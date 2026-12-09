#!/usr/bin/env bash
# Stage the accepted D.3b terminal-audit checkout on deepthought (read-only probe).
set -uo pipefail
ROOT=/ceph/dwong/d3b_audit_20261208
CODE=$ROOT/code
SHA=052aa576a3ae9c1a1eb998234eacf38978d0ad80
mkdir -p "$ROOT"
cd "$ROOT" || exit 2
if [ -e "$CODE" ]; then echo "STOP: $CODE already exists"; exit 2; fi
git clone --depth 1 --branch local-20261208-07-d3b-audit-checkout \
  https://github.com/dowlingwong/Agent_paper_B.git "$CODE" || exit 2
cd "$CODE" || exit 2
git fetch --depth 1 origin main:refs/remotes/origin/main || exit 2
git fetch --depth 1 origin "$SHA" 2>/dev/null || true
git checkout --detach "$SHA" || exit 2
git rev-parse HEAD > "$ROOT/checkout-head.txt"
git status --porcelain > "$ROOT/checkout-status.txt"
echo "harness $(git -C /work/dwong/d3-audit-harness-20261128 rev-parse HEAD)" > "$ROOT/harness-head.txt"
mkdir -p "$ROOT/authority-probe/campaigns"
printf '{}\n' > "$ROOT/authority-probe/admission.json"
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3
unset PYTHONPATH
export AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
"$PY" -B -m r1.c3.d3.d3b_audit stage \
  --campaigns "$ROOT/authority-probe/campaigns" \
  --admission "$ROOT/authority-probe/admission.json" \
  --admission-sha256 0000000000000000000000000000000000000000000000000000000000000000 \
  --out "$ROOT/authority-probe/out" \
  > "$ROOT/authority-probe.txt" 2>&1
RC=$?
echo "probe_rc=$RC" >> "$ROOT/authority-probe.txt"
echo "STAGED $SHA probe_rc=$RC" > "$ROOT/STAGED"
exit 0
