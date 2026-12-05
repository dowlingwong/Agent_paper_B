set -euo pipefail
: "${PUBLISHED:?}" "${PY:?}" "${OUT:?}" "${ACCEPTED_TIP:?}" "${FIX_BASE:?}" "${AR_HARNESS_ROOT:?}"
package=docs/r1/proposals/g5_p11_c15_recoverage_20261205
original=docs/r1/proposals/g5_p11_c15_20261203
original_tip=fa155bef77802204772a9bb3f8831d93eba9a6eb
umask 077
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
git fetch origin
test "$(git rev-parse HEAD)" = "$PUBLISHED"
test "$(git rev-parse origin/main)" = "$PUBLISHED"
test -z "$(git status --porcelain --untracked-files=all)"
git merge-base --is-ancestor "$FIX_BASE" "$PUBLISHED"
git merge-base --is-ancestor "$ACCEPTED_TIP" "$PUBLISHED"
git merge-base --is-ancestor "$original_tip" "$PUBLISHED"
git diff --exit-code "$ACCEPTED_TIP" "$PUBLISHED" -- "$package"
git diff --exit-code "$original_tip" "$PUBLISHED" -- "$original"
git diff --exit-code "$FIX_BASE" "$PUBLISHED" -- r1/c3 sweep2/t1_tasl sweep2/g1b \
  sweep2/g4 sweep2/s2_c2_lib.py r1/tests/test_c3_release.py r1/tests/test_t1_g5_seal.py \
  r1/tests/test_gate_input_builder.py r1/tests/g5_spec_fixtures.py
"$PY" -B - "$OUT" <<'PY'
from pathlib import Path
import sys
out = Path(sys.argv[1])
if not out.is_absolute() or out.resolve().is_relative_to(Path.cwd().resolve()):
    raise SystemExit('STOP: OUT must be an absolute path outside the checkout')
PY
mkdir -m 700 "$OUT"
git show "$PUBLISHED:docs/r1/PLAN.md" > "$OUT/published-PLAN.md"
sha256sum sweep2/t1_tasl/g5_{tasl,assemble,seal,addendum}.py \
  r1/c3/{p3_split,release,release_checks}.py > "$OUT/candidate-code.sha256"
read -r candidate_manifest_sha _ < <(sha256sum "$OUT/candidate-code.sha256")
"$PY" -B "$package/authority.py" "$OUT/published-PLAN.md" "$ACCEPTED_TIP" "$FIX_BASE" \
  "$candidate_manifest_sha" > "$OUT/author-decision.sha256"
sha256sum "$package"/{SPEC.md,authority.py,synthetic.py} "$original/roster.py" > "$OUT/package.sha256"
"$PY" -VV > "$OUT/python.txt"
"$PY" -m pip freeze --all | sha256sum > "$OUT/dependencies.sha256"
git -C "$AR_HARNESS_ROOT" rev-parse HEAD > "$OUT/harness.commit"
printf 'published %s\nfix_base %s\naccepted_tip %s\n' \
  "$PUBLISHED" "$FIX_BASE" "$ACCEPTED_TIP" > "$OUT/source-commits.txt"
mkdir -m 700 "$OUT/synthetic"
"$PY" -B "$package/synthetic.py" "$OUT/synthetic" > "$OUT/synthetic.json" 2> "$OUT/synthetic.stderr"
(cd "$OUT" && sha256sum author-decision.sha256 candidate-code.sha256 dependencies.sha256 \
  harness.commit package.sha256 published-PLAN.md python.txt source-commits.txt \
  synthetic.json synthetic.stderr > result.sha256)
