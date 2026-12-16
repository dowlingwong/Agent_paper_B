#!/bin/bash
set -u
ROOT=/ceph/dwong/pbc-20261216-17-a4-evidence
OUT="$ROOT/pbc-20261216-17-cpu-isolation"
mkdir -p "$OUT"
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
unset PYTHONPATH
export AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness
export PYTHONDONTWRITEBYTECODE=1
cd /ceph/dwong/pbc-20261216-16-a4/src || exit 97
taskset -c 80-87 /home/dwong/anaconda3/bin/python3 -B "$ROOT/cpu_isolation_check.py" \
  > "$OUT/runner.log" 2>&1
rc=$?
echo "runner_rc=$rc utc=$(date -u +%FT%TZ)" > "$OUT/runner.status"
exit $rc
