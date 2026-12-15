#!/bin/bash
# compute/20261213-10 engineering node preflight for CIFAR-10 and Breakout on TASL-2.
# Read-only w.r.t. launched attempts/signed files; uses our own GPU/CPU-set leases; no protected read.
set -u
ROOT="/home/dowling/r1_tracks/d3c_node_preflight_20261215a"
SCRIPTS="$ROOT/scripts"
OUT="$ROOT/out"
SAMPLES="$ROOT/samples"
LOGS="$ROOT/logs"
LAUNCH="/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-08"
GPU_UUID="GPU-4d623e76-7587-ee15-a633-46f60d220d94"
PY_TORCH="/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python"
PY_JAX="/home/dowling/r1_tracks/t1_tasl/envs/jax312/bin/python"
PY_TRACKP="/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3"
export AR_TRACKG_DATA_ROOT="/home/dowling/r1_tracks/t1_tasl/data"
export AR_NUM_WORKERS=0
export PYTHONPATH="$SCRIPTS"
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
export PYTHONHASHSEED=0 TORCH_CUDNN_V8_API_DISABLED=0
export CUDA_VISIBLE_DEVICES="$GPU_UUID"
DATE() { date -u +%Y-%m-%dT%H:%M:%SZ; }
echo "HOST $(hostname) USER $(id -un) START $(DATE)"
echo "GPU_UUID $GPU_UUID"
echo "PY_TORCH $($PY_TORCH -c 'import sys,torch,numpy;print(sys.version.split()[0],torch.__version__,numpy.__version__)')"
echo "PY_JAX $($PY_JAX -c 'import sys,jax,numpy;print(sys.version.split()[0],jax.__version__,numpy.__version__)')"
echo "PY_TRACKP $($PY_TRACKP -c 'import sys,torch,transformers;print(sys.version.split()[0],torch.__version__,transformers.__version__)')"
mkdir -p "$OUT" "$SAMPLES" "$LOGS" "$ROOT/node"

# own leases
exec 9>/home/dowling/r1_locks/gpu0.lock
flock -n 9 || { echo "STOP lease_busy gpu0.lock $(DATE)"; echo 3 > "$OUT/exit"; exit 3; }
exec 8>/home/dowling/r1_locks/cpus-0-3.lock
flock -n 8 || { echo "STOP lease_busy cpus-0-3.lock $(DATE)"; echo 3 > "$OUT/exit"; exit 3; }
APPS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
[ "$APPS" -eq 0 ] || { echo "STOP foreign_compute_apps=$APPS $(DATE)"; echo 4 > "$OUT/exit"; exit 4; }
echo "IDLE_BEFORE"; nvidia-smi --query-gpu=uuid,memory.used,memory.total --format=csv,noheader

# stage clean copies of the two node trees from the published launch-08 harness checkout
CIFAR_SRC="$LAUNCH/harness/nodes/mlab_cifar10"
BREAKOUT_SRC="$LAUNCH/harness/third_party/mlgym/nodes/mlgym_breakout_minatar"
CIFAR_DST="$ROOT/node/mlab_cifar10"
BREAKOUT_DST="$ROOT/node/mlgym_breakout_minatar"
if [ ! -d "$CIFAR_DST" ]; then cp -a "$CIFAR_SRC" "$CIFAR_DST"; fi
if [ ! -d "$BREAKOUT_DST" ]; then cp -a "$BREAKOUT_SRC" "$BREAKOUT_DST"; fi
if [ ! -e "$CIFAR_DST/data" ]; then ln -s /home/dowling/r1_tracks/t1_tasl/data/mlab_cifar10 "$CIFAR_DST/data"; fi
if [ -e "$BREAKOUT_DST/data" ]; then echo "STOP unexpected breakout data entry"; echo 5 > "$OUT/exit"; exit 5; fi
echo "CIFAR_DATA $(readlink -f "$CIFAR_DST/data")"
CIFAR_MANIFEST="$OUT/node-manifest-mlab_cifar10.txt"
BREAKOUT_MANIFEST="$OUT/node-manifest-mlgym_breakout_minatar.txt"
( cd "$CIFAR_DST" && find . -path ./data -prune -o -type f -print0 | sort -z | xargs -0 sha256sum ) > "$CIFAR_MANIFEST"
( cd "$BREAKOUT_DST" && find . -type f -print0 | sort -z | xargs -0 sha256sum ) > "$BREAKOUT_MANIFEST"
sha256sum "$CIFAR_MANIFEST" "$BREAKOUT_MANIFEST" > "$OUT/node-manifest-sha256.txt"
sha256sum /home/dowling/r1_tracks/t1_tasl/data/mlab_cifar10/data_manifest.json "$CIFAR_DST/config.yaml" 2>/dev/null > "$OUT/aux-pins.txt"
echo "NODE_MANIFESTS $(cat "$OUT/node-manifest-sha256.txt" | tr '\n' ' ')"

run_node() {
  local KIND="$1" NODE_DIR="$2" PY="$3" BUDGET="$4" VAL_SIZE="$5"
  local IDX="$6"
  for SEED in 0 1 2; do
    APPS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
    if [ "$APPS" -ne 0 ]; then echo "STOP foreign_compute_apps=$APPS during $KIND"; echo 4 > "$OUT/exit"; return 4; fi
    local SAMPLE="$SAMPLES/$KIND-seed$SEED.txt" LOG="$LOGS/$KIND-seed$SEED.log" RC="$OUT/$KIND-seed$SEED.rc"
    local TAG="$KIND seed=$SEED start=$(DATE)"
    echo "=== RUN $TAG ==="
    : > "$SAMPLE"
    ( while :; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i 0 >> "$SAMPLE" 2>/dev/null; sleep 0.5; done ) &
    local SAMPLER=$!
    NODE_DIR="$NODE_DIR" NODE_KIND="$KIND" MEASURE_BUDGET="$BUDGET" MEASURE_VAL_SIZE="$VAL_SIZE" \
      MEASURE_TRAIN_SEED="$SEED" MEASURE_SPLIT_SEED=0 \
      taskset -c 0-3 "$PY" "$SCRIPTS/measure_worker.py" > "$LOG" 2>&1
    local RC_CODE=$?
    kill "$SAMPLER" 2>/dev/null; wait "$SAMPLER" 2>/dev/null
    local MAXS
    MAXS=$(sort -n "$SAMPLE" | tail -1)
    echo "$RC_CODE" > "$RC"
    echo "RUN $KIND seed=$SEED rc=$RC_CODE max_nvidia_smi_used_mib=${MAXS:-none} end=$(DATE)"
    grep -E 'AR_MEM_PEAK|AR_MEM_PEAK_ERROR|AR_WORKER exit|AR_STEPS|AR_DEVICE|event' "$LOG" | tail -8
  done
}

run_node mlab_cifar10 "$CIFAR_DST" "$PY_TORCH" 1950 5000 0
run_node mlgym_breakout_minatar "$BREAKOUT_DST" "$PY_JAX" 2000000 0 1

# sidecar service measurement (node-independent frozen A5 service; one run)
APPS=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
if [ "$APPS" -ne 0 ]; then echo "STOP foreign_compute_apps=$APPS before sidecar"; echo 4 > "$OUT/exit"; exit 4; fi
if ss -ltn 2>/dev/null | grep -q ':18115 '; then echo "STOP port_18115_busy"; echo 5 > "$OUT/exit"; exit 5; fi
SC_SAMPLE="$SAMPLES/sidecar-memory.txt" SC_LOG="$LOGS/sidecar-preflight.log"
: > "$SC_SAMPLE"
( while :; do nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i 0 >> "$SC_SAMPLE" 2>/dev/null; sleep 0.2; done ) &
SC_SAMPLER=$!
SIDECAR_PREFLIGHT_PORT=18115 PYTHONDONTWRITEBYTECODE=1 \
  taskset -c 0-3 "$PY_TRACKP" "$SCRIPTS/measure_sidecar.py" > "$SC_LOG" 2>&1
SC_RC=$?
kill "$SC_SAMPLER" 2>/dev/null; wait "$SC_SAMPLER" 2>/dev/null
SC_MAXS=$(sort -n "$SC_SAMPLE" | tail -1)
echo "$SC_RC" > "$OUT/sidecar.rc"
echo "SIDECAR rc=$SC_RC max_nvidia_smi_used_mib=${SC_MAXS:-none} end=$(DATE)"
grep -E 'event|python|Traceback|Error|error' "$SC_LOG" | tail -20

echo "IDLE_AFTER"; nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
APPS_AFTER=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader | wc -l)
echo "APPS_AFTER $APPS_AFTER"
echo "DONE $(DATE)"
echo 0 > "$OUT/exit"
