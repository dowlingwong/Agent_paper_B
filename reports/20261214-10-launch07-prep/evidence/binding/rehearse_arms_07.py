#!/usr/bin/env python3
"""Full 4-arm value-free stub rehearsal for D.3c launch-07.

For every arm A0/A2/A3/A5, node and seed in the launch:
  * run the exact HarnessCampaign.campaign -> campaign_v2_diff.run_v2_diff_campaign
    setup path (A2/A3/A5 pin the node tree with the dataset manifest pin before
    the baseline run);
  * intercept the first runner call with a stub that builds the working-copy
    workspace, checks the frozen-file pins and the pinned workspace tree, then
    creates a run cgroup under the bound worker scope and forks a child through
    isolation.join_cgroup_preexec (no worker process is executed, no model call).
Then refusal checks on tampered data and an extra escaping symlink.
"""
from __future__ import annotations
import hashlib, json, os, shutil, sys, traceback
from pathlib import Path

ENV = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch06/rehearsal-env.json")
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch06/rehearsal")
env = json.loads(ENV.read_text())
ROOT = Path(env["root"]); PAPER = Path(env["paper"]); HARNESS = Path(env["harness"])
NOTE = Path(env["note"]); ADD = Path(env["addendum"])
LAUNCH = Path(env["launch"]); RUNTIME = Path(env["runtime"])
if OUT.exists():
    raise SystemExit(f"STOP: rehearsal output exists: {OUT}")
OUT.mkdir(parents=True)

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

assert sha(ADD) == env["addendum_sha256"]
assert sha(LAUNCH) == env["launch_sha256"]
assert sha(RUNTIME) == env["runtime_sha256"]
sys.path.insert(0, str(PAPER))
sys.path.insert(0, str(HARNESS / "src"))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Run
from autoresearch.trackg import isolation, controller_v2_diff as C2

note, note_sha = S.load_signed_note(NOTE, env["note_sha256"])
binding = S.load_launch_binding(ADD, env["addendum_sha256"], note_sha)
launch_raw = LAUNCH.read_bytes(); launch_sha = hashlib.sha256(launch_raw).hexdigest()
spec = Run.LaunchSpec.from_launch(json.loads(launch_raw))
runtime, runtime_sha = S.load_runtime(RUNTIME, spec.notes["smoke_runtime_sha256"])
# static binding validation (incl. receipts, pins, proposer attestation statically)
S.validate_bindings(note, spec, runtime, launch_spec_sha256=launch_sha,
                    runtime_sha256=runtime_sha, binding=binding)
S.validate_runtime_files(spec, runtime)
root, campaign_mod, manager_mod, node_mod, runner_mod = S._load_harness(runtime)
node_spec = node_mod.TrackGNodeSpec.from_mapping(json.loads(Path(runtime["node_spec_path"]).read_text()))
assert node_spec.raw_sha256 == spec.node_spec_sha256["mlgym_fmnist"]
assert node_spec.isolation is not None
node_dir = Path(runtime["node_dir"])
assert (node_dir / "data").is_symlink()

# Build the exact campaign factory (controllers, managers, TimedRunner, pins; no network/GPU).
campaign_out = OUT / "campaign_out"
factory = S.build_campaign_factory(spec, runtime, campaign_out, sidecar_url=runtime["sidecar_url"], sidecar_pid=None)
factory.code_state_hasher = None

class RehearsalReached(Exception):
    def __init__(self, record):
        self.record = record

state = {"arm": None, "seed": None}

class CgroupJoinError(RuntimeError):
    pass

def _selfcg():
    for line in open("/proc/self/cgroup"):
        if line.startswith("0::"):
            return line.strip().split("::", 1)[1]
    raise RuntimeError("no cgroup v2 line in /proc/self/cgroup")

def stub_run(self, run_id, limits, **kwargs):
    rec = {"run_id": run_id, "arm": state["arm"], "seed": state["seed"],
           "node": self.spec.name, "status": "START", "worker_executed": False, "model_called": False}
    try:
        run_dir, work = self.prepare(run_id)
        rec["workspace"] = str(work)
        rec["workspace_built"] = True
        copied = isolation.frozen_file_hashes(work, self.spec.frozen_paths)
        rec["frozen_file_pins_match"] = copied == self.frozen_pin
        if copied != self.frozen_pin:
            raise RuntimeError("frozen-file pins differ after workspace copy")
        dm = spec.pins["dataset"] if (work / "data").is_symlink() else None
        snap = C2.pin_tree(work, data_manifest_sha256=dm)
        snap.verify()
        rec["workspace_tree_sha256"] = snap.sha256
        rec["data_symlink_pinned_with_manifest"] = dm is not None
        if dm is not None:
            rec["data_link_target"] = os.readlink(work / "data")
        if limits.cgroup_parent is None:
            raise RuntimeError("no cgroup_parent on limits")
        rc = isolation.RunCgroup.create(Path(limits.cgroup_parent), "rehearsal-" + run_id)
        rec["run_cgroup"] = str(rc.path)
        r, w = os.pipe()
        pid = os.fork()
        if pid == 0:
            os.close(r)
            try:
                isolation.join_cgroup_preexec(rc)()
                msg = "CHILD_CGROUP " + _selfcg()
            except OSError as exc:
                msg = "JOIN_ERR %r" % (exc,)
            os.write(w, msg.encode())
            os._exit(0)
        os.close(w)
        data = os.read(r, 4096).decode()
        os.waitpid(pid, 0)
        rec["join_output"] = data.strip()
        run_cg = str(rc.path).removeprefix("/sys/fs/cgroup")
        rec["join_pass"] = data.strip() == ("CHILD_CGROUP " + run_cg)
        removed = rc.remove()
        rec["run_cgroup_removed"] = bool(removed)
        if not rec["join_pass"] or not removed:
            raise CgroupJoinError(f"cgroup join/remove failed: {rec['join_output']} removed={removed}")
        rec["status"] = "PRE_WORKER_SETUP_PASS"
    except Exception as exc:
        rec["status"] = "STOP"
        rec["error"] = f"{type(exc).__name__}: {exc}"
        if isinstance(exc, RehearsalReached):
            raise
        # record then propagate as a controlled stop record
        raise RehearsalReached(rec) from exc
    rec["stub_stopped_before_first_worker_run_and_model_call"] = True
    raise RehearsalReached(rec)

# monkeypatch the base runner method used by TimedRunner.run via super()
runner_mod.WorkingCopyRunner.run = stub_run

arms_results = []
overall = True
for seed in spec.instance_seeds["mlgym_fmnist"]:
    for arm in spec.arms:
        state["arm"] = arm; state["seed"] = seed
        inst = Run.instance_id(spec, "mlgym_fmnist", seed)
        runs_root = OUT / "arms" / arm / inst / "runs"
        rec = {"arm": arm, "node": "mlgym_fmnist", "seed": seed, "instance_id": inst,
               "status": "NOT_RUN"}
        try:
            campaign = factory(arm, "mlgym_fmnist", seed)
            campaign(runs_root=runs_root, record_gate=lambda _record: None)
            rec["status"] = "STOP"
            rec["error"] = "campaign returned without reaching the first runner setup"
        except RehearsalReached as reached:
            rec.update(reached.record)
        except Exception as exc:
            rec["status"] = "STOP"
            rec["error"] = f"{type(exc).__name__}: {exc}"
            rec["traceback"] = traceback.format_exc()[-2000:]
        if rec.get("status") != "PRE_WORKER_SETUP_PASS":
            overall = False
        arms_results.append(rec)
        print(json.dumps({"arm": arm, "seed": seed, "status": rec.get("status"),
                          "join_pass": rec.get("join_pass"), "workspace_pin": rec.get("workspace_tree_sha256"),
                          "error": rec.get("error")}, sort_keys=True), flush=True)
        (OUT / "arms").mkdir(parents=True, exist_ok=True)
        (OUT / "arms" / f"{arm}_{inst}.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")

# tampered-data refusal: copy data (53 MB) and tamper one byte, pin must refuse
tamper_dir = OUT / "tamper"
tamper_dir.mkdir(parents=True, exist_ok=True)
node_copy = tamper_dir / "node_tampered"
data_copy = tamper_dir / "data_copy"
shutil.copytree(node_dir, node_copy, symlinks=True)
shutil.copytree((node_dir / "data").resolve(), data_copy, symlinks=True)
os.chmod(data_copy / "train_y.npy", 0o600)
with open(data_copy / "train_y.npy", "ab") as fh:
    fh.write(b"x")
os.unlink(node_copy / "data")
os.symlink(data_copy, node_copy / "data")
tamper_result = {"tampered_file": "train_y.npy", "expected": "D3CContractError", "pass": False}
try:
    C2.pin_tree(node_copy, data_manifest_sha256=spec.pins["dataset"])
    tamper_result["error"] = "pin_tree accepted tampered data"
except C2.D3CContractError as exc:
    tamper_result["pass"] = True
    tamper_result["error"] = str(exc)
except Exception as exc:
    tamper_result["error"] = f"unexpected {type(exc).__name__}: {exc}"
if not tamper_result["pass"]:
    overall = False

# extra escaping symlink refusal
node_copy2 = tamper_dir / "node_extra_symlink"
shutil.copytree(node_dir, node_copy2, symlinks=True)
os.symlink("/etc/hostname", node_copy2 / "extra_escape")
extra_result = {"expected": "D3CContractError", "pass": False}
try:
    C2.pin_tree(node_copy2, data_manifest_sha256=spec.pins["dataset"])
    extra_result["error"] = "pin_tree accepted an extra escaping symlink"
except C2.D3CContractError as exc:
    extra_result["pass"] = True
    extra_result["error"] = str(exc)
except Exception as exc:
    extra_result["error"] = f"unexpected {type(exc).__name__}: {exc}"
if not extra_result["pass"]:
    overall = False

summary = {
    "schema": "d3c_gate_a_rehearsal/v1",
    "pass": overall,
    "launch_spec_sha256": launch_sha,
    "runtime_sha256": runtime_sha,
    "addendum_sha256": env["addendum_sha256"],
    "driver_sha256": sha(PAPER / "r1/c3/d3c_smoke.py"),
    "harness_commit": spec.harness_commit,
    "paper_commit": spec.paper_commit,
    "node_spec_sha256": spec.node_spec_sha256["mlgym_fmnist"],
    "dataset_pin": spec.pins["dataset"],
    "arms": arms_results,
    "tampered_data_refusal": tamper_result,
    "extra_symlink_refusal": extra_result,
    "no_worker_executed": True,
    "no_model_called": True,
    "no_lease_acquired": True,
}
(OUT / "rehearsal-summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
print(json.dumps({"rehearsal_pass": overall, "arms": len(arms_results),
                  "tampered_data_refusal": tamper_result["pass"],
                  "extra_symlink_refusal": extra_result["pass"]}, sort_keys=True), flush=True)
raise SystemExit(0 if overall else 2)
