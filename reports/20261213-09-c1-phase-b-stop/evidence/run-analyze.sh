#!/bin/bash
# compute/20261213-09 phase B: one full C1 analyze after the docs-only PLAN sync.
# Stable remote name: c1-full-analyze-20261213b
set -u
D=/work/dwong/c1_full_20261213
P=$D/paper
PY=/work/dwong/arms_t0_20261123/venv/bin/python3
HARNESS=/work/dwong/paperb/src/autoresearch_harness
OUT=$D/attempt-01
LOG=$D/phase-b/analyze.log
DOCS_HEAD=3e150177b71dda084e9ab6b7d1d80fff1bb07a1a
CODE_PIN=63824c96380b4771e7bde3bff45a56aa063539bb
MAIN_PIN=db57e6ef38d71f53bdc4d830a48f5b567f057308
PLAN_SHA=d1642f07b295b6e2b6307748ade9ed85d99a8fe0dec33912c388d6627438b55e
exec >>"$LOG" 2>&1
say(){ echo "[$(date -u +%FT%TZ)] $*"; }
stop(){ say "STOP: $*"; echo "STOP $(date -u +%FT%TZ) $*" > "$D/phase-b/status"; exit 90; }
say "START remote-name=c1-full-analyze-20261213b task=compute/20261213-09-phaseB"
cd "$P" || stop "checkout missing"
[ "$(git rev-parse HEAD)" = "$DOCS_HEAD" ] || stop "HEAD is not the docs-only sync commit: $(git rev-parse HEAD)"
[ "$(git diff --name-only "$CODE_PIN" HEAD | tr '\n' ' ')" = "docs/r1/PLAN.md " ] || stop "diff vs code pin is not PLAN-only"
[ "$(sha256sum docs/r1/PLAN.md | cut -d' ' -f1)" = "$PLAN_SHA" ] || stop "worktree PLAN hash mismatch"
"$PY" -c 'import sys,numpy,scipy; assert sys.version.split()[0]=="3.13.15"; assert numpy.__version__=="2.4.4"; assert scipy.__version__=="1.17.1"' || stop "interpreter pin mismatch"
[ "$(cd "$HARNESS" && git rev-parse HEAD)" = "a3fedbbd44309b3fdf99d853ad841b9ec2c299e2" ] || stop "harness pin mismatch"
[ ! -e "$OUT" ] || stop "attempt-01 already exists"
git fetch origin main >/dev/null 2>&1 || stop "fetch failed"
[ "$(git rev-parse origin/main)" = "$MAIN_PIN" ] || stop "origin/main moved: $(git rev-parse origin/main)"
[ "$(git show origin/main:docs/r1/PLAN.md | sha256sum | cut -d' ' -f1)" = "$PLAN_SHA" ] || stop "origin/main PLAN hash mismatch"
if pgrep -u "$(id -un)" -f 'r1.c3.c1_rates analyze' >/dev/null 2>&1; then stop "another c1_rates analyze is running"; fi
say "PASS preflight: HEAD=$DOCS_HEAD code_pin=$CODE_PIN main=$MAIN_PIN plan=$PLAN_SHA"
TMPD=$(mktemp -d "$D/phase-b/tmp.XXXXXX") || stop "mktemp failed"
say "RUN analyze mode=full binding=$D/binding.json out=$OUT tmp=$TMPD"
env -u PYTHONPATH TMPDIR="$TMPD" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    CUDA_VISIBLE_DEVICES= AR_HARNESS_ROOT="$HARNESS" \
    "$PY" -m r1.c3.c1_rates analyze --binding "$D/binding.json" --mode full --out-dir "$OUT"
rc=$?
say "analyze rc=$rc"
if [ "$rc" -ne 0 ]; then stop "analyze exited rc=$rc"; fi
[ -f "$OUT/SHA256SUMS" ] || stop "SHA256SUMS missing"
say "SHA256SUMS verify:"
( cd "$OUT" && sha256sum -c SHA256SUMS ) || stop "SHA256SUMS verification failed"
say "c1_rates.json sha256: $(sha256sum "$OUT/c1_rates.json" | cut -d' ' -f1)"
echo "DONE $(date -u +%FT%TZ) rc=$rc" > "$D/phase-b/status"
say "PHASE_B_DONE"
