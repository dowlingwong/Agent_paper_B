#!/bin/bash
set -u
ROOT=/ceph/dwong/m1-scoring-20261216/pbc-20261216-10-m1-glide
SRC=/tmp/pbc-20261216-06-m1-large-20261216a/src_main
export CUDA_VISIBLE_DEVICES=0,1
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:$SRC:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=12
export MKL_NUM_THREADS=12
export DATA_DIR=/ceph/dwong/m1-scoring-20261216/data
export SRC_MAIN="$SRC"
export OUT_DIR="$ROOT"
mkdir -p "$ROOT"
cd "$ROOT" || exit 97
/home/dwong/anaconda3/bin/python3 -B "$ROOT/score_glide.py" > "$ROOT/run.log" 2>&1
rc=$?
echo "glide_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS"
exit 0
