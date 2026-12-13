#!/bin/bash
# compute/20261213-10 worker-peak measurement on TASL-2.  Engineering only.
set -u
ROOT="$(cd "$(dirname "$0")" && pwd)"
NODE=/home/dowling/r1_tracks/d3c_smoke_20261213a/node/mlgym_fmnist
PY=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python
GPU_UUID="GPU-4d623e76-7587-ee15-a633-46f60d220d94"
DATE() { date -u +%Y-%m-%dT%H:%M:%SZ; }

echo "HOST $(hostname) START $(DATE)"
echo "PY $($PY -c 'import sys,torch,numpy;print(sys.version.split()[0],torch.__version__,numpy.__version__)')"
echo "GPU_ENV ${CUDA_VISIBLE_DEVICES:-unset}"
echo "ALLOC_BEFORE"; nvidia-smi --query-gpu=uuid,memory.used,memory.total --format=csv,noheader
echo "APPS_BEFORE";  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader

# our own card and CPU-set leases; never beside another compute app for a measured run
exec 9>/home/dowling/r1_locks/gpu0.lock
flock -n 9 || { echo "STOP lease_busy gpu0.lock"; exit 3; }
exec 8>/home/dowling/r1_locks/cpus-0-3.lock
flock -n 8 || { echo "STOP lease_busy cpus-0-3.lock"; exit 3; }
APPS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
[ "$APPS" -eq 0 ] || { echo "STOP foreign_compute_apps=$APPS"; exit 4; }

export CUDA_VISIBLE_DEVICES="$GPU_UUID"
export AR_TRACKG_DATA_ROOT=/home/dowling/r1_tracks/t1_tasl/data
export AR_NUM_WORKERS=0
export PYTHONPATH="$ROOT/sitecust"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
export PYTHONHASHSEED=0 TORCH_CUDNN_V8_API_DISABLED=0

for SEED in 0 1 2; do
  echo "=== RUN seed=$SEED START $(DATE) ==="
  rm -f "$ROOT/samples-$SEED.txt"
  ( while :; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i 0 >> "$ROOT/samples-$SEED.txt" 2>/dev/null; sleep 0.5; done ) &
  SAMPLER=$!
  MEASURE_TRAIN_SEED=$SEED MEASURE_SPLIT_SEED=0 taskset -c 0-3 "$PY" "$ROOT/measure_worker.py" \
      > "$ROOT/run-$SEED.log" 2>&1
  RC=$?
  kill "$SAMPLER" 2>/dev/null; wait "$SAMPLER" 2>/dev/null
  MAXS=$(sort -n "$ROOT/samples-$SEED.txt" | tail -1)
  echo "RUN seed=$SEED rc=$RC max_nvidia_smi_used_mib=${MAXS:-none} END $(DATE)"
  grep -E 'AR_MEM_PEAK|AR_MEM_PEAK_ERROR|AR_WORKER exit|event' "$ROOT/run-$SEED.log" | tail -6
  echo "$RC" > "$ROOT/run-$SEED.rc"
done

echo "APPS_AFTER";  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader
echo "ALLOC_AFTER"; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
echo "DONE $(DATE)"
