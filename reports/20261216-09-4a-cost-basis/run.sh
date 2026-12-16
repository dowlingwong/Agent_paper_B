#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-09-l40s-prefill-decode
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=16
export MKL_NUM_THREADS=16
cd "$ROOT" || exit 97
/home/dwong/anaconda3/bin/python3 -B "$ROOT/run.py"
rc=$?
echo "wrapper_rc=$rc utc=$(date -u +%FT%TZ)" >> "$ROOT/wrapper.status"
exit $rc
