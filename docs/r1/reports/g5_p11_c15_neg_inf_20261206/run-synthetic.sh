#!/bin/bash
# Exact SPEC block for docs/r1/proposals/g5_p11_c15_neg_inf_20261206/SPEC.md
set -euo pipefail
: "${PUBLISHED:?}" "${FIX_BASE:?}" "${ACCEPTED_TIP:?}" "${PY:?}" "${AR_HARNESS_ROOT:?}" "${OUT:?}"
cd "$CHECKOUT"
package=docs/r1/proposals/g5_p11_c15_neg_inf_20261206
prior=docs/r1/proposals/g5_p11_c15_recoverage_20261205
original=docs/r1/proposals/g5_p11_c15_20261203
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
umask 077
git fetch origin
test "$(git rev-parse HEAD)" = "$PUBLISHED"
test "$(git rev-parse origin/main)" = "$PUBLISHED"
test -z "$(git status --porcelain --untracked-files=all)"
git merge-base --is-ancestor "$FIX_BASE" "$PUBLISHED"
git merge-base --is-ancestor "$ACCEPTED_TIP" "$PUBLISHED"
git diff --exit-code "$ACCEPTED_TIP" "$PUBLISHED" -- "$package"
git diff --exit-code fa155bef77802204772a9bb3f8831d93eba9a6eb "$PUBLISHED" -- "$original"
git diff --exit-code 0ab623f36ad80586429875f8c0cbd5869e3a8e82 "$PUBLISHED" -- "$prior"
git diff --exit-code "$FIX_BASE" "$PUBLISHED" -- r1/c3 sweep2/t1_tasl sweep2/g1b \
  sweep2/g4 sweep2/s2_c2_lib.py r1/tests/test_c3_release.py r1/tests/test_t1_g5_seal.py \
  r1/tests/test_gate_input_builder.py r1/tests/g5_spec_fixtures.py
"$PY" -B - "$OUT" <<'PY'
from pathlib import Path
import sys
out = Path(sys.argv[1])
if not out.is_absolute() or out.resolve().is_relative_to(Path.cwd().resolve()):
    raise SystemExit("STOP: OUT must be an absolute path outside the checkout")
PY
mkdir -m 700 "$OUT"
sha256sum -c "$package/candidate-code.sha256"
cp "$package/candidate-code.sha256" "$OUT/candidate-code.sha256"
"$PY" -B "$package/authority.py" "$FIX_BASE" "$ACCEPTED_TIP" > "$OUT/author-decision.sha256"
git show "$PUBLISHED:docs/r1/PLAN.md" > "$OUT/published-PLAN.md"
git -C "$AR_HARNESS_ROOT" rev-parse HEAD > "$OUT/harness.commit"
"$PY" -VV > "$OUT/python.txt"
"$PY" -m pip freeze --all | sha256sum > "$OUT/dependencies.sha256"
printf 'published %s\nfix_base %s\naccepted_tip %s\n' \
  "$PUBLISHED" "$FIX_BASE" "$ACCEPTED_TIP" > "$OUT/source-commits.txt"
sha256sum "$package"/{SPEC.md,authority.py,synthetic.py,READINGS_AMENDMENT_DRAFT.md} \
  "$prior/synthetic.py" "$original/roster.py" > "$OUT/package.sha256"
mkdir -m 700 "$OUT/synthetic"
"$PY" -B "$package/synthetic.py" "$OUT/synthetic" > "$OUT/synthetic.json" 2> "$OUT/synthetic.stderr"
(cd "$OUT" && sha256sum author-decision.sha256 candidate-code.sha256 dependencies.sha256 harness.commit \
  package.sha256 published-PLAN.md python.txt source-commits.txt synthetic.json synthetic.stderr > result.sha256)
echo "C15_NEG_INF_DONE rc=0"
