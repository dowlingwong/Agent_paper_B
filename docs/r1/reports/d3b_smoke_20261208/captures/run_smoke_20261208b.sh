#!/usr/bin/env bash
set -uo pipefail
B=/data1/zli538/paperb_d3b_smoke_20261208
C=$B/code-e00be061
OUT=$B/d3b-smoke-eng-20261208b
LOG=$B/d3b-smoke-eng-20261208b.console.log
exec > "$LOG" 2>&1
echo "SMOKE_LAUNCH_START $(date -u +%FT%TZ) host=$(hostname) user=$(id -un) attempt=b"
export PATH=/home/zli538/.local/bin:$PATH
export AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness
export HF_HUB_CACHE="$(realpath /data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub)"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
cd "$C"
git fetch --quiet origin main || { echo "FETCH_FAIL"; exit 3; }
echo "ORIGIN_MAIN=$(git rev-parse refs/remotes/origin/main) CODE=$(git rev-parse HEAD)"
[[ ! -e "$OUT" ]] || { echo "OUT_EXISTS"; exit 3; }
bash docs/r1/proposals/d3b_same_job_smoke_20261208/run.sh 1 GPU-aa340032-6f94-9783-8f3d-50a15da47a6f \
  --job-id d3b-smoke-eng-20261208b --out "$OUT" --code-commit e00be06169abf36a9e6d8cf181ab4f38991b3b45 \
  --artifacts /data1/zli538/paperb_arms_frozen_20261208/artefacts \
  --base /data1/zli538/paperb_p4_phase2_20261206/assets/models/qwen3.5-4b-base \
  --host-config "$C/r1/scripts/configs/trackp_ada_v1.json" \
  --tokenizer-cache "$HF_HUB_CACHE"
rc=$?
echo "SMOKE_EXIT=$rc"
echo "SMOKE_END $(date -u +%FT%TZ)"
exit $rc
