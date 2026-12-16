#!/bin/bash
set -u
ROOT=/ceph/dwong/m1-scoring-20261216/pbc-20261216-10-m1-cpu
SRC=/tmp/pbc-20261216-06-m1-large-20261216a/src_main
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:$SRC:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1
export DATA_DIR=/ceph/dwong/m1-scoring-20261216/data
export SRC_MAIN="$SRC"
mkdir -p "$ROOT/d3ultra" "$ROOT/lightning"
cd "$ROOT" || exit 97
{
  echo "host=$(hostname)"
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "nproc=$(nproc)"
  free -g | head -2
} > "$ROOT/before_run.txt"
export OUT_DIR="$ROOT/d3ultra"
export OMP_NUM_THREADS=48
export MKL_NUM_THREADS=48
/home/dwong/anaconda3/bin/python3 -B "$ROOT/score_d3ultra.py" > "$OUT_DIR/run.log" 2>&1
rc1=$?
echo "d3ultra_rc=$rc1 utc=$(date -u +%FT%TZ)" > "$OUT_DIR/STATUS"
export OUT_DIR="$ROOT/lightning"
export OMP_NUM_THREADS=32
export MKL_NUM_THREADS=32
/home/dwong/anaconda3/bin/python3 -B "$ROOT/score_lightning.py" > "$OUT_DIR/run.log" 2>&1
rc2=$?
echo "lightning_rc=$rc2 utc=$(date -u +%FT%TZ)" > "$OUT_DIR/STATUS"
echo "cpu_runner_done d3ultra_rc=$rc1 lightning_rc=$rc2 utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS"
exit 0
