#!/bin/bash
# compute/20261213-09 phase B attempt 2: one full C1 analyze inside the clean
# checkout's private read-only namespace, unchanged binding dc8d4bd9.
# Authority: card -09 lines 13 Dec 12:45 / 13:45 / ~14:15 (coordinator go).
# Stable remote name: c1-full-analyze-20261213c-cont (continuation after driver error; no analyze ran)
set -u
D=/work/dwong/c1_full_20261213
NEW=$D/paper
OLD=/work/dwong/s2_audit_20261122/paper
PY=/work/dwong/arms_t0_20261123/venv/bin/python3
HARNESS=/work/dwong/paperb/src/autoresearch_harness
OUT=$D/attempt-02
LOG=$D/phase-b/analyze-attempt2-cont.log
DOCS_HEAD=3e150177b71dda084e9ab6b7d1d80fff1bb07a1a
CODE_PIN=63824c96380b4771e7bde3bff45a56aa063539bb
MAIN_PIN=db57e6ef38d71f53bdc4d830a48f5b567f057308
PLAN_SHA=d1642f07b295b6e2b6307748ade9ed85d99a8fe0dec33912c388d6627438b55e
BIND_SHA=dc8d4bd925dd1975e458d673d180656fb08cf4c46c50079557086d3d45c50efd
exec >>"$LOG" 2>&1
say(){ echo "[$(date -u +%FT%TZ)] $*"; }
stop(){ say "STOP: $*"; echo "STOP $(date -u +%FT%TZ) $*" > "$D/phase-b/status-attempt2-cont"; exit 90; }
say "START remote-name=c1-full-analyze-20261213c-cont task=compute/20261213-09-phaseB-attempt2 (continuation after driver error; previous log preserved)"
cd "$NEW" || stop "checkout missing"
[ "$(git rev-parse HEAD)" = "$DOCS_HEAD" ] || stop "HEAD is not the docs-only sync commit: $(git rev-parse HEAD)"
[ "$(git diff --name-only "$CODE_PIN" HEAD | tr '\n' ' ')" = "docs/r1/PLAN.md " ] || stop "diff vs code pin is not PLAN-only"
[ "$(sha256sum docs/r1/PLAN.md | cut -d' ' -f1)" = "$PLAN_SHA" ] || stop "worktree PLAN hash mismatch"
[ "$(git show HEAD:docs/r1/PLAN.md | sha256sum | cut -d' ' -f1)" = "$PLAN_SHA" ] || stop "committed PLAN hash mismatch"
"$PY" -c 'import sys,numpy,scipy; assert sys.version.split()[0]=="3.13.15"; assert numpy.__version__=="2.4.4"; assert scipy.__version__=="1.17.1"' || stop "interpreter pin mismatch"
[ "$(cd "$HARNESS" && git rev-parse HEAD)" = "a3fedbbd44309b3fdf99d853ad841b9ec2c299e2" ] || stop "harness pin mismatch"
[ ! -e "$OUT" ] || stop "attempt-02 already exists"
[ "$(sha256sum "$D/binding.json" | cut -d' ' -f1)" = "$BIND_SHA" ] || stop "binding hash mismatch"
git fetch origin main >/dev/null 2>&1 || stop "fetch failed"
[ "$(git rev-parse origin/main)" = "$MAIN_PIN" ] || stop "origin/main moved: $(git rev-parse origin/main)"
[ "$(git show origin/main:docs/r1/PLAN.md | sha256sum | cut -d' ' -f1)" = "$PLAN_SHA" ] || stop "origin/main PLAN hash mismatch"
if pgrep -u "$(id -un)" -f 'r1.c3.c1_rates analyze' >/dev/null 2>&1; then stop "another c1_rates analyze is running"; fi
say "PASS preflight: HEAD=$DOCS_HEAD code_pin=$CODE_PIN main=$MAIN_PIN plan=$PLAN_SHA bind=$BIND_SHA"
say "PREFLIGHT namespace + values-free dry run (no partition)"
export NEW OLD PY HARNESS D OUT
unshare --user --map-root-user --mount --propagation private bash -euo pipefail <<'SH'
mount --bind "$NEW" "$OLD"
mount -o remount,bind,ro "$OLD"
cd "$OLD"
test "$(git rev-parse HEAD)" = "3e150177b71dda084e9ab6b7d1d80fff1bb07a1a"
test "$(sha256sum docs/r1/PLAN.md | cut -d' ' -f1)" = "d1642f07b295b6e2b6307748ade9ed85d99a8fe0dec33912c388d6627438b55e"
PYTHONPATH="$OLD" AR_HARNESS_ROOT="$HARNESS" "$PY" -B "$D/phase-a/dry_run.py" "$D/binding.json" \
  > "$D/phase-b/dry-run-attempt2-namespace.json"
echo "DRY_RUN_NAMESPACE_PASS"
SH
grep -q 'DRY_RUN_NAMESPACE_PASS' "$LOG" || stop "namespace dry run did not report PASS"
say "PASS namespace dry run; mounting again for the single analyze"
unshare --user --map-root-user --mount --propagation private bash -euo pipefail <<'SH'
mount --bind "$NEW" "$OLD"
mount -o remount,bind,ro "$OLD"
cd "$OLD"
TMPD=$(mktemp -d "$D/phase-b/tmp2.XXXXXX")
echo "TMPD=$TMPD"
env -u PYTHONPATH TMPDIR="$TMPD" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
    OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
    CUDA_VISIBLE_DEVICES= AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$OLD" \
    "$PY" -m r1.c3.c1_rates analyze --binding "$D/binding.json" --mode full --out-dir "$OUT"
SH
rc=$?
say "analyze rc=$rc"
if [ "$rc" -ne 0 ]; then stop "analyze exited rc=$rc"; fi
[ -f "$OUT/SHA256SUMS" ] || stop "SHA256SUMS missing"
say "SHA256SUMS verify:"
( cd "$OUT" && sha256sum -c SHA256SUMS ) || stop "SHA256SUMS verification failed"
say "c1_rates.json sha256: $(sha256sum "$OUT/c1_rates.json" | cut -d' ' -f1)"
echo "DONE $(date -u +%FT%TZ) rc=$rc" > "$D/phase-b/status-attempt2-cont"
say "PHASE_B_DONE"
