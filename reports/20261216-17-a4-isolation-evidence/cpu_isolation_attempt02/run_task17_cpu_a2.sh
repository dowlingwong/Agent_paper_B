#!/bin/bash
set -u
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
unset PYTHONPATH
export AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness
export PYTHONDONTWRITEBYTECODE=1
export PBC_TASK17_CPU_OUT=/work/dwong/pbc-20261216-17-cpu-isolation-attempt02
OUT="$PBC_TASK17_CPU_OUT"
mkdir -p "$OUT"
cd /ceph/dwong/pbc-20261216-16-a4/src || exit 97
taskset -c 80-87 /home/dwong/anaconda3/bin/python3 -B /work/dwong/pbc-20261216-17-cpu-isolation-attempt02/cpu_isolation_check.py \
  > "$OUT/runner.log" 2>&1
rc=$?
echo "runner_rc=$rc utc=$(date -u +%FT%TZ)" > "$OUT/runner.status"
exit $rc
