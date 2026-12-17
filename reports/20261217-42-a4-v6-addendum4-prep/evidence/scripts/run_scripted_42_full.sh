#!/bin/bash
set -euo pipefail
BASE="${1:?base dir required}"
STAGE_SRC="${2:-/tmp/pbc-20261217-v7-bundle}"
PY=/home/dwong/anaconda3/bin/python3
mkdir -p "$BASE/stage" "$BASE/deploy/shim" "$BASE/tests"
cp -a "$STAGE_SRC/stage30/." "$BASE/stage/"
cp -a "$STAGE_SRC/deploy26/." "$BASE/deploy/"
cp "$STAGE_SRC/deploy26/sitecustomize_42_ab.py" "$BASE/deploy/shim/sitecustomize.py"
cp "$BASE/deploy/sitecustomize.py" "$BASE/deploy/shim/sitecustomize.py"
cp -a "$STAGE_SRC/tests/." "$BASE/tests/"
cp "$STAGE_SRC/run_test_42_full.py" "$BASE/run_test.py"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START" > "$BASE/status.log"
set +e
PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH" \
AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness \
A4_TEST_REAL_ROOT="${A4_TEST_REAL_ROOT:-/var/tmp/pbc-20261217-v7-staging}" \
PYTHONDONTWRITEBYTECODE=1 \
  "$PY" -B "$BASE/run_test.py" "$BASE" > "$BASE/run.log" 2>&1
RC=$?
set -e
echo "$RC" > "$BASE/rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$RC" >> "$BASE/status.log"
exit "$RC"
