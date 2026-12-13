# C3 primary gate read and full C1: execution plan and guard evidence

**Task.** `local/20261212-02` preparation, recovered under `local/20261213-01`, with coordinator minors enforced under `local/20261213-10` (P0; no real read). **Base.**
`origin/main` `bc28e7230b702b65a851fe38c546a7e01ad27e2e`; original deliverable base
`cc27302671d83bd8e6fde7ea0e3687c641b026cf`. **Status.** Preparation only. This
document grants no run authority and reads no test label, evaluation value, gate statistic or C1 rate.
This revision answers coordinator tier-E review `1d9d2ae2` (ACCEPTED WITH MINORS @ `80a31224e`): the
unpinned wrapper now enforces published-primary ordering, hashes prediction-file bytes, binds host
receipts to their release roots and committed copies, and refuses an already-published step-5 path. The 11 files
pinned by `R1-G5-TAILS-CODE-PIN-SUPERSESSION` were not edited.

## 1. Authority and readiness boundary

| Read | Authority already on main | Remaining gate before execution |
|---|---|---|
| Primary gate, PRE-DUP secondary and PRE-WDBC sensitivity | `R1-SWEEP2-PREREG`; `R1-BX-D8-CONFIRM-V31`; `R1-ARMS-FROZEN-CONFIRM`; `R1-S2-LABELS-TEST-RELEASE`; `R1-T1-LABELS-TEST-RELEASE`; `R1-G5-TAILS-CODE-PIN-SUPERSESSION`; `R1-STEP-ORDER`; `R1-TEST-RELEASE-ATTEMPT-2`; `R1-GATE-RECEIPTS-AND-ARTIFACT-PUSH` | The author's attempt-2 ruling and record push are complete; current published main is `bc28e7230`. Remaining: a coordinator execution card; verified proof checks/spot checks required by `R1-MINSUB-CHOICES` and `R1-PROOF-POLICY`; all three test receipts and the frozen artifacts visible on the execution host. |
| Full C1 | `R1-POSTFREEZE-READS-CHOICES`; `R1-POSTFREEZE-C1-UNIT5-CONFIRM`; `R1-S2-LABELS-TEST-RELEASE`; post-freeze amendment A§7, A§8 unit 5 and A§11 | **BLOCKED:** the signed chain receipt's dependency map and historical release grammar do not match an executable published checkout. A new reviewed binding and author row are required before any C1 statistic. See §4. |

The gate and C1 are independent reads. The C1 blocker does not block the gate. No partial C1 is
allowed once the T0 test row exists: `c1_rates.run_analysis` refuses `partial` in that state.

## 2. Shared checkout and environment

Use a clean, detached, **published** `main` checkout descending from `70ba7fce`. Record `HEAD`,
`git status --porcelain` (empty), `origin/main`, and the effective hashes of all 11 supersession-pinned
files. On the gate host, fetch both `origin/main` and `origin/c1-chain-checkout-20261210` before
staging; `capture` fetches origin again before every published-path check. Fetch
`origin/c1-chain-checkout-20261210` in every checkout used for release or C1 readers.
A later main is eligible only when the pinned files and the ten C1 chain dependencies are unchanged
from the test-row commit and `r1/c3/c1_rates.py` still has signed hash
`b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3`. Remedy A in §4.3 changes
`dataset.py` to the signed builder bytes; its new author CONFIRM row must therefore explicitly
supersede or scope this unchanged-dependency condition for that new C1 checkout. Until such a row
exists, the condition stands and current main remains ineligible for C1.

Use the accepted CPU environment `/work/dwong/arms_t0_20261123/venv/bin/python` (CPython 3.13.15,
NumPy 2.4.4, SciPy 1.17.1) or an independently recorded equivalent. Gate v3.1 refuses NumPy other
than exactly 2.4.4. Set fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, `COPYFILE_DISABLE=1` where tar is
used, `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=NUMEXPR_NUM_THREADS=1`, no `PYTHONPATH`,
and `CUDA_VISIBLE_DEVICES` empty. Run one analysis process at a time. LightGBM is not needed for the
gate or C1 read and stays off the test path.

## 3. Primary gate read

### 3.1 Entry points and order

1. **Build the three declared inputs:**
   `r1.c3.d3_gate_output.stage_inputs(table_dirs=table_dirs, receipt_pins=..., prediction_files=..., release_roots=...)`.
   The wrapper hashes the prediction-file bytes and validates the host receipts before the builder runs.
2. **Publish the step-5 export:** commit `results/r1/evidence/d8_gate_step5/` and push the named transfer branch in §3.4. The coordinator performs hash-only checks and fast-forwards main. The operator then fetches and verifies `HEAD == origin/main`; never move the staging directory and never pull over untracked captures.
3. **Capture once per declared run, in this order:**
   - `"$PY" -m r1.c3.d3_gate_output capture primary`
   - `"$PY" -m r1.c3.d3_gate_output capture dup_secondary`
   - `"$PY" -m r1.c3.d3_gate_output capture wdbc_sensitivity`
   On a statistical STOP publish the complete capture and stop before any further runs.
   The wrapper refuses a secondary/sensitivity capture unless `primary` is already published.
4. **Publish each step-6 capture immediately**, before the next run, with the same commit/push/fetch/verify route in §3.4.
5. **After all three captures are published:** `"$PY" -m r1.c3.d3_gate_output utility` writes
   `results/r1/evidence/d3_offline_online_utility/gate_utility.json` and its `SHA256SUMS`; publish it
   through the coordinator. This derives point utilities from the committed primary input and does
   not rerun the gate or Holm step.

Only `primary` supplies the preregistered verdict. `dup_secondary` and `wdbc_sensitivity` are separate
descriptive captures required by PRE-SECONDARY/PRE-WDBC; they are not additional primary reads.
PRE-SECONDARY step-7 reads (A4 under `R1-A4-CALIBRATION-DISCLOSURE`, and the other secondary tables,
fold analyses and recomputes) are outside this card and require their own dispatch after the primary captures.

### 3.2 Inputs and pins

| Input | Path / binding |
|---|---|
| Execution checkout | Published main descendant of `70ba7fce`; exact `HEAD` recorded in the run record |
| Arms-frozen record | `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md`, sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| A4 supplementary record | `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md`, sha256 `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` |
| Preregistration | `docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md`, sha256 `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Gate v3.1 | `r1/c3/gate.py`, sha256 `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23` |
| Effective gate-input builder | `r1/c3/gate_input_builder.py`, sha256 `0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e` (the arms-frozen record's effective pin) |
| P3 split v1 / v2 | `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` / `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |
| Noise source | `results/r1/noise/D28_REPAIR_20261027/summary.json`, sha256 `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |
| A3 primary predictions | Artifact root `/ceph/dwong/paperb_arms_frozen_20261208/artefacts`; `arms_t1_20261206/a3/A3/predictions.json`, sha256 `ba72b524af72835f7c1014b35c8ab0101959717ae59d24c2a1857b000258e14b` |
| A5 primary predictions | Same artifact root; `a5-predict-only/A5/predictions.json`, sha256 `662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701` |
| Sweep 1 release root | `/work/dwong/s2_release_20261123/release_sweep1_traindev` |
| Sweep 1 table | `/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table` |
| Sweep 1 train/dev receipt | `f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1` |
| Sweep 1 test receipt | `5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248` |
| Sweep 2 release root | `/work/dwong/s2_release_20261122/release_sweep2_traindev_v2` |
| Sweep 2 table | `/work/dwong/s2_audit_20261122/table` |
| Sweep 2 train/dev receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Sweep 2 test receipt | `ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be` |
| G.5 release root | TASL-2 source: `/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1/work/release`; already staged on deepthought at `/ceph/dwong/paperb_t1_release_20261206/release` in attempt 1. Retain the copy and its hash record |
| G.5 table | Expected staged path `/ceph/dwong/paperb_t1_release_20261206/table`; verify `proposals.jsonl` sha256 `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` and `build.json` sha256 `9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4`; never use a raw audit directory |
| G.5 train/dev receipt | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| G.5 test receipt | `18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465` |

Use the sealed sweep-1 table for repeat keys. Both release stages and the frozen
`label_tables.sweep1` and `feature_tables.sweep1.sealed_proposals_sha256` bind
`b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4`.
The arms v3 rebuild shares the configuration digest but has different proposal
(`d0048567…`) and build hashes. Keep the receipt equality check for all three sources.
The path evidence in `docs/r1/reports/gate_template_20261213/deepthought-hashes.txt`
is the unchanged Compute -15 inventory from coord/compute commit `67441f059`.

The three committed test-receipt copies are
`docs/r1/reports/release_20261212/RECEIPT_sweep1_test.json`,
`RECEIPT_sweep2_test.json` and `RECEIPT_g5_test.json` from corrected record commit
`c8d4a6e87d78dd336815d55a995bd0314054becf`. The wrapper requires both the host receipt at its declared
release root and this committed copy; a committed copy cannot be supplied as the host path.

### 3.3 Staging call template (do not run before dispatch)

```bash
"$PY" - <<'PY'
from pathlib import Path
from r1.c3 import arms_freeze, d3_gate_output

repo = Path.cwd()
artefacts = Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts")
record = arms_freeze.parse_record((repo / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md").read_text())
prediction_files = {
    name: str(artefacts / record["arms"][name]["predictions"]["path"]) for name in ("A3", "A5")
}
release_roots = {
    "sweep1": "/work/dwong/s2_release_20261123/release_sweep1_traindev",
    "sweep2": "/work/dwong/s2_release_20261122/release_sweep2_traindev_v2",
    "g5": "/ceph/dwong/paperb_t1_release_20261206/release",
}
receipt_pins = {
    "sweep1": {"path": release_roots["sweep1"] + "/sweep1/test/RECEIPT.json",
               "sha256": "5cdc19898aef648ca741ab8d0490cdeb707b5d40a8f341868481a11705c26248"},
    "sweep2": {"path": release_roots["sweep2"] + "/sweep2/test/RECEIPT.json",
               "sha256": "ac08fce035839c5d7a42e3798db76e8559f388cd44c119824d9c5adf0ed956be"},
    "g5": {"path": release_roots["g5"] + "/g5/test/RECEIPT.json",
           "sha256": "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465"},
}

table_dirs = {
    "sweep1": "/ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table",
    "sweep2": "/work/dwong/s2_audit_20261122/table",
    "g5": "/ceph/dwong/paperb_t1_release_20261206/table",
}
d3_gate_output.stage_inputs(
    table_dirs=table_dirs, receipt_pins=receipt_pins,
    prediction_files=prediction_files, release_roots=release_roots)
PY
```

**Step-5 attempt 2 only.** The previous card is spent. Require the author's completed ruling,
worker acceptance, coordinator tier-E acceptance, publication and a fresh execution card.
Use the preserved, already staged G.5 release root after metadata verification. Never repeat the copy.
Before creating the checkout, exclusively create the directory and record in §3.4.
On the single designated host, use a fresh detached checkout in the new attempt directory. Verify
clean HEAD equals published main, environment, wrapper and signed pins, push dry run and absence of
all gate outputs before invocation. No diagnostic may open a block.

The wrapper accepts paths only. In order it checks local and published output absence, T0-v1/T1-v2
rows and T0 assignment equality, frozen record and D8 pins, three test receipts and both prediction
files. It loads pinned D28 (including WDBC for sensitivity), checks each frozen G.1b summary SHA,
and uses g5_noise.node_delta on its hash-bound ASSEMBLY and runs copies (D6 A, D6-σ B, D18).
Require exact node coverage and finite positive δ_n and σ_node. Before any builder_source call it
checks train/dev and test receipt metadata, gate-source proofs, block presence, proposal hashes,
G.5 tail laws, split, modes, table σ_node, non-inert dev candidates, T0 coverage before and after
PRE-DUP, and test prediction coverage and shape. PRE-T1 omissions remain with the pinned builder. Only then may
the pinned sources open and verify block bytes. The builder retains all checks on actual records.
It writes `primary.json`, `dup_secondary.json`, `wdbc_sensitivity.json` and `build.json`
under `results/r1/evidence/d8_gate_step5/`. Build schema `r1_d8_step5_gate_inputs/v2` records both split
hashes, all three committed receipt pins and both prediction-file hashes. It refuses an existing local
or published directory. The builder report contains counts and coverage only; the gate inputs contain
the utilities that the authorized gate will read.

### 3.4 Outputs, single-read guard and STOPs

| Run | Output directory | Required files |
|---|---|---|
| primary | `results/r1/evidence/d8_gate_step6/primary/` | `input.json`, `gate_report.json`, `SHA256SUMS`; or `input.json`, empty `gate_report.json`, `statistical_stop.txt`, `SHA256SUMS` for a statistical STOP |
| dup_secondary | `results/r1/evidence/d8_gate_step6/dup_secondary/` | same schema |
| wdbc_sensitivity | `results/r1/evidence/d8_gate_step6/wdbc_sensitivity/` | same schema |
| utility | `results/r1/evidence/d3_offline_online_utility/` | `gate_utility.json`, `SHA256SUMS` |

`capture` fetches origin, then enforces one write per fixed run path in three ways: the local
directory must not exist, the path must be absent from published main, and every file is created
exclusively (`mkdir(..., exist_ok=False)` / `open("x")` / `open("xb")`). A secondary or sensitivity
capture is refused unless `primary` is already published. A second primary capture is therefore a
refusal, not a rerun. The staged input must match the step-5 receipt hash and published bytes; the
report is schema-checked and its point rows are recomputed from the input before the manifest is written.

**Operator single-read rules (mandatory):** use one host and one clean checkout for all three
captures; never call `python -m r1.c3.gate`, `gate._point`, `gate.evaluate` or
`d3_gate_output._point_utilities` outside `capture`/`utility`; run `primary` first; never move, rename
or delete a capture directory; publish each capture to main immediately after it is produced and
before the next capture; do not open step-5 inputs between publication and the primary capture, and
review step 5 by hashes and `build.json` pins only. `gate_report.json` is first opened by the
coordinator's reviewer after publication, never by Compute. Any direct gate call, second capture,
moved or incomplete capture directory, step-5 value peek, operator invocation error or any other
refusal is a STOP reported to the author under `R1-TEST-RELEASE-ATTEMPT-2-DEVIATIONS`.

**Exact publication route (step 5, each step-6 capture, then utility).** Set `REL` to the one produced
directory and `BRANCH` to the coordinator-named transfer branch. Run from the same checkout:

```bash
git add -- "$REL"
git diff --cached --check
git commit -m "gate: publish $REL"
git push origin HEAD:refs/heads/$BRANCH
```

Pause here until the coordinator confirms main at the exact published SHA. Keep unrelated
main updates frozen from step-5 push through utility publication. Only then resume with

```bash
git fetch origin
test "$(git rev-parse HEAD)" = "$(git rev-parse refs/remotes/origin/main)"
```

The coordinator checks only hashes/pins and fast-forwards main to that exact commit; the operator does
not pull or merge over untracked captures. For a capture or utility, `(cd "$REL" && shasum -a 256 -c SHA256SUMS)`
is the hash-only check. For step 5, compare each named file's SHA-256 with `build.json.inputs` and the
receipt/prediction pins without parsing any gate input. No capture directory is moved.

**Step-5 attempt 2.** Preserve attempt 1 at `/work/dwong/c3_gate_read_20261212/ATTEMPT.json`
(SHA-256 `7e7028f6bee2bf9e9ecceac50429a1bda9ae2c14fd26a78c200f1e3f09d42819`), its log and checkout.
Record that hash and the new authority in the second record. Use only the new checkout under
`attempt-02/` with a fresh relative `results/r1/evidence/d8_gate_step5/` (the publication path is fixed).
Any existing second attempt or output is a STOP.

**One operator and one shared attempt record.** The Compute operator named in the execution card is
the only person who invokes the wrapper. Before the first invocation, create one exclusive attempt
record outside every checkout. The coordinator's new execution card must supply FINAL_MAIN
(full published SHA), BRANCH (step-5 transfer branch), OPERATOR and AUTHORITY (card and ruling).
Run the following once under Bash on the named host after dispatch. Any failure ends the attempt.

```bash
set -euo pipefail
: "${FINAL_MAIN:?}" "${BRANCH:?}" "${OPERATOR:?}" "${AUTHORITY:?}"
export FINAL_MAIN OPERATOR AUTHORITY
export PY=/work/dwong/arms_t0_20261123/venv/bin/python
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 CUDA_VISIBLE_DEVICES=''
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONPATH
ROOT=/work/dwong/c3_gate_read_20261212
export ATTEMPT_DIR="$ROOT/attempt-02"
"$PY" - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, os, socket
directory = Path(os.environ["ATTEMPT_DIR"])
prior = hashlib.sha256((directory.parent / "ATTEMPT.json").read_bytes()).hexdigest()
if prior != "7e7028f6bee2bf9e9ecceac50429a1bda9ae2c14fd26a78c200f1e3f09d42819":
    raise SystemExit("STOP: attempt 1 changed")
directory.mkdir(exist_ok=False)
with (directory / "ATTEMPT.json").open("x", encoding="utf-8") as handle:
    json.dump(dict(attempt=2, attempt_1_sha256=prior, authority=os.environ["AUTHORITY"],
                   operator=os.environ["OPERATOR"], host=socket.gethostname(),
                   checkout=str(directory / "checkout"), expected_main=os.environ["FINAL_MAIN"],
                   started_utc=datetime.now(timezone.utc).isoformat(), status="created",
                   runs=["primary", "dup_secondary", "wdbc_sensitivity"]), handle, sort_keys=True)
    handle.write("\n")
    handle.flush()
    os.fsync(handle.fileno())
PY
TMPDIR=$(mktemp -d "$ATTEMPT_DIR/tmp.XXXXXXXX")
export TMPDIR
git clone --no-tags https://github.com/dowlingwong/Agent_paper_B.git "$ATTEMPT_DIR/checkout"
cd "$ATTEMPT_DIR/checkout"
git checkout --detach "$FINAL_MAIN"
git fetch origin main c1-chain-checkout-20261210 coord/compute
test "$(git rev-parse HEAD)" = "$FINAL_MAIN"
test "$(git rev-parse origin/main)" = "$FINAL_MAIN"
dirty=$(git status --porcelain)
test -z "$dirty"
echo 'f8ce6a4c11523c8cad8bb7143efe454fd3b4f8adf24d1a2580ce327866fe007d  r1/c3/d3_gate_output.py' | sha256sum -c -
"$PY" -c 'from r1.c3.a4_freeze import check_supersession; check_supersession()'
git push --dry-run origin "HEAD:refs/heads/$BRANCH"
for name in d8_gate_step5 d8_gate_step6 d3_offline_online_utility; do
    rel="results/r1/evidence/$name"
    test ! -e "$rel"
    test ! -L "$rel"
    existing=$(git ls-tree origin/main -- "$rel")
    test -z "$existing"
done
G5=/ceph/dwong/paperb_t1_release_20261206/release/g5
echo "aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604  $G5/traindev/RECEIPT.json" | sha256sum -c -
echo "18f2fb908b5de321a246ab29dda3b34bd1f78c394b90bb514ba702a6df022465  $G5/test/RECEIPT.json" | sha256sum -c -
git show origin/coord/compute:reports/20261213-08-gate-read-stop/evidence/G5_DEST.sha256 > "$TMPDIR/G5_DEST.sha256"
echo "13ea1ea5ec3424038ba622e2a80a4ef9dc7a7ce8071ac98ecc83dca97bd6c897  $TMPDIR/G5_DEST.sha256" | sha256sum -c -
grep '  RECEIPT.json$' "$TMPDIR/G5_DEST.sha256" | (cd "$G5/test" && sha256sum -c -)
```

Compare only the receipt entry in the preserved G.5 test manifest. Never hash partition
blocks as an operator diagnostic. Complete the dispatch checks and update the same record
before §3.3. Keep the environment and checkout for subsequent commands.

It covers all checkouts and records the operator, host, checkout path, `HEAD`,
`origin/main`, stage/build receipt hashes, the three run names, start time, each capture's published
commit and final status. Record all six host receipt hashes: sweep 1 train/dev
`f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1`, sweep 2 train/dev
`de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c`, G.5 train/dev
`aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604`, and the three test receipts
in §3.2. Record a before/after inventory of `d8_gate_step5` and every `d8_gate_step6`
run directory (relative path, size and SHA-256) in that record without opening step-5 values. A
partial write or interruption leaves the record and directory in place; recovery first reconciles
the record, published main and inventory, and any second invocation is refused until the coordinator
routes a decision. The synthetic replay covers a partial staging write, interruption, second
invocation and a second checkout after publication.

**ANY refusal is a STOP**, including an operator invocation error, missing or mispathed receipt,
wrong receipt/prediction hash, unpublished or changed staged bytes, an unpublished primary before a
secondary, pinned-code drift, NumPy drift, malformed report, partial write or unexpected exception.
Preserve the scene and both attempt records and report to the coordinator/author; do not retry, edit a
signed file or bypass a guard. A **statistical STOP** after test values are used is preserved with no
verdict; the primary run is never repeated and any remedy needs an author row.

During an authorized capture, `d3_gate_output.capture` redirects `gate.main` stdout into
`gate_report.json`. On success this contains the verdict, arm statistics, node coverage, eligibility
and protocol pins; it is not echoed to the terminal. On a statistical STOP the report file is empty,
the reason is written to `statistical_stop.txt` (it may name nodes and eligibility labels), and the
CLI prints `gate output stopped: ...` on stderr. Other refusals also print only that short stderr
summary. The C1 CLI prints a compact JSON summary (`schema`, `mode`, output path and SHA-256) on
success and `C1 REFUSAL: ...` on stderr for a refusal; the rates themselves are written only to
`c1_rates.json`. This preparation and its tests print no real label, evaluation, gate or C1 value.

## 4. Full C1 read — BLOCKED before execution

### 4.1 Intended entry point and inputs

The intended command is:

```bash
"$PY" -m r1.c3.c1_rates analyze \
  --binding /work/dwong/c1_full_20261212/binding.json \
  --mode full \
  --out-dir /work/dwong/c1_full_20261212/attempt-01
```

The binding must extend `docs/r1/reports/c1_chain_check_20261210/binding-r9.json` with the sweep1 and
sweep2 **test** receipts, `release_root = /work/dwong/c1_full_20261212/release-root`, and the
committed chain-check receipt
`docs/r1/reports/c1_chain_check_20261210/attempt-06/chain_check.json` sha256
`c96994c633c6fec6b4f4cfe101bf3b294215614b46cc5006ed19765b41789e02`. The chain input binding hash is
`d17f4d22d1ef57aa903f6d0617b04b6a29b94b4071a62b02a4a8eaefbaf5092f`. Because the sweep1 and
sweep2 release roots differ, Compute must prepare the values-free staging root exposing
`sweep1/{traindev,test}` and `sweep2/{traindev,test}` as symlinks to the receipted roots or as
byte-identical copies, record the resolved paths and hashes, and confirm that
`c1_rates._partition_dir` accepts them; raw blocks and evidence directories remain forbidden. The
output directory must not exist; the command writes `c1_rates.json` and `SHA256SUMS` once. After
review, the coordinator commits those two files plus the binding copy and run record under
`docs/r1/reports/c1_full_20261212/`.

### 4.2 Blocking findings (values-free)

1. **Dependency-code mismatch.** `c1_rates._load_chain_receipt` (`r1/c3/c1_rates.py:724-741`) requires
   `receipt["code_bindings"] == _code_bindings()` for the executing tree. Current main matches the
   signed `c1_rates.py` hash but differs from the signed chain checkout in `audit.py`, `dataset.py` and
   `release.py`. The exact values-free comparison is
   `docs/r1/reports/gate_c1_read_prep_20261212/c1_code_map_probe.json`.
2. **Sweep-2 replay-builder mismatch.** `_assert_sweep2_builder`
   (`r1/c3/c1_rates.py:273-288`) requires the executing `dataset.py` and `features.py` bytes to equal
   those at the sweep-2 train/dev receipt's `release_commit`. Receipt `de95b218…` names
   `a9d8ff5e6964ae25730b266d854927d85dc99c94`; current `dataset.py` is `60e8ac92…`, while the
   required/signed-chain bytes are `30a195e2…`. `features.py` matches. `load_source` calls this guard
   before `_load_chain_receipt`, so a new current-main binding alone cannot produce a chain receipt.
   The values-free pins are
   `docs/r1/reports/gate_c1_read_prep_20261212/c1_builder_guard_probe.json`.
3. **Historical release grammar mismatch.** The signed chain checkout's `release.py` is
   `5b5f6d4f…`; its T0/T1 test-row patterns do not match the signed rows on current main. The
   values-free grammar probe is
   `docs/r1/reports/gate_c1_read_prep_20261212/c1_chain_release_grammar_probe.json`.
4. **Consequence.** Current main fails both C1 code guards. The historical chain checkout has the
   signed builder bytes but fails to parse the current release rows. No published checkout currently
   satisfies all three conditions, so full C1 must not run. The release-prerequisite checker's
   historical-map allowance does not remove the separate runtime checks inside `c1_rates.py`.

### 4.3 Resolution requiring a coordinator/author line

The coordinator must choose and route one of the following before any C1 statistic:

- **A — reviewed side-branch rebind and new binding (recommended; separate card after this gate
  fix):** prepare a committed C1 side branch descending from the test-row commit that restores
  `dataset.py` (`30a195e2…`) and `audit.py` (`31feb07a…`, if it imports cleanly), keeps
  `features.py` and `c1_rates.py` at their signed bytes, and uses the current release reader. Never
  put the restored files on main. Run a new label-free chain check with the same
  tables/index/classification paths; require the replacement receipt to equal attempt-06 in
  `campaigns`, `counts`, `pass`, `mode`, both attestations and `input_bindings`, differing only in
  `code_bindings`. Commit the receipt and obtain a new author amendment-type row
  `R1-C1-CHAIN-REBIND` (not a duplicate `R1-POSTFREEZE-C1-UNIT5-CONFIRM`) that binds the side-branch
  commit, new code map and receipt sha256, supersedes the old "same code bytes" clause for
  `release.py`/`audit.py` as applicable, scopes A§7.4(3)'s timing to the replacement receipt, and
  scopes plan §2's unchanged-dependency rule to gate/main checkouts. Before the new chain check, run
  a values-free side-branch dry run of reading-mode `release_row` and
  `check_prerequisite_proof` up to, but not including, partition rows. No C1 statistic may be
  computed before the new row.
- **B — explicit signed amendment plus reviewed adapter:** only if the author explicitly amends the
  A§7.4(4) builder-byte requirement, review a `c1_rates.py` adapter that validates the signed
  historical chain map and the amended builder rule; obtain a new unit hash, independent review and
  author CONFIRM row. This is a signed-rule and signed-unit change, not a G.5 pinned-file edit.
- **C — omission/STOP:** if neither is authorized, record C1 as omitted/STOP under `R1-STEP-ORDER` and
  do not run partial mode after the T0 test row. This is the only currently executable disposition.

The gate read does not wait for this C1 decision.

## 5. Synthetic guard evidence

The prior C1/guard lane remains **36 passed, 0 skipped, 0 failed**. The recovered coordinator-fix lane
was **44 passed**. The `local/20261213-10` minors lane
(`test_d3_gate_output.py` + `test_gate_c1_read_prep.py`) is **50 passed, 0 skipped, 0 failed** with
Python 3.11.5, NumPy 2.4.4, SciPy 1.17.1 and pytest 7.4.0. The real release-parser refusal matrix remains
**29 passed, 31 deselected**. Minors logs: `docs/r1/reports/gate_wrapper_minors_20261213/focused.log`
and `release-parser.log`; earlier logs remain under `gate_c1_read_prep_20261212/`. A separate values-free
run of the fixed `_release_record()` against published main passed; see `release_record_real_main.json`.
The 27 migration-only failures are disposed individually in
`docs/r1/reports/gate_c1_read_prep_20261212/migration_failure_id_disposition.md`.

Coverage:

- missing receipt before any partition open;
- wrong receipt hash before JSON/partition open;
- missing C1 pinned receipt before `open_partition`;
- wrong C1 receipt hash before `open_partition`;
- second C1 output-directory write refused;
- C1 execution dependency-code drift refused;
- sweep-2 replay-builder byte match accepted and drift refused;
- gate second capture refused after one launch;
- gate missing release row refused before staged input open;
- gate substituted input hash refused;
- committed gate/PLAN pin drift and unpublished execution-head dependency drift refused;
- real T0-v1/T1-v2 release rows accepted without stubbing `_release_record`;
- fabricated mixed-schema T0-v1/T1-v2 rows accepted by the production parser and wrapper validator;
- wrong tier, wrong split hash, missing row, duplicate row and stale published row refused;
- wrong receipt bytes, missing receipt pin, duplicate receipt key, wrong receipt source/stage,
  committed receipt-copy mismatch and wrong prediction pins refused before the builder;
- real builder exercised with synthetic T0 and T1 inputs together;
- partial staging write preserved, interrupted second invocation refused, and a second checkout
  refused after the capture is published;
- origin fetch occurs before the published-capture check;
- secondary/sensitivity capture refused unless primary is published;
- prediction-file bytes and schema checked by the wrapper, including a matching-hash wrong-schema refusal;
- committed receipt copy and host receipt outside its declared release root refused;
- already-published step-5 path refused before the builder.

All fixtures are synthetic or temporary. No real table, label, evaluation, receipt or evidence
directory was opened. Required focused tests had no skips.

The recovered coordinator-fix round ran the full suite serially in valid Git checkouts with the same
command and environment: base `cc273026` **94 failed / 5,605 passed / 179 skipped / 28 errors** → tip
`dc1f709a` **94 failed / 5,625 passed / 179 skipped / 28 errors**. The **122 FAILED/ERROR IDs are
identical** (SHA-256 `977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f`), with
**zero new and zero missing IDs**; the 20 additional passes are the new synthetic guard cases.
Evidence: `docs/r1/reports/gate_c1_read_prep_20261212/recovery_full_suite/suite-summary.json`,
`base-full.log`, `tip-full.log` and the two failure-ID lists. The earlier valid code-only comparison
(`70ba7fce` → `4d5ca7f0`, 5,597 → 5,605 passes, the same 122 IDs) remains in `full_suite_summary.json`.

## 6. Required handoffs before any read

1. **Author:** the release-attempt-2 ruling is complete on published main `bc28e7230`; separately choose
    the C1 resolution in §4.3. No new author line is needed for the gate's scientific scope if the existing
    signed rows and proof-check conditions are satisfied.
2. **Coordinator:** the corrected release record and attempt-2 PLAN rows are published; issue the gate
   execution card; verify proof checks/spot checks; publish step-5 and step-6 artifacts; preserve the
   single-read paths; route tier-E review of this plan and the eventual read record.
3. **Compute:** after dispatch only, stage the G.5 test partition and frozen artifacts to the gate
   host, rehash them, run §3 in order, preserve every refusal/STOP, and report commands, `HEAD`, paths,
   SHA-256s, timings and coverage without printing values in the report. Do not resubmit any of the
   completed attempt-2 release job keys.
4. **Local:** do not run the gate or C1 from the Mac. After coordinator acceptance, support the read
   record and review; do not edit the 11 pinned files.

## 7. Evidence hashes

| Item | SHA-256 / commit |
|---|---|
| Original base main | `70ba7fcee49eb864c6e2a22463c60bade2f50821` |
| Published main at recovery | `9e44891ca0d98675095dc4ad465e47160c8616fe` |
| Minors base main | `bc28e7230b702b65a851fe38c546a7e01ad27e2e` |
| Test-only implementation commit | `179b225e724a78fdd52ce8908dd18680397d25e6` |
| Gate | `a3f7d002b54829c1fa40b7b18a1e2f4c5327749f20ae3ab7e0751b68c009cf23` |
| Effective builder | `0feed789e5e98b005995b4e0e933f3ef33ef1efcede02591e4f2df29bbf62c6e` |
| Release step | `df803881ab972989aa22b0742e9c9cf8e0464af65fefb4bdc4bb2014ee1235fc` |
| C1 unit 5 | `b74551a42d6d86629a9bd148827b123ce83ab6951965a49c814868e5780f58d3` |
| Sweep-2 signed builder dataset | `30a195e2951ee6b842d54268eec097df625ce00df916e5a3cac162856a0eaff1` |
| Recovered step-6 wrapper | `2973deb819d48171d31d6702e9eb90687c128587ea617b0932410119309c1eb9` |
| Minors step-6 wrapper | `bb4998f1323ebfc23016875c2cdcd5c85ee8025ebb0f5b484d5a5a834472ecc6` |
| Minors gate-wrapper tests | `337cb298ca94c9e10c65123c655e8778a7a8df54144f62a5af3692b8b9ae2550` |
| Signed supersession | `74a001f21a6f7fc374748d9fd7aa406363e07580350867b1be095385ef207655` |
| Corrected release record tip | `c8d4a6e87d78dd336815d55a995bd0314054becf` |

**Decided alone:** kept the gate and C1 lanes separate; used only synthetic/temporary guard fixtures;
preserved all signed and pinned bytes; documented the C1 binding blocker instead of bypassing it; and
prepared no live submission.
