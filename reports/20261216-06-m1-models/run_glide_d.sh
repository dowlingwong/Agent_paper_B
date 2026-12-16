#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-06-m1-large-gpu-d
export CUDA_VISIBLE_DEVICES=0,1
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:/tmp/pbc-20261216-06-m1-large-20261216a/src_main:${PYTHONPATH:-}"
export OMP_NUM_THREADS=16
export MKL_NUM_THREADS=16
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$ROOT/glide"
cd "$ROOT" || exit 97
/home/dwong/anaconda3/bin/python3 -B "$ROOT/measure_glide_d.py" > "$ROOT/glide/run.log" 2>&1
rc=$?
echo "glide_c_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS_GLIDE"
exit 0
