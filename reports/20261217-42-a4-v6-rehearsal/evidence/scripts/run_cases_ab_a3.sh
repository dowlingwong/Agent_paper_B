#!/bin/bash
set -uo pipefail
BASE=/var/tmp/pbc-20261217-42-cases-ab-a3
OUT=/var/tmp/pbc-20261217-42-cases-ab-a3-ctl
BUNDLE=/tmp/pbc-20261217-42-cases-bundle
export A4_TEST_REAL_ROOT=/var/tmp/pbc-20261217-42-staging
mkdir -p "$OUT"
/home/dwong/anaconda3/bin/python3 -B "$BUNDLE/run_test_42_ab.py" "$BASE" > "$OUT/run.log" 2>&1
echo $? > "$OUT/rc"
