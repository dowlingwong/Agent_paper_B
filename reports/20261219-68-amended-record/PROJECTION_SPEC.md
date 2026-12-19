# compute/20261219-68 addendum 4 — L1-only Mac-local projection specification

**Status:** prepared for Science scope review; **no real row, outcome, label, increment or
prediction content was opened in this preparation. No host access, scoring, tuning, release or
PLAN row is claimed.** Source main `66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91`; card
`tasks/compute/20261219-68-paperc-prior-reliability-by-phase.md` addendum 4 from
`origin/coord/coordinator` `3a8cc9a5a61fe2e7b321455e8ebd7e625c9055dd` (Science ruling
`reports/20261219-sci-packets/B68_SCIENCE_RULING.md`, case
`20261219-b-phase-prior-coverage`). Machine-readable inventory: `sources_manifest.json`,
`kev_fit_inventory.json` (SHA-256 of every source; row counts/field names only).

## 1. Scope

A hash-pinned, **Mac-local, L1-only** projection of the three held-out grouped folds of the
72-root/eight-task L1 roster. **No M1 rows, models, priors or predictions are substituted,
imputed or joined.** The projection must be built from the 27 declared files only after the
bound hashes verify; no host query or host CPU is used in this preparation.

The projection has one row per L1 proposal/descendant (5,055 rows across the three held-out
folds) and exposes only declared fields (§3). Scoring, mixture tuning and phase analysis remain
blocked until Science fixes scope/tuning support and a PLAN row exists.

## 2. Keys, eligibility and lineage

**Keys (all unique per projection row):**

| Key | Definition | Expected count / check |
|---|---|---|
| `task_key` | row `task` | 8 tasks, 9 roots each in roster; 3 roots per task per fold |
| `root_key` | row `root_id` (`<task>__s<seed>`) | 72 unique roots; 24 held-out roots per fold |
| `fold_key` | `fold` from `folds.json` keyed by `root_id` | 0/1/2; must equal role file fold and manifest fold |
| `descendant_key` | row `proposal_id` (`<campaign>:t<NNN>`, token unique row id) | 5,055 unique; no row duplicated across folds |
| `edit_key` | `sha256(json(["paperb_l1_edit/v1", task, canonical_edit_text]))` where canonical edit text comes from pinned main `a4_exposure_map.parse_prompt_opportunity` (`r1/c3/a4_exposure_map.py` sha `2c414f8f…`) on `prompt.payload`; exact-match key also `sha256(json(["paperb_l1_exact_edit/v1", task, active_config, edit_text]))` | deterministic; used only to identify repeated edits (no split by edit); cross-check published L1 reading counts: 2,141 rows, 1,101 distinct combinations, 306 combinations repeated; mismatch is STOP |
| `fold_role` | role in fold manifest: `heldout`, `sft`, `early_stop`, `calibration` | held-out row must be in `heldout.jsonl` of its fold; SFT/early/calibration roots disjoint from heldout roots |

`descendant_key` is the row/trial identity; `edit_key` is the edit identity shared across starts;
`root_key` is the start; a root's linked edit groups (`(incumbent_hash, candidate_hash)`) are in
the L1 audit manifest (`manifest.json` sha `8e7af9b1…`; 72 roots, 2,003 linked groups, 5,055
edits). **Row-level membership in a linked descendant group is not present in the materialized
fold rows** (`rows.jsonl` fields do not carry `incumbent_hash`/`candidate_hash`); root-level
lineage and the keys above are available, but a row-level linked-group join would require a
ledger replay or an additional released mapping. This is listed as a blocker for Science to
decide whether row-level group membership is required.

**Eligibility / endpoints:**

- Roster: 72 roots, 8 tasks, 3 folds, 24 held-out roots per fold. Held-out rows: fold 0 = 1,692
  (733 soft), fold 1 = 1,676 (693 soft), fold 2 = 1,687 (715 soft); total 5,055 rows, 2,141 soft
  labelled rows, 2,914 duplicate/unlabelled rows.
- Forecast/calibration endpoint: row has a valid 12-bin `soft` target and valid prior, history
  and frozen-Kev forecast vectors.
- Decision/utility endpoint: additionally `audit_measured == true` and finite audited
  `delta_label` from `increments.jsonl`, plus finite positive `sigma_node`, `sigma_cmp` and finite
  `delta_hat`. Missing increments/labels stay unsupported; they are counted and reported, never
  imputed, filled from M1, or silently dropped.
- No unavailable cell is imputed. Failures, agreements and unsupported cells are retained in
  coverage tables with reasons.

**Lineage checks:** fold root sets disjoint and equal to manifests; per-fold `sft`,
`early_stop`, `calibration` and `heldout` root sets pairwise disjoint; no held-out root in another
role of its fold; all 5,055 row `root_id`/`task` match `folds.json`; all 27 Kev fits are
out-of-fold (fit roles for fold f exclude fold f held-out roots); training_prior and history_only
are computed from SFT roots only (§MIXTURE_SPEC).

## 3. Projection row schema (fields to materialize)

Fields and sources: `proposal_id`, `root_id`, `task`, `source`, `memory_mode`, `noop`, `duplicate`
from role `heldout.jsonl`/`rows.jsonl`; `soft` (12-bin, validated finite nonnegative sum 1 within
1e-6) from `heldout.jsonl`; `audit_measured`, `label_kind` from `heldout.jsonl`; `delta_label`
(audited scalar increment; finite required for utility) from `increments.jsonl` joined 1:1 by
`proposal_id`/`root_id`/`task`; `delta_hat`, `sigma_node`, `sigma_cmp` from `heldout.jsonl`;
`features` (all 28 published feature names; the 7 history features are explicitly
`budget_frac_left`, `budget_index`, `keeps_so_far`, `trials_since_keep`, `recorded_gain_z`,
`memory_on`, `invalid_so_far`); `task_key`, `root_key`, `fold_key`, `descendant_key`, `edit_key`,
`exact_edit_key`; `prior_forecast` = `training_prior.predictions[proposal_id]` from
`baselines_fold{fold}.json`; `history_forecast` = `history_only.predictions[proposal_id]` from the
same fold file; `kev_forecast` = calibrated `probabilities` from each of the 27 fit
`heldout_predictions.jsonl` files (fixed setting(s), 3 seeds each; `probabilities_raw` retained
only for audit, selector uses calibrated `probabilities` normalized with `_dist12`);
`lineage_root` summary from the fold manifest/audit manifest (root fold, role, linked group
counts/hash, seed namespaces).

**Pre-action fields and original cap:**

- `pre_action_charged_runs` = `round(20 * (1 - features.budget_frac_left))`, with **W = 20
  worker runs per campaign** (trial backstop 40; W2 `R1-SEQ-BUDGET-FIELDS`; W2 STOP RULE
  `docs/r1/reports/W2_STOP_RULE_20261114.md`, `W2_BUDGET_FIELDS_20261109.md`).
- `remaining_budget_fraction` = `features.budget_frac_left`; `remaining_runs` = `20 - runs`;
  `prior_keeps` = `features.keeps_so_far`; `trials_since_keep` = `features.trials_since_keep`;
  `incumbent_quality` = `features.recorded_gain_z` = `(current_best_before − first_metric) /
  sigma_node` (pre-action; NaN/missing marked unsupported for quality summaries, never imputed);
  `pre_action_trial_index` = `features.budget_index`.
- **Conversion verification (exact, no floating phase boundaries):**
  1. require finite `budget_frac_left` in [0,1] and `x = 20*(1−f)` within `1e-9` of an integer
     `k ∈ {0,…,20}`; otherwise STOP;
  2. `u = k/20`;
  3. `budget_index` must be a positive integer and `k ≤ budget_index − 1` (skips/precheck rows
     consume trials but no runs, so trial index may exceed runs+1; proposal order is never used
     as runs spent);
  4. within each campaign key `(task, root_id, source, memory_mode)`, ordered by `budget_index`,
     `k` is nondecreasing; increments are 0 or 1 normally (verify reruns may add 2r; any jump >2
     is a STOP unless a released ledger reconciles it); final `k ≤ 20`;
  5. cross-check `k` against the released row-level worker-run rule (`row_worker_runs`: executed
     row 1, control-plane/precheck 0, verify `2r`) if a released decision/ledger column is
     supplied; no guess or imputation. `budget_index` is **not** used as the phase variable.
- Phase cuts: thirds (`k` early iff `3k<20`, middle iff `3k<40`, late iff `3k≥40`) and 25/75
  sensitivity (`4k<20` early, `4k<60` middle, `4k≥60` late); equality goes to the later bin.

## 4. Input inventory and host-only blockers

Complete inventory with SHA-256, path, location (Mac / Git commit / host), row counts and field
names is in `sources_manifest.json` (103 entries: 19 Git-readable, 1 Mac-local cleared folds
copy, 70 host-only, 13 Mac-local M1 files excluded from substitution) and `kev_fit_inventory.json`
(all 27 fits).

**Available on Mac without host work:**

- Git objects (Mac-readable via fetch from `origin/coord/compute`): `folds.json`
  (`88c52535…`), L1 audit `manifest.json` (`8e7af9b1…`), `counts.json` (`386132e5…`),
  `overlap.json` (`fc9b3f78…`); fold manifests (`594d2590…`, `f2474515…`, `ed2ce856…`);
  `fold_inputs_manifest.json` (`244b37ed…`); `materialization_manifest.json` (`3aecec1a…`);
  baselines `baselines_fold{0,1,2}.json` (`bf6d366c…`, `fa0ef912…`, `11ff5f76…`); selector
  metadata `attempt-03.json` (`3d50bb07…`); increments manifest `50c2376c…`; one committed Kev
  fit (`fold 0, lr=1e-5, seed 0`): `heldout_predictions.jsonl` `c79a84aa…` and `fit_report.json`
  `5c26da45…`.
- Mac local cleared copy of `folds.json` (`88c52535…`) at
  `local/.scratch/m1-card15-data/folds.json` and `.compute-supervisor/m1-20261216/folds.json`.
- Mac local M1/dev copies inventoried only (NOT used / no substitution): `dev.inputs.jsonl`
  `6e9f4355…` (181 rows), `dev.targets.jsonl` `2c68f5a2…` (181 rows), `train.targets.jsonl`
  `eaa243ce…` (757 rows), `pred-kev-4b-dev.jsonl` `429bdea0…` (181 rows), `m1_table_result.json`
  `5951185b…`.

**Blockers — host-only, no host work authorised under addendum 4:**

1. **Fold role rows:** `/work/dwong/paperb/kev_fold_inputs_v1/attempt-04/fold-{0,1,2}/`
   `sft.jsonl`, `early_stop.jsonl`, `calibration.jsonl`, `heldout.jsonl` (hashes `e51ea33e…`,
   `b7d2758e…`, `f5cd1e84…`, `8293b0fe…` / `9bfdbaec…`, `f740bce2…`, `fc724468…`, `8b86a0da…` /
   `3d20d14c…`, `2522519f…`, `6f2070ab…`, `7c2e3f3f…`); same hashes under TASL-7
   `/home/dowling/r1_tracks/pbc-20261217-26-selector-third/inputs/kev_fold_inputs_v1/attempt-04/`.
   `heldout.jsonl` carries the 5,055 rows/soft targets/features/prompts; **not committed, no Mac
   copy**. The materialized `/work/dwong/paperb/kev_fold_rows_v1/attempt-04/rows.jsonl`
   (`df74c4d3…`, 5,055 rows) is also host-only.
2. **Audited increments rows:** `/work/dwong/paperb/kev_fold_increments_v1/attempt-01/increments.jsonl`
   (`ab772e7b…`, 5,055 rows, 2,141 `with_increment`, fields `proposal_id`, `root_id`, `task`,
   `delta_label`, `label_kind`), same hash at TASL-7
   `/home/dowling/r1_tracks/pbc-20261217-26-selector-third/inputs/kev_fold_increments_v1/attempt-01/increments.jsonl`.
   Only the manifest (`d4ff65ae1` path `reports/20261216-18-increments-m1-evidence/increments_manifest.json`,
   `50c2376c…`) is committed; rows are host-only, no Mac copy. Utility/B/H/M/C cannot be formed
   without these rows.
3. **26 of 27 Kev out-of-fold predictions:** only `fold 0, lr=1e-5, seed 0` is committed. The
   other 26 `heldout_predictions.jsonl` and all 27 `fit_report.json` files are on **TASL-7**
   `/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit/runs/<run>/` and copied/verified 27/27
   on **deepthought** `/work/dwong/kev-fold-fits-20261217/runs/<run>/` (`COPY_STATUS = copied /
   27_runs_sha256_verified / 2026-12-17T04:12:48Z`, `COPY_SUMMARY.json` `d5acf358…`). Exact
   per-fit paths and SHA-256 are in `kev_fit_inventory.json` (from `attempt-03.json` loader);
   the frozen selector needs all 27 for 3 lr × 3 seeds × 3 folds.
4. **Row-level descendant linked-group membership** (see §2) is not in the published fold rows;
   root-level groups are available. If Science requires row-level membership, a ledger replay or
   an extra released mapping is needed.
5. **Disjoint source-root families for w tuning** (see `MIXTURE_SPEC.md`): the L1 fold bundle
   contains exactly 72 roots; no root is outside the 72 for phase scoring. Proposed split uses
   fold-0 held-out roots (24 roots, 733 labelled rows) for tuning and fold-1+fold-2 held-out
   roots (48 roots, 1,408 labelled rows) for mixture scoring; all 72 remain projected and
   join-checked. If all 72 must be scored for mixtures, fresh separately authorised source roots
   are required.

## 5. Join, provenance and missingness checks (run only after release)

1. Verify SHA-256 of every input against the hashes bound in the PLAN/stage record and
   `sources_manifest.json`; any mismatch is STOP (no partial read).
2. Verify `folds.json` = 72 roots, 8 tasks × 9 roots, 3 folds × 24 roots (3 per task), root ids
   unique; role manifests hash `594d2590/f2474515/ed2ce856`; `fold_inputs_manifest` `244b37ed`.
3. Verify held-out row counts 1,692/1,676/1,687 = 5,055, soft rows 733/693/715 = 2,141,
   unlabelled/duplicate 2,914; `proposal_id` unique; every row key (`task`, `root_id`, `fold`)
   matches roster; edit-key cross-check against published L1 reading (1,101 distinct exact
   combinations, 306 repeated) — mismatch STOP.
4. Join increments 1:1 by `proposal_id`/`root_id`/`task`: 5,055 rows, 2,141 `with_increment`,
   audit=2,141, divergent=0, inert=0, rule_noop=0; no missing/extra joins; any unjoined row
   retained as unsupported with reason.
5. Join the three fold baselines: prediction keys = the 2,141 soft rows for that fold;
   training_prior rows 733/693/715, history_only rows 733/693/715; `unavailable_no_soft`
   959/983/972; 12 bins each sum 1 within 1e-6; no baseline uses held-out information.
6. Join all 27 Kev fits: each fit matches its `fit_report.json` and `attempt-03.json`
   prediction/report SHA-256; each `heldout_predictions.jsonl` has 1,692/1,676/1,687 rows
   (same count as its fold heldout), root/task/fold agree, no duplicate `proposal_id`; all rows
   have calibrated `probabilities` 12 finite nonnegative sum 1 within 1e-6 (raw retained);
   3 lr × 3 seeds per fold; missing fit is STOP. Frozen selection uses `attempt-03` settings;
   no prediction is newly fitted or re-selected.
7. Verify phase-feature conversion and monotonicity (§3); report every missing field count and
   unsupported reason; no M1 values enter; no imputation; any ambiguity is STOP.
8. Output a projection manifest with input hashes, row/key/missingness counts and code SHA-256.
   No projection row is written until checks 1–7 pass.
