#!/bin/bash
# compute/20261213-10 engineering CIFAR-10 node preflight attempt 2 on TASL-2.
# First attempt logs preserved; this attempt uses only the corrected import order. No protected read.
set -u
ROOT="/home/dowling/r1_tracks/d3c_node_preflight_20261215a"
SCRIPTS="$ROOT/scripts"
OUT="$ROOT/out/cifar2"
SAMPLES="$ROOT/samples/cifar2"
LOGS="$ROOT/logs/cifar2"
NODE_DIR="$ROOT/node/mlab_cifar10"
GPU_UUID="GPU-4d623e76-7587-ee15-a633-46f60d220d94"
PY_TORCH="/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python"
export AR_TRACKG_DATA_ROOT="/home/dowling/r1_tracks/t1_tasl/data"
export AR_NUM_WORKERS=0
export PYTHONPATH="$SCRIPTS"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
export PYTHONHASHSEED=0 TORCH_CUDNN_V8_API_DISABLED=0
export CUDA_VISIBLE_DEVICES="$GPU_UUID"
DATE() { date -u +%Y-%m-%dT%H:%M:%SZ; }
echo "HOST $(hostname) USER $(id -un) START $(DATE)"
mkdir -p "$OUT" "$SAMPLES" "$LOGS"

exec 9>/home/dowling/r1_locks/gpu0.lock
flock -n 9 || { echo "STOP lease_busy gpu0.lock $(DATE)"; echo 3 > "$OUT/exit"; exit 3; }
exec 8>/home/dowling/r1_locks/cpus-0-3.lock
flock -n 8 || { echo "STOP lease_busy cpus-0-3.lock $(DATE)"; echo 3 > "$OUT/exit"; exit 3; }
APPS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
[ "$APPS" -eq 0 ] || { echo "STOP foreign_compute_apps=$APPS $(DATE)"; echo 4 > "$OUT/exit"; exit 4; }
echo "IDLE_BEFORE"; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
sha256sum "$SCRIPTS/measure_worker_cifar_v2.py" "$OUT" >/dev/null 2>&1 || true

for SEED in 0 1 2; do
  APPS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
  if [ "$APPS" -ne 0 ]; then echo "STOP foreign_compute_apps=$APPS"; echo 4 > "$OUT/exit"; exit 4; fi
  SAMPLE="$SAMPLES/mlab_cifar10-seed$SEED.txt" LOG="$LOGS/mlab_cifar10-seed$SEED.log"
  echo "=== RUN mlab_cifar10 seed=$SEED start=$(DATE) ==="
  : > "$SAMPLE"
  ( while :; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i 0 >> "$SAMPLE" 2>/dev/null; sleep 0.5; done ) &
  SAMPLER=$!
  NODE_DIR="$NODE_DIR" MEASURE_BUDGET=1950 MEASURE_VAL_SIZE=5000 MEASURE_TRAIN_SEED="$SEED" MEASURE_SPLIT_SEED=0 \
    taskset -c 0-3 "$PY_TORCH" "$SCRIPTS/measure_worker_cifar_v2.py" > "$LOG" 2>&1
  RC=$?
  kill "$SAMPLER" 2>/dev/null; wait "$SAMPLER" 2>/dev/null
  MAXS=$(sort -n "$SAMPLE" | tail -1)
  echo "$RC" > "$OUT/mlab_cifar10-seed$SEED.rc"
  echo "RUN mlab_cifar10 seed=$SEED rc=$RC max_nvidia_smi_used_mib=${MAXS:-none} end=$(DATE)"
  grep -E 'AR_MEM_PEAK|AR_MEM_PEAK_ERROR|AR_WORKER exit|AR_STEPS|AR_DEVICE|event' "$LOG" | tail -8
done
echo "IDLE_AFTER"; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
echo "APPS_AFTER $(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)"
echo "DONE $(DATE)"
echo 0 > "$OUT/exit"
