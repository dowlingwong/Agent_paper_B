#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-06-m1-lightning-cpu-c
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:/tmp/pbc-20261216-06-m1-large-20261216a/src_main:${PYTHONPATH:-}"
export OMP_NUM_THREADS=32
export MKL_NUM_THREADS=32
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$ROOT"
cd "$ROOT" || exit 97
/home/dwong/anaconda3/bin/python3 -B "$ROOT/measure_lightning_cpu_c.py" > "$ROOT/run.log" 2>&1
rc=$?
echo "lightning_cpu_c_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS_CPU"
exit 0
