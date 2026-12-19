#!/bin/bash
set -euo pipefail
SCRATCH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 PYTHONHASHSEED=0
unset PYTHONPATH PYTHONHOME CUDA_VISIBLE_DEVICES || true
export CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
PY=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python
mkdir -p "$SCRATCH/run/train"
run_start=$(date +%s%N)
exec 8>>/home/dowling/r1_locks/cpus-4-7.lock
flock -n 8
set +e
taskset -c 4-7 "$PY" -B "$SCRATCH/tools/sgd_dl_pilot_wrapper.py" \
  --repo "$SCRATCH/repo" --out "$SCRATCH/run/out" --roots 2 \
  --train-dir "$SCRATCH/run/train" --device cpu \
  --commit 395783f8d43a9c5d87d6ddd41cc095f15c4a5abe \
  --d3c-state "$SCRATCH/d3c_admission_state.json" \
  --science-queue-dir "$SCRATCH/science-queue" \
  --receipt-dir "$SCRATCH/run/wrapper-receipt" \
  --python "$PY" \
  --task-timeout-s 600 --watchdog-timeout-s 700 --kill-grace-s 5 \
  --command-json "$(cat "$SCRATCH/run_command.json")" \
  > "$SCRATCH/run/wrapper.stdout" 2> "$SCRATCH/run/wrapper.stderr"
wrc=$?
set -e
echo "$wrc" > "$SCRATCH/run/wrapper.rc"
set +e
"$PY" -B "$SCRATCH/tools/sgd_dl_pilot_verify.py" \
  --out "$SCRATCH/run/out" --roots 2 \
  --json-out "$SCRATCH/run/classification.json" \
  --manifest-out "$SCRATCH/run/trace_manifest.json" \
  --expect-stop-wrapper no \
  > "$SCRATCH/run/verify.stdout" 2> "$SCRATCH/run/verify.stderr"
vrc=$?
set -e
echo "$vrc" > "$SCRATCH/run/verify.rc"
run_end=$(date +%s%N)
printf '{"wrapper_rc":%s,"verify_rc":%s,"run_start_ns":%s,"run_end_ns":%s,"run_wall_s":%s}\n' \
  "$wrc" "$vrc" "$run_start" "$run_end" "$(python3 -c "print(($run_end-$run_start)/1e9)")" > "$SCRATCH/run/run_timing.json"
flock -u 8
exit 0
