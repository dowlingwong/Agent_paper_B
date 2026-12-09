#!/usr/bin/env bash
set -euo pipefail
ROOT=/work/dwong/d3b_audit_20261210
CODE=/work/dwong/d3b_audit_20261209b/code
STAGED=$ROOT/staged-d3b-audit-20261210-a
OUT=$ROOT/out-d3b-terminal-audit-20261210-b
SCRATCH=$ROOT/scratch-d3b-terminal-audit-20261210-b
VENV=/ceph/dwong/r1_prepare_20261025/venv
unset PYTHONPATH
export PATH="$VENV/bin:$PATH"
export AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd "$CODE"
echo "AUDIT_START $(date -u +%FT%TZ) HEAD=$(git rev-parse HEAD) origin_main=$(git rev-parse refs/remotes/origin/main) python3=$(command -v python3)"
"$VENV/bin/python3" -B -m r1.c3.d3.d3b_audit run \
  --staged "$STAGED" \
  --admission-sha256 7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30 \
  --out "$OUT" --scratch "$SCRATCH"
rc=$?
echo "AUDIT_EXIT=$rc"
if [ "$rc" -eq 0 ]; then
  ( cd "$OUT" && sha256sum --check --strict SHA256SUMS >/dev/null && echo "AUDIT_SEAL_PASS files=$(find "$OUT" -type f | wc -l) seal=$(sha256sum SHA256SUMS | cut -d' ' -f1)" )
fi
exit "$rc"
