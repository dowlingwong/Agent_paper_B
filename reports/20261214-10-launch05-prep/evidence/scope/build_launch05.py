#!/usr/bin/env python3
"""Build the launch-05 binding: runtime-05, launch-05, prior-attempts-v5, addendum F, run/gate scripts."""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def mapping_sha(m):
    return hashlib.sha256(json.dumps(m, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def dump(path, obj, indent=1):
    path.write_text(json.dumps(obj, indent=indent, sort_keys=True) + "\n")

ap = argparse.ArgumentParser()
ap.add_argument("--root", default="/home/dowling/r1_tracks/d3c_smoke_20261213a")
ap.add_argument("--worker-cgroup", required=True)
ap.add_argument("--driver-pane-pid", type=int, required=True)
ap.add_argument("--driver-cgroup", required=True)
ap.add_argument("--attestation", required=True)
ap.add_argument("--identity", required=True)
ap.add_argument("--adapter-argv", required=True, help="JSON list of the real adapter argv")
ap.add_argument("--attempt-root", required=True)
a = ap.parse_args()

R = Path(a.root)
C = R / "launch-binding/launch05"
C.mkdir(parents=True, exist_ok=True)
SRC = R / "launch-binding/launch04c"
ATT = R / "attempts/d3c-smoke-20261213b"
OUT_ROOT = Path(a.attempt_root)
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440"
E3_SHA = "19323800175b1f65221c98f42846a37b4fd52f55a0943289f2fb61ef41b54e3e"
DRIVER_SHA = "95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525"
SIDECAR_SHA = "d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851"
REVIEW = "a3ab0f61f58c5d6e904f7464e4081d607de523cb"
PAPER = R / "launch-04c/paper"
HARNESS = R / "launch-04c/harness"
assert sha(NOTE) == NOTE_SHA
assert sha(SRC / "ADDENDUM_D3C_20261214E3.md") == E3_SHA
assert subprocess.check_output(["git", "-C", str(PAPER), "rev-parse", "HEAD"], text=True).strip() == "c2bdf9aa8d2b6072f76d903c53140727d22e0ed5"
assert subprocess.check_output(["git", "-C", str(HARNESS), "rev-parse", "HEAD"], text=True).strip() == "100dd560a3819853aebe2d366eca581e0bd3014a"
assert not subprocess.check_output(["git", "-C", str(PAPER), "status", "--porcelain"], text=True).strip()
assert not subprocess.check_output(["git", "-C", str(HARNESS), "status", "--porcelain"], text=True).strip()

# receipts and launcher: copy exact bytes
for name in ("final-fixture-receipt.json", "launch-fixture-receipt.json", "matched-suite.json",
             "snapshot-policy.json", "d3c_sidecar_launcher.py"):
    shutil.copy2(SRC / name, C / name)
assert sha(C / "d3c_sidecar_launcher.py") == SIDECAR_SHA
FINAL_SHA = sha(C / "final-fixture-receipt.json")
LFIX_SHA = sha(C / "launch-fixture-receipt.json")
SUITE_SHA = sha(C / "matched-suite.json")
SNAP_SHA = sha(C / "snapshot-policy.json")

# prior attempts v5: attempts 1..3 from v4 + attempt 4 (launch-04c STOP)
prior = json.loads((SRC / "prior-attempts-v4.json").read_text())
prior["current_attempt"] = 5
seal4 = sha(ATT / "launch-04/SHA256SUMS")
assert seal4 == "5408cb73aba8cc410b853cf0082193763704f3abbda556056c8ad1934a923f2d", seal4
prior["attempts"].append({
    "attempt": 4, "gpu_model": "NVIDIA GeForce RTX 4090", "launch_id": "d3c-smoke-20261213b",
    "paper_commit": "c2bdf9aa8d2b6072f76d903c53140727d22e0ed5",
    "root": str(ATT / "launch-04"), "seal_sha256": seal4,
    "worker_gpu_uuid": "GPU-4d623e76-7587-ee15-a633-46f60d220d94", "worker_host": "TASL-2"})
dump(C / "prior-attempts-v5.json", prior, indent=2)
PRIOR_SHA = sha(C / "prior-attempts-v5.json")

# runtime-05
rt = json.loads((SRC / "runtime-04c.json").read_text())
rt["sidecar_runtime_path"] = str(C / "d3c_sidecar_launcher.py")
rt["sidecar_command"] = [
    "/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3", "-I", "-B",
    str(C / "d3c_sidecar_launcher.py"),
    "--launch", str(C / "launch-05.json"),
    "--runtime", str(C / "runtime-05.json"),
    "--paper", str(PAPER),
    "--record", str(R / "runtime/intents/d3c-smoke-20261213b-launch-05.json"),
    "--owner", "741fd30387da67c8a31ef5b488d31e11ff1a9abccdc2de2a75b535bc9d8308b0",
    "--port", "8765",
]
rt["worker_cgroup_parent"] = a.worker_cgroup
rt["own_pids"] = [a.driver_pane_pid]
rt["proposer_attestation_path"] = a.attestation
rt["proposer_attestation_sha256"] = sha(a.attestation)
rt["proposer_identity_path"] = a.identity
rt["proposer_identity_sha256"] = sha(a.identity)
argv = json.loads(a.adapter_argv)
assert isinstance(argv, list) and argv and all(isinstance(x, str) and x for x in argv)
rt["proposer_adapter"]["argv"] = argv
rt["proposer_adapter"]["path"] = argv[1]
rt["proposer_adapter"]["sha256"] = "02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d"
rt["worker_scope"] = {
    "child_cgroup_creation": "verified: mkdir in the delegated scope succeeded",
    "create_argv": ["systemd-run", "--user", "--scope", "--collect", "--unit",
                    "d3c-smoke-worker-launch05-20261214a", "-p", "Delegate=yes",
                    "-p", "MemoryMax=8G", "-p", "MemorySwapMax=0", "sleep", "86400"],
    "delegated": True,
    "driver_and_sidecar_outside": True,
    "memory_max_bytes": 8589934592,
    "memory_swap_max": "0",
    "unit": "d3c-smoke-worker-launch05-20261214a",
    "driver_scope": {
        "unit": "d3c-smoke-launch05-driver-20261214a",
        "cgroup": a.driver_cgroup,
        "create_argv": ["systemd-run", "--user", "--scope", "--collect", "--unit",
                        "d3c-smoke-launch05-driver-20261214a", "-p", "Delegate=yes", "--",
                        "bash", "-c", "tmux -L d3c-l05 new-session -d -s main; sleep 86400"],
        "pane_pid": a.driver_pane_pid,
        "common_writable_ancestor": "app.slice",
        "placement_note": "driver scope and worker scope are siblings under app.slice; the run cgroup's common ancestor is the user-writable app.slice (why the join succeeds). Driver+sidecar remain outside the 8 GiB worker cgroup.",
    },
}
dump(C / "runtime-05.json", rt)
RT_SHA = sha(C / "runtime-05.json")

# launch-05
lp = json.loads((SRC / "launch-04c.json").read_text())
lp["attempt"] = 5
lp["notes"]["smoke_runtime_sha256"] = RT_SHA
lp["notes"]["launch_id_and_fresh_attempt_root"] = f"d3c-smoke-20261213b:{OUT_ROOT}"
lp["notes"]["independent_review_commit"] = REVIEW
dump(C / "launch-05.json", lp)
LAUNCH_SHA = sha(C / "launch-05.json")
assert sha(PAPER / "r1/c3/d3c_smoke.py") == DRIVER_SHA

# addendum F
PAPER_PINS_SHA = mapping_sha(rt["paper_file_pins"])
HARNESS_PINS_SHA = mapping_sha(rt["harness_file_pins"])
payload = {
    "schema": "r1_d3c_launch_binding/v1",
    "note_sha256": NOTE_SHA,
    "launch_spec_sha256": LAUNCH_SHA,
    "independent_review_commit": REVIEW,
    "launch_id_and_fresh_attempt_root": f"d3c-smoke-20261213b:{OUT_ROOT}",
    "driver_sha256": DRIVER_SHA,
    "final_fixture_receipt_path": str(C / "final-fixture-receipt.json"),
    "final_fixture_receipt_sha256": FINAL_SHA,
    "matched_suite_receipt_path": str(C / "matched-suite.json"),
    "matched_suite_receipt_sha256": SUITE_SHA,
    "launch_fixture_receipt_path": str(C / "launch-fixture-receipt.json"),
    "launch_fixture_receipt_sha256": LFIX_SHA,
    "prior_attempts_path": str(C / "prior-attempts-v5.json"),
    "prior_attempts_sha256": PRIOR_SHA,
    "paper_file_pins_sha256": PAPER_PINS_SHA,
    "harness_file_pins_sha256": HARNESS_PINS_SHA,
    "snapshot_policy_path": str(C / "snapshot-policy.json"),
    "snapshot_policy_sha256": SNAP_SHA,
    "pin_supersessions": {"sidecar": {
        "from_sha256": "ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857",
        "to_sha256": SIDECAR_SHA, "plan_row": "R1-D3C-PIN-SUPERSESSION-2"}},
}
addendum = f"""# D.3c launch-binding addendum r7 — `d3c-smoke-20261213b` attempt 5, launch-05 (final change set for Gate B)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, engineering only.
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256 `{NOTE_SHA}`.
**Launch commit.** `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`; harness `100dd560a3819853aebe2d366eca581e0bd3014a`.
**Independent review.** `review-20261213-d3c-combined-claude` @ `{REVIEW}` (consolidated pin-supersession fix ACCEPT; driver `{DRIVER_SHA}`, sidecar `{SIDECAR_SHA}`).
**Supersedes.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261214E3.md` (sha256 `{E3_SHA}`), which is unpublished. The signed note, harness, pins, launch id, hardware class and attempt-1..4 seals are unchanged.
**Status.** Final change set for Gate B; not published. No worker lease, sidecar, campaign or protected read is part of this preparation. A fresh TASL-7 proposer is started under the `gpu0` lease with the reviewed health adapter `02e74522…` immediately before this report; its attestation is bound in `runtime-05.json`.

**Basis of this retry.** `launch-04c` stopped in the first charged worker run's `preexec` (`STOP.json` `a22eb8f5…`, seal `5408cb73…`): the worker child could not join `…/d3c-smoke-worker-…scope/ar_…/cgroup.procs` with EACCES because the driver ran in `session-2145.scope` while the run cgroup was under `user@1008.service/app.slice/…`; their common ancestor `user-1008.slice` is root-owned. The sidecar loaded and passed the fixture; 0/8 campaigns, no admission, no model call. This is an infrastructure placement defect, not an outcome.

**Placement fix (option A, no pinned-file change).** The launch shell/driver now runs in a fresh delegated driver scope `d3c-smoke-launch05-driver-20261214a.scope` under `app.slice`; the 8 GiB worker cgroup is a fresh sibling delegated scope `d3c-smoke-worker-launch05-20261214a.scope` under the same `app.slice`. The common ancestor of the driver and every run cgroup is therefore the user-writable `app.slice`, which is what the join requires, while the driver and sidecar stay outside the worker's 8 GiB host-memory limit. `worker_cgroup_parent` and `own_pids` are rebound in `runtime-05.json`; the exact create commands are recorded there. Gate A now includes a live no-GPU fork+join probe that creates a throwaway child cgroup under the worker scope and forks a child through the SAME `isolation.join_cgroup_preexec` path; it passed.

**Preparation receipts at the launch commit.** The final-fixture receipt was regenerated at `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5` on harness `100dd560a3819853aebe2d366eca581e0bd3014a` (sha256 `{FINAL_SHA}`); the `d3c_launch_fixture/v1` receipt is `{LFIX_SHA}`; the matched full suite (base `8d7b1a3e`, tip `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`) has no new FAILED/ERROR id (receipt `{SUITE_SHA}`). The checkouts `launch-04c/paper` and `launch-04c/harness` are clean at those commits. No worker lease, GPU worker, sidecar start, campaign or protected read was used.

**History.** `launch-01` (`f65d58a1…`, seal `a1f287e1…`), `launch-02` (`5a3cadd6…`, seal `9b26a1f3…`) and `launch-03` (`6c86e2f7…`, seal `19b6a505…`) on `e277cf48…`, and `launch-04c` (`a22eb8f5…`, seal `5408cb73…`) on `c2bdf9aa…`, are bound in `prior-attempts-v5.json`. The `launch-04` and `launch-04b` preparations stopped before any attempt root was created and are not prior attempts.

**Final binding.** The launch spec is `{LAUNCH_SHA}` (attempt 5, root `launch-05`); the runtime is `{RT_SHA}`. The sidecar command names `launch-05.json`, `runtime-05.json`, the fresh `…-launch-05.json` intent, the clean `launch-04c/paper` at `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`, the accepted launcher `{SIDECAR_SHA}` and a fresh ownership token. `pin_supersessions` lists only the sidecar transition for attempts 1–3; attempt 4 already carries the launch pins.

```json
{json.dumps(payload, indent=1, sort_keys=True)}
```
"""
(C / "ADDENDUM_D3C_20261214F.md").write_text(addendum)
ADD_SHA = sha(C / "ADDENDUM_D3C_20261214F.md")

# run script
run = f"""#!/usr/bin/env bash
# compute/20261213-10 phase 5 - D.3c engineering smoke attempt 5 (launch-05), after "D.3c launch-05 go".
# Stable remote name: d3c-smoke-launch-05-20261214a. One invocation, no retry.
set -uo pipefail
R={R}
PAPER=$R/launch-04c/paper
HARNESS=$R/launch-04c/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
C=$R/launch-binding/launch05
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-05
LOG=$ATT/launch-05.driver.log
NOTE=$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${{ADD:-$C/ADDENDUM_D3C_20261214F.md}}
NOTE_SHA={NOTE_SHA}
LAUNCH=$C/launch-05.json
RUNTIME=$C/runtime-05.json
LAUNCH_SHA={LAUNCH_SHA}
RUNTIME_SHA={RT_SHA}
: "${{ADD_SHA:?set ADD_SHA to the published addendum F sha256}}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-05-20261214a task=compute/20261213-10 phase=5 host=TASL-2 attempt=launch-05"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || {{ echo "STOP: note hash" >&2; exit 2; }}
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || {{ echo "STOP: addendum hash" >&2; exit 2; }}
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || {{ echo "STOP: launch-05 hash" >&2; exit 2; }}
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || {{ echo "STOP: runtime-05 hash" >&2; exit 2; }}
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \\
  "$PY" -m r1.c3.d3c_smoke \\
    --note "$NOTE" --note-sha256 "$NOTE_SHA" \\
    --binding "$ADD" --binding-sha256 "$ADD_SHA" \\
    --launch "$LAUNCH" --runtime "$RUNTIME" \\
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-05.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
"""
(C / "run-launch-05.sh").write_text(run)
(C / "run-launch-05.sh").chmod(0o755)

# static walk
walk = f"""#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
R = Path("{R}")
PAPER = R / "launch-04c/paper"
C = R / "launch-binding/launch05"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "{NOTE_SHA}"
ADD = C / "ADDENDUM_D3C_20261214F.md"
ADD_SHA = "{ADD_SHA}"
LAUNCH = C / "launch-05.json"
RUNTIME = C / "runtime-05.json"
EXPECT_LAUNCH = "{LAUNCH_SHA}"
EXPECT_RUNTIME = "{RT_SHA}"
assert hashlib.sha256(ADD.read_bytes()).hexdigest() == ADD_SHA
assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == EXPECT_LAUNCH
assert hashlib.sha256(RUNTIME.read_bytes()).hexdigest() == EXPECT_RUNTIME
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Run
note, note_sha = S.load_signed_note(NOTE, NOTE_SHA)
binding = S.load_launch_binding(ADD, ADD_SHA, note_sha)
launch_raw = LAUNCH.read_bytes(); launch_sha = hashlib.sha256(launch_raw).hexdigest()
spec = Run.LaunchSpec.from_launch(json.loads(launch_raw))
runtime, runtime_sha = S.load_runtime(RUNTIME, spec.notes["smoke_runtime_sha256"])
assert spec.notes["independent_review_commit"] == binding["independent_review_commit"]
assert binding["driver_sha256"] == S.sha256_file(Path(S.__file__))
S._check_pin_supersessions(S._pin_supersessions(binding["pin_supersessions"]), spec.pins)
assert S._mapping_sha(runtime["paper_file_pins"]) == binding["paper_file_pins_sha256"]
assert S._mapping_sha(runtime["harness_file_pins"]) == binding["harness_file_pins_sha256"]
repo = Path(S.__file__).resolve().parents[2]
for rel, digest in runtime["paper_file_pins"].items(): S._check_file_pin(repo / rel, digest, f"paper pin {{rel}}")
for rel, digest in runtime["harness_file_pins"].items(): S._check_file_pin(Path(runtime["harness_root"]) / rel, digest, f"harness pin {{rel}}")
S._validate_final_fixture_receipt(binding, spec)
S._validate_matched_suite_receipt(binding, note, spec)
S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out)
print("PASS bindings, file pins, receipts, launch fixture, preconditions, prior attempts")
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts:", [r.get("attempt") for r in prior.get("attempts", [])])
print("OUT_ROOT_ABSENT", not out.exists() and not out.is_symlink())
"""
(C / "static_walk_05.py").write_text(walk)

# gate A live
live = f"""#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
R = Path("{R}")
PAPER = R / "launch-04c/paper"
C = R / "launch-binding/launch05"
NOTE = R / "launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md"
NOTE_SHA = "{NOTE_SHA}"
ADD = C / "ADDENDUM_D3C_20261214F.md"
ADD_SHA = "{ADD_SHA}"
LAUNCH = C / "launch-05.json"; RUNTIME = C / "runtime-05.json"
EXPECT_LAUNCH = "{LAUNCH_SHA}"; EXPECT_RUNTIME = "{RT_SHA}"
assert hashlib.sha256(ADD.read_bytes()).hexdigest() == ADD_SHA
assert hashlib.sha256(LAUNCH.read_bytes()).hexdigest() == EXPECT_LAUNCH
assert hashlib.sha256(RUNTIME.read_bytes()).hexdigest() == EXPECT_RUNTIME
sys.path.insert(0, str(PAPER))
from r1.c3 import d3c_smoke as S
from r1.c3 import d3c_runner as Run
note, note_sha = S.load_signed_note(NOTE, NOTE_SHA)
binding = S.load_launch_binding(ADD, ADD_SHA, note_sha)
launch_raw = LAUNCH.read_bytes(); launch_sha = hashlib.sha256(launch_raw).hexdigest()
spec = Run.LaunchSpec.from_launch(json.loads(launch_raw))
runtime, runtime_sha = S.load_runtime(RUNTIME, spec.notes["smoke_runtime_sha256"])
focused = S.validate_bindings(note, spec, runtime, launch_spec_sha256=launch_sha, runtime_sha256=runtime_sha, binding=binding)
S.validate_runtime_files(spec, runtime)
launch_fixture = S._validate_launch_fixture_receipt(binding, runtime, spec)
pre = Run.check_preconditions(spec)
out_root = spec.notes["launch_id_and_fresh_attempt_root"].split(":", 1)[1]
out = S._validate_attempt_root_binding(spec, binding, out_root)
prior = S._validate_prior_attempts(binding, spec, out)
repo = Path(S.__file__).resolve().parents[2]
S._validate_live_checkout(repo, spec)
S._validate_harness_checkout(runtime, spec)
live = S._validate_live_runtime(runtime, spec)
result = {{"schema": "d3c_gate_a_live/v1", "pass": True, "launch_spec_sha256": launch_sha,
          "runtime_sha256": runtime_sha, "addendum_sha256": ADD_SHA,
          "driver_sha256": S.sha256_file(Path(S.__file__)),
          "check_preconditions": pre, "prior_attempts": [r.get("attempt") for r in prior.get("attempts", [])],
          "launch_fixture_call_index": launch_fixture["call_index"],
          "live_runtime": {{k: live[k] for k in ("cgroup_parent", "memory_max", "memory_swap_max",
                                                "worker_cpu_list", "gpu_uuid", "gpu_model", "gpu_driver")}},
          "live_proposer": live["proposer"], "out_root": str(out), "out_root_absent": not out.exists() and not out.is_symlink()}}
(C / "gate-a-live-05.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\\n")
print("PASS validate_bindings")
print("PASS validate_runtime_files")
print("PASS _validate_launch_fixture_receipt:", launch_fixture["call_index"])
print("PASS check_preconditions:", pre["verdict"], "campaigns", pre["campaigns"])
print("PASS _validate_prior_attempts:", [r.get("attempt") for r in prior.get("attempts", [])])
print("PASS _validate_live_checkout")
print("PASS _validate_harness_checkout")
print("PASS _validate_live_runtime:", json.dumps({{k: live[k] for k in ("cgroup_parent", "memory_max", "memory_swap_max", "worker_cpu_list", "gpu_uuid", "gpu_model", "gpu_driver")}}, sort_keys=True))
print("PASS _validate_live_proposer:", json.dumps(live["proposer"], sort_keys=True))
print("OUT_ROOT_ABSENT", result["out_root_absent"])
"""
(C / "gate_a_live_05.py").write_text(live)

gate = f"""#!/usr/bin/env bash
# Gate A for launch-05: static walk + driver value-free pre-lease sequence + live fork+join probe.
# MUST run from the launch shell inside the driver scope d3c-smoke-launch05-driver-20261214a.scope.
set -uo pipefail
R={R}
C=$R/launch-binding/launch05
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-05.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-05: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-04c/harness" PYTHONPATH="$R/launch-04c/paper" PYTHONDONTWRITEBYTECODE=1 \\
  "$PY" static_walk_05.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-05: driver value-free pre-lease sequence" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-04c/harness" PYTHONPATH="$R/launch-04c/paper" PYTHONDONTWRITEBYTECODE=1 \\
  "$PY" gate_a_live_05.py >> "$OUT" 2>&1
RC2=$?
echo "LIVE_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-05: live fork+join probe (same isolation.join_cgroup_preexec)" | tee -a "$OUT"
"$PY" "$R/runtime/probe_join_05.py" "$(cat $R/runtime/launch05-scope/worker_cgroup.txt)" "$R/launch-04c/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3)) > "$C/gate-a-05.exit"
"""
(C / "run-gate-a-05.sh").write_text(gate)
(C / "run-gate-a-05.sh").chmod(0o755)

summary = {
    "launch_spec_sha256": LAUNCH_SHA, "runtime_sha256": RT_SHA,
    "addendum_sha256": ADD_SHA, "prior_attempts_sha256": PRIOR_SHA,
    "final_fixture_sha256": FINAL_SHA, "launch_fixture_sha256": LFIX_SHA,
    "matched_suite_sha256": SUITE_SHA, "snapshot_policy_sha256": SNAP_SHA,
    "paper_file_pins_sha256": PAPER_PINS_SHA, "harness_file_pins_sha256": HARNESS_PINS_SHA,
    "attestation_sha256": rt["proposer_attestation_sha256"], "identity_sha256": rt["proposer_identity_sha256"],
    "worker_cgroup_parent": a.worker_cgroup, "own_pids": rt["own_pids"],
}
print(json.dumps(summary, indent=1, sort_keys=True))
(C / "BUILD_SUMMARY.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
