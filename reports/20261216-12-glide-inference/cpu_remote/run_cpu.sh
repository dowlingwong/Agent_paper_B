#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-12-glide-inference-check
OUT=/ceph/dwong/m1-scoring-20261216/pbc-20261216-12-glide-cpu-check
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=48
export MKL_NUM_THREADS=48
export NUMEXPR_NUM_THREADS=48
export TOKENIZERS_PARALLELISM=false
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:/ceph/dwong/m1-models-20261216/glide-27b"
cd "$ROOT" || exit 97
echo "host=$(hostname) start_utc=$(date -u +%FT%TZ) mode=cpu" > "$ROOT/before.txt"
/home/dwong/anaconda3/bin/python3 -B "$ROOT/glide_inference_check.py" --mode cpu --out "$OUT" --threads 48 > "$ROOT/run.log" 2>&1
rc=$?
echo "glide_cpu_check_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS"
exit 0
