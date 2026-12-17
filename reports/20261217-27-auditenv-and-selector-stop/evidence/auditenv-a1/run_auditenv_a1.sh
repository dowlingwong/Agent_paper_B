#!/bin/bash
set -euo pipefail
ROOT=/tmp/pbc-20261217-27-auditenv
SRC="$ROOT/src"
COMMIT=7ca6d3a609baa2fd426e26f867c6360ad803cc79
mkdir -p "$ROOT/scripts"
if [ ! -d "$SRC/.git" ]; then
  git init -q "$SRC"
  git -C "$SRC" remote add origin https://github.com/dowlingwong/Agent_paper_B.git
  if ! git -C "$SRC" fetch -q --depth 1 origin "$COMMIT"; then
    git -C "$SRC" fetch -q origin refs/heads/main:refs/remotes/origin/main || true
    git -C "$SRC" fetch -q origin "$COMMIT" || true
  fi
  git -C "$SRC" checkout -q --detach "$COMMIT" 2>/dev/null || git -C "$SRC" checkout -q --detach FETCH_HEAD
fi
HEAD_NOW=$(git -C "$SRC" rev-parse HEAD)
if [ "$HEAD_NOW" != "$COMMIT" ]; then echo "STOP: src HEAD $HEAD_NOW != $COMMIT" > "$ROOT/status.log"; echo 2 > "$ROOT/rc"; exit 2; fi
if [ -n "$(git -C "$SRC" status --porcelain --untracked-files=all)" ]; then echo "STOP: src dirty" > "$ROOT/status.log"; echo 2 > "$ROOT/rc"; exit 2; fi
export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export AR_HARNESS_ROOT=/ceph/dwong/pbc-20261216-16-a4/harness
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH || true
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START host=$(hostname) commit=$COMMIT" > "$ROOT/status.log"
# Verify pinned wrapper environment on this host without writing the real root.
taskset -c 0-39 /home/dwong/anaconda3/bin/python3 -B /work/dwong/pbc-20261216-19-a4/launch_wrapper.py verify > "$ROOT/launch_wrapper_verify.json" 2> "$ROOT/launch_wrapper_verify.err" || echo "verify_rc=$?" >> "$ROOT/status.log"
set +e
taskset -c 0-39 /home/dwong/anaconda3/bin/python3 -B "$ROOT/scripts/run_auditenv_measure.py" "$SRC" "$ROOT/out-a1" deepthought '[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39]' > "$ROOT/run.log" 2>&1
RC=$?
set -e
echo "$RC" > "$ROOT/rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$RC" >> "$ROOT/status.log"
exit "$RC"
