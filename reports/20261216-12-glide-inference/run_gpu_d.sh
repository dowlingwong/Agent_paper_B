#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-12-glide-inference-check
OUT=/ceph/dwong/m1-scoring-20261216/pbc-20261216-12-glide-gpu-logits-d
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=12
export MKL_NUM_THREADS=12
export NUMEXPR_NUM_THREADS=12
export TOKENIZERS_PARALLELISM=false
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export CUDA_VISIBLE_DEVICES=0,1
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:/ceph/dwong/m1-models-20261216/glide-27b"
export OUT_DIR="$OUT"
cd "$ROOT" || exit 97
echo "host=$(hostname) start_utc=$(date -u +%FT%TZ) mode=gpu attempt=d direct-logits no-readout-hook" > "$ROOT/before_gpu_d.txt"
nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,utilization.gpu --format=csv,noheader > "$ROOT/before_gpu_d_smi.txt" 2>&1
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader >> "$ROOT/before_gpu_d_smi.txt" 2>&1
/home/dwong/anaconda3/bin/python3 -B "$ROOT/glide_gpu_logits_d.py" > "$ROOT/run_gpu_d.log" 2>&1
rc=$?
echo "glide_gpu_logits_d_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS_GPU_D"
nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,utilization.gpu --format=csv,noheader > "$ROOT/after_gpu_d_smi.txt" 2>&1
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader >> "$ROOT/after_gpu_d_smi.txt" 2>&1
exit 0
