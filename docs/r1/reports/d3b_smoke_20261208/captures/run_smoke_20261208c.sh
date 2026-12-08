#!/usr/bin/env bash
set -uo pipefail
B=/data1/zli538/paperb_d3b_smoke_20261208
C=$B/code-ee80538c
OUT=$B/d3b-smoke-eng-20261208c
LOG=$B/d3b-smoke-eng-20261208c.console.log
exec > "$LOG" 2>&1
echo "SMOKE_LAUNCH_START $(date -u +%FT%TZ) host=$(hostname) user=$(id -un) attempt=c"
export PATH=/home/zli538/.local/bin:$PATH
export AR_HARNESS_ROOT=/data1/zli538/paperb_d3a_20261129/repo/harness
export HF_HUB_CACHE="$(realpath /data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub)"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
cd "$C"
git fetch --quiet origin main || { echo "FETCH_FAIL"; exit 3; }
echo "ORIGIN_MAIN=$(git rev-parse refs/remotes/origin/main) CODE=$(git rev-parse HEAD)"
if [ "$(git rev-parse HEAD)" != "ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3" ]; then echo "CODE_MISMATCH"; exit 3; fi
if [ "$(git rev-parse refs/remotes/origin/main)" != "ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3" ]; then echo "MAIN_MOVED"; exit 3; fi
[[ ! -e "$OUT" ]] || { echo "OUT_EXISTS"; exit 3; }
bash docs/r1/proposals/d3b_same_job_smoke_20261208/run.sh 2 GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154 \
  --job-id d3b-smoke-eng-20261208c --out "$OUT" --code-commit ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3 \
  --artifacts /data1/zli538/paperb_arms_frozen_20261208/artefacts \
  --base /data1/zli538/paperb_p4_phase2_20261206/assets/models/qwen3.5-4b-base \
  --host-config "$C/r1/scripts/configs/trackp_ada_v1.json" \
  --tokenizer-cache "$HF_HUB_CACHE"
rc=$?
echo "SMOKE_EXIT=$rc"
echo "SMOKE_END $(date -u +%FT%TZ)"
exit $rc
