# G.5 P11 C15 synthetic re-coverage of the corrected T1 assembly

**Proposed, pending author confirmation.** Task `local/20261205-02`. The production train/dev attempt stopped on 4 December when the assembly compared the raw Git blob hash with the signed node-spec digest. Compute owns the correction under `compute/20261205-01` and R1-T1-FIX-ROUTE. This rehearsal covers the corrected assembly and the release integrity replay on generated fixtures. Its executable-diff base `FIX_BASE` is `<published-fix-commit>` until the reviewed fix is published. Resolve that placeholder and `<candidate-code-manifest-sha256>` through the new author row and release-package delta. The reviewed package bytes can then stay fixed.

The original SPEC and companion files at `fa155bef77802204772a9bb3f8831d93eba9a6eb` and the metadata-lane coverage reviewed at `09574f9e3205d7a8982626407ca78c50e6b51817` remain the provenance for the production roster checks. The metadata lane uses published metadata and does not import `g5_assemble`, so its accepted coverage carries forward. Verify its bindings during the exact release-package review. The only execution here is the synthetic lane. Use a host or an execution environment with no production seal or release storage mounted. The launch requires the published author confirmation below and independent tier-E acceptance of the companion commit. A separate tier-E coverage review follows execution.

## Cases and pass conditions

| Case | Required result |
| --- | --- |
| Canonical digests | The fixture generator hashes sorted, compact UTF-8 JSON of parsed YAML using `ensure_ascii=False` and `default=str`, independently of the assembly helper. Every fixture's canonical digest differs from its raw blob digest. Each node spec is committed in a private scratch Git repository. The fixture spec's family Git paths and commits point there, so production preflight and integrity replay fetch actual fixture blobs through the unmodified Git path. |
| Main raw digest | Use the raw digest for `mlab_cifar10` alone on the primary roster. Train/dev assembly raises the node-specific `node_spec_sha256` STOP before `SealedTree`, `sealed_run_checks`, any open under the generated seal or run roots, any access log, and any table or evidence output. |
| Addendum raw digest | In a separate scratch world with a canonical main roster, give `mlgym_titanic` alone the raw digest. Expect the same node-specific STOP and zero seal opens, access logs and assembly outputs. This case checks that a late, addendum-side metadata failure precedes reads even for valid main nodes. |
| Primary and sibling | Preserve the original synthetic cases. The seven main nodes and Titanic form the eight-node primary build, with the two Student-t nodes at ν = 5 and `sd_matched`. The paired case adds Gaussian Forest Cover only as a descriptive sibling with no gate suite. Synthetic unauthorized roster and addendum cases still refuse. The Forest Cover sibling remains a synthetic routing case. |
| Partition and integrity | Preserve exact train/dev assembly, integrity replay and release through `assemble`, `SealedTree`, `release_checks.g5_integrity` and `release`. Synthetic test assembly and test release refuse the missing fixture test row. The test release refuses before a synthetic label, evaluation block or archive open. A test-assigned source label must exist. Test and evaluation rows released are zero. The primary release contains only `RECEIPT.json` and `label_block.traindev.jsonl`. |

As in the original lane, a private paper Git ref supplies fixture-only release, split and tail-law authority. The fixture addendum loader supplies generated deployment inputs. The published G.5 module check runs against the clean candidate before the fixture authority is installed. Negative controls add tripwires at the sealed reader constructor and run check, and record file opens. Positive cases use the unmodified consumers and their generated seals. Production-format fields in scratch are required by the consumer schema. Treat all scratch bytes as synthetic and keep them away from publication and evidence storage.

## Compute procedure after publication

Use a clean checkout of `origin/main` with complete ancestry, attested Python with the existing Paper B test dependencies, and a local harness source checkout for imports. Use local CPU with no Git-local environment overrides. Record the review tip before execution. Set `PUBLISHED` to the author-row publication as checked against fetched `origin/main`, `ACCEPTED_TIP` to the exact independently accepted companion commit, and `FIX_BASE` to the published fix commit named in the author row. Use absolute `PY` and `AR_HARNESS_ROOT` paths and a fresh absolute `OUT` outside the checkout. The command binds the SHA-256 of the seven-path manifest to the author row before running the fixture. The existing signed train/dev row is required. A T1 test-release row causes a STOP.

```bash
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
```

Preserve `OUT` on any STOP and route the failing check to the coordinator. Report the exact command and published source, interpreter and harness, both control verdicts, both positive verdicts, and the digest of `result.sha256`. Include the package, candidate code manifest and synthetic JSON digests in the coverage record. Keep the generated label blocks and seals in scratch. Rebind the exact release-package delta to the accepted coverage record and review, the author-confirmed executable base and candidate-code manifest, and the previously accepted metadata-lane record. The release rerun needs its own coordinator dispatch, accepted package and fresh attempt directory.

## Tier-E reviewer checklist

1. Verify the proposed scope, original metadata coverage, complete ancestry and exact published author-row bindings. Check that the signed T1 train/dev row passes with the new confirmation, the test row fails, and any missing, duplicate or mismatched confirmation fails before fixtures run.
2. Check the fixture-only Git paths, commits, canonical hash independent of the consumer, one deliberately raw digest per control, and exact node-specific STOPs. Verify the addendum control reaches preflight with the main digests valid. Verify no seal API call, open under seal or run roots, access log or assembly output in either control.
3. Check both positive cases, unchanged integrity replay, route and roster, Student-t and Gaussian laws, test-source coverage and test/evaluation refusal. Check that no production payload path is available and no collection takes place.
4. Review the later execution separately. Recompute the manifest and reviewed source bindings, compare the JSON verdicts and artifact hashes with synthetic scratch, and publish an accepted coverage review before the exact release-package review and rerun.

## Proposed PLAN §10 author cell

`R1-G5-P11-C15-RECOVERAGE` — Under R1-G5-P11, R1-STAGE-APPROVAL and R1-T1-FIX-ROUTE, authorize Compute to execute the independently accepted synthetic-only C15 re-coverage spec `docs/r1/proposals/g5_p11_c15_recoverage_20261205/SPEC.md` sha256 `<reviewed-SPEC-sha256>` with reviewed companion files at Git commit `<accepted-task-tip>`. Confirm executable-diff base `<published-fix-commit>` and C15 candidate-code manifest sha256 `<candidate-code-manifest-sha256>` for the corrected T1 train/dev release procedure. Carry forward the accepted label-free metadata coverage and obtain separate independent acceptance of the synthetic execution before using the revised release package. This confirmation covers generated fixtures only. Production assembly and release remain subject to the existing signed T1 cells and exact-package review. The confirmation grants no real label, test label, evaluation value, live seal read or evidence submission and changes no roster, split, tail law or STOP rule.
