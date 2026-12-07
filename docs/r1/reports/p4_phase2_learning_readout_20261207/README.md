# P.4 phase-2 learning curves — sanitized readout and tree seal (compute/20261207-06 item 5)

**Task ID.** `compute/20261207-06` (P.4 phase-2 exports/seals; item 5, the learning readout).
**Base.** `origin/main` `042623a94` (merged exports + recheck `ACCEPTED WITH MINORS`), plus the
unmerged `compute/20261207-06-p4-minors` follow-up `9080486a3` (post-erratum manifest, MINOR-B).
Queue `origin/coord/coordinator` `386a6349b`.
**Run.** Ada (`ucrtasl`, user `zli538`), run root `/data1/zli538/paperb_p4_phase2_20261206`,
output root `out/trackp-p4-p2-a5-20261206-a`.
**Status.** Delivered for independent review; not merged.

## Result (five lines)

- **72/72 cells sealed.** 2 data variants × 4 arms × 3 row points (250/500/1,000) × 3 seeds;
  `complete.json` 72, `suites.json` 72, no missing or extra cell, dev roster `n_dev = 371` for
  every cell; 0 fit failures in the completed relaunch (the only two STOP lines predate it).
- **The net paired 250→1,000 change is positive in 7 of 8 arm–variant pairs (three seeds;
  non-monotone in 4 of 8).** At 1,000 rows the best mean dev `rps_skill` is
  `sweep2_only`/`kev-4b` **+0.159** (sd 0.049 across seeds); all four `sweep2_only` arms are
  ≥ 0, while every `pooled` arm is still < 0 at 1,000 rows (best `kev-0.8b` −0.020,
  sd 0.039). Positive = better than the task-mean reference.
- **The full-training point reverses the small-n ordering.** From the same selection file
  (`selection/full/selection.json`, `score`): `pooled` is higher for `kev-4b` (+0.147 vs
  +0.075), `kev-0.8b` (+0.096 vs +0.056) and `qwen3.5-4b` (+0.118 vs +0.009), and essentially
  tied for `qwen3.5-0.8b` (−0.014 vs −0.012). A row count is not like-for-like across the two
  variants: 1,000 rows is 53 % of `pooled` (1,904 rows) but 76 % of `sweep2_only` (1,311).
- **Cost.** The 72 learning cells used **4.920795 step / 10.244899 held device-h**; the
  consolidated P.4 stage total is **87.7457 step / ≤128.0235 held device-h**, still far below
  the 255 GPU-h reporting threshold.
- **Seal.** 1,872 files / 25,861,390,974 bytes over the 72 learning attempt dirs; manifest
  sha256 `0288f5e5…`; `sha256sum -c` **1,872/1,872 PASS** from the output root on Ada.
- **No test or evaluation value was read.** Only aggregate dev scores and counts are exported;
  this is a three-seed development diagnostic, not a confirmatory test, and no interval or
  verdict is claimed.

## Readout

Source table: [`LEARNING_READOUT.md`](LEARNING_READOUT.md); machine-readable:
[`LEARNING_READOUT.json`](LEARNING_READOUT.json) (72 per-cell records, point means, paired
row-count and paired arm contrasts). Mean aggregate dev `rps_skill` over seeds 0–2 (sd in
parentheses), positive = better than the task-mean reference:

| variant | arm | 250 | 500 | 1,000 | full | paired 1,000 − 250 |
|---|---|---:|---:|---:|---:|---:|
| pooled | kev-0.8b | −0.150 (0.020) | −0.059 (0.010) | −0.020 (0.039) | +0.096 | +0.1293 |
| pooled | kev-4b | −0.281 (0.317) | −0.009 (0.048) | −0.037 (0.129) | +0.147 | +0.2445 |
| pooled | qwen3.5-0.8b-base | −0.145 (0.032) | −0.127 (0.022) | −0.191 (0.128) | −0.014 | −0.0455 |
| pooled | qwen3.5-4b-base | −0.179 (0.041) | −0.111 (0.097) | −0.077 (0.177) | +0.118 | +0.1014 |
| sweep2_only | kev-0.8b | −0.067 (0.043) | −0.079 (0.066) | +0.038 (0.065) | +0.056 | +0.1056 |
| sweep2_only | kev-4b | −0.088 (0.063) | −0.023 (0.048) | **+0.159 (0.049)** | +0.075 | +0.2471 |
| sweep2_only | qwen3.5-0.8b-base | −0.110 (0.022) | −0.134 (0.031) | +0.002 (0.122) | −0.012 | +0.1115 |
| sweep2_only | qwen3.5-4b-base | −0.143 (0.103) | −0.139 (0.089) | +0.041 (0.136) | +0.009 | +0.1831 |

`full` is the full-fold selection `score` (same metric, rates, seeds and 371-row dev roster),
not one of the 250/500/1,000-row cells; it is read from
`p4_phase2_exports_20261207/selection/full/selection.json` (`4fa03146…`). The four
250/500/1,000-row points are the 72 learning cells. Two descriptions that the earlier
headline did not carry: the `pooled`/`kev-4b` +0.2445 change rests largely on one seed at
250 rows (SD 0.317 there; seeds 0 and 1 are near 0 or negative), and the variant ordering by
point is not constant — `sweep2_only` is higher at 250 and 1,000 rows for all four arms,
`pooled` at 500. `published_main` in the 72 cells spans `b9a8c612` (27 cells), `ef70aa72`
(21) and `042623a9` (24); the differences between them are confined to `docs/`.

The only non-improving arm–variant from 250 to 1,000 rows is `pooled`/`qwen3.5-0.8b-base`
(−0.0455). The exported grid's `primary_kev` is `kev-4b`/`pooled`; `sweep2_only` is not the
selected variant. This record does **not** propose an arm-selection change, and the reviewed
arms-freeze binding is unchanged.

## Method

1. `stage_cells_20261207.sh` copied only `complete.json` and `suites.json` from each of the 72
   attempt-01 dirs into `cells/`, then wrote `CELLS.sha256` (144 entries, all verify).
2. `build_readout.py` asserts the declared 72-cell set (no missing, no extra), that each cell's
   `variant`/`arm`/`seed` match its directory, and that `learning_rows` matches the point. It
   reads only `aggregate.rps_skill`, `n_train`, `n_dev`, `missing`, the two lease costs, the
   best-tree/prediction hashes and the launch binding — no proposal-level, label or evaluation
   value. The `full` table column is transcribed from the already-exported
   `selection/full/selection.json` `score` (same metric, rates, seeds and dev roster); it is not
   one of the 72 learning cells, and no cell value or seal entry depends on it.
3. `seal/tree_seal_learning_20261207.sh` hashed every file under the 72 attempt dirs with
   `sha256sum`, relative paths, then verified the full manifest on Ada. The two pre-relaunch
   STOP scenes are outside this seal and are preserved under their own record
   (`p4_learning_fix_20261207`).

## Cost

| Stage | Step GPU-h | Held device-h | Basis |
|---|---:|---:|---|
| Grid, 396 sealed cells | 82.693946 | 116.968017 | `p4_phase2_exports_20261207/EXPORTS.md` §5 |
| Seven stopped `attempt-01` leases | 0 | 0.000806 | relaunch receipts |
| Grid-fix smoke (off-roster) | 0.131 | 0.209686 | grid-fix record |
| STOP/driver diagnostics (6 Dec) | 0 | 0.000100 + ≤0.60 | `EXPORTS.md` §5 upper bound |
| Two learning STOPs (18:21Z, 18:32Z) | 0 | 0 | no fit started |
| **Learning cells, 72/72** | **4.920795** | **10.244899** | sum of the 72 `complete.json` lease records |
| **Total P.4 phase 2** | **87.7457** | **≤128.0235** | vs the 255 GPU-h threshold |

The learning stage ran from `18:33:40Z` to `DONE 20:48:26Z`; the two pre-fit STOPs were
`18:21:23Z` and `18:32:39Z` (missing `pooled` selection in the top-level driver path; fixed
host-side, 0 fits). `learning-failures.txt` contains only those two lines; 72/72 completed at
attempt-01 with no fit failure. At `DONE` the detached Gemma context waiter was released; it
then STOPped at its first baseline on a cgroup-join permission error (separate record
`gemma_context_stop_20261207`), so this record is not a Gemma result.

## Evidence and checks

| Item | Value |
|---|---|
| Cells | 72 dirs, 72 `complete.json`, 72 `suites.json`; `n_dev = 371`; 0 missing / 0 extra |
| `CELLS.sha256` | 144/144 `sha256sum -c` OK; sha256 `5962338d231b149f5ab70ac70928382cd9dfe2248df49124b3c203d489504d23` |
| `LEARNING_READOUT.json` | sha256 `b5afe63a4ef76491cd516dfe32fdcc147332b96d9d43171f8048cb549d9dc758` (adds the `full_training` block; all 72 cell values unchanged) |
| `LEARNING_READOUT.md` | sha256 `e6127fef0fa3f474228984c99668cbb5dfee0218905e2dd7d7e1e0bae041cbea` |
| Learning tree | 1,872 files / 25,861,390,974 bytes / 72 attempt dirs |
| `seal/SEAL_CELLS.sha256` | 1,872 entries; sha256 `0288f5e5590f88c385ea2da8847a968e2acd305b9deeeaec65b8f75c9f959a93` |
| Seal verification | `sha256sum -c` on Ada from `out/trackp-p4-p2-a5-20261206-a`: rc 0, 1,872 OK / 0 FAILED |
| `seal/SEAL_META.json` | counts, bytes, roots, start/finish times, manifest hash |
| Record `MANIFEST.sha256` | every committed file except itself; verify from this directory |

Verify locally:

```bash
cd docs/r1/reports/p4_phase2_learning_readout_20261207
sha256sum -c CELLS.sha256          # 144/144
sha256sum -c MANIFEST.sha256       # all record files
```

The tree seal is verified on Ada (it names paths under the run's output root, not this record):

```bash
cd /data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a
sha256sum -c /path/to/this/record/seal/SEAL_CELLS.sha256
```

## Review verdict

**ACCEPTED WITH MINORS** by the independent recheck `review-20261207-p4-learning` @ `a153c873`
(`docs/r1/reviews/P4_PHASE2_LEARNING_READOUT_REVIEW_20261207.md`): all 72 values recompute from
the exported aggregates, every manifest verifies, the seal is consistent and the costs
reconcile. The review's MINOR-1 (wording and missing full-training point) and NIT-1
(`published_main` commits) are applied in this follow-up commit; no cell value, binding or seal
changed. NIT-2 (reword the `PREP.md` erratum sentence) is deliberately **not** applied here:
editing `PREP.md` again would make the preserved launch-time `MANIFEST.sha256` fail on a second
file and would require relaxing the relaunch record's precisely reviewed "only `PREP.md` may
mismatch" invariant. The wording correction is recorded here instead: the launch was **ratified
by** the author's 7 Dec disposition (`R1-P4-PHASE2-RETRY-A`, `b9a8c612`) after the coordinator
corrected the misquoted proposed reply; the later ratification is not the launch's
contemporaneous basis.

## What happens next

1. Coordinator: recheck/merge this follow-up with the review (`a153c873`); Local prepares the
   `trackp_p4_arm_pin/` entries as already carded.
2. If the readout is accepted, it stays a secondary development diagnostic; it does not by
   itself change `primary_kev`, the calibration, the arms-freeze bindings or the D.3b launch
   conditions.
3. No further learning cell is queued; the run tree is complete at 72/72 and must not be
   relaunched. The detached Gemma STOP scene is preserved for its own fix card.

## Decided alone

Applied MINOR-1 as a wording/context change without touching any of the 72 cell values or the
seal: narrowed the headline to the net paired 250→1,000 change, added the full-training column
from the already-exported full-fold selection, and added the one-seed and variant-ordering
descriptions. Declined NIT-2 because a further `PREP.md` edit would break the relaunch record's
reviewed single-mismatch invariant; recorded the corrected wording here instead. Read the 72
aggregate cell records and sealed the whole learning tree, rather than reporting partial cells
while the last three lane-1 fits were still queued; kept the two pre-fit STOP scenes out of this
seal and out of the cell count; used the existing grid/export cost table and added the learning
stage's exact lease sums; and explicitly declined to turn the three-seed curves into an
arm-selection recommendation. No signed binding, budget, cap, seed, host rule or grid result
changed.
