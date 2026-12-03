# G.5 P11 C15 assembly and release rehearsal

**Proposed, pending author confirmation.** Task `local/20261203-05`, candidate code base
`247a59b728a681a89a6d8f4361f7a922ec0b818c`. R1-G5-P11 requires assembly coverage before the
first label assembly and release coverage before the T1 release row. This spec supplies both
checks on generated fixtures, alongside a label-free review of the final production roster.
Compute runs the rehearsal after independent tier-E acceptance and publication of the author row below.

## Inputs and verdicts

| Check | Input and required result |
| --- | --- |
| Candidate assembly | Both waves from generated sealed fixtures, using the candidate `g5_assemble.assemble` and `SealedTree` through their supported Python entry points. The seven main nodes include Gaussian and both Student-t nodes. The build carries ν = 5 and `sd_matched` for the two Student-t nodes. Titanic is Gaussian and enters the eight-node primary build as MLGym. The paired fixture includes a Gaussian Forest Cover addendum with `source=g5_extra_task` and no gate suite. It appears only under the `extra_tasks/gc7rc_forestcover` sibling. |
| Exclusions | The exact roster guard refuses three separately published fixture rows, each including one excluded node, through the candidate release-row parser. The candidate assembly also rejects the unauthorized MetaMaze and ETTh1 addendum specs and, in the primary-only fixture, the Forest Cover spec. The production assembler derives its roster from the train/dev row. Node 8 is a base-run node, so its refusal is enforced at that roster boundary. No refusal creates a table or opens a production payload. |
| Candidate release | `release.release` writes the synthetic train/dev partition after the registered `release_checks.g5_integrity` executes `verify_evidence` against the generated seals. The sibling, when present, is re-derived during integrity. The primary release includes all eight nodes and only train/dev assignments. At least one test-assigned fixture label exists in the source, so the split refusal is exercised. The release writes `RECEIPT.json` and `label_block.traindev.jsonl` only, with zero released evaluation rows. `assemble(test)` and `release(test)` refuse the absent test row, and `release(test)` refuses before a synthetic label, evaluation block or archive open. |
| Real roster | Reconcile the published main and four addendum run-receipt hashes, node-receipt hashes, main attempt ledger, addon K = 10 and settled remote claim metadata. Verify split v2 against v1 for all 96 original T1 assignments, including excluded node 8, and for T0. Verify 32 train / 16 dev / 48 test slots for the eight primary nodes. Inspect signed law and routing fields. Record node 8's STOPs, MetaMaze's and Forest Cover's timing STOPs, ETTh1's G5-DIV A STOP, the node-8 exposure disclosure and S13 as inputs to the eventual release record. |
| Payload boundary | The metadata lane receives only individually pinned, published Git blobs listed in `METADATA_SHA256SUMS`, the published PLAN, and one generated canary. Its Python audit hook refuses every file open outside the exact read allowlist, including the canary, before the OS can open it. Record every accepted path and the canary refusal. Real seal digests and prior verification come from the published receipt ledgers. Rehashing the live archive or using `verify_sealed` on a real directory would open the underlying files. |

The synthetic runner creates a private Git repository and fixture-only `origin/main` ref and invokes
unmodified assembly, seal-reader, roster-join, release resolver, partition and integrity logic. Its
fixtures replace author/host inputs with local Git and generated inputs. The synthetic authority
includes the original preregistration shape and fixture-only split and tail-law amendments. Specifically the addendum
loader returns generated deployment metadata, node YAML comes from a fixture Git response, and the
G.5 publication check runs against the clean candidate checkout before the release integrity routine
is redirected to that verified module in the fixture process. Publication and launch-note checks on the
real inputs are established by the signed production records and the pinned metadata, outside that
process. Production-format `EVIDENCE` schema fields exist inside scratch because the exact reader
consumes that schema. All scratch output is synthetic and may never enter the evidence tree.

The real lane accepts an eight-node release only after a published Forest Cover disposition excludes
its current timing-STOP attempt from this release. If the author re-bases and reruns the node, keep the
real lane pending. A clean replacement seal and an updated, independently accepted final-roster
projection are needed for a real descriptive sibling. The synthetic sibling exercise covers the
conditional route in either case. ETTh1's node receipt says `wave 2 checked`; the signed-rule G5-DIV A
STOP, as cited in the checklist, controls its exclusion.

The candidate's sealed chunk reader validates and drops evaluation-seed outcomes in train/dev mode
(`g5_seal.reduce_rows`). That work occurs only on generated values in this rehearsal. Zero released
rows is a partition assertion. It does not establish zero reads by a later evidence assembler. Include
this distinction in the separate exact T1 release-package review.

## Compute procedure after publication

Use a clean checkout of current `origin/main` with complete ancestry and the spec package merged.
Use an attested Python with the existing Paper B test dependencies and a local harness source checkout
for fixture imports. Use a shell without Git-local environment overrides. The fixture process disables
user and system Git configuration before creating its private refs. Run with local CPU only on a host or in an execution environment with no production
seal or release storage mounted. The two lanes use new private directories with no live-path input.
Set `PUBLISHED` to the verified publication commit, `PY` to the absolute interpreter path, `OUT` to a new
absolute path outside the checkout, and `ACCEPTED_TIP` to the independently accepted task commit.
For the metadata lane, set `FOREST_ROW` to the published Forest Cover decision ID. For option A or C,
the coordinator can open the decision cell with ``**G.5 addendum 4 `gc7rc_forestcover` is excluded from
the T1 train/dev release by its timing STOP**``, the affirmative wording verified by the commands. Confirm
that both author rows have the correct scope and the author heading in the published PLAN. If Forest
Cover lacks its final disposition, the synthetic command may run after rehearsal approval. The real
metadata lane waits for the disposition and release remains pending.

```bash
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
```

When `FOREST_ROW` is published, run from the same checked checkout. Verify again that `HEAD` and fetched
`origin/main` equal `PUBLISHED`. If publication moved, do a new preflight and retain the prior output.
The Git projection contains only these fixed committed metadata paths. Its PLAN is the one checked above.

```bash
: "${FOREST_ROW:?}"
git fetch origin
test "$(git rev-parse HEAD)" = "$PUBLISHED"
test "$(git rev-parse origin/main)" = "$PUBLISHED"
git diff --exit-code "$ACCEPTED_TIP" "$PUBLISHED" -- "$package"
git show "$PUBLISHED:docs/r1/PLAN.md" | cmp - "$OUT/published-PLAN.md"
"$PY" -B - "$OUT/published-PLAN.md" "$FOREST_ROW" "$package" <<'PY'
from pathlib import Path
import sys
from r1.c3.release import author_rows
sys.path.insert(0, sys.argv[3])
from roster import require_forest_exclusion
cells = [cell for key, cell in author_rows(Path(sys.argv[1]).read_text()) if key == sys.argv[2]]
if len(cells) != 1:
    raise SystemExit('STOP: a unique Forest Cover author decision is required')
require_forest_exclusion(cells[0])
PY
projection="$OUT/projection"
mkdir -m 700 "$projection"
while read -r digest path; do
  mkdir -p "$projection/$(dirname "$path")"
  git show "$base:$path" > "$projection/$path"
done < "$package/METADATA_SHA256SUMS"
(cd "$projection" && sha256sum -c "$OLDPWD/$package/METADATA_SHA256SUMS") > "$OUT/projection-check.txt"
cp "$OUT/published-PLAN.md" "$projection/docs/r1/PLAN.md"
printf '%s\n' 'SYNTHETIC CANARY: C15 must refuse this path' > "$projection/protected-label-canary.jsonl"
"$PY" -B "$package/roster.py" "$projection" "$FOREST_ROW" > "$OUT/roster.json"
sha256sum "$OUT/synthetic.json" "$OUT/roster.json" "$OUT/published-PLAN.md" > "$OUT/result.sha256"
```

A refusal outside the expected controls, a missing binding, a changed roster or an unexpected payload
open is a STOP. Preserve the private attempt, report the failing check and route it to the coordinator.
Report only metadata, command, source commit, package and results SHA-256, runtime and verdict. Bind
both JSON reports and the independent review digest before the separate exact release-package review.

## Tier-E reviewer checklist

1. Verify the source base, digest manifest and exact author decision. Verify the candidate ancestry, source
   diff and interpreter/harness provenance. Check both split digests and the unchanged original assignments.
2. Trace the synthetic producer to scratch-only ledgers, generated audit outcomes and private Git refs.
   Verify the release resolver, seal/archive reader, noise and tail laws, table combiner, registered integrity
   replay and partition writer execute the candidate logic. Confirm the fixture seams and production paths
   named above. Check the three individual roster exclusions, extra addendum refusals, both law declarations,
   both sibling cases and test/evaluation refusal with positive test-assigned source rows.
3. Inspect the metadata lane for all file-open sites. Confirm the exact allowlist is the Git projection,
   no payload path is present, and the canary is rejected before the first approved read. Verify the published
   receipts, K/remote metadata, split, law and routing projection and the signed STOP dispositions. Require
   explicit confirmation of the Forest Cover branch applicable to the exact roster.
4. Review the execution separately after author approval. Compare reported counts, path lists and digests
   against actual scratch artifacts and sealed metadata provenance. Review the main/sibling completion hashes
   and zero released test/evaluation values. Require an accepted, committed review of coverage before use.

## Proposed PLAN §10 author cell

`R1-G5-P11-C15-REHEARSAL` — Under R1-G5-P11 and R1-STAGE-APPROVAL, confirm that the pre-use C15
assembly and release checks may be satisfied by executing the exact candidate paths on synthetic fixtures
and verifying the final production roster using only published label-free receipt, split, law and routing
metadata with a before-open canary. Compute may execute the independently accepted spec
`docs/r1/proposals/g5_p11_c15_20261203/SPEC.md` (sha256 `<reviewed-SPEC-sha256>`), with its reviewed
companion files at Git commit `<accepted-task-tip>`. The rehearsal authorizes no real label, test label, evaluation
value, live sealed payload read or evidence submission. Review and record the coverage separately before
its first use. Production assembly and release require their own applicable signed rows and exact-package
review. The rehearsal grants no Forest Cover disposition and changes no STOP, split, tail law or gate rule.
