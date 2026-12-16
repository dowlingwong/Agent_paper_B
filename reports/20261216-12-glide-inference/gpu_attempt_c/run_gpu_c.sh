#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-12-glide-inference-check
OUT=/ceph/dwong/m1-scoring-20261216/pbc-20261216-12-glide-gpu-check-c
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=12
export MKL_NUM_THREADS=12
export NUMEXPR_NUM_THREADS=12
export TOKENIZERS_PARALLELISM=false
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export CUDA_VISIBLE_DEVICES=0,1
export PYTHONPATH="/tmp/pbc-20261216-06-4a-lane-check/pydeps:/ceph/dwong/m1-models-20261216/glide-27b"
cd "$ROOT" || exit 97
echo "host=$(hostname) start_utc=$(date -u +%FT%TZ) mode=gpu attempt=c reserve_mib=5120 raw_logits_copy_fixed" > "$ROOT/before_gpu_c.txt"
nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,utilization.gpu --format=csv,noheader > "$ROOT/before_gpu_c_smi.txt" 2>&1
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader >> "$ROOT/before_gpu_c_smi.txt" 2>&1
/home/dwong/anaconda3/bin/python3 -B "$ROOT/glide_inference_check.py" --mode gpu --out "$OUT" --threads 12 --reserve-mib 5120 > "$ROOT/run_gpu_c.log" 2>&1
rc=$?
echo "glide_gpu_check_c_rc=$rc utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS_GPU_C"
nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,utilization.gpu --format=csv,noheader > "$ROOT/after_gpu_c_smi.txt" 2>&1
nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader >> "$ROOT/after_gpu_c_smi.txt" 2>&1
exit 0
