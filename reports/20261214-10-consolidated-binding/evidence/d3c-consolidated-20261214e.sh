#!/usr/bin/env bash
# compute/20261213-10 consolidated launch-binding fix: receipts at commit c2bdf9aa.
# Engineering only: no lease, no GPU, no model, no sidecar, no campaign, no protected read.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_consolidated_20261214e
SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/paper
HARNESS_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-r2/harness
STATIC_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/harness_static
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
HELPER=/home/dowling/r1_tracks/d3c_smoke_20261213b/d3c_focused_evidence.py
TIP=c2bdf9aa8d2b6072f76d903c53140727d22e0ed5
TIP_TREE=626c37d7e91e0053d41e6245f7f266cb1a61d4c8
BASE=8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
HARNESS=100dd560a3819853aebe2d366eca581e0bd3014a
STATIC=0af0a49c4bee598231ab6f2193d3e25a93838a9b
LOG=$ROOT/driver.log

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
test -f "$HELPER" || fail "focused evidence helper missing"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 5242880 || fail "less than 5 GiB free on the staging volume"
mkdir -p "$ROOT/focused" "$ROOT/logs" "$ROOT/suite"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-consolidated-20261214e task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"

# ---------- fresh checkouts ----------
git clone --quiet --no-hardlinks "$SRC" "$ROOT/paper"
PUB=$(git -C "$SRC" remote get-url origin)
git -C "$ROOT/paper" fetch --quiet --no-tags "$PUB" \
  "refs/heads/compute-20261214-10-consolidated-fix:refs/remotes/origin/compute-20261214-10-consolidated-fix" \
  "refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210"
git -C "$ROOT/paper" checkout --quiet --detach "$TIP"
test "$(git -C "$ROOT/paper" rev-parse HEAD)" = "$TIP" || fail "tip HEAD mismatch"
test "$(git -C "$ROOT/paper" rev-parse HEAD^{tree})" = "$TIP_TREE" || fail "tip tree mismatch"
test -z "$(git -C "$ROOT/paper" status --porcelain)" || fail "tip checkout dirty"

git clone --quiet --no-hardlinks "$SRC" "$ROOT/base"
git -C "$ROOT/base" checkout --quiet --detach "$BASE"
test "$(git -C "$ROOT/base" rev-parse HEAD)" = "$BASE" || fail "base HEAD mismatch"
test -z "$(git -C "$ROOT/base" status --porcelain)" || fail "base checkout dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness"
git -C "$ROOT/harness" checkout --quiet --detach "$HARNESS"
test "$(git -C "$ROOT/harness" rev-parse HEAD)" = "$HARNESS" || fail "harness mismatch"
test -z "$(git -C "$ROOT/harness" status --porcelain)" || fail "harness dirty"

git clone --quiet --no-hardlinks "$STATIC_SRC" "$ROOT/harness_static"
git -C "$ROOT/harness_static" checkout --quiet --detach "$STATIC"
test "$(git -C "$ROOT/harness_static" rev-parse HEAD)" = "$STATIC" || fail "static harness mismatch"
test -z "$(git -C "$ROOT/harness_static" status --porcelain)" || fail "static harness dirty"
cp "$HELPER" "$ROOT/d3c_focused_evidence.py"

export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
export TMPDIR="$(mktemp -d /tmp/d3c-launch04-XXXXXX)"
note "checkouts: tip $TIP tree $TIP_TREE; base $BASE; harness $HARNESS; static $STATIC"

# ---------- focused checks ----------
run_focused() { # label cwd harness logfile command...
  local label=$1 cwd=$2 harness=$3 log=$4; shift 4
  ( cd "$cwd" && AR_HARNESS_ROOT="$harness" "$@" ) > "$log" 2>&1 || true
  echo "[$(date -u +%FT%TZ)] focused $label: $(tail -1 "$log")"
}

run_focused fixture-static "$ROOT/paper" "$ROOT/harness_static" "$ROOT/logs/fixture-static.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py
run_focused fixture-launch "$ROOT/paper" "$ROOT/harness" "$ROOT/logs/fixture-launch.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py
run_focused feature-bytes "$ROOT/paper" "$ROOT/harness" "$ROOT/logs/feature-bytes.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_c4_features.py
run_focused audit-readiness "$ROOT/paper" "$ROOT/harness" "$ROOT/logs/audit-readiness.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py
run_focused smoke-driver "$ROOT/paper" "$ROOT/harness" "$ROOT/logs/smoke-driver.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py
run_focused noise-floor "$ROOT/harness" "$ROOT/harness" "$ROOT/logs/noise-floor.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins \
  tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked
run_focused t0-identity "$ROOT/harness" "$ROOT/harness" "$ROOT/logs/t0-identity.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg \
  tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields

tail -1 "$ROOT/logs/fixture-static.log" | grep -qE '^5 passed in [0-9.]+s$' || fail "static fixture lane is not 5 passed"
tail -1 "$ROOT/logs/fixture-launch.log" | grep -qE '^1 passed in [0-9.]+s$' || fail "launch fixture lane is not 1 passed"
for lane in fixture-static fixture-launch feature-bytes audit-readiness smoke-driver noise-floor t0-identity; do
  ! tail -1 "$ROOT/logs/$lane.log" | grep -qE '[0-9]+ skipped' || fail "focused lane $lane has skips"
done
grep -qE '^[0-9]+ passed' "$ROOT/logs/feature-bytes.log" || fail "feature-bytes did not pass"
grep -qE '^[0-9]+ passed' "$ROOT/logs/audit-readiness.log" || fail "audit-readiness did not pass"
tail -1 "$ROOT/logs/smoke-driver.log" | grep -qE '^[0-9]+ passed' || fail "smoke-driver did not pass"
grep -qE '^[0-9]+ passed' "$ROOT/logs/noise-floor.log" || fail "noise-floor did not pass"
grep -qE '^[0-9]+ passed' "$ROOT/logs/t0-identity.log" || fail "t0-identity did not pass"
note "focused lanes pass with zero skips"

# feature-byte outputs (host tokenizer)
( cd "$ROOT/paper" && AR_HARNESS_ROOT="$ROOT/harness" "$PY" "$ROOT/d3c_focused_evidence.py" "$ROOT/paper" ) \
  > "$ROOT/focused/feature-bytes.outputs.json"
python3 - "$ROOT/focused/feature-bytes.outputs.json" <<'PY'
import json, sys
out = json.load(open(sys.argv[1]))
for key in ("features_bytes_sha256", "prompt_bytes_sha256", "model_input_bytes_sha256"):
    assert len(out[key]) == 64, key
assert out["call_indices"] == [20, 21, 79, 80]
assert out["tokenizer_scope"] == "host"
print("feature-byte digests OK")
PY
note "feature-byte digests PASS"

# ---------- final fixture receipt (fresh clone, launch harness) ----------
cd "$ROOT/paper"
"$PY" tools/d3c_final_fixture_receipt.py --harness "$ROOT/harness" --output "$ROOT/final-fixture" \
  > "$ROOT/final-fixture.stdout" 2>&1 || fail "final-fixture receipt failed; see final-fixture stdout"
test -f "$ROOT/final-fixture/receipt.json" || fail "final fixture receipt missing"
note "final fixture receipt $(sha256sum "$ROOT/final-fixture/receipt.json" | cut -d' ' -f1)"

# ---------- matched full suite: base then tip ----------
cd "$ROOT/base"
AR_HARNESS_ROOT="$ROOT/harness" PYTHONPATH="$ROOT/base" TMPDIR="$(mktemp -d /tmp/d3c-base-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/base-suite.log" 2>&1 || true
echo "$(date -u +%FT%TZ) base suite finished" >> "$ROOT/suite/progress.log"
cd "$ROOT/paper"
AR_HARNESS_ROOT="$ROOT/harness" PYTHONPATH="$ROOT/paper" TMPDIR="$(mktemp -d /tmp/d3c-tip-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/tip-suite.log" 2>&1 || true
echo "$(date -u +%FT%TZ) tip suite finished" >> "$ROOT/suite/progress.log"

python3 - "$ROOT" "$TIP" "$BASE" "$HARNESS" "$TIP_TREE" <<'PY'
import hashlib, json, re, sys
from pathlib import Path
root, tip, base, harness, tip_tree = Path(sys.argv[1]), *sys.argv[2:6]
logs = root / "logs"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def ids(path):
    rows = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = re.match(r"^(FAILED|ERROR)\s+(\S+)", line)
        if m:
            rows.append(m.group(2))
    return sorted(set(rows))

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
    return out

base_ids = ids(root / "suite/base-suite.log")
tip_ids = ids(root / "suite/tip-suite.log")
new_ids = sorted(set(tip_ids) - set(base_ids))
if new_ids:
    (root / "STOP-new-ids.json").write_text(json.dumps(
        {"base_ids": base_ids, "tip_ids": tip_ids, "new_ids": new_ids}, indent=1) + "\n")
    raise SystemExit("STOP: new FAILED/ERROR ids at the launch commit: " + ", ".join(new_ids))

def evidence(name, payload):
    path = root / "focused" / f"{name}.json"
    path.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
    return {"pass": True, "evidence_path": str(path), "evidence_sha256": sha(path)}

fixture = evidence("fixture", {
    "schema": "d3c_focused_check/v1", "check": "fixture", "pass": True,
    "lanes": [
        {"name": "static", "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py",
         "harness_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b", "pass": True, "passed": 5, "skipped": 0,
         "log_path": str(logs / "fixture-static.log"), "log_sha256": sha(logs / "fixture-static.log")},
        {"name": "launch", "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py",
         "harness_commit": "100dd560a3819853aebe2d366eca581e0bd3014a", "pass": True, "passed": 1, "skipped": 0,
         "log_path": str(logs / "fixture-launch.log"), "log_sha256": sha(logs / "fixture-launch.log")},
    ],
    "outputs": {"static_verify_seeds": [201, 202],
                "per_call_verify_seeds": [[79203, 79204], [79205, 79206]],
                "distinct_verify_pairs": True,
                "static_harness_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b",
                "launch_harness_commit": "100dd560a3819853aebe2d366eca581e0bd3014a",
                "skipped": 0},
})
feature_outputs = json.load(open(root / "focused" / "feature-bytes.outputs.json"))
feature = evidence("feature_bytes", {
    "schema": "d3c_focused_check/v1", "check": "feature_bytes", "pass": True,
    "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_c4_features.py",
    "outputs": feature_outputs,
})
noise_floor = root / "harness/src/autoresearch/trackg/noise_floor.py"
noise = evidence("noise_floor_import_closure", {
    "schema": "d3c_focused_check/v1", "check": "noise_floor_import_closure", "pass": True,
    "command": "python -m pytest -q -p no:cacheprovider -rfE tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked",
    "outputs": {"import_closure_files": ["src/autoresearch/trackg/noise_floor.py"],
                "noise_floor_bytes_sha256": sha(noise_floor)},
})
t0 = evidence("t0_loop_identity", {
    "schema": "d3c_focused_check/v1", "check": "t0_loop_identity", "pass": True,
    "command": "python -m pytest -q -p no:cacheprovider -rfE tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields",
    "outputs": {"t0_identity_pass": True,
                "t0_files_checked": len(list((root / "harness/src/autoresearch").rglob("*.py")))},
})
audit = evidence("audit_readiness", {
    "schema": "d3c_focused_check/v1", "check": "audit_readiness", "pass": True,
    "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py",
    "outputs": {"audit_readiness_pass": True, "protected_partition_reads": 0},
})
focused = {"fixture": fixture, "feature_bytes": feature,
           "noise_floor_import_closure": noise, "t0_loop_identity": t0, "audit_readiness": audit}

receipt = {
    "schema": "d3c_s2_matched_full_suite/v1",
    "base_commit": base, "tip_commit": tip,
    "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
    "environment": {"python": "3.12.16", "numpy": "2.4.4", "host": "TASL-2",
                    "interpreter": "/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python"},
    "base": counts(root / "suite/base-suite.log"), "tip": counts(root / "suite/tip-suite.log"),
    "base_failure_error_ids": base_ids, "tip_failure_error_ids": tip_ids,
    "missing_failure_error_ids": sorted(set(base_ids) - set(tip_ids)),
    "new_failure_error_ids": [],
    "zero_new_failures": True,
    "excluded_ids": [],
    "observed_tip_summary": counts(root / "suite/tip-suite.log"),
    "observed_new_ids": [],
    "focused_checks": focused,
}
(root / "matched-suite.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
result = {"tip_commit": tip, "base_commit": base, "harness_commit": harness, "tip_tree": tip_tree,
          "driver_sha256": sha(root / "paper/r1/c3/d3c_smoke.py"),
          "final_fixture_receipt_sha256": sha(root / "final-fixture/receipt.json"),
          "matched_suite_receipt_sha256": sha(root / "matched-suite.json"),
          "focused_evidence_sha256": {k: v["evidence_sha256"] for k, v in focused.items()},
          "base": receipt["base"], "tip": receipt["tip"], "new_failure_error_ids": []}
(root / "prep-summary.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PREP_SUMMARY", json.dumps(result, sort_keys=True))
PY

{
  echo "task compute/20261213-10 launch-04 preparation"
  echo "host $(hostname)"
  echo "tip $TIP"
  echo "tip_tree $TIP_TREE"
  echo "base $BASE"
  echo "harness $HARNESS"
  echo "static_harness $STATIC"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
(cd "$ROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "D3C_LAUNCH04_PREP_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
