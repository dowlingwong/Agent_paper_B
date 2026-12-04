set -euo pipefail
: "${PUBLISHED:?}" "${PY:?}" "${OUT:?}" "${ACCEPTED_TIP:?}" "${AR_HARNESS_ROOT:?}"
base=247a59b728a681a89a6d8f4361f7a922ec0b818c
package=docs/r1/proposals/g5_p11_c15_20261203
umask 077
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
git fetch origin
test "$(git rev-parse HEAD)" = "$PUBLISHED"
test "$(git rev-parse origin/main)" = "$PUBLISHED"
test -z "$(git status --porcelain --untracked-files=all)"
git merge-base --is-ancestor "$base" "$PUBLISHED"
git merge-base --is-ancestor "$ACCEPTED_TIP" "$PUBLISHED"
git diff --exit-code "$ACCEPTED_TIP" "$PUBLISHED" -- "$package"
git diff --exit-code "$base" "$PUBLISHED" -- r1/c3 sweep2/t1_tasl sweep2/g1b \
  sweep2/g4 sweep2/s2_c2_lib.py r1/tests/test_c3_release.py r1/tests/test_t1_g5_seal.py \
  r1/tests/test_gate_input_builder.py r1/tests/g5_spec_fixtures.py
mkdir -m 700 "$OUT"
git show "$PUBLISHED:docs/r1/PLAN.md" > "$OUT/published-PLAN.md"
"$PY" -B - "$package" "$OUT/published-PLAN.md" "$ACCEPTED_TIP" <<'PY'
import hashlib
from pathlib import Path
import sys
from r1.c3.release import author_rows
package, plan = map(Path, sys.argv[1:3])
accepted_tip = sys.argv[3]
rows = author_rows(plan.read_text())
approval = [cell for key, cell in rows if key == 'R1-G5-P11-C15-REHEARSAL']
spec = package / 'SPEC.md'
digest = hashlib.sha256(spec.read_bytes()).hexdigest()
if (len(approval) != 1 or f'`{spec}`' not in approval[0] or f'sha256 `{digest}`' not in approval[0]
        or f'`{accepted_tip}`' not in approval[0]
        or any(key in {'R1-T1-LABELS-UNSEAL', 'R1-T1-LABELS-TEST-RELEASE'} for key, _ in rows)):
    raise SystemExit('STOP: exact C15 rehearsal row required before either T1 release row')
PY
sha256sum "$package"/{SPEC.md,synthetic.py,roster.py,METADATA_SHA256SUMS} > "$OUT/package.sha256"
"$PY" -VV > "$OUT/python.txt"
"$PY" -m pip freeze --all | sha256sum > "$OUT/dependencies.sha256"
git -C "$AR_HARNESS_ROOT" rev-parse HEAD > "$OUT/harness.commit"
mkdir -m 700 "$OUT/synthetic"
sha256sum sweep2/t1_tasl/g5_{tasl,assemble,seal,addendum}.py \
  r1/c3/{p3_split,release,release_checks}.py > "$OUT/candidate-code.sha256"
"$PY" -B "$package/synthetic.py" "$OUT/synthetic" > "$OUT/synthetic.json"
