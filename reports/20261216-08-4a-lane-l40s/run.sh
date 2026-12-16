#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-08-l40s-lane-20261216a
LANE=/tmp/pbc-20261216-06-4a-lane-check
export CUDA_VISIBLE_DEVICES=1
export AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128
export PYTHONPATH="$LANE/pydeps:$LANE/src:${PYTHONPATH:-}"
export HF_HUB_OFFLINE=1
export OMP_NUM_THREADS=16
export MKL_NUM_THREADS=16
export PYTHONDONTWRITEBYTECODE=1
cd "$ROOT" || exit 97
/home/dwong/anaconda3/bin/python3 -B "$ROOT/run.py"
rc=$?
echo "wrapper_rc=$rc utc=$(date -u +%FT%TZ)" >> "$ROOT/wrapper.status"
exit $rc
