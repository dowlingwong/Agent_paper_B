#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-14-lightning-rescore
SRC=/tmp/pbc-20261216-14-lightning-rescore/src
OUT=/ceph/dwong/m1-scoring-20261216/pbc-20261216-14-lightning-rescore
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:$SRC:${PYTHONPATH:-}"
export PYTHONDONTWRITEBYTECODE=1
export DATA_DIR=/ceph/dwong/m1-scoring-20261216/data
export SRC_MAIN="$SRC"
export OUT_DIR="$OUT"
export OMP_NUM_THREADS=32
export MKL_NUM_THREADS=32
mkdir -p "$OUT"
cd "$ROOT" || exit 97
{
  echo "host=$(hostname)"
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "nproc=$(nproc)"
  free -g | head -2
} > "$OUT/before.txt"
/home/dwong/anaconda3/bin/python3 -B "$ROOT/score_lightning_chat.py" > "$OUT/run.log" 2>&1
rc=$?
echo "lightning_rc=$rc utc=$(date -u +%FT%TZ)" > "$OUT/STATUS"
cd "$OUT" && find . -maxdepth 1 -type f ! -name SHA256SUMS -printf '%f\n' | sort | xargs -r sha256sum > SHA256SUMS
exit $rc
