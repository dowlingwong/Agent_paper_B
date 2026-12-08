#!/usr/bin/env bash
# Launch once on the approved Ada route after reconciling the Compute journal.
set -euo pipefail
if [[ $# -lt 3 || ! "$1" =~ ^[0-7]$ || ! "$2" =~ ^GPU-[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$ ]]; then
  echo 'usage: run.sh GPU_INDEX GPU_UUID [smoke arguments]' >&2
  exit 2
fi
index=$1
uuid=$2
shift 2
cd "$(dirname "${BASH_SOURCE[0]}")/../../../.."
lock_dir=/data1/zli538/r1_locks
lease="$lock_dir/gpu${index}.lock"
exec 8>>"$lock_dir/cpus-64-79.lock"
flock -n 8
exec 9>>"$lease"
flock -n 9
unset OMP_NUM_THREADS MKL_NUM_THREADS OPENBLAS_NUM_THREADS NUMEXPR_NUM_THREADS
export CUDA_VISIBLE_DEVICES="$uuid" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208
campaign=/data1/zli538/paperb_d3a_20261129/venv/bin/python
exec taskset -c 64-79 "$campaign" -B -m r1.c3.d3.d3b_smoke "$@" --lease "$lease" --gpu-uuid "$uuid"
