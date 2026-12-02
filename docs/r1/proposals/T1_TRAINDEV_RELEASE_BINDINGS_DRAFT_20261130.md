# T1 train/dev release bindings and receipt procedure

**Approved: false.** Updated by `local/20261202-04` at published base
`3dd32543000e755800af2b2ea94cb32f4a039843`. This procedure supersedes the
train/dev instructions in the [23 November draft](T1_RELEASE_ROWS_DRAFT_20261123.md).
The signed PRE-STAGE A, REL-T1-G1B with D6, R1-G5-S9, R1-STEP-ORDER and the signed
G.5 authorizations govern the release, with the STOP disposition in R1-G5-NODE8-EXCLUDED.

## Publication checklist

1. **Compute** verifies the run, node and attempt seals of the signed main G.5
   run and each admitted addendum, including registered remote audits and the K
   lock. The [release checklist](T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md) binds
   the main receipts and tracks the pending addendum receipts. Node 8
   (`autoresearch_fixedtokens`) is STOP on record at wave 1 (STOP 3 and STOP 9).
   The signed exclusion leaves seven main nodes supplying the table. Record the STOP and
   the prior audit-value exposure, with no value or label from node 8 in the
   release. Carry R1-G5-S13-DISPOSITION into the seal and release records,
   including the admission of the 28 named attempts with the CPU-lease omission.
   Both dispositions also go into the paper's deviations table.
2. **Local** verifies the published REL-T1-G1B copies against the spec and the
   assembly→runs hash links. The candidate row binds seven main nodes and
   four addenda. Nine nodes supply the primary table and two 1GC nodes supply
   descriptive siblings. The main run and four addenda use the same signed K
   and audit-seed rules. Record D21 in the funnel under R1-T1-D21-SCOPE.
3. **Compute and tier-E reviewer** close the two outstanding P11 C15 checks on
   the exact release path. R1-G5-P11 requires the assembly part before the first
   label assembly and the release part before the T1 release row, covering the 11 bindings and the
   excluded node's absence. The signed
   G.5 note records pre-run C15 coverage only. Attach accepted C15 evidence
   and its hashes before those deadlines. Use only an authorized label-free or
   synthetic rehearsal for pre-use checks. If the existing authority cannot
   establish that rehearsal satisfies signed C15, keep release pending and ask
   the coordinator to obtain the author's disposition before publication.
4. **Author and coordinator** publish the independently reviewed
   [tail-law amendment](G5_TAILS_PREREG_AMENDMENT_DRAFT_20261130.md) and its exact
   `R1-G5-TAILS-PREREG-AMEND` author row. Local fills the frozen amendment digest in
   the release sentence below, reconciles the roster with reviewed seals and signed
   STOP dispositions, and gets tier-E review on the exact release package. The
   author approves that sentence and the coordinator publishes it as the sole
   `R1-T1-LABELS-UNSEAL` decision cell in a dated author table in PLAN §10.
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

## Exact candidate author decision cell

Render with `release.row_text("T1", "traindev", ...)` using the frozen tail
amendment digest and the exact 11-node map. Use standard single spaces and
include no trailing material in the decision cell.

<!-- DECISION -->
```text
Release under PRE-STAGE A of the frozen sweep-2 analysis preregistration (`docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md`, sha256 `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5`) and the G.5 tail-law amendment (`docs/r1/authorizations/C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md`, sha256 `<FROZEN_TAIL_AMENDMENT_SHA256>`): the train and dev label blocks of the G.5 T1 tables, with the T1 nodes' G.1b noise summaries `gc7rc_etth1`: `docs/r1/reports/g5_rel_t1_g1b_20261128/x/summary.json` (sha256 `67355b668aad1d930814b51e91ccd76620bdad349516d7d630a467d884feaa10`); `gc7rc_forestcover`: `docs/r1/reports/g5_rel_t1_g1b_20261128/x/summary.json` (sha256 `67355b668aad1d930814b51e91ccd76620bdad349516d7d630a467d884feaa10`); `mlab_cifar10`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlab_imdb`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlab_ogbn_arxiv`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_breakout_minatar`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_cifar10`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_fmnist`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_houseprice`: `docs/r1/reports/g5_rel_t1_g1b_20261126/seven/summary.json` (sha256 `945abc0a7ced28a7ffa27905c3282b7ad4b25ed6f9c49de01ca7c595491e7a67`); `mlgym_metamaze`: `docs/r1/reports/g5_rel_t1_g1b_20261128/x/summary.json` (sha256 `67355b668aad1d930814b51e91ccd76620bdad349516d7d630a467d884feaa10`); `mlgym_titanic`: `docs/r1/reports/g5_rel_t1_g1b_20261128/x/summary.json` (sha256 `67355b668aad1d930814b51e91ccd76620bdad349516d7d630a467d884feaa10`), partitioned by the P3 split file (sha256 `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a`) with the release step `r1/c3/release.py` @ `8af98215ef10558d3aef944ba84ffe71ff260fa3`. No test label and no evaluation value is released by this row.
```

## TASL-2 command sequence after publication

Use a clean checkout at the published revision containing both rows, the published
main G.5 note and all applicable addendum notes. The original launch checkout ran
the jobs. The release checkout reads their seals with the current authority and
the reviewed runnable tree. Set `PAPER` to that checkout, `PY` to the absolute
path of the attested interpreter, and `T1_RELEASE_WORK` to a fresh private
directory path outside all sealed roots. Record the interpreter path, version and
package freeze SHA-256. Run both blocks in the same Bash shell. The commands below assume seven main
nodes and all four addenda. If another signed STOP changes the roster, reconcile
the rendered row and exact addendum arguments in tier-E review before the handoff.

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
git diff --exit-code a70c8872ead621696b8f8f14134319009f0fa3e6 HEAD -- \
  sweep2/t1_tasl sweep2/g1b sweep2/g4 sweep2/s2_c2_lib.py \
  ':(exclude)sweep2/t1_tasl/g5_tasl_spec.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_etth1_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_metamaze_20261128.json' \
  ':(exclude)sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json'
"$PY" -B - <<'PY'
import json
import sys

from r1.c3 import p3_split, release
from r1.c3.analysis_guard import require_d8_confirmation

require_d8_confirmation()
row = release.release_row("T1", "traindev", writing=True)
if row["split_sha256"] != p3_split.P3_SPLIT_V2_SHA256 or release.test_released("T1"):
    raise SystemExit("STOP: the train/dev operation requires P3 v2 before the T1 test release")
if "g5_tail_amendment_sha256" not in row:
    raise SystemExit("STOP: the T1 release row requires the signed tail-law amendment")
sys.path.insert(0, "sweep2/t1_tasl")
import g5_assemble
import g5_tasl as g5

main_nodes = set(p3_split.T1_NODES_V1) - {g5.AR}
expected_nodes = main_nodes | set(p3_split.T1_EXPANSION_MLGYM) | set(p3_split.T1_EXTRA_TASKS)
if set(row["g1b_summaries"]) != expected_nodes:
    raise SystemExit("STOP: the train/dev row differs from the reviewed 11-node roster")
spec_path = g5_assemble.S.REPO_ROOT / g5_assemble.SPEC_REL
spec = g5.load_spec(spec_path)
g5.check_seven_copy(spec, g5.G._read_main)
print(json.dumps(row, sort_keys=True))
PY
spec=sweep2/t1_tasl/g5_tasl_spec.json
sha256sum "$spec" sweep2/t1_tasl/g5_tasl_addendum_*.json \
  docs/r1/authorizations/c3_t1_labels_20261128*.md
```

Compare the preflight row's exact node-to-summary map and every spec and note
digest with the reviewed ledger. Confirm accepted C15 coverage as described
above. The separately pinned specs are excluded from the executable diff
because the initial launch base predates their publication. Proceed to the
following block only after those checks pass.

```bash
mkdir -m 700 "$T1_RELEASE_WORK"
"$PY" -B sweep2/t1_tasl/g5_tasl.py assemble "$spec" --stage traindev \
  --note docs/r1/authorizations/c3_t1_labels_20261128.md \
  --addendum-spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json \
  --addendum-spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_metamaze_20261128.json \
  --addendum-spec sweep2/t1_tasl/g5_tasl_addendum_gc7rc_etth1_20261128.json \
  --addendum-spec sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json \
  --table "$T1_RELEASE_WORK/table" --evidence "$T1_RELEASE_WORK/evidence"
"$PY" -B -m r1.c3.release --stage traindev --source g5 \
  --table "$T1_RELEASE_WORK/table" --audit "$T1_RELEASE_WORK/evidence" \
  --out "$T1_RELEASE_WORK/release"
sha256sum "$T1_RELEASE_WORK/release/g5/traindev/RECEIPT.json"
```

A failed check is a STOP. Keep the output tree and escalate.

## Outputs and receipt

- The nine-node primary table includes Titanic and MetaMaze as MLGym. ETTh1 and Forest Cover
  each get separate 1GC artifacts under `table/extra_tasks/<node>` and
  `evidence/extra_tasks/<node>`. The primary integrity check re-derives these
  sibling artifacts along with the primary assembly. Keep their evidence
  protected. The primary receipt contains only primary train/dev labels as
  partitioned by P3 v2 and does not separately release the 1GC label blocks.
- The private intermediate `evidence/label_block.jsonl` holds label-seed values
  for all named primary instances including test. Its sibling 1GC label blocks
  likewise stay private. Use the reviewed integrity context to compare them.
  Do not open or copy any raw block, test label or evaluation value. The
  train/dev stage writes no evaluation block. The proposals table contains the
  authorized campaign values and features, including test-instance features.
- Review the receipt's `row_id`, `decision_sha256`, stage, source, tier,
  implementation and published commits, original preregistration and amendment
  digests, gate and builder pins, split v2, G.1b summary bindings and
  `release_checks_sha256`. Verify integrity PASS and the primary
  `integrity.completion_sha256` and `integrity.completion.build_sha256`. Record
  `inputs.proposals_sha256`, the protected label-block hash from the receipt, the
  sole output `label_block.traindev.jsonl` SHA-256 and the receipt's own SHA-256.
  Validate counts from the receipt, including released rows equal to train plus
  dev and zero evaluation rows. Record the sibling build and completion digests
  from integrity-verified artifacts and the seal inputs from the first step.
  Verify that the primary build contains exactly the nine supplied nodes. Record
  both signed disclosures in the receipt's accompanying metadata ledger.
- The signed split's T1 roster is a catalog of assignments. G.5 assembly
  selects nodes from the row's summary map, and P.4 phase 2 checks its table
  against that map minus the descriptive nodes. SFT, arm fitting and the gate
  use the verified primary table or the frozen T1 roster derived from it.
  Carry only the nine primary nodes into those inputs. With the full candidate
  roster admitted, the primary split covers 36 train, 18 dev and 54 test
  instance assignments. These are split slots, distinct from observed label counts.
- The coordinator publishes the metadata-only receipt and independent review.
  Authorized consumers use `release.traindev_labels(..., receipt_sha256=...)`,
  the bound primary table and build, and any further stage authority their path
  requires. The future test row must cite the arms-frozen record and the same
  split v2. Readers use the original train/dev receipt and exact table/evidence
  bindings for that later stage.
