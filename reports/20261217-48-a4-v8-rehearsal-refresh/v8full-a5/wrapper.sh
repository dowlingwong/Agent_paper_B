#!/bin/bash
set -uo pipefail
BASE=/var/tmp/pbc-20261217-48-v8full-a5
STAGE=/var/tmp/pbc-20261217-48-v8full-a4/stage
ROOT_SCRIPTS=/var/tmp/pbc-20261217-48-v8full-a4/root/scripts
PY=/home/dwong/anaconda3/bin/python3
export A4_P4B_STAGE_SCRIPTS="$ROOT_SCRIPTS"
export A4_TEST_RESULT_JSON="$BASE/add4-p4b/result.json"
export PYTHONDONTWRITEBYTECODE=1
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START" > "$BASE/status.log"
"$PY" -B "$BASE/tests/p4b_test.py" "$STAGE" "$BASE/add4-p4b" after > "$BASE/p4b_run.log" 2>&1
rc=$?
echo "$rc" > "$BASE/p4b.rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$rc" >> "$BASE/status.log"
exit $rc
