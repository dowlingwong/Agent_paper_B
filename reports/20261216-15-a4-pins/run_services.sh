#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-15-a4-pins
export AR_HARNESS_ROOT=$ROOT/harness
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:$ROOT/src:$ROOT/harness/src"
export PYTHONDONTWRITEBYTECODE=1
export PATH="/home/dwong/anaconda3/bin:$PATH"
unset PAPERB_ADMISSION_ONLY
cd "$ROOT/src" || exit 97
/home/dwong/anaconda3/bin/python3 -B "$ROOT/service_aa_t0.py" > "$ROOT/services_runner.log" 2>&1
rc=$?
echo "runner_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/services_runner.status"
exit $rc
