#!/usr/bin/env bash
# compute/20261213-10 monitor-retry fix: corrected final-fixture focused lanes (D3C_LAUNCH_HARNESS=commit).
# Engineering only: no lease, GPU, model, campaign or protected read.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_monitor_retry_focused_20261214b
SUITE=/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214a
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
PAPER_TIP=fc80a7525279bb4c69af4d0de0413a765805610c
HARNESS_TIP=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09
HARNESS_BASE=100dd560a3819853aebe2d366eca581e0bd3014a
LOG=$ROOT/run.log

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "output root already exists: $ROOT"
test -x "$PY" || fail "interpreter missing: $PY"
test "$("$PY" -c 'import numpy; print(numpy.__version__)')" = "2.4.4" || fail "numpy is not 2.4.4"
mkdir -p "$ROOT/focused"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-monitor-retry-focused-20261214b task=compute/20261213-10 host=$(hostname)"

# Wait until the main focused lanes have finished and the paper_tip checkout is present.
for i in $(seq 1 120); do
  if [ -f "$SUITE/focused/launcher.log" ] || [ -f "$SUITE/suite/progress.log" ]; then break; fi
  sleep 5
done
test -d "$SUITE/paper_tip/.git" || fail "paper_tip checkout missing"
test "$(git -C "$SUITE/paper_tip" rev-parse HEAD)" = "$PAPER_TIP" || fail "paper tip mismatch"
test -z "$(git -C "$SUITE/paper_tip" status --porcelain)" || fail "paper tip dirty"
test "$(git -C "$SUITE/harness_tip" rev-parse HEAD)" = "$HARNESS_TIP" || fail "harness tip mismatch"
test "$(git -C "$SUITE/harness_base" rev-parse HEAD)" = "$HARNESS_BASE" || fail "harness base mismatch"

run_focused() {
  local label=$1 harness=$2 harness_sha=$3 log=$4; shift 4
  ( cd "$SUITE/paper_tip" && AR_HARNESS_ROOT="$harness" D3C_LAUNCH_HARNESS="$harness_sha" "$@" ) > "$log" 2>&1 || true
  echo "[$(date -u +%FT%TZ)] focused $label: $(tail -1 "$log")"
}

export PATH="$(dirname "$PY"):$PATH"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
run_focused final-fixture-new "$SUITE/harness_tip" "$HARNESS_TIP" "$ROOT/focused/final-fixture-new.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py
run_focused final-fixture-old "$SUITE/harness_base" "$HARNESS_BASE" "$ROOT/focused/final-fixture-old.log" \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py

{
  echo "task compute/20261213-10 monitor-retry focused correction"
  echo "host $(hostname)"
  echo "paper_tip $PAPER_TIP"
  echo "harness_tip $HARNESS_TIP"
  echo "harness_base $HARNESS_BASE"
  echo "finished_utc $(date -u +%FT%TZ)"
} > "$ROOT/run-record.txt"
(cd "$ROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo "D3C_MONITOR_RETRY_FOCUSED_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
