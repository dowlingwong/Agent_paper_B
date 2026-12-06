# G.5 P11 C15 synthetic re-coverage for the campaign-divergent reading

Proposed under `local/20261206-03` and R1-T1-DIVERGENT-READING-B. Run only on a host or in an environment with no production seal or release storage mounted. The test generates its own archives, labels, addenda and private Git authority. The code review and the author’s published confirmation of this spec and its pins precede the formal rehearsal. Compute records the rehearsal separately and obtains independent tier-E acceptance before any production rerun.

| Case | Required result |
|---|---|
| Existing C15 matrix | Carry forward the accepted label-free production metadata lane. Repeat the two canonical-digest failures and both previous synthetic positives. Preserve roster, addendum routing, tail laws, partition and integrity checks. |
| Refuse control | With generated campaign-divergent proposals, original G.5 note and spec both on `refuse`, and no overlay published, assembly stops on a divergent proposal. No table, evidence output or release is created. The open trace confines every archive read to the generated seal root. |
| Amended positive | The same kind of generated proposals occurs on all primary nodes, including Titanic, and the synthetic Forest Cover descriptive sibling. The exact synthetic amendment and its matching author cell are committed to the private fixture’s published ref. Keep each divergent proposal in its route with semantic negative infinity. The proposed amendment and S8 author cell both pin strict JSON with `"-Infinity"` for negative infinity and `null` for missing numeric features. The audit-label block includes the corresponding label. Keep the two Student-t tail-law checks and eight-node primary build. Release recomputes integrity against private Git authority, retains divergent train/dev labels, excludes the sibling and releases zero evaluation rows. A test release refuses the absent test row. |
| Invalid readings and provenance | The task branch tests cover absent, duplicate, unsigned and altered authority, mismatched base pins, no launch note, an original reading other than `refuse`, and a tampered build. The authority failures stop before replay. The consumer test checks both table loaders, A0, A2, oracle, the label action target and T1 history. |

## Run after publication

Use a clean checkout at the exact published authority commit and absolute paths for an attested `PY`, a local harness checkout `AR_HARNESS_ROOT`, and a fresh `OUT` outside the paper checkout. `FIX_BASE` is `<published-fix-commit>` and `ACCEPTED_TIP` is `<accepted-companion-tip>`; the candidate manifest pin is `<candidate-code-manifest-sha256>`. Resolve the placeholders in the proposed PLAN cell before execution.

```bash
set -euo pipefail
: "${PUBLISHED:?}" "${FIX_BASE:?}" "${ACCEPTED_TIP:?}" "${PY:?}" "${AR_HARNESS_ROOT:?}" "${OUT:?}"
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
```

Preserve scratch on a failure and route the STOP with sanitized metadata. For review, report both new verdicts, the four carried-forward verdicts, and the package, manifest and result hashes. Commit the receipt for the synthetic command and its manifest. Keep generated label blocks and archives in scratch. After independent coverage acceptance, the coordinator binds the exact revised production procedure and dispatches a fresh TASL-2 attempt. Only the existing closed eight-node train/dev release is in scope.
