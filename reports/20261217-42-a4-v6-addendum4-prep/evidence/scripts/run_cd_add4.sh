#!/bin/bash
set -euo pipefail
BASE="${1:?base dir required}"
BUNDLE="${2:-/tmp/pbc-20261217-v7-bundle}"
EXPECTED="${3:?expected code commit required}"
PY=/home/dwong/anaconda3/bin/python3
mkdir -p "$BASE"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START" > "$BASE/status.log"
set +e
AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness \
A4_TEST_REAL_ROOT="${A4_TEST_REAL_ROOT:-/var/tmp/pbc-20261217-v7-staging}" \
A4_EXPECTED_CODE="$EXPECTED" \
PYTHONDONTWRITEBYTECODE=1 \
  "$PY" -B "$BUNDLE/run_test_42_cd.py" "$BASE" > "$BASE/run.log" 2>&1
RC=$?
set -e
echo "$RC" > "$BASE/rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$RC" >> "$BASE/status.log"
exit "$RC"
