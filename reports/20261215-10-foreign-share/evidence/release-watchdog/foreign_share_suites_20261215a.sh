#!/usr/bin/env bash
# compute/20261213-10 foreign-share fix: focused lanes (0 skips) + paper matched suite
# with R1-D3C-M9-RACE-EXCLUSION only. Engineering only: no lease, GPU, model,
# campaign or protected read. Stable remote name: d3c-foreign-share-suites-20261215a.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_foreign_share_suites_20261215a
PAPER_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/paper
HARNESS_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/harness
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
PAPER_TIP=925461d64dcb2b77015b948992e6e6f0c8b46e03
PAPER_TIP_TREE=3b19524bcf42dfaa96bc7a5edceb41ec914decdc
PAPER_BASE=8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
HARNESS_TIP=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09
HARNESS_BASE=100dd560a3819853aebe2d366eca581e0bd3014a
HARNESS_STATIC=0af0a49c4bee598231ab6f2193d3e25a93838a9b
PAPER_URL=https://github.com/dowlingwong/Agent_paper_B.git
HARNESS_URL=https://github.com/dowlingwong/autoresearch_harness.git
BRANCH=compute-20261214-10-foreign-share
LOG=$ROOT/run.log

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -d "$PAPER_SRC/.git" || fail "paper source clone missing"
test -d "$HARNESS_SRC/.git" || fail "harness source clone missing"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 5242880 || fail "less than 5 GiB free on the staging volume"
mkdir -p "$ROOT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-foreign-share-suites-20261215a task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"

# ---------- fresh checkouts ----------
git clone --quiet --no-hardlinks "$PAPER_SRC" "$ROOT/paper_tip"
git -C "$ROOT/paper_tip" fetch --quiet --no-tags "$PAPER_URL" \
  "refs/heads/$BRANCH:refs/remotes/origin/$BRANCH" \
  refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210
git -C "$ROOT/paper_tip" checkout --quiet --detach "$PAPER_TIP"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD)" = "$PAPER_TIP" || fail "paper tip mismatch"
test "$(git -C "$ROOT/paper_tip" rev-parse HEAD^{tree})" = "$PAPER_TIP_TREE" || fail "paper tip tree mismatch"
test -z "$(git -C "$ROOT/paper_tip" status --porcelain)" || fail "paper tip dirty"

git clone --quiet --no-hardlinks "$PAPER_SRC" "$ROOT/paper_base"
git -C "$ROOT/paper_base" fetch --quiet --no-tags "$PAPER_URL" \
  refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210
git -C "$ROOT/paper_base" checkout --quiet --detach "$PAPER_BASE"
test "$(git -C "$ROOT/paper_base" rev-parse HEAD)" = "$PAPER_BASE" || fail "paper base mismatch"
test -z "$(git -C "$ROOT/paper_base" status --porcelain)" || fail "paper base dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness_tip"
git -C "$ROOT/harness_tip" fetch --quiet --no-tags "$HARNESS_URL" \
  refs/heads/compute-20261214-d3c-data-link:refs/remotes/origin/compute-20261214-d3c-data-link
git -C "$ROOT/harness_tip" checkout --quiet --detach "$HARNESS_TIP"
test "$(git -C "$ROOT/harness_tip" rev-parse HEAD)" = "$HARNESS_TIP" || fail "harness tip mismatch"
test -z "$(git -C "$ROOT/harness_tip" status --porcelain)" || fail "harness tip dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness_base"
git -C "$ROOT/harness_base" checkout --quiet --detach "$HARNESS_BASE"
test "$(git -C "$ROOT/harness_base" rev-parse HEAD)" = "$HARNESS_BASE" || fail "harness base mismatch"
test -z "$(git -C "$ROOT/harness_base" status --porcelain)" || fail "harness base dirty"

git clone --quiet --no-hardlinks "$HARNESS_SRC" "$ROOT/harness_static"
git -C "$ROOT/harness_static" checkout --quiet --detach "$HARNESS_STATIC"
test "$(git -C "$ROOT/harness_static" rev-parse HEAD)" = "$HARNESS_STATIC" || fail "static harness mismatch"
test -z "$(git -C "$ROOT/harness_static" status --porcelain)" || fail "static harness dirty"

mkdir -p "$ROOT/focused" "$ROOT/suite"
export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
note "checkouts: paper_tip $PAPER_TIP tree $PAPER_TIP_TREE; paper_base $PAPER_BASE; harness_tip $HARNESS_TIP; harness_base $HARNESS_BASE; static $HARNESS_STATIC"

# ---------- focused checks (0 skips required) ----------
run_focused() {
  local label=$1 cwd=$2 harness=$3 log=$4; shift 4
  local harness_sha
  harness_sha=$(git -C "$harness" rev-parse HEAD)
  ( cd "$cwd" && AR_HARNESS_ROOT="$harness" D3C_LAUNCH_HARNESS="$harness_sha" "$@" ) > "$log" 2>&1 || true
  echo "[$(date -u +%FT%TZ)] focused $label: $(tail -1 "$log")"
}

run_focused fixture-static "$ROOT/paper_tip" "$ROOT/harness_static" "$ROOT/focused/fixture-static.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py
run_focused fixture-launch-new "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/fixture-launch-new.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py
run_focused fixture-launch-old "$ROOT/paper_tip" "$ROOT/harness_base" "$ROOT/focused/fixture-launch-old.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py
run_focused final-fixture-new "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/final-fixture-new.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py
run_focused final-fixture-old "$ROOT/paper_tip" "$ROOT/harness_base" "$ROOT/focused/final-fixture-old.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py
run_focused feature-bytes "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/feature-bytes.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_c4_features.py
run_focused audit-readiness "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/audit-readiness.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py
run_focused smoke-driver "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/smoke-driver.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py
run_focused smoke-runner "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/smoke-runner.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_runner.py
run_focused launcher "$ROOT/paper_tip" "$ROOT/harness_tip" "$ROOT/focused/launcher.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_sidecar_launcher.py
run_focused harness-c1 "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/harness-c1.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE tests/trackg/test_trackg_d3c_c1.py
run_focused harness-integration "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/harness-integration.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE tests/trackg/test_trackg_d3c_c123_integration.py tests/trackg/test_trackg_d3c_verify_seed_provider.py
run_focused noise-floor "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/noise-floor.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins \
  tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked
run_focused t0-identity "$ROOT/harness_tip" "$ROOT/harness_tip" "$ROOT/focused/t0-identity.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg \
  tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields

python3 - "$ROOT" <<'PY'
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
result = {}
bad = []
for log in sorted((root / "focused").glob("*.log")):
    text = log.read_text(errors="replace")
    tail = [line for line in text.splitlines()
            if re.search(r"\b(?:passed|failed|error|errors|skipped)\b.* in [0-9.]+s", line)]
    line = tail[-1] if tail else ""
    skipped = bool(re.search(r"\b[1-9]\d* skipped\b", line))
    failed = bool(re.search(r"\b[1-9]\d* (?:failed|error|errors)\b", line))
    passed_m = re.search(r"(\d+) passed\b", line)
    entry = {"summary": line, "passed": int(passed_m.group(1)) if passed_m else 0,
             "skipped": skipped, "failed_or_error": failed}
    result[log.stem] = entry
    if skipped or failed or not line or entry["passed"] == 0:
        bad.append(log.stem)
(root / "focused/compare.json").write_text(json.dumps(
    {"focused": result, "zero_skips": True, "all_pass": not bad, "bad": bad},
    indent=1, sort_keys=True) + "\n")
print("FOCUSED_COUNTS", json.dumps(result, sort_keys=True))
if bad:
    raise SystemExit("STOP: focused lanes failed or skipped: " + ", ".join(bad))
PY
note "all focused lanes passed with zero skips"

# ---------- matched full suite: paper base then tip (harness unchanged at 51c4a169) ----------
cd "$ROOT/paper_base"
AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/paper_base" TMPDIR="$(mktemp -d /tmp/d3c-fs-paper-base-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/paper-base.log" 2>&1 || true
echo "$(date -u +%FT%TZ) paper base suite finished" >> "$ROOT/suite/progress.log"
cd "$ROOT/paper_tip"
AR_HARNESS_ROOT="$ROOT/harness_tip" PYTHONPATH="$ROOT/paper_tip" TMPDIR="$(mktemp -d /tmp/d3c-fs-paper-tip-XXXXXX)" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests \
  > "$ROOT/suite/paper-tip.log" 2>&1 || true
echo "$(date -u +%FT%TZ) paper tip suite finished" >> "$ROOT/suite/progress.log"

python3 - "$ROOT" "$PAPER_TIP" "$PAPER_BASE" "$PAPER_TIP_TREE" "$HARNESS_TIP" <<'PY'
import hashlib, json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
paper_tip, paper_base, paper_tree, harness_tip = sys.argv[2:6]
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
    (root / "suite/STOP-new-ids.json").write_text(json.dumps(
        {"base_ids": base_ids, "observed_tip_ids": observed_tip_ids,
         "observed_new_ids": observed_new_ids, "unknown_new_ids": unknown_new},
        indent=1, sort_keys=True) + "\n")
    raise SystemExit("STOP: new FAILED/ERROR ids at the task commit: " + ", ".join(unknown_new))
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
        "coordinator_acceptance": "PLAN §10 14 Dec (h) R1-D3C-M9-RACE-EXCLUSION; coordinator card 15 Dec ~00:15 ruling step 3 (M9 exclusion only)",
        "reason": "documented base/tip fork/exec race; neither the test nor r1/c3/a4_run.py differs between base and tip",
    }
focused = json.loads((root / "focused/compare.json").read_text())
result = {
    "paper": {
        "label": "paper", "base_commit": paper_base, "tip_commit": paper_tip,
        "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
        "base": base_counts, "tip": tip_counts,
        "base_log_sha256": sha(base_log), "tip_log_sha256": sha(tip_log),
        "base_failure_error_ids": base_ids, "tip_failure_error_ids": tip_ids,
        "new_failure_error_ids": new_ids, "missing_failure_error_ids": missing_ids,
        "observed_tip_ids": observed_tip_ids, "observed_new_ids": observed_new_ids,
        "excluded_ids": excluded_ids, "exclusion_basis": exclusion_basis,
        "observed_tip_summary": observed_tip_counts,
        "zero_new_failures": True, "tip_tree": paper_tree, "harness_commit": harness_tip,
    },
    "harness": {"unchanged": harness_tip,
                "note": "harness matched suite from G6-1 (base 100dd560 vs tip 51c4a169, 0 new ids) stands; no harness file changed"},
    "focused": focused,
    "interpreter": sys.executable,
}
(root / "suite/paper-compare.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("PAPER_SUITE", json.dumps({"base": base_counts, "tip": tip_counts,
                                 "new": new_ids, "missing": missing_ids,
                                 "excluded_ids": excluded_ids},
                                sort_keys=True))
PY

{
  echo "task compute/20261213-10 foreign-share fix (focused 0 skips + matched suite; M9 exclusion only)"
  echo "host $(hostname)"
  echo "paper_tip $PAPER_TIP"
  echo "paper_tip_tree $PAPER_TIP_TREE"
  echo "paper_base $PAPER_BASE"
  echo "harness_tip $HARNESS_TIP"
  echo "harness_base $HARNESS_BASE"
  echo "harness_static $HARNESS_STATIC"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
(cd "$ROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "D3C_FOREIGN_SHARE_SUITES_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
