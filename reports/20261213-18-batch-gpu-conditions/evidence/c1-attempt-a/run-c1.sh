#!/bin/bash
set -u
ROOT=/data1/zli538/paperb_batch_c1_20261213a
cd "$ROOT"
unset BATCH_GPU_HOURS
export PYTHONPATH="$ROOT"
export PATH=/data1/zli538/paperb_p4_20261127/venv/bin:$PATH
{
  date -u
  hostname
  id -un
  nvidia-smi --query-gpu=uuid,memory.total,memory.used,utilization.gpu --format=csv,noheader
  echo apps:
  nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader
} > pre-state.txt 2>&1
python "$ROOT/r1/scripts/batch_gpu_accounting_probe.py" --root "$ROOT/probe" --gpu-uuid "$1" --seconds 180 --cadence 60 --timeout 900
rc=$?
echo "RC=$rc $(date -u +%FT%TZ)" > "$ROOT/c1.status"
exit $rc
