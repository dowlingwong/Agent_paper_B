# T1 train/dev release bindings and receipt procedure

**Approved: false.** Updated by `local/20261204-01` at published base
`055d2601e0945ed3bc337d32212c4d6821045825`. This procedure supersedes the
train/dev instructions in the [23 November draft](T1_RELEASE_ROWS_DRAFT_20261123.md).
The signed PRE-STAGE A, REL-T1-G1B with D6, R1-G5-S9, R1-STEP-ORDER and the signed
G.5 authorizations govern the release. R1-G5-FORESTCOVER-EXCLUDED closes the roster at the seven
sealed main nodes and Titanic.

## Publication checklist

1. **Compute** verifies the run, node and attempt seals of the signed main G.5
   run and each admitted addendum, including registered remote audits and the K
   lock. The [release checklist](T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md) binds
   the reviewed run-level receipts and tracks release conditions. Record the four
   STOPs and the node-8 exposure. Preserve the sealed records for
   `autoresearch_fixedtokens` (STOP 3 and STOP 9), `mlgym_metamaze`
   (wave-1 timing STOP), `gc7rc_etth1` (wave-2 G5-DIV A), and `gc7rc_forestcover` (wave-1 timing STOP).
   Those nodes contribute zero labels. Carry R1-G5-S13-DISPOSITION into the seal
   and release records, including the admission of the 28 named attempts with
   the CPU-lease omission. Include these disclosures in the paper's deviations table.
2. **Local** verifies the published REL-T1-G1B copies against the spec and the
   assembly→runs hash links. Seven main nodes and Titanic supply the primary
   roster. The signed K and audit-seed rules apply to the
   admitted runs. Record D21 in the funnel under R1-T1-D21-SCOPE.
3. **Compute and tier-E reviewer** close the two outstanding P11 C15 checks on
   the exact release path. R1-G5-P11 requires the assembly part before the first
   label assembly and the release part before the T1 release row. Cover the
   final roster and verify absence of the four excluded nodes. R1-G5-P11-C15-REHEARSAL
   authorizes the synthetic and label-free metadata lanes. Both lanes passed
   and the final record was independently accepted with minors applied.
   The [coverage ledger](T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md#accepted-c15-rehearsal-coverage)
   pins the final execution record, traces and review. The coordinator publishes
   those records before their first production use.
4. **Author and coordinator** use the [signing batch](#unsigned-signing-batch)
   for the tail-law amendment, the scoped sealed-reader disposition and the
   single exact train/dev decision cell. The coordinator reproduces the reviewed
   publication bytes and records the author's approval before publishing them.
   The test release is a separate post-freeze author decision.
5. **Compute** performs the post-publication metadata preflight and train/dev-only
   release below. Local and a fresh reviewer verify the receipt and its bindings.
   The coordinator publishes the receipt record and directs A3/A5 consumers to the
   reviewed partitions they are authorized to use.

## Published inputs

Note paths are under `docs/r1/authorizations/` and spec paths under `sweep2/t1_tasl/`.
All digests are SHA-256. Retain the signed launch bindings and pin each spec separately
from the executable tree.

| Run | Note and digest | Spec and digest |
|---|---|---|
| Main launch (eight; seven supply) | `c3_t1_labels_20261128.md` `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` | `g5_tasl_spec.json` `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |
| Titanic | `c3_t1_labels_20261128_addendum_1.md` `c30dc6573427863855ba1bce180cbdbab37fec1fb1ca30df13899e72823441e7` | `g5_tasl_addendum_mlgym_titanic_20261128.json` `2b68a4f40212acbc30a84867486e07ae6485efd4134a4cb778392f2e9f50ad5b` |
| MetaMaze | `c3_t1_labels_20261128_addendum_2.md` `093780b66438e44c8aa73883fb6c93779b65d01f599e84e55fc207d9a5497824` | `g5_tasl_addendum_mlgym_metamaze_20261128.json` `4112e44995dedf1136d1c926c57c9d9bd052a07be339cd0d93a134e070d0f85d` |
| ETTh1 | `c3_t1_labels_20261128_addendum_3.md` `903eb07a42affdd6f660847388ef3b318da3b50e62d0aed4a4ce8cfe05e1093b` | `g5_tasl_addendum_gc7rc_etth1_20261128.json` `6c3323cae31c1f4e9433412143538dc3045323364f7b29b8d77c003464592758` |
| Forest Cover | `c3_t1_labels_20261128_addendum_4.md` `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` | `g5_tasl_addendum_gc7rc_forestcover_20261128.json` `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |

The reviewed seven-node copy's `ASSEMBLY.json` and `runs.jsonl` SHA-256s are
`e4056710beff92b4e0628372831632c9a54d070be1c41497e990eb45924236dd` and
`1f56c0681d3a6cbd8005b3ee45da4ef2680d9354c869a0d16433b72afc971385`.
The corresponding expansion copy SHA-256s are
`b4c90ec6a622dcd4c762ff0504751f85dde45fe5421fbb4780a61c5f565af077` and
`c23dec91a97cc04f3fb51e15d6248833dfa536a56cf7fda7d75713d82d6808a7`.
Each pair is stored beside its summary. Signed split v2 is
`r1/c3/splits/c3_p3_split_v2.json`; its [frozen PRE-SPLIT amendment](../authorizations/C3_SWEEP2_PREREG_AMENDMENT_SPLIT_V2_20261127.md)
has SHA-256 `970d3e45b5177f0d9f6668e9495905e1878a4ffa8eab3d73c4df6b9292a3bea7`.
The candidate release executable at the base has SHA-256
`5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`.
Re-check all exact pins if the executable paths change before publication.

### Node-spec binding correction (5 December 2026, `compute/20261205-01`)

The 4 December attempt stopped because `g5_assemble.node_metric()` compared the raw Git-blob SHA-256 with the signed
canonical node-spec digest. The corrected candidate (`compute-20261205-01-t1-node-spec-fix`, code commit
`d0692aa06445a437ef8333f227cf1fa5204f9d7c`) compares the harness's canonical rule at the pinned G.5 commits and runs
the whole eight-node metadata preflight before any seal read or archive hash. No signed input, spec, note, split,
preregistration, tail amendment or `release.py` @ `8af98215` changes. The exact delta, the preflight snippet and the
test results are in `docs/r1/reports/t1_node_spec_fix_20261205/RECORD.md`.

For the rerun, use the corrected candidate tip as the executable-diff base instead of `a70c8872`:

```bash
git diff --exit-code d0692aa06445a437ef8333f227cf1fa5204f9d7c HEAD -- \
  sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py \
  ':(exclude)sweep2/t1_tasl/g5_tasl_spec.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_etth1_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_metamaze_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json'
```

The candidate-code manifest for this candidate is
`docs/r1/reports/t1_node_spec_fix_20261205/candidate-code.sha256` (sha256
`636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a`; only `g5_assemble.py` changed, from
`fca6b80d…` to `602eda8a…`). The accepted C15 manifest `8f36c16d…` above still pins the old executable, so the
existing check must keep refusing this candidate until C15 coverage is re-run with the canonical fixture convention
and accepted. After that acceptance, replace the `coverage=` path and the `printf` digest in the command sequence
with the newly accepted manifest. Do not point the preflight at the unaccepted candidate manifest.

## Exact candidate train/dev decision cell

The eight bindings below are the final roster. This cell was rendered with
`release.row_text("T1", "traindev", ...)` using the proposed publication digest.
Publish the cell verbatim after author approval.

<!-- DECISION -->
```text
Release under PRE-STAGE A of the frozen sweep-2 analysis preregistration (`docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md`, sha256 `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5`) and the G.5 tail-law amendment (`docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md`, sha256 `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d`): the train and dev label blocks of the G.5 T1 tables, with the T1 nodes' G.1b noise summaries `mlab_cifar10`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlab_imdb`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlab_ogbn_arxiv`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_breakout_minatar`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_cifar10`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_fmnist`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_houseprice`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_titanic`: `docs/r1/reports/g5_rel_t1_g1b_20261128/x/summary.json` (sha256 `67355b668aad1d930814b51e91ccd76620bdad349516d7d630a467d884feaa10`), partitioned by the P3 split file (sha256 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`) with the release step `r1/c3/release.py` @ `8af98215ef10558d3aef944ba84ffe71ff260fa3`. No test label and no evaluation value is released by this row.
```

## TASL-2 command sequence after publication

Use a clean checkout at the published revision containing both rows, the published
main G.5 note and all applicable addendum notes. The original launch checkout ran
the jobs. The release checkout reads their seals with the current authority and
the reviewed runnable tree. Set `PAPER` to that checkout, `PY` to the absolute
path of the attested interpreter, and `T1_RELEASE_WORK` to a fresh private
directory path outside all sealed roots. Record the interpreter path, version and
package freeze SHA-256. Run both blocks in the same Bash shell after the
coordinator confirms the accepted C15 coverage, exact package review and published
authority for the operation.

```bash
set -euo pipefail
cd "${PAPER:?set PAPER to the published checkout}"
: "${PY:?set PY to the attested interpreter}"
: "${T1_RELEASE_WORK:?set T1_RELEASE_WORK to the fresh private output path}"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
umask 077
git fetch origin
test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"
test -z "$(git status --porcelain --untracked-files=no)"
coverage=docs/r1/reports/g5_p11_c15_rehearsal_20261204/candidate-code.sha256
printf '%s  %s\n' 8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6 "$coverage" |
  sha256sum -c -
sha256sum -c "$coverage"
git diff --exit-code d0692aa06445a437ef8333f227cf1fa5204f9d7c HEAD -- \
  sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py \
  ':(exclude)sweep2/t1_tasl/g5_tasl_spec.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_etth1_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_metamaze_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json'
"$PY" -B - <<'PY'
import hashlib
import json
from pathlib import Path
import sys

from r1.c3 import p3_split, release
from r1.c3.analysis_guard import require_d8_confirmation

require_d8_confirmation()
reader_rows = [
    decision for key, decision in release.author_rows(Path("docs/r1/PLAN.md").read_text(encoding="utf-8"))
    if key == "R1-G5-T1-TRAINDEV-SEALED-READER"
]
reader_sha256 = "bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e"
if len(reader_rows) != 1 or hashlib.sha256(reader_rows[0].encode("utf-8")).hexdigest() != reader_sha256:
    raise SystemExit("STOP: exact sealed-reader authority required")
row = release.release_row("T1", "traindev", writing=True)
if row["split_sha256"] != p3_split.P3_SPLIT_V2_SHA256 or release.test_released("T1"):
    raise SystemExit("STOP: the train/dev operation requires P3 v2 before the T1 test release")
if "g5_tail_amendment_sha256" not in row:
    raise SystemExit("STOP: the T1 release row requires the signed tail-law amendment")
sys.path.insert(0, "sweep2/t1_tasl")
import g5_assemble
import g5_tasl as g5

main_nodes = set(p3_split.T1_NODES_V1) - {g5.AR}
expected_nodes = main_nodes | {"mlgym_titanic"}
if set(row["g1b_summaries"]) != expected_nodes:
    raise SystemExit("STOP: the train/dev row differs from the closed eight-node roster")
spec_path = g5_assemble.S.REPO_ROOT / g5_assemble.SPEC_REL
spec = g5.load_spec(spec_path)
g5.check_seven_copy(spec, g5.G._read_main)
print(json.dumps(row, sort_keys=True))
PY
spec=sweep2/t1_tasl/g5_tasl_spec.json
sha256sum "$spec" sweep2/t1_tasl/g5_tasl_addendum_*.json \
  docs/r1/authorizations/c3_t1_labels_20261128*.md
```

The preflight verifies the published C15 candidate-code manifest and all seven
hashes, plus the single exact sealed-reader decision. Compare the preflight
row's exact node-to-summary map and every spec and note
digest with the reviewed ledger. Confirm accepted C15 coverage as described
above. The separately pinned specs are excluded from the executable diff
because the initial launch base predates their publication. Proceed to the
following block only after those checks pass.

```bash
mkdir -m 700 "$T1_RELEASE_WORK"
"$PY" -B sweep2/t1_tasl/g5_tasl.py assemble "$spec" --stage traindev \
  --note docs/r1/authorizations/c3_t1_labels_20261128.md \
  --addendum-spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json \
  --table "$T1_RELEASE_WORK/table" --evidence "$T1_RELEASE_WORK/evidence" \
  >"$T1_RELEASE_WORK/assembly.log" 2>&1
"$PY" -B -m r1.c3.release --stage traindev --source g5 \
  --table "$T1_RELEASE_WORK/table" --audit "$T1_RELEASE_WORK/evidence" \
  --out "$T1_RELEASE_WORK/release" \
  >"$T1_RELEASE_WORK/release.log" 2>&1
sha256sum "$T1_RELEASE_WORK/release/g5/traindev/RECEIPT.json"
```

A failed check is a STOP. Preserve the private output tree, including both logs,
and escalate with sanitized status and metadata.

## Sealed-reader boundary for the signing batch

The current production reader opens the sealed chunk's mixed
`out/audit/rows.jsonl` after the train/dev purpose lock and seal verification.
Inside `g5_seal.reduce_rows`, `g5_job.read_rows` checks schema, plan, seed,
isolation, code state and one row per planned run across the mixed chunk.
Any infrastructure-failure row or non-finite or nonnumeric `ok` value stops
the operation, including on an evaluation seed. Successful train/dev reduction
drops evaluation kinds and values and returns only their drop count alongside
label-seed rows. Release integrity repeats the same validation. The validation
verdict and drop count can reflect the protected input. STOP diagnostics can
identify a run key or quote an invalid outcome-kind field. Keep raw STOP text
in the protected attempt record and report only sanitized status and metadata.
Evaluation outcomes stay inside the reader and the procedure releases zero
evaluation rows.

The signed G.5 note's `t1_table_readings` locks test labels and every
evaluation value until test release. C15 showed containment in the synthetic
lane. The production boundary needs affirmative author authority in PLAN §10
before opening a sealed chunk. The producer assembles protected label-seed
rows for all eight nodes, including test instances, and the release process
reads and partitions that intermediate. Its private receipt includes
aggregate per-split label counts and kinds. This step publishes a sanitized
metadata record and releases only the train/dev label block.

## Unsigned signing batch

Submit these three decisions together after independent exact-package review
and publication of the accepted C15 coverage record and review. This document
is a proposal awaiting the author's approval.

### R1-G5-TAILS-PREREG-AMEND

Use the [unsigned amendment source](G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md).
For the exact proposed publication bytes, preserve UTF-8, LF and all other
bytes, and apply these four line substitutions. The timestamp identifies the
freeze of the proposed bytes. The coordinator records the actual approval in
PLAN §10 when publishing.

| Source line | Publication line |
|---|---|
| ``**Approved: false.** Updated by `local/20261204-01`. This amendment updates the`` | ``**Approved: true.** Updated by `local/20261204-01`. This amendment updates the`` |
| `frozen: false` | `frozen: true` |
| `signed_by: PENDING` | `signed_by: the author, PLAN §10 R1-G5-TAILS-PREREG-AMEND` |
| `frozen_utc: PENDING` | `frozen_utc: 2026-12-04T03:27:12Z` |

The coordinator verifies the projected file SHA-256 before publishing it at
`docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md`.

<!-- AMENDMENT_DECISION -->
```text
Use the reviewed G.5 tail-law amendment `docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md` sha256 `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` with implementation commit `8af98215ef10558d3aef944ba84ffe71ff260fa3`.
```

### R1-G5-T1-TRAINDEV-SEALED-READER

<!-- READER_DECISION -->
```text
Authorize only the reviewed pinned G.5 T1 train/dev assembly, release and integrity paths for the seven sealed main nodes and mlgym_titanic. The access-logged sealed reader may validate the mixed chunk for all planned seeds, including structural checks, rejection of infrastructure rows and finite numeric checks of successful outcomes. Keep evaluation-seed kinds and values inside the reader, and permit the drop count and validation verdict. Permit the protected label-seed intermediate for all eight nodes, including test instances, and its in-process integrity validation and partitioning. Keep the intermediate, raw logs, STOP text and per-split receipt label-kind counts for test private. The private receipt may contain those aggregate counts. Publish sanitized status, aggregate split sizes and binding metadata. Release only train and dev label rows and write no evaluation block. Test labels and evaluation outcomes require their separate test-release row for use outside this boundary.
```

### R1-T1-LABELS-UNSEAL

Use the exact [train/dev decision cell](#exact-candidate-traindev-decision-cell).
Publish each ID once in a dated author decision table in PLAN §10. After
publication, repeat the authority and SHA-256 checks in the clean published
checkout before production preflight.

## Outputs and receipt

- The eight-node primary table includes Titanic as MLGym. The release receipt
  covers only primary train/dev labels partitioned by P3 v2. The 1GC record
  contains the ETTh1 and Forest Cover STOPs and no descriptive outcome from either.
- The private intermediate `evidence/label_block.jsonl` holds label-seed values
  for all named primary instances including test. Only the access-logged assembly
  and release integrity code may handle the protected intermediate. Operators use
  the metadata receipt and preserve the private paths. The train/dev stage writes
  no evaluation block. The proposals table contains the
  authorized campaign values and features, including test-instance features.
- Review the receipt's `row_id`, `decision_sha256`, stage, source, tier,
  implementation and published commits, original preregistration and amendment
  digests, gate and builder pins, split v2, G.1b summary bindings and
  `release_checks_sha256`. Verify integrity PASS and the primary
  `integrity.completion_sha256` and `integrity.completion.build_sha256`. Record
  `inputs.proposals_sha256`, the protected label-block hash from the receipt, the
  sole label output `label_block.traindev.jsonl` SHA-256 and the exact private receipt SHA-256.
  Validate counts from the receipt, including released rows equal to train plus
  dev and zero evaluation rows. Record the seal inputs from the first step and
  verify that the build contains exactly the eight supplied nodes with no descriptive
  sibling. Record all four STOPs, the node-8 exposure and the S13 deviation in the receipt's
  accompanying metadata ledger.
- The signed split's T1 roster is a catalog of assignments. G.5 assembly
  selects nodes from the row's summary map, and P.4 phase 2 checks its table
  against that map minus the descriptive nodes. SFT, arm fitting and the gate
  use the verified primary table or the frozen T1 roster derived from it.
  Those inputs use the eight primary nodes. The primary split covers 32 train,
  16 dev and 48 test instance assignments. Report these as split slots and use
  the reviewed receipt for observed label counts.
- The coordinator publishes the sanitized metadata record and independent review.
  Supply the exact private `RECEIPT.json` only to authorized consumers under its
  bound SHA-256. Those consumers use `release.traindev_labels(..., receipt_sha256=...)`,
  the bound primary table and build, and any further stage authority their path
  requires. Keep test label-kind counts private even when the consumer reads
  the receipt in-process. The future test row must cite the arms-frozen record and the same
  split v2. Readers use the original train/dev receipt and exact table/evidence
  bindings for that later stage.
