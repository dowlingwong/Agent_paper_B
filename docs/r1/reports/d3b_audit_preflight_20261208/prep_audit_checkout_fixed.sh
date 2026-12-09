#!/usr/bin/env bash
# Stage the accepted D.3b terminal-audit checkout on deepthought.
#
# FIX (2026-12-08): the first staging used `git clone --depth 1` and therefore
# lacked the signed paper commit ee80538c in the object graph.  The audit gate
# requires that commit to be an ancestor of the audit checkout, so the
# authority probe stopped at `merge-base --is-ancestor` (rc 2).  This script
# unshallows the checkout before probing.  See README.md.
#
# Read-only with respect to evidence: it stages code and runs the authority
# gate with a dummy admission, which must stop before creating --out.
set -uo pipefail

ROOT=/ceph/dwong/d3b_audit_20261208
CODE=$ROOT/code
SHA=052aa576a3ae9c1a1eb998234eacf38978d0ad80
PAPER=ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3
HARNESS=/work/dwong/d3-audit-harness-20261128
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3

mkdir -p "$ROOT"
cd "$ROOT" || exit 2
if [ -e "$CODE" ]; then
  echo "STOP: $CODE already exists; reconcile it instead of restaging" >&2
  exit 2
fi

git clone --depth 1 --branch local-20261208-07-d3b-audit-checkout \
  https://github.com/dowlingwong/Agent_paper_B.git "$CODE" || exit 2
cd "$CODE" || exit 2
# The ancestry check needs the signed paper commit's history, not a shallow tip.
git fetch --unshallow origin || exit 2
git fetch origin main:refs/remotes/origin/main || exit 2
git checkout --detach "$SHA" || exit 2
git cat-file -e "$PAPER" || { echo "STOP: paper commit missing" >&2; exit 2; }
git merge-base --is-ancestor "$PAPER" "$SHA" \
  || { echo "STOP: paper commit is not an ancestor of the audit commit" >&2; exit 2; }

git rev-parse HEAD > "$ROOT/checkout-head.txt"
git status --porcelain > "$ROOT/checkout-status.txt"
echo "harness $(git -C "$HARNESS" rev-parse HEAD)" > "$ROOT/harness-head.txt"

# Authority probe with a dummy admission.  A pass of the gate ends at the
# admission-mismatch STOP; it must not create $ROOT/authority-probe/out.
PROBE=$ROOT/authority-probe
rm -rf "$PROBE"
mkdir -p "$PROBE/campaigns"
printf '{}\n' > "$PROBE/admission.json"
unset PYTHONPATH
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
"$PY" -B -m r1.c3.d3.d3b_audit stage \
  --campaigns "$PROBE/campaigns" \
  --admission "$PROBE/admission.json" \
  --admission-sha256 0000000000000000000000000000000000000000000000000000000000000000 \
  --out "$PROBE/out" > "$PROBE/probe.txt" 2>&1
RC=$?
echo "probe_rc=$RC" >> "$PROBE/probe.txt"
# Expected: rc 2 with an admission mismatch, and no out directory.
[ "$RC" = "2" ] && [ ! -e "$PROBE/out" ] || {
  echo "STOP: authority probe did not reach the expected admission gate" >&2
  exit 2
}
echo "STAGED $SHA paper=$PAPER probe_rc=$RC"
