#!/bin/bash
set -euo pipefail
AUDIT_CODE='c577cd8fa2dde81354b6bc439d00d5f47b3e5a31'
ATTEMPT='d3a-terminal-audit-20261201-a'
STAGED='/work/dwong/d3a_audit_20261130/staged-20261201-a'
ADMISSION_SHA='6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a'
BASE=/work/dwong/d3a_audit_20261130
VENV=/ceph/dwong/r1_prepare_20261025/venv
CHECKOUT=$BASE/paper-$ATTEMPT
git clone --no-checkout --single-branch --branch main \
  https://github.com/dowlingwong/Agent_paper_B.git "$CHECKOUT"
cd "$CHECKOUT"
git checkout --detach "$AUDIT_CODE"
for authority in docs/r1/PLAN.md docs/r1/authorizations/d3a_20261129.md \
    docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md \
    docs/r1/authorizations/d3a_audit_20261130.md; do
  git show "refs/remotes/origin/main:$authority" > "$authority"
done
unset PYTHONPATH
export PATH="$VENV/bin:$PATH"
export AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec "$VENV/bin/python3" -B -m r1.c3.d3.audit_launcher run \
  --staged "$STAGED" --admission-sha256 "$ADMISSION_SHA" \
  --out "$BASE/out-$ATTEMPT" --scratch "$BASE/scratch-$ATTEMPT"
