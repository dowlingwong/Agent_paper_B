#!/bin/bash
set -u
ROOT=/home/dowling/r1_tracks/pbc-20261216-06-m1-d3mini-b
SRC=/home/dowling/r1_tracks/pbc-20261216-06-m1-d3mini/src
OUT=$ROOT
exec 9>/home/dowling/r1_locks/gpu0.lock
if ! flock -n 9; then echo "LOCKED" > "$OUT/STATUS"; exit 3; fi
START=$(date -u +%FT%TZ)
{
  echo "host=$(hostname)"
  echo "start_utc=$START"
  nvidia-smi --query-gpu=uuid,name,memory.total,memory.used,memory.free --format=csv,noheader
  nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
} > "$OUT/before.txt"
echo "SRC_HEAD=$(git -C "$SRC" rev-parse HEAD) SRC_DIRTY=$(git -C "$SRC" status --porcelain --untracked-files=no | wc -l)" > "$OUT/source-state.txt"
export HF_HOME=/home/dowling/paperb/hf-cache
export PYTHONDONTWRITEBYTECODE=1
export CUDA_VISIBLE_DEVICES=0
/home/dowling/paperb/m1-d3mini-venv/bin/python -B "$OUT/score_d3mini.py" > "$OUT/score.stdout" 2> "$OUT/score.stderr"
RC=$?
{
  echo "host=$(hostname)"
  echo "end_utc=$(date -u +%FT%TZ)"
  nvidia-smi --query-gpu=uuid,name,memory.total,memory.used,memory.free --format=csv,noheader
  nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader
} > "$OUT/after.txt"
echo "RC=$RC START=$START END=$(date -u +%FT%TZ)" > "$OUT/STATUS"
flock -u 9
exit $RC
