#!/usr/bin/env bash
# compute/20261213-10 launch-07 preparation: fresh checkouts at c4a3a538d / 51c4a169,
# focused + matched receipts, final-fixture (--launch-spec) + launch-fixture receipts,
# runtime-07 / launch-07 / prior-attempts-v7 / addendum H draft / scripts, Gate A
# (static + driver dry walk + fork/join probe + full 4-arm stub rehearsal + tamper refusal).
# Engineering only: no lease, no proposer, no GPU worker, no campaign, no protected read.
set -euo pipefail
ROOT=/home/dowling/r1_tracks/d3c_launch07_prep_20261214b
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
INPUT=/home/dowling/r1_tracks/d3c_launch07_prep_inputs
SRC_PAPER=$R/paper
SRC_HARNESS=$R/harness
STATIC_SRC=$R/harness_static
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
HELPER=/home/dowling/r1_tracks/d3c_smoke_20261213b/d3c_focused_evidence.py
TIP=c4a3a538d4accf47fe0251a0c954635ed9ed3747
TIP_TREE=3845db60fc0dcf433b713527497ee025a2c3b497
BASE=8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
HARNESS=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09
HARNESS_TREE=932aabe52a243091b8e284d0622c6fb8e632e849
HARNESS_BASE=100dd560a3819853aebe2d366eca581e0bd3014a
STATIC=0af0a49c4bee598231ab6f2193d3e25a93838a9b
BRANCH_PAPER=compute-20261214-10-monitor-retry
BRANCH_HARNESS=compute-20261214-d3c-data-link
NOTE=$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
C=$R/launch-binding/launch07
CORRECTED=/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214c
LOG=$ROOT/driver.log
fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }
test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -d "$R/launch-07/paper/.git" || fail "reusable launch-07 paper checkout missing"
test -d "$R/launch-07/harness/.git" || fail "reusable launch-07 harness checkout missing"
test ! -e "$C" || fail "launch07 binding dir already exists"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
test -f "$HELPER" || fail "focused evidence helper missing"
test -f "$NOTE" || fail "signed note missing"
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || fail "note hash mismatch"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 5242880 || fail "less than 5 GiB free on the staging volume"
mkdir -p "$ROOT/focused" "$ROOT/logs" "$ROOT/suite" "$ROOT/tool-inputs"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-launch07-prep-20261214b task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"

# ---------- fresh checkouts for tests ----------
git clone --quiet --no-hardlinks "$SRC_PAPER" "$ROOT/paper"
PUB=$(git -C "$SRC_PAPER" remote get-url origin)
git -C "$ROOT/paper" fetch --quiet --no-tags "$PUB" \
  "refs/heads/$BRANCH_PAPER:refs/remotes/origin/$BRANCH_PAPER" \
  "refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210"
git -C "$ROOT/paper" checkout --quiet --detach "$TIP"
test "$(git -C "$ROOT/paper" rev-parse HEAD)" = "$TIP" || fail "tip HEAD mismatch"
test "$(git -C "$ROOT/paper" rev-parse HEAD^{tree})" = "$TIP_TREE" || fail "tip tree mismatch"
test -z "$(git -C "$ROOT/paper" status --porcelain)" || fail "tip checkout dirty"

git clone --quiet --no-hardlinks "$SRC_PAPER" "$ROOT/base"
git -C "$ROOT/base" fetch --quiet --no-tags "$PUB" \
  "refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210"
git -C "$ROOT/base" checkout --quiet --detach "$BASE"
test "$(git -C "$ROOT/base" rev-parse HEAD)" = "$BASE" || fail "base HEAD mismatch"
test -z "$(git -C "$ROOT/base" status --porcelain)" || fail "base checkout dirty"

HURL=$(git -C "$SRC_HARNESS" remote get-url origin)
git clone --quiet --no-hardlinks "$SRC_HARNESS" "$ROOT/harness"
git -C "$ROOT/harness" fetch --quiet --no-tags "$HURL" \
  "refs/heads/$BRANCH_HARNESS:refs/remotes/origin/$BRANCH_HARNESS"
git -C "$ROOT/harness" checkout --quiet --detach "$HARNESS"
test "$(git -C "$ROOT/harness" rev-parse HEAD)" = "$HARNESS" || fail "harness HEAD mismatch"
test "$(git -C "$ROOT/harness" rev-parse HEAD^{tree})" = "$HARNESS_TREE" || fail "harness tree mismatch"
test -z "$(git -C "$ROOT/harness" status --porcelain)" || fail "harness dirty"

git clone --quiet --no-hardlinks "$SRC_HARNESS" "$ROOT/harness_base"
git -C "$ROOT/harness_base" checkout --quiet --detach "$HARNESS_BASE"
test "$(git -C "$ROOT/harness_base" rev-parse HEAD)" = "$HARNESS_BASE" || fail "harness base mismatch"
test -z "$(git -C "$ROOT/harness_base" status --porcelain)" || fail "harness base dirty"

git clone --quiet --no-hardlinks "$SRC_HARNESS" "$ROOT/harness_static"
git -C "$ROOT/harness_static" checkout --quiet --detach "$STATIC"
test "$(git -C "$ROOT/harness_static" rev-parse HEAD)" = "$STATIC" || fail "static harness mismatch"
test -z "$(git -C "$ROOT/harness_static" status --porcelain)" || fail "static harness dirty"
cp "$HELPER" "$ROOT/d3c_focused_evidence.py"

# reuse and verify the permanent clean launch-07 checkouts created by prep a (no deletion)
test "$(git -C "$R/launch-07/paper" rev-parse HEAD)" = "$TIP" || fail "launch-07 paper HEAD mismatch"
test "$(git -C "$R/launch-07/paper" rev-parse HEAD^{tree})" = "$TIP_TREE" || fail "launch-07 paper tree mismatch"
test -z "$(git -C "$R/launch-07/paper" status --porcelain)" || fail "launch-07 paper dirty"
test "$(git -C "$R/launch-07/harness" rev-parse HEAD)" = "$HARNESS" || fail "launch-07 harness HEAD mismatch"
test "$(git -C "$R/launch-07/harness" rev-parse HEAD^{tree})" = "$HARNESS_TREE" || fail "launch-07 harness tree mismatch"
test -z "$(git -C "$R/launch-07/harness" status --porcelain)" || fail "launch-07 harness dirty"

export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
export TMPDIR="$(mktemp -d /tmp/d3c-l07-XXXXXX)"
note "checkouts: paper $TIP tree $TIP_TREE; base $BASE; harness $HARNESS tree $HARNESS_TREE; harness_base $HARNESS_BASE; static $STATIC"

# ---------- focused checks at the final commits ----------
run_focused() {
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
run_focused smoke-runner "$ROOT/paper" "$ROOT/harness" "$ROOT/logs/smoke-runner.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_runner.py
run_focused launcher "$ROOT/paper" "$ROOT/harness" "$ROOT/logs/launcher.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_sidecar_launcher.py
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
for lane in fixture-static fixture-launch feature-bytes audit-readiness smoke-driver smoke-runner launcher noise-floor t0-identity; do
  ! tail -1 "$ROOT/logs/$lane.log" | grep -qE '[0-9]+ skipped' || fail "focused lane $lane has skips"
  grep -qE '^[0-9]+ passed' "$ROOT/logs/$lane.log" || fail "focused lane $lane did not pass: $(tail -1 "$ROOT/logs/$lane.log")"
done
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

# ---------- final-fixture receipt with --launch-spec (fresh checkouts) ----------
cat > "$ROOT/tool-inputs/addendum.json" <<'JSON'
{"pin_supersessions": {"harness_commit": [{"from_sha256": "100dd560a3819853aebe2d366eca581e0bd3014a", "to_sha256": "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09", "plan_row": "R1-D3C-ROUTE1-SUPERSESSION"}]}}
JSON
cat > "$ROOT/tool-inputs/launch-spec.json" <<'JSON'
{"schema": "r1_d3c_launch/v1", "harness_commit": "51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09"}
JSON
cat > "$ROOT/tool-inputs/launch-spec-wrong.json" <<'JSON'
{"schema": "r1_d3c_launch/v1", "harness_commit": "0af0a49c4bee598231ab6f2193d3e25a93838a9b"}
JSON
cd "$ROOT/paper"
"$PY" tools/d3c_final_fixture_receipt.py --harness "$ROOT/harness" --output "$ROOT/final-fixture" \
  --note "$NOTE" --addendum "$ROOT/tool-inputs/addendum.json" \
  --launch-spec "$ROOT/tool-inputs/launch-spec.json" > "$ROOT/final-fixture.stdout" 2>&1 || fail "final-fixture tool failed"
test -f "$ROOT/final-fixture/receipt.json" || fail "final fixture receipt missing"
note "final fixture receipt $(sha256sum "$ROOT/final-fixture/receipt.json" | cut -d' ' -f1)"
if "$PY" tools/d3c_final_fixture_receipt.py --harness "$ROOT/harness" --output "$ROOT/final-fixture-negative" \
  --note "$NOTE" --addendum "$ROOT/tool-inputs/addendum.json" \
  --launch-spec "$ROOT/tool-inputs/launch-spec-wrong.json" > "$ROOT/focused/final-fixture-tool-negative.log" 2>&1; then
  fail "final-fixture tool accepted a mismatched launch spec"
fi
test ! -e "$ROOT/final-fixture-negative" || fail "negative tool run created an output root"
note "final-fixture tool negative launch-spec mismatch refused as expected"

# ---------- wait for corrected matched-suite job c, copy logs, build receipts ----------
while [ ! -e "$CORRECTED/DONE" ]; do
  if ! tmux -L default has-session -t d3c-monitor-retry-suites-20261214c 2>/dev/null; then
    fail "corrected matched-suite job c is not running and DONE is absent"
  fi
  sleep 10
done
cp "$CORRECTED/suite/paper-base.log" "$ROOT/suite/paper-base.log"
cp "$CORRECTED/suite/paper-tip.log" "$ROOT/suite/paper-tip.log"
cp "$CORRECTED/suite/compare.json" "$ROOT/suite/job-c-compare.json"
cp "$CORRECTED/run-record.txt" "$ROOT/suite/job-c-run-record.txt"
cp /home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214d/suite/compare.json "$ROOT/suite/job-d-compare.json"
cp /home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214d/run-record.txt "$ROOT/suite/job-d-run-record.txt"
cp /home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214d/DONE "$ROOT/suite/job-d-DONE.txt"
note "corrected matched-suite job c DONE copied; job d zero-new corroboration copied"

python3 - "$ROOT" "$TIP" "$BASE" "$HARNESS" "$TIP_TREE" "$STATIC" <<'PY'
import hashlib, json, re, sys
from pathlib import Path
root = Path(sys.argv[1]); tip, base, harness, tip_tree, static = sys.argv[2:7]
logs = root / "logs"
M9_ID = "r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process"
M9_ROW = "R1-D3C-M9-RACE-EXCLUSION"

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

base_log = root / "suite/paper-base.log"
tip_log = root / "suite/paper-tip.log"
base_ids = ids(base_log); observed_tip_ids = ids(tip_log)
observed_new_ids = sorted(set(observed_tip_ids) - set(base_ids))
unknown_new = sorted(set(observed_new_ids) - {M9_ID})
if unknown_new:
    (root / "STOP-new-ids.json").write_text(json.dumps(
        {"base_ids": base_ids, "observed_tip_ids": observed_tip_ids,
         "observed_new_ids": observed_new_ids, "unknown_new_ids": unknown_new},
        indent=1) + "\n")
    raise SystemExit("STOP: new FAILED/ERROR ids at the launch commit: " + ", ".join(unknown_new))
base_counts = counts(base_log); observed_tip_counts = counts(tip_log)
assert base_counts["failed"] + base_counts["errors"] == len(base_ids), (base_counts, len(base_ids))
assert observed_tip_counts["failed"] + observed_tip_counts["errors"] == len(observed_tip_ids), \
    (observed_tip_counts, len(observed_tip_ids))
excluded_ids = sorted(set(observed_new_ids) & {M9_ID})
tip_ids = sorted(set(observed_tip_ids) - set(excluded_ids))
tip_counts = dict(observed_tip_counts)
tip_counts["failed"] = observed_tip_counts["failed"] - len(excluded_ids)
assert tip_counts["failed"] + tip_counts["errors"] == len(tip_ids), (tip_counts, len(tip_ids))
new_ids = sorted(set(tip_ids) - set(base_ids))
assert new_ids == [], new_ids
missing_ids = sorted(set(base_ids) - set(tip_ids))
exclusion_basis = None
if excluded_ids:
    exclusion_basis = {
        "row": M9_ROW,
        "coordinator_acceptance": "PLAN §10 14 Dec (h) R1-D3C-M9-RACE-EXCLUSION; coord/coordinator b587073f8 task 20261213-10 21:45 update",
        "reason": "documented base/tip fork/exec race; neither the test nor r1/c3/a4_run.py differs between base and tip; job d (same commits) passed with zero new FAILED/ERROR ids",
        "job_c_compare_sha256": sha(root / "suite/job-c-compare.json"),
        "job_d_compare_sha256": sha(root / "suite/job-d-compare.json"),
    }
(root / "suite/paper-compare.json").write_text(json.dumps({
    "base_commit": base, "tip_commit": tip, "base_log": str(base_log), "tip_log": str(tip_log),
    "base_log_sha256": sha(base_log), "tip_log_sha256": sha(tip_log),
    "base": base_counts, "tip": tip_counts,
    "base_failure_error_ids": base_ids, "tip_failure_error_ids": tip_ids,
    "new_failure_error_ids": new_ids, "missing_failure_error_ids": missing_ids,
    "observed_tip_ids": observed_tip_ids, "observed_new_ids": observed_new_ids,
    "excluded_ids": excluded_ids, "exclusion_basis": exclusion_basis,
    "observed_tip_summary": observed_tip_counts, "zero_new_failures": True}, indent=1, sort_keys=True) + "\n")

def evidence(name, payload):
    path = root / "focused" / f"{name}.json"
    path.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
    return {"pass": True, "evidence_path": str(path), "evidence_sha256": sha(path)}

fixture = evidence("fixture", {
    "schema": "d3c_focused_check/v1", "check": "fixture", "pass": True,
    "lanes": [
        {"name": "static", "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py",
         "harness_commit": static, "pass": True, "passed": 5, "skipped": 0,
         "log_path": str(logs / "fixture-static.log"), "log_sha256": sha(logs / "fixture-static.log")},
        {"name": "launch", "command": "python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py",
         "harness_commit": harness, "pass": True, "passed": 1, "skipped": 0,
         "log_path": str(logs / "fixture-launch.log"), "log_sha256": sha(logs / "fixture-launch.log")},
    ],
    "outputs": {"static_verify_seeds": [201, 202],
                "per_call_verify_seeds": [[79203, 79204], [79205, 79206]],
                "distinct_verify_pairs": True,
                "static_harness_commit": static,
                "launch_harness_commit": harness,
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
    "base": base_counts, "tip": tip_counts,
    "base_failure_error_ids": base_ids, "tip_failure_error_ids": tip_ids,
    "missing_failure_error_ids": missing_ids,
    "new_failure_error_ids": new_ids, "zero_new_failures": True,
    "excluded_ids": excluded_ids, "exclusion_basis": exclusion_basis,
    "observed_tip_summary": observed_tip_counts, "observed_new_ids": observed_new_ids,
    "focused_checks": focused,
}
(root / "matched-suite.json").write_text(json.dumps(receipt, indent=1, sort_keys=True) + "\n")
print("MATCHED_SUITE", json.dumps({"base": base_counts, "tip": tip_counts,
                                    "new": new_ids, "missing": missing_ids,
                                    "observed_new_ids": observed_new_ids,
                                    "excluded_ids": excluded_ids}, sort_keys=True))
PY
note "matched-suite receipt $(sha256sum "$ROOT/matched-suite.json" | cut -d' ' -f1)"

# ---------- build launch-07 bindings, addendum H draft and scripts ----------
"$PY" "$INPUT/build_launch07.py" --root "$R" --prep-root "$ROOT" \
  --final-fixture "$ROOT/final-fixture/receipt.json" \
  --matched-suite "$ROOT/matched-suite.json" --note "$NOTE" \
  > "$ROOT/build-summary.stdout" 2>&1 || fail "build_launch07 failed"
chmod 755 "$C/run-gate-a-07.sh" "$C/run-launch-07.sh" "$C/rehearse_arms_07.py"
note "built launch-07 bindings; addendum H draft $(sha256sum "$C/ADDENDUM_D3C_20261214H.md" | cut -d' ' -f1)"

# ---------- Gate A on the draft bytes (inside driver scope) ----------
set +e
bash "$C/run-gate-a-07.sh"
GATE_RC=$?
set -e
echo "[$(date -u +%FT%TZ)] Gate A rc=$GATE_RC"; tail -40 "$C/gate-a-07.txt" || true

# seal prep receipts (exclude checkouts)
( cd "$ROOT" && find . -maxdepth 3 -type f \( -path './focused/*' -o -path './logs/*' -o -path './tool-inputs/*' -o -path './suite/*' -o -name 'matched-suite.json' -o -name 'final-fixture.stdout' -o -name 'build-summary.stdout' -o -name 'driver.log' \) -print0 | sort -z | xargs -0 sha256sum > prep-SHA256SUMS )
( cd "$ROOT" && sha256sum -c prep-SHA256SUMS --quiet )
cp "$C/BUILD_SUMMARY.json" "$ROOT/BUILD_SUMMARY.json"
cp "$C/gate-a-07.txt" "$ROOT/gate-a-07.txt" 2>/dev/null || true
{
  echo "task compute/20261213-10 launch-07 preparation"
  echo "host $(hostname)"
  echo "paper_tip $TIP"
  echo "paper_tip_tree $TIP_TREE"
  echo "paper_base $BASE"
  echo "harness_tip $HARNESS"
  echo "harness_tip_tree $HARNESS_TREE"
  echo "harness_base $HARNESS_BASE"
  echo "harness_static $STATIC"
  echo "gate_rc $GATE_RC"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
echo "D3C_LAUNCH07_PREP_DONE $(date -u +%FT%TZ) gate_rc=$GATE_RC" | tee "$ROOT/DONE"
