#!/bin/bash
set -u
ROOT=/home/dowling/r1_tracks/pbc-20261216-10-m1-optorder
mkdir -p "$ROOT/out"
exec 9>/home/dowling/r1_locks/gpu0.lock
if ! flock -n 9; then echo "LOCKED" > "$ROOT/out/STATUS"; exit 3; fi
START=$(date -u +%FT%TZ)
{
  echo "host=$(hostname)"
  echo "start_utc=$START"
  nvidia-smi --query-gpu=uuid,name,memory.total,memory.used,memory.free --format=csv,noheader
  nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
} > "$ROOT/out/before.txt"
export HF_HOME=/home/dowling/paperb/hf-cache
export PYTHONDONTWRITEBYTECODE=1
export CUDA_VISIBLE_DEVICES=0
/home/dowling/paperb/m1-d3mini-venv/bin/python -B "$ROOT/score_d3mini_optorder.py" > "$ROOT/out/run.log" 2>&1
RC=$?
{
  echo "host=$(hostname)"
  echo "end_utc=$(date -u +%FT%TZ)"
  nvidia-smi --query-gpu=uuid,name,memory.total,memory.used,memory.free --format=csv,noheader
  nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
} > "$ROOT/out/after.txt"
echo "RC=$RC START=$START END=$(date -u +%FT%TZ)" > "$ROOT/out/STATUS"
flock -u 9
exit $RC
