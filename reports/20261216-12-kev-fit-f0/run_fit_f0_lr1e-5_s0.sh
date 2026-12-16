#!/bin/bash
set -u
BASE=/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit
SRC=$BASE/src
INPUTS=$BASE/inputs/kev_fold_inputs_v1_attempt-04
ROOT=$BASE/runs/pbc-20261216-12-kev-fit-f0-lr1e-5-s0-attempt01
SCRIPT=$BASE/kev_fold_fit.py
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=8
export MKL_NUM_THREADS=8
export NUMEXPR_NUM_THREADS=8
export TOKENIZERS_PARALLELISM=false
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export PYTHONPATH="$SRC"
cd "$BASE" || exit 97
{
  echo "host=$(hostname)"
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "src_head=$(git -C "$SRC" rev-parse HEAD)"
  echo "src_status_count=$(git -C "$SRC" status --porcelain | wc -l)"
  echo "script_sha256=$(sha256sum "$SCRIPT" | awk '{print $1}')"
  echo "run_script_sha256=$(sha256sum "$0" | awk '{print $1}')"
  echo "manifest_sha256=$(sha256sum "$INPUTS/fold_inputs_manifest.json" | awk '{print $1}')"
  echo "fold_manifest_sha256=$(sha256sum "$INPUTS/fold-0/manifest.json" | awk '{print $1}')"
  echo "python=$PY"
  "$PY" -c "import sys,torch,transformers,peft; print('python',sys.version.split()[0],'torch',torch.__version__,'transformers',transformers.__version__,'peft',peft.__version__)" 2>&1
  nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,driver_version --format=csv
  echo "lock_held=$(flock -n /home/dowling/r1_locks/gpu0.lock true && echo no || echo yes)"
  echo "other_apps=$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader | wc -l)"
} > "$BASE/before_fit_f0_lr1e-5_s0.txt" 2>&1
mkdir -p "$BASE/runs"
"$PY" -B "$SCRIPT" \
  --src "$SRC" \
  --inputs "$INPUTS" \
  --fold 0 --lr 1e-5 --seed 0 \
  --out "$ROOT" \
  --base-model /home/dowling/r1_trackp/models/Qwen__Qwen3.5-4B-Base@1001bb4d826a \
  --adapter /home/dowling/r1_trackp/models/jaredpalmer__kev-4b@591dcb5bd6d0 \
  --gpu 0 \
  --lock-path /home/dowling/r1_locks/gpu0.lock \
  --lease-log /home/dowling/r1_trackp/runs/gpu_lease_log.jsonl \
  --batch-size 8 > "$BASE/run_fit_f0_lr1e-5_s0.log" 2>&1
rc=$?
echo "fit_rc=$rc utc=$(date -u +%FT%TZ)" > "$BASE/STATUS_fit_f0_lr1e-5_s0.txt"
if [ "$rc" -eq 0 ] && [ -d "$ROOT" ]; then
  (cd "$ROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
  sha256sum "$ROOT/fit_report.json" "$ROOT/heldout_predictions.jsonl" "$ROOT/calibration_temperature.json" "$ROOT/sanity_checks.json" "$ROOT/stage_s/sft_report.json" > "$BASE/SHA256SUMS_fit_f0_lr1e-5_s0.txt" 2>&1
fi
exit 0
