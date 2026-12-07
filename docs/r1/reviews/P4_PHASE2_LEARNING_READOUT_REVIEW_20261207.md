# Independent tier-E review: P.4 phase 2 learning readout, learning seal and the export-recheck minors

**Candidates.** I reviewed two branches together:

| Branch | Tip | Contents |
|---|---|---|
| (a) `compute-20261207-06-p4-minors` | `9080486a3d5300fede107a51ddc4c6f037d9fe53` | Two commits on `main` `042623a9`: MINOR-A–D of `P4_PHASE2_EXPORTS_RECHECK_20261207.md`, plus the post-erratum manifest for the relaunch `PREP.md` |
| (b) `compute-20261207-06-p4-learning-readout` | `c333f233d9b0cfbb6aaec09b5feba4d2f5885530` | Two commits on (a): the 72-cell learning readout, 144 exported cell JSONs, the learning tree seal and run captures |

**Method.**
- I worked from a fresh clone at `c333f233`, using committed bytes only and no host access. I
  opened no sealed payload.
- I verified every P.4 record manifest from its own directory and ran
  `verify_post_erratum.sh`.
- I wrote my own checker for the learning roster, bindings, readout values, seal and costs.
  `build_readout.py` was read but not used for any check.
- The exported `suites.json` files are per-stratum aggregates: counts, `rps_skill`, NLL, ECE,
  PIT histograms and interval-width ratios.
  - No stratum has 1–4 dev rows; every stratum has either 0 or at least 5.
  - They contain no proposal IDs, predictions or targets.
  - This review quotes only aggregate dev skill means and differences.

## Verdict summary

**Minors closed.** MINOR-A–D from the exports recheck are closed. Every P.4 manifest verifies,
or fails only in the documented and superseded way.

**Roster and data.** The 72 learning cells are exactly the eligible roster:
- each fold variant uses its full-fold selected rate;
- 250/500/1,000 rows, all below the actual training counts, and no 2,000-row point;
- seeds 0–2.

Each cell has one `attempt-01` and binds the signed launcher, spec and full-fold selection. Every
cell uses the common 371-row dev roster and has no stop and no co-tenancy.

**Values, seal and cost.** Every readout value recomputes exactly from the exported aggregates.
The learning seal is internally consistent with the exported cells. Costs reconcile: 4.920795
step and 10.244899 held hours. The P.4 total is 87.745741 step and at most 128.023508 held
hours.

**Open findings.** One MINOR is about wording and context. "The curves improve with rows" claims
more than three seeds and the 250→1,000 paired change show. The readout also omits the
full-training point, which reverses the small-n variant ordering. The other findings are NITs.

## Part (a): export-recheck minors

| Minor | Status | Evidence |
|---|---|---|
| A: ignored evidence | **Closed** | `p4_learning_fix_20261207/captures/smoke.out` (`dd91e1ba…`, contains `SMOKE PASS`, 72 pending, `primary_kev kev-4b/pooled`), both STOP `learning.log` files (`69aff608…`, `19b1b5b7…`) and `p4_phase2_exports_20261207/drivers/scope-test.out` (`ACCEPT_7`, exactly the seven RETRY-A tuples, `REJECT_count 410`) are committed and match their listed hashes. Both STOP directories gain `MANIFEST.relpaths.sha256`, which verifies 5/5 in each. The learning-fix `MANIFEST.sha256` is regenerated, verifies 42/42 and lists every file. |
| B: relaunch pointer | **Closed** | `PREP.md` now carries a dated erratum: the quoted `AUTHOR.md` line was a proposed reply, with a pointer to the coordinator correction, RETRY-A (`b9a8c612`) and `EXPORTS.md` §4.3. The launch-time `MANIFEST.sha256` is preserved and fails only on `./PREP.md` (`497c3d3d…` → `066e560c…`). `verify_post_erratum.sh` passes: it allows exactly that one mismatch and checks `MANIFEST.post-erratum.sha256` 1/1. |
| C: launcher receipts | **Closed** | 20 launcher-written `build/launcher/<fold>/<variant>/build-receipt.json` are exported. Each equals its `build/run/build-*.json` with the `launch` key removed, and each binds `4b79adc3…`/`184cf414…`. The two full receipts are byte-identical to the launch record's captures. `EXPORTS.sha256` grows to 94/94 and its companion hash (`3bc16ce8…`) is correct. They are committed rather than added to the host seal; committed bytes are an adequate binding. |
| D: seal repair | **Closed** | `SEAL_MANIFEST.flat` is committed (`1b6a28b7…`). Inserting the two-space separator reproduces `SEAL_MANIFEST.sha256` byte for byte (`e702c1a2…`), which I checked independently of `repair_seal_manifest.sh`. `seal/README.md` discloses the post-run `SEAL_META.json` edit. |

The exports record `MANIFEST.sha256` verifies 120/120 and lists every file.

## Part (b): learning readout

### 1. Roster, attempts and bindings

- **Expected roster.**
  - Rows: for each variant, every point in {250, 500, 1,000, 2,000} strictly below the actual
    train count. That is 1,904 for pooled and 1,311 for sweep2_only, so 2,000 is ineligible for
    both.
  - Rates: the full-fold `selection.json` (`4fa03146…`) rate for each arm/variant:

    | Arm | pooled | sweep2_only |
    |---|---|---|
    | kev-0.8b | 1e-5 | 3e-5 |
    | kev-4b | 1e-4 | 3e-5 |
    | qwen3.5-0.8b | 1e-5 | 1e-4 |
    | qwen3.5-4b | 1e-4 | 1e-4 |

  - Seeds 0–2.

  This gives 72 cell names. The exported cells are exactly these 72, with none missing and none
  extra.
- **One attempt each.** Every cell has only `attempt-01`. The seal has no `attempt-02` or later
  path. `learning-done.txt` has 72 lines. `learning-failures.txt` has only the two pre-fit STOP
  lines (18:21:23Z and 18:32:39Z), and `learning.status` reads `DONE learning 20:48:26Z`.
- **Bindings.**
  - Every `complete.json` binds launch commit `4b79adc3…` and spec `184cf414…`, with
    `learning_rows` equal to the point, `lease.stop` null and zero foreign processes at start
    and end.
  - Every `suites.json` has provenance `fold full`, `selection_sha256 = 4fa03146…`,
    `calibration_sha256 null`, and arm, variant, seed and rate equal to the cell. It has
    `n_train` equal to the point and `n_dev = 371`.
  - `suites.predictions_sha256` equals `complete.prediction_sha256`, and
    `complete.suites_sha256` equals the exported `suites.json`.
  - The signed launcher also refuses a `--rows` fit whose rate or data differ from the selection.
- **Caller and data.** These follow from the launcher's constant-caller and clean-checkout guard
  and from `fit --rows` drawing its subset (`lc_subset`) from the bound full-fold build.
  Training uses released train/dev only. No test or evaluation operation exists, and none is
  recorded.
- **`published_main` values.** They are `b9a8c612` ×27, `ef70aa72` ×21 and `042623a9` ×24. I
  checked `b9a8c612..042623a9`: it has no change outside `docs/` (NIT-1).

**Result: PASS.**

### 2. Readout values and claims

- **Recomputation.** From the 72 exported `suites.json` I recomputed, matching to the printed
  precision:
  - all 24 point means and sample SDs;
  - the 8 paired 1,000−250 differences;
  - the 18 paired arm contrasts against kev-4b, including every per-seed value.

  `LEARNING_READOUT.json` reports 72/72 cells, no missing or extra cell, `n_dev [371]`, and cost
  totals equal to my sums.
- **Factual claims that hold.**
  - At 1,000 rows, `sweep2_only`/`kev-4b` has the best mean, +0.159 (SD 0.049).
  - All four `sweep2_only` means are at least 0 at 1,000 rows; the smallest is
    `qwen3.5-0.8b-base` at +0.002 (SD 0.122).
  - All four `pooled` means are below 0 at 1,000 rows.
  - Only `pooled`/`qwen3.5-0.8b-base` has a negative paired 1,000−250 change.
  - The record says it does not change `primary_kev` or the arms binding, calls itself a
    three-seed development diagnostic, and claims no interval or verdict. That framing is
    correct.
- **Description of the data, without interpretation:**
  - **Non-monotone curves.** Mean skill does not rise at every step in 4 of 8 arm/variant pairs:
    - pooled kev-4b and pooled qwen3.5-0.8b fall from 500 to 1,000;
    - sweep2_only kev-0.8b and qwen3.5-0.8b fall from 250 to 500.

    "Improve with rows for 7 of 8" is true only of the net paired 250→1,000 change.
  - **One seed drives the pooled kev-4b change.** Its +0.2445 change rests largely on one seed
    at 250 rows: SD 0.317 there, and seed 2's contrast is about +0.46 to +0.51 in all three
    pooled-250 comparisons, while seeds 0 and 1 are near 0 or negative. The pooled-250 contrast
    means of about +0.10 to +0.14 "vs kev-4b" carry the same seed effect.
  - **Variant ordering by point.** Comparing variants at the same arm and point:
    - sweep2_only is higher at 250 and 1,000 for all four arms;
    - at 500, pooled is higher for all four arms.
  - **The full-training point reverses the small-n ordering.** The exported full-fold selection
    holds the full-training point for the same metric, rates, seeds and 371-row dev roster
    (selection `score`):

    | Arm | pooled (1,904 rows) | sweep2_only (1,311 rows) | Higher |
    |---|---:|---:|---|
    | kev-4b | +0.147 | +0.075 | pooled |
    | kev-0.8b | +0.096 | +0.056 | pooled |
    | qwen3.5-4b | +0.118 | +0.009 | pooled |
    | qwen3.5-0.8b | −0.014 | −0.012 | sweep2_only, by 0.002 |

    sweep2_only/kev-4b is higher at 1,000 rows (+0.159) than at its full 1,311 rows (+0.075).
  - **Not like-for-like across variants.** A given row count is a different fraction of each
    variant's pool: 1,000 rows is 53% of pooled and 76% of sweep2_only.

  The readout states none of the last three points (MINOR-1).

**Result: PASS on values. Wording and context fall under MINOR-1.**

### 3. Manifests (fresh clone)

| Manifest | Result |
|---|---|
| `p4_phase2_learning_readout_20261207/MANIFEST.sha256` | 160/160; lists every file |
| `…/CELLS.sha256` | 144/144 |
| `p4_phase2_exports_20261207/MANIFEST.sha256` / `EXPORTS.sha256` | 120/120 / 94/94 |
| `p4_learning_fix_20261207/MANIFEST.sha256` and both `MANIFEST.relpaths.sha256` | 42/42; 5/5; 5/5 |
| Both host-absolute inner `MANIFEST.sha256` | fail by construction (`/data1/...` paths); superseded by the relpaths copies, as documented |
| `p4_phase2_relaunch_20261207` | launch manifest fails only on `./PREP.md`, as documented; `verify_post_erratum.sh` PASS |
| launch, STOP, grid-fix, hold and final-grid manifests | all pass |

No listed file is missing. The ignored names (`*.out`, `*.log`) are all committed, including the
readout's `captures/learning.log` (commit `c333f233`).

**Result: PASS.**

### 4. Learning tree seal

- `seal/SEAL_CELLS.sha256` has 1,872 unique relative paths and hashes to `0288f5e5…`, matching
  its `.sha256` companion and `SEAL_META.json`.
- It covers exactly 26 files per cell × 72. These are 25 files under `attempt-01/` (including
  `data/`, `stage_s/` checkpoints, `predictions.json` and the lease files) plus the cell's
  `fit.lock`.
- Every exported `complete.json` and `suites.json` hash equals its seal entry.
- `learning_attempt_dirs.txt` lists the 72 cell directories (NIT-3).
- The full verification run on Ada (1,872/1,872) is a host-side claim outside this review.

**Result: PASS.**

### 5. Costs

| Item | Value |
|---|---|
| 72 learning cells | 4.920795 step / 10.244899 held hours, my sums from the 72 `complete.json` |
| Two learning STOPs | 0 |
| Consolidated P.4 step | 82.824946 + 4.920795 = **87.745741** |
| Consolidated P.4 held | 117.778609 + 10.244899 = **≤128.023508**; the ≤ comes from the disclosed 0.60 diagnostics upper bound |
| Threshold | 255; it was not reached and no report is due |

**Result: PASS.**

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

1. **The headline says more than the data, and the readout leaves out the full-training point.**
   - `README.md` says "The curves improve with rows for 7 of 8 arm–variant pairs". The data show
     a positive net paired 250→1,000 change in 7 of 8 pairs with three seeds, but 4 of 8 pairs
     are not monotone across 250/500/1,000.
   - The pooled kev-4b change, and the pooled-250 contrasts against it, are dominated by one
     seed at 250 rows (SD 0.317).
   - The readout puts the sweep2_only > pooled pattern at 1,000 rows next to `primary_kev` but
     does not show the full-training point from the same selection file.
     - At full training counts, pooled is higher for kev-4b, kev-0.8b and qwen3.5-4b; it is
       essentially tied for qwen3.5-0.8b.
     - sweep2_only/kev-4b scores +0.159 at 1,000 rows but +0.075 at its full 1,311 rows.
     - At 500 rows pooled is higher for all four arms; at 250 and 1,000, sweep2_only is.
     - Row counts are different fractions of the two variants' pools.
   - Fix: reword the headline to "net paired 250→1,000 change positive in 7/8 (three seeds;
     non-monotone in 4/8)". Add the full-training point as a fourth column (from
     `selection/full/selection.json` `score`) and a one-line, uninterpreted note on the variant
     ordering by point. No value or binding changes.

### NIT

1. The learning cells' `published_main` spans three `main` commits: `b9a8c612`, `ef70aa72` and
   `042623a9`. All differences are in `docs/`. The readout does not list them. Add one line, as
   the grid record did.
2. The `PREP.md` erratum also rewrote the launch-time sentence in place. The launch-time text
   stays recoverable through the preserved `MANIFEST.sha256` hash and Git history. "The launch's
   actual basis is … the author's later ratification" should read "the launch was ratified by …":
   a later ratification is not the launch's basis.
3. The learning-fix record regenerated its `MANIFEST.sha256` in place, while the relaunch record
   kept the launch-time manifest and added a post-erratum one. Both are disclosed, but the two
   conventions differ. Also, `seal/learning_attempt_dirs.txt` lists cell directories (the seal
   includes each cell's `fit.lock`), not attempt directories, despite its name.

## What remains before the A5 artifacts bind into the arms-frozen record

1. Merge (a) and (b) after MINOR-1 is fixed. MINOR-1 is a wording and context edit only; no
   rerun or value change.
2. Local prepares `trackp_p4_arm_pin/` entries for each chosen fit from the reviewed exports:
   - `best_tree_sha256`, `temperature_sha256` and `data_sha256`, which equals the build
     `manifest_sha256` and is the `best_manifest.sha256` for the D.3b binding;
   - arm and base metadata, host-config and staged-weight digests;
   - the launch binding and the grid and learning seal hashes (`e702c1a2…`, `0288f5e5…`).

   This includes the primary `kev-4b/pooled` entry, calibrated on
   `full/pooled/kev-4b-lr0.0001-s0/attempt-02` under RETRY-A, and the two Qwen controls. Those
   entries need their own independent review.
3. The arms-freeze or stage decision record must state:
   - the secondary bin-token reporting scope;
   - the downstream `suite:autoresearch` leave-one-suite-out STOP (R1-BX-D8-CONFIRM-V31), with
     the two computable T1 suite folds kept;
   - that the learning curves are a secondary development diagnostic only.
4. The post-freeze test/evaluation release and the D.3b launch each still need their own
   authorization. Nothing reviewed here opens either.

FINAL VERDICT: ACCEPTED WITH MINORS @ c333f233d9b0cfbb6aaec09b5feba4d2f5885530
