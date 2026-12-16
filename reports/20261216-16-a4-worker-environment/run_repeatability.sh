#!/bin/bash
set -u
ROOT=/ceph/dwong/pbc-20261216-16-a4
mkdir -p "$ROOT/repeatability"
OUT="$ROOT/repeatability/pbc-20261216-16-repeatability"
if [ -e "$OUT" ]; then echo "STOP: repeatability output exists: $OUT"; exit 3; fi
export PYTHONDONTWRITEBYTECODE=1
/home/dwong/anaconda3/bin/python3 -B "$ROOT/repeatability_check.py" > "$ROOT/repeatability/pbc-20261216-16-repeatability.runner.log" 2>&1
RC=$?
echo "repeatability_rc=$RC utc=$(date -u +%FT%TZ)" > "$ROOT/repeatability/pbc-20261216-16-repeatability.runner.status"
exit $RC
