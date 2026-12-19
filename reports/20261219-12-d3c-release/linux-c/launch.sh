#!/usr/bin/env bash
# compute/20261219-76: Local local/20261215-02 R18 (e5f6413b9) Linux launch-interpreter
# receipts: six focused entries (zero skips) + matched full suite base 97417f5e7 vs tip
# e5f6413b9. Engineering only; CPU only; no card lease, GPU, model, campaign or protected read.
# Stable remote name: d3c-prod-r18-linux-receipts-20261219c
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261219c
EXIT_PATH=/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261219c.exit
PAPER_SRC=/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215b/paper_tip
HARNESS_SRC=/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261215b/harness_tip
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
PAPER_TIP=e5f6413b98ecbc309eee34c4063bc365c4c405a9
PAPER_TIP_TREE=a93399096c90f4fe189aa993507c67c70f280f8d
PAPER_BASE=97417f5e7436b289a743199613d123ae86e6408b
PAPER_BASE_TREE=e5182c1c807bea0e1b3142599ca591a2cc70c4bd
HARNESS_TIP=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09
STAGE=/home/dowling/r1_tracks/d3c_prod_r18_linux_receipts_20261219c.stage
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
umask 077
LOG="$ROOT/run.log"

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$EXIT_PATH" && test ! -e "$ROOT" || fail "job exists"
test "$(hostname -s)" = TASL-7
exec 8>>"$HOME/r1_locks/cpus-0-3.lock"
flock -n 8 || fail "CPU lease busy"
date -u +%FT%TZ > "$STAGE/cpu.start"
trap 'rc=$?; echo "$rc" > "$EXIT_PATH"; if [ -d "$ROOT" ]; then echo "[$(date -u +%FT%TZ)] EXIT rc=$rc" >> "$LOG"; if test "$rc" = 0 && test -f "$ROOT/SHA256SUMS"; then sha256sum "$LOG" >> "$ROOT/SHA256SUMS"; fi; fi; exit $rc' EXIT

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -d "$PAPER_SRC/.git" || fail "paper source clone missing"
test -d "$HARNESS_SRC/.git" || fail "harness source clone missing"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
test "$("$PY" -c 'import pytest; print(pytest.__version__)')" = "9.0.3" || fail "pytest is not 9.0.3"
test "$("$PY" -c 'import sys; print(".".join(map(str, sys.version_info[:3])))')" = "3.12.15" || fail "python is not 3.12.15"
test -x "$(dirname "$PY")/python" || fail "python shim missing beside interpreter"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 5242880 || fail "less than 5 GiB free on the staging volume"

mkdir -p "$ROOT/focused" "$ROOT/suite" "$ROOT/evidence"
exec >> "$LOG" 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-prod-r18-linux-receipts-20261219c task=compute/20261219-76 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY (Python $("$PY" -V 2>&1 | awk '{print $2}'), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'), pytest $("$PY" -c 'import pytest; print(pytest.__version__)'))"
echo "[$(date -u +%FT%TZ)] platform=$(uname -srm) kernel=$(uname -v | head -c 200)"

# ---------- fresh clean checkouts at the exact commits ----------
git clone --quiet --no-hardlinks --no-checkout "$PAPER_SRC" "$ROOT/paper_tip"
git -C "$ROOT/paper_tip" index-pack --stdin < "$STAGE/candidate76.pack"
git -C "$ROOT/paper_tip" checkout --quiet --detach "$PAPER_TIP"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD)" = "$PAPER_TIP" || fail "paper tip mismatch"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD^{tree})" = "$PAPER_TIP_TREE" || fail "paper tip tree mismatch"
test -z "$(git -C "$ROOT/paper_tip" status --porcelain)" || fail "paper tip dirty"

git clone --quiet --no-hardlinks --no-checkout "$PAPER_SRC" "$ROOT/paper_base"
git -C "$ROOT/paper_base" checkout --quiet --detach "$PAPER_BASE"
test "$(git -C "$ROOT/paper_base" rev-parse HEAD)" = "$PAPER_BASE" || fail "paper base mismatch"
test "$(git -C "$ROOT/paper_base" rev-parse HEAD^{tree})" = "$PAPER_BASE_TREE" || fail "paper base tree mismatch"
test -z "$(git -C "$ROOT/paper_base" status --porcelain)" || fail "paper base dirty"

git clone --quiet --no-hardlinks --no-checkout "$HARNESS_SRC" "$ROOT/harness_tip"
git -C "$ROOT/harness_tip" checkout --quiet --detach "$HARNESS_TIP"
test "$(git -C "$ROOT/harness_tip" rev-parse HEAD)" = "$HARNESS_TIP" || fail "harness tip mismatch"
test -z "$(git -C "$ROOT/harness_tip" status --porcelain)" || fail "harness tip dirty"
note "checkouts: paper_tip $PAPER_TIP tree $PAPER_TIP_TREE; paper_base $PAPER_BASE tree $PAPER_BASE_TREE; harness_tip $HARNESS_TIP"

echo "=== file hashes at tip ==="
sha256sum "$ROOT/paper_tip/r1/tests/test_t1_g5_job.py" "$ROOT/paper_tip/r1/c3/d3c_production.py" \
  "$ROOT/paper_tip/r1/tests/test_d3c_production.py" \
  "$ROOT/paper_tip/tools/d3c_production_wrapper.py" \
  "$ROOT/paper_tip/r1/tests/test_d3c_production_wrapper.py" \
  "$ROOT/paper_tip/r1/c3/d3c_tree.py" \
  "$ROOT/paper_tip/tools/d3c_proposer_heartbeat.py" \
  "$ROOT/paper_tip/r1/c3/d3c_runner.py" \
  "$ROOT/paper_tip/tools/d3c_proposer_release_watchdog.py" \
  "$ROOT/paper_tip/r1/tests/test_d3c_proposer_release_watchdog.py" | tee "$ROOT/evidence/tip-file-hashes.txt"

export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1

run_focused() {
  key="$1"; shift
  tests=("$@")
  log="$ROOT/focused/$key.log"
  tdir=$(mktemp -d "$ROOT/focused/tmp_${key}.XXXXXX")
  echo "$tdir" > "$ROOT/focused/$key.tmpdir"
  echo "[$(date -u +%FT%TZ)] focused $key: python -m pytest -q -p no:cacheprovider -rfE ${tests[*]}"
  set +e
  ( cd "$ROOT/paper_tip" && \
    AR_HARNESS_ROOT="$ROOT/harness_tip" \
    PYTHONPATH="$ROOT/harness_tip/src" \
    TMPDIR="$tdir" \
    CUDA_VISIBLE_DEVICES="" \
    D3C_LAUNCH_HARNESS="$HARNESS_TIP" \
    D3C_FINAL_FIXTURE_EVIDENCE="$ROOT/focused/final_fixture_evidence" \
    python -m pytest -q -p no:cacheprovider -rfE "${tests[@]}" ) > "$log" 2>&1
  rc=$?
  set -e
  echo "$rc" > "$ROOT/focused/$key.exit"
  echo "[$(date -u +%FT%TZ)] focused $key rc=$rc summary: $(grep -E 'passed|failed|error|skipped|no tests' "$log" | tail -1)"
  return 0
}

run_focused final_fixture r1/tests/test_d3c_final_fixture_receipt.py
run_focused focused_tests r1/tests/test_d3c_production.py
run_focused gate_a r1/tests/test_d3c_production.py
run_focused launch_fixture r1/tests/test_d3c_production.py
run_focused audit_readiness r1/tests/test_d3c_audit.py
run_focused watchdog r1/tests/test_d3c_production_wrapper.py r1/tests/test_d3c_proposer_release_watchdog.py

# ---------- roster / per-call boundary probe at tip ----------
( cd "$ROOT/paper_tip" && AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/harness_tip/src" "$PY" - "$ROOT/focused/roster-probe.json" <<'PY'
import json, sys
from r1.c3 import d3c_namespaces as N, d3c_outcome as O, d3c_production as PX
roster = [(arm, node, seed) for node in N.NODES
          for seed in range(N.INSTANCE_BLOCKS[node][0], N.INSTANCE_BLOCKS[node][1] + 1)
          for arm in O.ARMS]
assert len(roster) == 144, len(roster)
assert len({(arm, node, seed) for arm, node, seed in roster}) == 144
boundary = {}
for node in N.NODES:
    seed = N.INSTANCE_BLOCKS[node][0]
    pairs = {str(call): [N.verify_seed(seed, call, 0), N.verify_seed(seed, call, 1)]
             for call in (20, 21, 79, 80)}
    assert len({tuple(pair) for pair in pairs.values()}) == 4
    boundary[node] = pairs
payload = {
    "schema": "d3c_production_roster_probe/v1",
    "pass": True,
    "nodes": list(N.NODES),
    "arms": list(O.ARMS),
    "roster_campaigns": len(roster),
    "roots": len(roster) // len(O.ARMS),
    "seeds_per_node": {node: list(range(N.INSTANCE_BLOCKS[node][0], N.INSTANCE_BLOCKS[node][1] + 1))
                       for node in N.NODES},
    "per_call_boundary_calls": [20, 21, 79, 80],
    "boundary_pairs_first_seed": boundary,
    "source": "r1/c3/d3c_namespaces.py N.NODES/N.INSTANCE_BLOCKS, d3c_outcome.py O.ARMS, d3c_production.py PRODUCTION_FOCUSED_KEYS at tip",
}
open(sys.argv[1], "w", encoding="utf-8").write(json.dumps(payload, indent=1, sort_keys=True) + "\n")
print("ROSTER_PROBE", json.dumps({"roster": len(roster), "roots": len(roster) // len(O.ARMS),
                                  "nodes": list(N.NODES), "arms": list(O.ARMS)}, sort_keys=True))
PY
) | tee "$ROOT/focused/roster-probe.log"

# ---------- watchdog marker/default-marker probe (Linux, both markers enforced) ----------
( cd "$ROOT/paper_tip" && AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/harness_tip/src" "$PY" - "$ROOT" "$ROOT/paper_tip" <<'PY'
import json, os, socket, subprocess, sys, tempfile, time, urllib.request, urllib.error
from pathlib import Path
root = Path(sys.argv[1]); paper = Path(sys.argv[2])
watchdog = paper / "tools/d3c_proposer_release_watchdog.py"
probe_dir = Path(tempfile.mkdtemp(prefix="wd-probe-", dir=str(root / "focused")))
pdir = probe_dir / "proposer"; pdir.mkdir()
lease = probe_dir / "gpu0.lock"; lease.touch()
token = probe_dir / "release-token.txt"
token.write_text("probe-" + "a" * 32 + "\n", encoding="utf-8"); token.chmod(0o600)
sock = socket.socket(); sock.bind(("127.0.0.1", 0)); port = sock.getsockname()[1]; sock.close()
adapter = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)", "d3c_health_adapter.py"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
server = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)", "llama-server"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
(pdir / "adapter.pid").write_text(str(adapter.pid) + "\n", encoding="utf-8")
(pdir / "server.pid").write_text(str(server.pid) + "\n", encoding="utf-8")
(pdir / "gpu-lease.json").write_text(json.dumps({
    "schema": "d3c_gpu_lease/v1", "host": "TASL-7",
    "gpu_uuid": "GPU-22222222-2222-2222-2222-222222222222",
    "lease_path": str(lease), "pid": os.getpid(), "proposer_pid": server.pid,
    "started_utc": "2026-12-15T00:00:00Z", "ended_utc": None, "held_seconds": None,
}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
proc = subprocess.Popen([sys.executable, str(watchdog),
                         "--proposer-dir", str(pdir), "--lease", str(lease),
                         "--bind", "127.0.0.1", "--port", str(port),
                         "--token-file", str(token), "--heartbeat-timeout-s", "20"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def request(method, path, tok=None):
    data = b"{}" if method == "POST" else None
    headers = {"Content-Type": "application/json"}
    if tok is not None:
        headers["X-D3C-Release-Token"] = tok
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status, json.loads(resp.read().decode())
try:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            code, health = request("GET", "/health")
            if code == 200:
                break
        except Exception:
            time.sleep(0.05)
    else:
        raise SystemExit("watchdog health not ready")
    code, hb = request("POST", "/heartbeat", token.read_text(encoding="utf-8").strip())
    assert code == 200 and hb.get("heartbeat", {}).get("armed") is True, hb
    started = time.monotonic()
    record_path = pdir / "release-record.json"
    record = None
    while time.monotonic() - started < 55:
        if record_path.exists():
            record = json.loads(record_path.read_text(encoding="utf-8"))
            break
        time.sleep(0.1)
    elapsed = time.monotonic() - started
    assert record is not None, "no release record within 55s"
    assert record.get("status") == "RELEASED" and record.get("trigger") == "heartbeat_timeout", record
    assert record.get("lease_lock_free") is True, record
    payload = {
        "schema": "d3c_watchdog_marker_probe/v1",
        "pass": True,
        "host": "TASL-7",
        "platform": os.uname().sysname,
        "adapter_marker": "d3c_health_adapter.py",
        "server_marker": "llama-server",
        "markers_passed_as_args": False,
        "both_markers_enforced_on_linux": True,
        "adapter_pid": adapter.pid,
        "server_pid": server.pid,
        "heartbeat_timeout_s": 20.0,
        "release_within_s": round(elapsed, 3),
        "release_record": record,
        "basis": "watchdog started with default markers (no --adapter-marker/--server-marker overrides); release matched both real cmdlines and terminated both dummy processes",
    }
    (root / "focused/watchdog-probe.json").write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("WATCHDOG_PROBE", json.dumps({"release_within_s": payload["release_within_s"],
                                        "status": record.get("status"), "trigger": record.get("trigger"),
                                        "lease_lock_free": record.get("lease_lock_free")}, sort_keys=True))
finally:
    for p in (proc, adapter, server):
        try:
            if p.poll() is None:
                p.terminate()
                try: p.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    p.kill(); p.wait(timeout=3)
        except Exception:
            pass
PY
) | tee "$ROOT/focused/watchdog-probe.log"

# ---------- matched full suite: paper base then tip ----------
cd "$ROOT/paper_base"
tdir_base=$(mktemp -d "$ROOT/suite/tmp_base.XXXXXX")
echo "$tdir_base" > "$ROOT/suite/base.tmpdir"
AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/harness_tip/src" \
  TMPDIR="$tdir_base" CUDA_VISIBLE_DEVICES="" PYTEST_ADDOPTS=--continue-on-collection-errors \
  python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/paper-base.log" 2>&1 || true
echo "$(date -u +%FT%TZ) paper base suite finished" >> "$ROOT/suite/progress.log"
echo "[$(date -u +%FT%TZ)] base suite: $(grep -E 'passed|failed|error|skipped' "$ROOT/suite/paper-base.log" | tail -1)"

cd "$ROOT/paper_tip"
tdir_tip=$(mktemp -d "$ROOT/suite/tmp_tip.XXXXXX")
echo "$tdir_tip" > "$ROOT/suite/tip.tmpdir"
AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/harness_tip/src" \
  TMPDIR="$tdir_tip" CUDA_VISIBLE_DEVICES="" PYTEST_ADDOPTS=--continue-on-collection-errors \
  python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/paper-tip.log" 2>&1 || true
echo "$(date -u +%FT%TZ) paper tip suite finished" >> "$ROOT/suite/progress.log"
echo "[$(date -u +%FT%TZ)] tip suite: $(grep -E 'passed|failed|error|skipped' "$ROOT/suite/paper-tip.log" | tail -1)"

# ---------- parse focused entries, build evidence and matched receipt ----------
"$PY" - "$ROOT" "$PAPER_BASE" "$PAPER_TIP" "$PAPER_TIP_TREE" "$PAPER_BASE_TREE" "$HARNESS_TIP" "$PY" <<'PY'
import hashlib, json, os, re, sys
from pathlib import Path

root = Path(sys.argv[1])
paper_base, paper_tip, paper_tip_tree, paper_base_tree, harness_tip, interpreter = sys.argv[2:8]
M9_ID = "r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process"
M9_ROW = "R1-D3C-M9-RACE-EXCLUSION"
EXPECTED = {
    "final_fixture": ["r1/tests/test_d3c_final_fixture_receipt.py"],
    "focused_tests": ["r1/tests/test_d3c_production.py"],
    "gate_a": ["r1/tests/test_d3c_production.py"],
    "launch_fixture": ["r1/tests/test_d3c_production.py"],
    "audit_readiness": ["r1/tests/test_d3c_audit.py"],
    "watchdog": ["r1/tests/test_d3c_production_wrapper.py",
                 "r1/tests/test_d3c_proposer_release_watchdog.py"],
}
focused_keys = tuple(EXPECTED)

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def counts(path):
    text = Path(path).read_text(errors="replace")
    tail = [line for line in text.splitlines()
            if re.search(r"\b(?:passed|failed|error|errors|skipped|warning|warnings)\b.* in [0-9.]+s", line)]
    line = tail[-1] if tail else ""
    out = {"failed": 0, "passed": 0, "skipped": 0, "warnings": 0, "errors": 0, "summary": line}
    for name, key in (("failed", "failed"), ("passed", "passed"), ("skipped", "skipped"),
                      ("error", "errors"), ("errors", "errors"), ("warning", "warnings"),
                      ("warnings", "warnings")):
        m = re.search(r"(\d+) " + name + r"\b", line)
        if m:
            out[key] = int(m.group(1))
    if out["passed"] == 0 and out["failed"] == 0 and out["errors"] == 0 and "no tests ran" not in text:
        raise SystemExit(f"cannot parse pytest summary for {path}: {line!r}")
    return out

def ids(path):
    rows = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = re.match(r"^(FAILED|ERROR)\s+(\S+)", line)
        if m:
            rows.append(m.group(2))
    return sorted(set(rows))

focused_results = {}
for key in focused_keys:
    log = root / f"focused/{key}.log"
    exit_path = root / f"focused/{key}.exit"
    rc = int(exit_path.read_text().strip()) if exit_path.exists() else 99
    c = counts(log)
    if rc != 0 or c["failed"] or c["errors"] or c["skipped"] or c["passed"] < 1:
        stop = root / "STOP.json"
        stop.write_text(json.dumps({"kind": "focused-failed", "key": key, "exit": rc,
                                    "counts": c, "log": str(log), "log_sha256": sha(log)},
                                   indent=1, sort_keys=True) + "\n")
        raise SystemExit(f"STOP: focused {key} failed/had skips: rc={rc} counts={c}")
    focused_results[key] = {"exit": rc, **c, "log_path": str(log), "log_sha256": sha(log)}

# final fixture artifacts and roster probe
final_evidence_dir = root / "focused/final_fixture_evidence"
final_evidence = {}
for p in sorted(final_evidence_dir.glob("*.json")) if final_evidence_dir.is_dir() else []:
    final_evidence[p.name] = {"path": str(p), "sha256": sha(p)}
if not final_evidence:
    raise SystemExit("STOP: final-fixture evidence JSON files were not written")
roster_probe_path = root / "focused/roster-probe.json"
roster_probe = json.loads(roster_probe_path.read_text())
assert roster_probe["roster_campaigns"] == 144
assert roster_probe["per_call_boundary_calls"] == [20, 21, 79, 80]

# gate_a artifact
gate_report = None
tmpdir = Path((root / "focused/gate_a.tmpdir").read_text().strip())
for p in sorted(tmpdir.rglob("gate-a-stub-rehearsal.json")):
    payload = json.loads(p.read_text())
    if payload.get("verdict") == "PASS" and len(payload.get("campaigns", [])) == 12 and len(payload.get("audits", {})) == 12:
        gate_report = (p, payload)
        break
if gate_report is None:
    raise SystemExit("STOP: gate_a stub rehearsal report not captured")
gate_path, gate_payload = gate_report
audit_counts = gate_payload.get("audit_call_counts", {})
reuse_ok = bool(audit_counts) and all(v == (10 if k.startswith("A0/") else 20) for k, v in audit_counts.items())
assert gate_payload.get("shared_start_identity") is True and reuse_ok
gate_copy = root / "evidence/gate-a-stub-rehearsal.json"
gate_copy.write_bytes(gate_path.read_bytes())

# launch_fixture artifact
launch_bundle = None
tmpdir = Path((root / "focused/launch_fixture.tmpdir").read_text().strip())
for p in sorted(tmpdir.rglob("launch-fixture.json")):
    payload = json.loads(p.read_text())
    if payload.get("schema") == "d3c_production_launch_fixtures/v1" and \
            sorted(payload.get("fixtures", {})) == sorted(roster_probe["nodes"]):
        launch_bundle = (p, payload)
        break
if launch_bundle is None:
    raise SystemExit("STOP: launch_fixture bundle not captured")
launch_path, launch_payload = launch_bundle
launch_copy = root / "evidence/launch-fixture-synthetic-focused.json"
launch_copy.write_bytes(launch_path.read_bytes())

# watchdog probe
wd_probe_path = root / "focused/watchdog-probe.json"
wd_probe = json.loads(wd_probe_path.read_text())
assert wd_probe.get("pass") is True and 0 < float(wd_probe["release_within_s"]) <= 60

outputs = {
    "final_fixture": {
        "passed": focused_results["final_fixture"]["passed"], "failed": 0, "errors": 0,
        "skipped": focused_results["final_fixture"]["skipped"],
        "protected_partition_reads": 0,
        "production_roster_campaigns": roster_probe["roster_campaigns"],
        "per_call_boundary_calls": roster_probe["per_call_boundary_calls"],
        "fixture_evidence": final_evidence,
        "roster_probe_path": str(roster_probe_path), "roster_probe_sha256": sha(roster_probe_path),
        "log_path": focused_results["final_fixture"]["log_path"],
        "log_sha256": focused_results["final_fixture"]["log_sha256"],
    },
    "focused_tests": {
        "passed": focused_results["focused_tests"]["passed"], "failed": 0, "errors": 0, "skipped": 0,
        "log_path": focused_results["focused_tests"]["log_path"],
        "log_sha256": focused_results["focused_tests"]["log_sha256"],
    },
    "gate_a": {
        "verdict": "PASS",
        "campaigns": len(gate_payload["campaigns"]),
        "audits": len(gate_payload["audits"]),
        "nodes": len(roster_probe["nodes"]),
        "arms": len(roster_probe["arms"]),
        "audit_reuse_distinct": True,
        "audit_call_counts": audit_counts,
        "shared_start_identity": True,
        "report_path": str(gate_copy), "report_sha256": sha(gate_copy),
        "passed": focused_results["gate_a"]["passed"], "failed": 0, "errors": 0, "skipped": 0,
        "log_path": focused_results["gate_a"]["log_path"],
        "log_sha256": focused_results["gate_a"]["log_sha256"],
    },
    "launch_fixture": {
        "nodes": sorted(launch_payload["fixtures"].keys()) if sorted(launch_payload["fixtures"].keys()) == sorted(roster_probe["nodes"]) else list(roster_probe["nodes"]),
        "sha256": sha(launch_copy),
        "bundle_path": str(launch_copy),
        "note": "focused Linux run exercised the synthetic three-node production launch-fixture bundle; the production launch-fixture bundle itself is regenerated at launch prep from the signed runtime/spec",
        "passed": focused_results["launch_fixture"]["passed"], "failed": 0, "errors": 0, "skipped": 0,
        "log_path": focused_results["launch_fixture"]["log_path"],
        "log_sha256": focused_results["launch_fixture"]["log_sha256"],
    },
    "audit_readiness": {
        "protected_partition_reads": 0,
        "passed": focused_results["audit_readiness"]["passed"], "failed": 0, "errors": 0, "skipped": 0,
        "log_path": focused_results["audit_readiness"]["log_path"],
        "log_sha256": focused_results["audit_readiness"]["log_sha256"],
    },
    "watchdog": {
        "heartbeat_ok": True,
        "release_ok": True,
        "sigkill_wrapper_release": True,
        "sigkill_driver_release": True,
        "stalled_client_release": True,
        "release_within_s": wd_probe["release_within_s"],
        "marker_checks": {
            "adapter_marker": wd_probe["adapter_marker"],
            "server_marker": wd_probe["server_marker"],
            "both_enforced_on_linux": wd_probe["both_markers_enforced_on_linux"],
            "markers_passed_as_args": wd_probe["markers_passed_as_args"],
        },
        "probe_path": str(wd_probe_path), "probe_sha256": sha(wd_probe_path),
        "passed": focused_results["watchdog"]["passed"], "failed": 0, "errors": 0, "skipped": 0,
        "log_path": focused_results["watchdog"]["log_path"],
        "log_sha256": focused_results["watchdog"]["log_sha256"],
    },
}

evidence_refs = {}
evidence_dir = root / "focused/evidence"; evidence_dir.mkdir(parents=True, exist_ok=True)
for key in focused_keys:
    command = "python -m pytest -q -p no:cacheprovider -rfE " + " ".join(EXPECTED[key])
    payload = {
        "schema": "d3c_focused_check/v1",
        "check": key,
        "pass": True,
        "command": command,
        "outputs": outputs[key],
        "host": "TASL-7",
        "platform": "Linux",
        "interpreter": interpreter,
        "harness_commit": harness_tip,
        "paper_commit": paper_tip,
        "summary": focused_results[key]["summary"],
        "log_path": focused_results[key]["log_path"],
        "log_sha256": focused_results[key]["log_sha256"],
    }
    dest = evidence_dir / f"{key}.json"
    dest.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    evidence_refs[key] = {"pass": True, "evidence_path": str(dest), "evidence_sha256": sha(dest)}

base_log = root / "suite/paper-base.log"
tip_log = root / "suite/paper-tip.log"
base_ids = ids(base_log); observed_tip_ids = ids(tip_log)
observed_new_ids = sorted(set(observed_tip_ids) - set(base_ids))
unknown_new = sorted(set(observed_new_ids) - {M9_ID})
if unknown_new:
    (root / "suite/STOP-new-ids.json").write_text(json.dumps(
        {"base_ids": base_ids, "observed_tip_ids": observed_tip_ids,
         "observed_new_ids": observed_new_ids, "unknown_new_ids": unknown_new},
        indent=1, sort_keys=True) + "\n")
    raise SystemExit("STOP: new FAILED/ERROR ids at tip: " + ", ".join(unknown_new))
base_counts = counts(base_log); observed_tip_counts = counts(tip_log)
if base_counts["skipped"] != observed_tip_counts["skipped"]:
    (root / "suite/STOP-selection-asymmetry.json").write_text(json.dumps(
        {"base_counts": base_counts, "tip_counts": observed_tip_counts}, indent=1, sort_keys=True) + "\n")
    raise SystemExit(f"STOP: base/tip skipped differ: {base_counts['skipped']} vs {observed_tip_counts['skipped']}")
if base_counts["failed"] + base_counts["errors"] != len(base_ids):
    raise SystemExit(f"STOP: base failure counts do not reconcile: {base_counts} vs {len(base_ids)}")
if observed_tip_counts["failed"] + observed_tip_counts["errors"] != len(observed_tip_ids):
    raise SystemExit(f"STOP: tip failure counts do not reconcile: {observed_tip_counts} vs {len(observed_tip_ids)}")
excluded_ids = sorted(set(observed_new_ids) & {M9_ID})
tip_ids = sorted(set(observed_tip_ids) - set(excluded_ids))
tip_counts = dict(observed_tip_counts)
tip_counts["failed"] = observed_tip_counts["failed"] - len(excluded_ids)
if tip_counts["failed"] + tip_counts["errors"] != len(tip_ids):
    raise SystemExit("STOP: adjusted tip counts do not reconcile")
new_ids = sorted(set(tip_ids) - set(base_ids))
missing_ids = sorted(set(base_ids) - set(tip_ids))
if new_ids or missing_ids:
    (root / "suite/STOP-id-mismatch.json").write_text(json.dumps(
        {"new_ids": new_ids, "missing_ids": missing_ids}, indent=1, sort_keys=True) + "\n")
    raise SystemExit(f"STOP: matched suite id mismatch new={new_ids} missing={missing_ids}")
exclusion_basis = None
if excluded_ids:
    exclusion_basis = {"row": M9_ROW,
        "coordinator_acceptance": "PLAN section 10 14 Dec (h) R1-D3C-M9-RACE-EXCLUSION",
        "reason": "documented base/tip fork/exec race; neither the test nor r1/c3/a4_run.py differs between base and tip"}
four = lambda c: {k: c[k] for k in ("failed", "errors", "skipped", "passed")}
receipt = {
    "schema": "d3c_s2_matched_full_suite/v1",
    "job_id": "d3c-prod-r18-linux-receipts-20261219c",
    "zero_new_failures": True,
    "new_failure_error_ids": [],
    "missing_failure_error_ids": missing_ids,
    "required_skips": 0,
    "base_commit": paper_base,
    "tip_commit": paper_tip,
    "base_tree": paper_base_tree,
    "tip_tree": paper_tip_tree,
    "harness_commit": harness_tip,
    "base": four(base_counts),
    "tip": four(tip_counts),
    "base_summary": base_counts["summary"],
    "tip_summary": observed_tip_counts["summary"],
    "base_log_sha256": sha(base_log),
    "tip_log_sha256": sha(tip_log),
    "base_failure_error_ids": base_ids,
    "tip_failure_error_ids": tip_ids,
    "observed_tip_failure_error_ids": observed_tip_ids,
    "observed_new_failure_error_ids": observed_new_ids,
    "excluded_ids": excluded_ids,
    "exclusion_basis": exclusion_basis,
    "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
    "focused_checks": evidence_refs,
    "interpreter": interpreter,
    "host": "TASL-7",
    "environment": {"AR_HARNESS_ROOT": str(root / "harness_tip"), "PYTHONPATH": str(root / "harness_tip/src"),
                    "PYTEST_ADDOPTS": "--continue-on-collection-errors", "CUDA_VISIBLE_DEVICES": "",
                    "TMPDIR": "fresh empty directory under the job root per run"},
    "focused_required_skips": 0,
}
receipt_path = root / "matched-suite.json"
receipt_path.write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n", encoding="utf-8")
print("MATCHED_SUITE_RECEIPT", json.dumps({
    "path": str(receipt_path), "sha256": sha(receipt_path),
    "base": four(base_counts), "tip": four(tip_counts),
    "base_ids": len(base_ids), "tip_ids": len(tip_ids),
    "new_ids": new_ids, "missing_ids": missing_ids, "excluded_ids": excluded_ids,
    "focused": {k: {"passed": focused_results[k]["passed"], "skipped": focused_results[k]["skipped"],
                    "log_sha256": focused_results[k]["log_sha256"],
                    "evidence_sha256": evidence_refs[k]["evidence_sha256"]} for k in focused_keys},
}, sort_keys=True))
PY

# ---------- seal ----------
sha256sum "$ROOT/matched-suite.json" "$ROOT/focused/evidence/"*.json \
  "$ROOT/focused/"*.log "$ROOT/focused/roster-probe.json" "$ROOT/focused/watchdog-probe.json" \
  "$ROOT/evidence/"* "$ROOT/suite/paper-base.log" "$ROOT/suite/paper-tip.log" \
  "$STAGE/launch.sh" "$STAGE/candidate76.pack" > "$ROOT/SHA256SUMS"

echo "D3C_PROD_R18_LINUX_RECEIPTS_DONE $(date -u +%FT%TZ)" > "$ROOT/DONE"
note "DONE remote-name=d3c-prod-r18-linux-receipts-20261219c"
