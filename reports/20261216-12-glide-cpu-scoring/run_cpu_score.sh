#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-12-glide-cpu-scoring
OUT=/ceph/dwong/m1-scoring-20261216/pbc-20261216-12-glide-cpu-scoring
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=48
export MKL_NUM_THREADS=48
export NUMEXPR_NUM_THREADS=48
export TOKENIZERS_PARALLELISM=false
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:/ceph/dwong/m1-models-20261216/glide-27b"
export SRC_MAIN="/tmp/pbc-20261216-12-fold-bundle-attempt4/src"
export DATA_DIR="/ceph/dwong/m1-scoring-20261216/data"
export OUT_DIR="$OUT"
cd "$ROOT" || exit 97
echo "host=$(hostname) start_utc=$(date -u +%FT%TZ) mode=cpu-scoring threads=48 unpatched no-split" > "$ROOT/before.txt"
/home/dwong/anaconda3/bin/python3 -B "$ROOT/glide_cpu_score.py" > "$ROOT/run.log" 2>&1
rc=$?
echo "glide_cpu_score_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS"
exit 0
