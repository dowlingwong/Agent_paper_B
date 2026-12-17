#!/home/dwong/anaconda3/bin/python3
"""Addendum 3 rehearsal: pinned wrapper + real A._manager + real client + loopback proposer.

Runs one whole F and one whole X campaign of a synthetic test roster through
a4_pilot_batch, with a loopback stand-in answering /v1/chat/completions (first
request HTTP 500, later valid manager_proposal/v1 JSON), then checks the pair.
Also builds the "before" run with the old wrapper (no clientdeps on the
controller path), which must pass wrapper verify and then fail in the campaign
with ImportError.  No production root, service, real seed, GPU or sealed input.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

MODE = sys.argv[1] if len(sys.argv) > 1 else "after"
if MODE not in ("before", "after"):
    raise SystemExit("usage: run_add3_rehearsal.py before|after [base]")
BASE = Path(sys.argv[2] if len(sys.argv) > 2 else "/var/tmp/pbc-20261217-39-add3-rehearsal").resolve()
STAGING = Path("/dev/shm/pbc-20261217-39-staging")
CLIENTDEPS = Path("/var/tmp/pbc-20261217-39-clientdeps/clientdeps")
CLIENTDEPS_LIST = Path("/var/tmp/pbc-20261217-39-clientdeps/clientdeps.sha256")
PY = "/home/dwong/anaconda3/bin/python3"
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
NEW_COMMIT = "7646276a9efbb4a166be1142c7f30e62623c2320"  # local -38 candidate code
V5_PINS = Path("/dev/shm/pbc-20261217-30-staging-local/pins-full.json")
ADD3 = BASE / "add3-src"
ROOT = BASE / f"{MODE}_root"
OUTFILE = BASE / f"{MODE}_result.json"

if ROOT.exists():
    shutil.rmtree(ROOT)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def free_port() -> int:
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def wait_health(url: str, timeout: float = 20.0) -> bool:
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        try:
            with urllib.request.urlopen(url, timeout=1) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.05)
    return False


def patch_allowlist(wrapper: Path, root: Path, old_line: str | None = None) -> None:
    text = wrapper.read_text()
    if old_line is None:
        lines = text.splitlines(keepends=True)
        for i, line in enumerate(lines):
            if line.startswith("ALLOWED_DURABLE_ROOTS = ("):
                old_line = line.rstrip("\n")
                break
    if old_line is None or old_line not in text:
        raise RuntimeError("ALLOWED_DURABLE_ROOTS line not found")
    replacement = f'ALLOWED_DURABLE_ROOTS = ("{root}",)'
    wrapper.write_text(text.replace(old_line, replacement, 1))


def load_json(path: Path):
    return json.loads(path.read_text())


# ---------------------------------------------------------------- build test root
subprocess.run(["cp", "-a", str(STAGING), str(ROOT)], check=True)
# New commit for the candidate code (local -38), detached and clean.
src = ROOT / "src"
if subprocess.run(["git", "-C", str(src), "cat-file", "-e", f"{NEW_COMMIT}^{{commit}}"],
                  capture_output=True).returncode != 0:
    subprocess.run(["git", "-C", str(src), "fetch", "-q", "origin",
                    "refs/heads/local-20261217-38-a4-v6:refs/remotes/origin/local-20261217-38-a4-v6"],
                   check=True)
subprocess.run(["git", "-C", str(src), "checkout", "-q", "--detach", NEW_COMMIT], check=True)
subprocess.run(["git", "-C", str(src), "checkout", "-q", "--", "."], check=True)
subprocess.run(["git", "-C", str(src), "clean", "-qfd"], check=True)
head = subprocess.check_output(["git", "-C", str(src), "rev-parse", "HEAD"], text=True).strip()
status = subprocess.check_output(["git", "-C", str(src), "status", "--porcelain",
                                  "--untracked-files=all"], text=True).strip()
assert head == NEW_COMMIT and status == "", (head, status)

# Clientdeps folder and digest list (controller only; present in both before and after).
shutil.copytree(CLIENTDEPS, ROOT / "clientdeps", symlinks=True)
shutil.copy2(CLIENTDEPS_LIST, ROOT / "clientdeps.sha256")
# Loopback proposer binary and fake model.
shutil.copy2(BASE / "loopback_proposer", ROOT / "loopback_proposer")
(ROOT / "fake_model.gguf").write_bytes(b"GGUF-loopback-stand-in-test-model\n")
# Deploy helpers.
(ROOT / "deploy").mkdir(exist_ok=True)
for name in ("stub_sidecar_add3.py", "nvidia_smi.py"):
    shutil.copy2(ADD3 / name, ROOT / "deploy" / name)
(ROOT / "fakebin").mkdir(exist_ok=True)
shutil.copy2(ADD3 / "nvidia_smi.py", ROOT / "fakebin" / "nvidia-smi")
(ROOT / "fakebin" / "nvidia-smi").chmod(0o755)

# Wrapper: old for before, new (staged) for after; allowlist patched to this test root.
if MODE == "before":
    wrapper_text = (ADD3 / "old_launch_wrapper.py").read_text()
    wrapper_path = ROOT / "launch_wrapper.py"
    wrapper_path.write_text(wrapper_text)
else:
    wrapper_path = ROOT / "launch_wrapper.py"
wrapper_path.chmod(0o755)
patch_allowlist(wrapper_path, ROOT)

# Import r1 helpers from the test root's src (current candidate code).
for p in (str(HARNESS / "src"), str(src), str(PYDEPS)):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

from r1.c3 import live_ablation as LA  # noqa: E402
from r1.c3 import a4_pilot_batch as PB  # noqa: E402
from r1.c3 import a4_seed_roster as RS  # noqa: E402
from r1.c3.serve import Pin, write_fake_pin  # noqa: E402

# Test seed roster only (no real seeds).
roster = RS.build_roster(start_base=13_000_001, audit_base=13_200_001,
                         confirmation_block=(13_100_001, 13_100_427), seed=20261222)
RS.check_roster(roster)
roster_path = ROOT / "roster.json"
write_json(roster_path, roster)
first_start = roster["starts"][0]
assert first_start["task"] == "digits_mlp" and first_start["arm_order"] == ["F", "X"], first_start
real_start_seeds = set(range(11_000_001, 11_000_057))
assert not (real_start_seeds & {s["start_seed"] for s in roster["starts"]})

# Test reduced-X payload.
features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
base_features = list(LA.X_BASE_FEATURES)
y = [1.0 / 12.0] * 12
x_payload = {
    "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "addendum-3 loopback test",
    "features": features, "base_features": base_features,
    "modes": ["append_only_summary", "none"], "second_mode": "none",
    "k_neighbors": 20, "shrinkage": 10,
    "tasks": {
        "digits_mlp": {"means": [0.0] * len(base_features), "sds": [1.0] * len(base_features),
                       "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y},
    },
}
x_model = ROOT / "x_model.json"
x_model.write_bytes(json.dumps(x_payload, sort_keys=True, separators=(",", ":")).encode() + b"\n")

observed = {
    "model": "NVIDIA L40S", "proposer_model": "gemma4_31b", "memory_check": "pass",
    "lease": True, "gpu_uuid": "GPU-TEST-PROPOSER", "driver": "570.211.01",
    "memory_total": 46068, "memory_free": 31000, "other_processes_start": 0,
    "other_processes_end": 0, "request": "addendum-3 loopback rehearsal", "scope": "tier-2 test",
    "environment_freeze": "fake", "host_class": "deepthought",
    "lease_path": str(ROOT / "r1_locks" / "GPU-TEST-PROPOSER.lock"),
    "chunk_start_utc": "2026-12-17T00:00:00Z",
}
observed_path = ROOT / "observed.json"
write_json(observed_path, observed)

side_ready = ROOT / "deploy" / "sidecar-pin"
sidecar_digest = Pin.load(write_fake_pin(side_ready)).digest
prop_port, side_port = free_port(), free_port()
while side_port == prop_port:
    side_port = free_port()
proposer_log = ROOT / "proposer_requests.log"
server_path = ROOT / "loopback_proposer"
model_path = ROOT / "fake_model.gguf"
service_argv = [str(server_path), "-m", str(model_path), "--host", "127.0.0.1",
                "--port", str(prop_port), "--log", str(proposer_log)]

ids = [f"{first_start['campaign_id']}:{arm}" for arm in first_start["arm_order"]]
base_pins = load_json(V5_PINS)
pins = copy.deepcopy(base_pins)
pins.pop("durable_root_storage", None)
pins.pop("storage", None)
pins["code_commit"] = head
pins["repo_root"] = str(src)
pins["harness_root"] = str(HARNESS)
pins["observed_path"] = str(observed_path)
pins["durable_root"] = str(ROOT)
pins["batch_output_root"] = str(ROOT / "batch-output")
pins["launch_wrapper"] = {"path": str(wrapper_path), "sha256": sha(wrapper_path)}
pins["lease_runner"] = {"path": str(ROOT / "lease_runner.py"), "sha256": sha(ROOT / "lease_runner.py")}
pins["audit_worker"] = {
    "worker_python": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
    "worker_prefix": "/ceph/dwong/r1_prepare_20261025/venv",
    "worker_versions": {"numpy": "2.4.4", "pandas": "3.0.3",
                        "scikit-learn": "1.8.0", "scipy": "1.17.1"},
    "package_list_sha256": "a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3",
}
pins["audit_data_caches"] = {
    "root": str(ROOT / "data_cache_20261127T134927Z"),
    "tree_sha256": {
        "openml_breast_w": "c07486003c351332ada3af669be284a94d929dba0568f7f6f87c2cd2ec0c623d",
        "openml_climate": "20bae0312d3750efc45632fe893e7b6a2719a907e3bfad46b47af5b8ad900c96",
        "openml_credit_approval": "f8560292acaba9713915f19307ea85c34d95c8a636463cef977bd134f6fa679a",
        "openml_ionosphere": "d6c036c746ef15dccd56637c1fa166430612bb6c95bc133ba217b4b2b0239635",
        "openml_sonar": "7946ab0063d6a627c59f3f9363a976377f7277fc4a02490a69a0517ca76f3cb3",
        "openml_wdbc": "0050c06b866ce8663b4b91654274d381115341a63151639509ac2dc8cc55a2a1",
    },
}
pins["audit_thread_vars"] = {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
                             "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"}
pins["lease_lock_dir"] = str(ROOT / "r1_locks")
pins["lease_record_dir"] = str(ROOT / "lease-records")
pins["a4_pins"] = {
    "sidecar": {"url": f"http://127.0.0.1:{side_port}", "expected_digest": sidecar_digest},
    "x_model": {"path": str(x_model), "sha256": sha(x_model)},
}
pins["bindings"] = {
    "x_model": {"path": str(x_model), "sha256": sha(x_model)},
    "donor_counts": {"path": str(ROOT / "donor_counts_by_cell_and_fold.json"),
                     "sha256": sha(ROOT / "donor_counts_by_cell_and_fold.json")},
    "folds": {"path": str(ROOT / "folds.json"), "sha256": sha(ROOT / "folds.json")},
    "seed_registry": {"path": str(roster_path), "sha256": sha(roster_path)},
}
pins["runtime"] = {
    "proposer_model_path": str(model_path),
    "proposer_server_path": str(server_path),
    "proposer_health_url": f"http://127.0.0.1:{prop_port}/health",
    "sidecar_health_url": f"http://127.0.0.1:{side_port}/health",
    "proposer_service_argv": service_argv,
    "sidecar_service_argv": [PY, "-B", str(ROOT / "deploy" / "stub_sidecar_add3.py"),
                             str(ROOT), str(side_port), str(src)],
}
d3 = pins["d3"]
d3["proposer"]["base_url"] = f"http://127.0.0.1:{prop_port}/v1"
d3["proposer"]["model_sha256"] = sha(model_path)
d3["route"]["llama_server_sha256"] = sha(server_path)
d3["route"]["server_argv"] = service_argv
d3["route"]["host"] = "deepthought"
d3["route"]["cpu_affinity"] = "0-39"
d3["data_cache_root"] = str(ROOT / "data_cache_20261127T134927Z")
pins["memory"] = {
    "poll_seconds": 0.05,
    "proposer_gpu_uuid": "GPU-TEST-PROPOSER", "sidecar_gpu_uuid": "GPU-TEST-SIDECAR",
    "proposer_min_free_mib": 23608, "sidecar_min_free_mib": 11390,
    "proposer_running_min_free_mib": 2048, "sidecar_running_min_free_mib": 2048,
}
limits = dict(base_pins["limits"])
limits["audit_fits"] = 2240
limits["max_attempts"] = 2
pins["limits"] = limits
pins["admissible_campaign_ids"] = ids
pins["first_pair_campaign_ids"] = ids
pins_full = ROOT / "pins-full.json"
pins_first = ROOT / "pins-first-pair.json"
write_json(pins_full, pins)
write_json(pins_first, pins)
# Verify the pins load before running.
PB.load_pins(pins_full)
PB.load_pins(pins_first)

env = os.environ.copy()
env["PATH"] = str(ROOT / "fakebin") + os.pathsep + env.get("PATH", "")
env["AR_HARNESS_ROOT"] = str(HARNESS)
env["PYTHONDONTWRITEBYTECODE"] = "1"
env["TMPDIR"] = str(BASE / "tmp")
Path(env["TMPDIR"]).mkdir(parents=True, exist_ok=True)

# Start loopback proposer and stub sidecar (test-only local processes).
log_lock = open(ROOT / "sidecar.out", "wb")
sidecar_proc = subprocess.Popen(
    [PY, "-B", str(ROOT / "deploy" / "stub_sidecar_add3.py"),
     str(ROOT), str(side_port), str(src)],
    env=env, stdout=log_lock, stderr=subprocess.STDOUT,
)
proposer_proc = subprocess.Popen(service_argv, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
result = {"mode": MODE, "root": str(ROOT), "code_commit": head, "checks": {}, "errors": []}


def check(name: str, cond: bool, detail=None) -> None:
    result["checks"][name] = {"ok": bool(cond), "detail": detail}
    if not cond:
        result["errors"].append(name)
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond and detail is not None else ""), flush=True)


try:
    ok_health = wait_health(f"http://127.0.0.1:{prop_port}/health") and \
                wait_health(f"http://127.0.0.1:{side_port}/health")
    check("stand_in_services_ready", ok_health)

    # Wrapper verify before the batch.
    ver = subprocess.run([PY, "-B", str(wrapper_path), "verify"],
                         env=env, capture_output=True, text=True, timeout=90)
    (ROOT / "wrapper_verify.out").write_text(ver.stdout)
    (ROOT / "wrapper_verify.err").write_text(ver.stderr)
    try:
        ver_doc = json.loads(ver.stdout)
    except Exception:
        ver_doc = None
    check("wrapper_verify_rc0", ver.returncode == 0 and ver_doc is not None and ver_doc.get("ok") is True,
          {"rc": ver.returncode, "stderr_tail": ver.stderr[-400:], "stdout_tail": ver.stdout[-400:]})
    if MODE == "before":
        check("old_wrapper_has_no_clientdeps_check",
              ver_doc is not None and "client_versions" not in ver_doc.get("controller", {}))
    else:
        check("new_wrapper_checks_clientdeps",
              ver_doc is not None
              and len(ver_doc.get("controller", {}).get("client_versions", {})) == 23
              and sorted(ver_doc.get("controller", {}).get("client_modules", {})) ==
                  ["langchain_core.messages", "langchain_openai", "langgraph.graph", "openai"])

    # The batch through the pinned wrapper: two campaigns, F then X.
    batch_cmd = [PY, "-B", str(wrapper_path), "batch",
                 "--roster", str(roster_path), "--pins", str(pins_full),
                 "--out", str(ROOT / "batch-output"), "--job-id", f"add3-{MODE}",
                 "--repo-root", str(src), "--harness-root", str(HARNESS),
                 "--observed", str(observed_path)]
    (ROOT / "batch_cmd.txt").write_text(json.dumps(batch_cmd) + "\n")
    bp = subprocess.run(batch_cmd, env=env, capture_output=True, text=True, timeout=600)
    (ROOT / "batch.out").write_text(bp.stdout)
    (ROOT / "batch.err").write_text(bp.stderr)
    result["batch_rc"] = bp.returncode
    attempts_root = ROOT / "batch-output" / "attempts"
    terminals = []
    if attempts_root.is_dir():
        for term in sorted(attempts_root.glob("*/*/attempt-*/terminal.json")):
            doc = load_json(term)
            terminals.append({"path": str(term.relative_to(ROOT)), "status": doc.get("status"),
                              "error": doc.get("error"), "stop_class": doc.get("stop_class"),
                              "spending": doc.get("spending")})
    result["terminals"] = terminals
    batch_result_path = ROOT / "batch-output" / "batch_result.json"
    batch_doc = load_json(batch_result_path) if batch_result_path.is_file() else None
    result["batch_status"] = (batch_doc or {}).get("status")
    result["batch_usage"] = (batch_doc or {}).get("usage")
    result["batch_pair_checks"] = (batch_doc or {}).get("pair_checks")

    if MODE == "before":
        text = bp.stdout + bp.stderr + "".join(
            json.dumps(t, sort_keys=True) for t in terminals)
        check("before_ends_with_import_error",
              bp.returncode != 0 and "ImportError" in text
              and all(t.get("status") != "COMPLETE" for t in terminals),
              {"rc": bp.returncode, "terminals": [t.get("error") for t in terminals],
               "stderr_tail": bp.stderr[-800:], "stdout_tail": bp.stdout[-800:]})
    else:
        check("after_batch_complete",
              bp.returncode == 0 and batch_doc is not None and batch_doc.get("status") == "COMPLETE"
              and batch_doc.get("campaigns_total") == 2 and batch_doc.get("campaigns_completed") == 2,
              {"rc": bp.returncode, "status": (batch_doc or {}).get("status"),
               "stderr_tail": bp.stderr[-600:], "stdout_tail": bp.stdout[-600:]})
        pair_dir = ROOT / "batch-output" / "pair-checks"
        pair_files = sorted(pair_dir.glob("*.json")) if pair_dir.is_dir() else []
        pair_docs = [load_json(p) for p in pair_files]
        result["pair_checks"] = pair_docs
        check("pair_check_present_and_pass",
              len(pair_docs) >= 1 and all(d.get("status") == "pass" for d in pair_docs),
              pair_docs)
        posts = 0
        statuses = []
        if proposer_log.is_file():
            for line in proposer_log.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    posts += 1
                    statuses.append(row.get("status"))
        terminal_reqs = sum(int((t.get("spending") or {}).get("manager_requests", 0) or 0)
                            for t in terminals)
        batch_reqs = int(((batch_doc or {}).get("usage") or {}).get("manager_requests_first", 0))
        # Count the request attempts in the event records as a third count.
        event_reqs = 0
        for ev in sorted(attempts_root.glob("*/*/attempt-*/chunk/campaigns/*/events.jsonl")):
            for line in ev.read_text().splitlines():
                if line.strip():
                    row = json.loads(line)
                    if row.get("event_type") == "llm_call":
                        event_reqs += len((row.get("payload") or {}).get("transport_attempts") or [])
        result["counts"] = {"proposer_posts": posts, "statuses": statuses,
                            "terminal_spending_manager_requests": terminal_reqs,
                            "batch_usage_manager_requests_first": batch_reqs,
                            "event_request_rows": event_reqs}
        check("proposer_post_counts_match_charges",
              posts > 0 and statuses.count(500) == 1 and statuses.count(200) == posts - 1
              and posts == terminal_reqs == batch_reqs,
              result["counts"])
finally:
    for proc in (sidecar_proc, proposer_proc):
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
    log_lock.close()

result["ok"] = not result["errors"]
write_json(OUTFILE, result)
print(json.dumps({k: result[k] for k in ("mode", "ok", "errors", "batch_rc", "batch_status",
                                         "counts", "terminals") if k in result},
                 indent=1, sort_keys=True))
raise SystemExit(0 if result["ok"] else 1)
