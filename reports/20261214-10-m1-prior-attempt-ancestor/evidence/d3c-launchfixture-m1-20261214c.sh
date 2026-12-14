#!/usr/bin/env bash
# compute/20261213-10 M-1: prior attempts on an ancestor paper commit - focused + matched suites.
# Engineering only: no lease, no GPU, no model, no campaign, no protected partition.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_launch_fixture_m1_20261214c
SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/paper
HARNESS_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-r2/harness
STATIC_SRC=/home/dowling/r1_tracks/d3c_smoke_20261213a/harness_static
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
TIP=2bd42a462cd403fefda8a207b80099e4f7bbecdb
BASE=8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4
HARNESS=100dd560a3819853aebe2d366eca581e0bd3014a
STATIC=0af0a49c4bee598231ab6f2193d3e25a93838a9b
TIP_TREE=""
LOG=$ROOT/driver.log

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
free_kb=$(df -Pk /home/dowling | awk 'NR==2 {print $4}')
test "$free_kb" -ge 3145728 || fail "less than 3 GiB free on the staging volume"
mkdir -p "$ROOT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-launchfixture-m1-20261214c task=compute/20261213-10 host=$(hostname)"
echo "[$(date -u +%FT%TZ)] interpreter=$PY ($("$PY" -V 2>&1), numpy $("$PY" -c 'import numpy; print(numpy.__version__)'))"

# ---------- fresh checkouts ----------
git clone --quiet --no-hardlinks "$SRC" "$ROOT/paper"
PUB=$(git -C "$SRC" remote get-url origin)
git -C "$ROOT/paper" fetch --quiet --no-tags "$PUB" \
  "refs/heads/compute-20261214-10-launch-fixture:refs/remotes/origin/compute-20261214-10-launch-fixture" \
  "refs/heads/c1-chain-checkout-20261210:refs/remotes/origin/c1-chain-checkout-20261210"
git -C "$ROOT/paper" checkout --quiet --detach "$TIP"
test "$(git -C "$ROOT/paper" rev-parse HEAD)" = "$TIP" || fail "tip HEAD mismatch"
TIP_TREE=$(git -C "$ROOT/paper" rev-parse HEAD^{tree})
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

mkdir -p "$ROOT/focused" "$ROOT/suite"
export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
note "checkouts: tip $TIP tree $TIP_TREE; base $BASE; harness $HARNESS; static $STATIC"

# ---------- focused checks ----------
run_focused() { # label cwd harness logfile command...
  local label=$1 cwd=$2 harness=$3 log=$4; shift 4
  ( cd "$cwd" && AR_HARNESS_ROOT="$harness" "$@" ) > "$log" 2>&1 || true
  echo "[$(date -u +%FT%TZ)] focused $label: $(tail -1 "$log")"
}

run_focused fixture-static "$ROOT/paper" "$ROOT/harness_static" "$ROOT/focused/fixture-static.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_fixed_smoke_fixture.py
run_focused fixture-launch "$ROOT/paper" "$ROOT/harness" "$ROOT/focused/fixture-launch.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_per_call_integration.py
run_focused feature-bytes "$ROOT/paper" "$ROOT/harness" "$ROOT/focused/feature-bytes.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_c4_features.py
run_focused audit-readiness "$ROOT/paper" "$ROOT/harness" "$ROOT/focused/audit-readiness.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_audit.py
run_focused smoke-driver "$ROOT/paper" "$ROOT/harness" "$ROOT/focused/smoke-driver.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py
run_focused noise-floor "$ROOT/harness" "$ROOT/harness" "$ROOT/focused/noise-floor.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_noise_floor.py::test_load_node_checks_the_pins \
  tests/trackg/test_trackg_noise_floor.py::test_data_link_is_left_out_of_the_pin_and_the_data_manifest_is_checked
run_focused t0-identity "$ROOT/harness" "$ROOT/harness" "$ROOT/focused/t0-identity.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE \
  tests/trackg/test_trackg_t0_identity.py::test_no_base_file_differs_and_no_t0_module_imports_trackg \
  tests/trackg/test_trackg_t0_identity.py::test_normalisation_touches_only_the_documented_fields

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

base_ids, tip_ids = ids(root / "suite/base-suite.log"), ids(root / "suite/tip-suite.log")
focused = {}
for log in sorted((root / "focused").glob("*.log")):
    text = log.read_text(errors="replace")
    tail = [line for line in text.splitlines() if re.search(r"\bpassed\b.* in [0-9.]+s", line)]
    focused[log.stem] = {"summary": tail[-1] if tail else "", "skipped": " skipped" in (tail[-1] if tail else "")}
result = {"tip_commit": tip, "base_commit": base, "harness_commit": harness, "tip_tree": tip_tree,
          "interpreter": sys.executable, "command": "python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests",
          "base_failure_error_ids": base_ids, "tip_failure_error_ids": tip_ids,
          "new_failure_error_ids": sorted(set(tip_ids) - set(base_ids)),
          "base": counts(root / "suite/base-suite.log"), "tip": counts(root / "suite/tip-suite.log"),
          "focused": focused}
(root / "suite/compare.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
print("SUITE_COUNTS", json.dumps({"base": result["base"], "tip": result["tip"],
                                 "new": result["new_failure_error_ids"]}, sort_keys=True))
print("FOCUSED_COUNTS", json.dumps(focused, sort_keys=True))
PY

{
  echo "task compute/20261213-10 option A"
  echo "host $(hostname)"
  echo "tip $TIP"
  echo "tip_tree $TIP_TREE"
  echo "base $BASE"
  echo "harness $HARNESS"
  echo "static_harness $STATIC"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
(cd "$ROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "D3C_LAUNCHFIXTURE_M1_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
