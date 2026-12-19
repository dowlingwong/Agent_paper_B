# compute/20261219-68 addendum 4 — mixture, lineage and frozen-Kev specification

**Status:** proposed amended-record specification for Science scope review. No scoring, tuning,
host work, release or PLAN row is authorized here. Mac CPU only; `-63` first and untouched.

## 1. Forecasts and mixture

For each eligible aligned row with 12-bin probability vectors on the same bins (bin 0 = inert,
bins 1..11 ordered z bins), define before applying the frozen selector:

- `p_prior` = fold `training_prior.predictions[proposal_id]` from
  `baselines_fold{fold}.json`; `p_history` = fold `history_only.predictions[proposal_id]` from
  the same file; both retained as pure forecasts (`w=1`, `w=0`).
- `p_kev` = calibrated `probabilities` from the 27 Kev fold fits (normalized with the frozen
  `_dist12` rule; `probabilities_raw` retained for audit only).
- **Constant mixture:** `p_mix(w) = w p_prior + (1-w) p_history` on the same 12 bins,
  **mixed before** the frozen selector/decision layer at price 0.1 σ_node per charged run.
- **Decaying mixture:** `p_decay(u) = (1-u) p_prior + u p_history`, i.e. `w = 1-u` where `u` is
  the pre-action fraction of the original cap spent (`u = charged runs spent / 20`; see
  `ANALYSIS_SPEC.md`). At `u=0` prior weight is 1; at `u=1` history weight is 1.
- All vectors must be finite nonnegative and sum to 1 within 1e-6; invalid vector is STOP.
- Both pure forecasts and Kev are retained in every table and comparison; no method is dropped
  for an unavailable cell (counted unsupported).

## 2. Kev selection frozen before phase scoring

- The selector third run (`coord/compute` `62d73b3cf`,
  `reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json`,
  sha `3d50bb07…`) was run on all 27 fits before this phase work. It selected
  **Kev-Decision = `lr=0.0001`** and **Kev-Pred = `lr=3e-05`** (same_setting=false). Those
  settings are **frozen before any phase scoring**; no setting, seed or calibration is
  re-selected on phase rows.
- Primary Kev forecast for phase diagnostics: **Kev-Decision-selected `lr=0.0001`** (same
  price 0.1 σ_node and same decision rule as the frozen selector); secondary retained forecast:
  **Kev-Pred-selected `lr=3e-05`**. Seeds 0,1,2 are frozen replicates from the 3×3×3 grid; per-seed
  outputs and seed-averaged outputs are both retained (actions per seed, paired across seeds;
  no post hoc seed choice). All 27 fit files are required for the frozen verification (only 1/27
  is committed; 26 host-only — see `kev_fit_inventory.json`).
- Verified selector facts: 2,141 common-support rows; 72 roots (9 per task); 27 fits; calibrated
  probabilities; `attempt-03` prediction/report hashes; no retraining, no new temperature.

## 3. Constant-w tuning on disjoint source-root families

The L1 fold bundle contains exactly 72 roots (3 folds × 24 roots; 9 roots per task). All 72 are
used as held-out roots across the three folds, so **no root in the bundle is disjoint from all
72 if all 72 are scored as mixtures**. To satisfy “one constant `w` selected on separately
authorised, disjoint source-root families”, the amended record proposes:

- **Tuning source-root family:** fold-0 held-out roots — 24 roots, 8 tasks × 3 roots/task,
  **733 labelled rows** (`baselines_fold0` / fold-0 `heldout.jsonl`). This family is disjoint by
  `root_id`, start and descendants from the scoring families.
- **Scoring source-root families:** fold-1 and fold-2 held-out roots — 48 roots, 8 tasks × 6
  roots/task, **1,408 labelled rows** (693 + 715). Mixture constant-vs-decay comparison and
  mixture phase metrics use only these disjoint roots.
- All 72 roots / 5,055 rows / 2,141 soft rows remain projected and join-checked (§PROJECTION_SPEC).
  Pure forecasts (task prior, History-only, Kev) may be reported on the full 72 roots and on the
  disjoint 48-root scoring families; the mixture comparison is restricted to the disjoint
  families so tuning is not recycled into scoring. **If Science requires all 72 roots for mixture
  scoring, fresh separately authorised source roots are required; that is an unmet binding
  condition, not something to work around.**

**Pinned tuning rule:**

- **Population:** the 733 labelled rows of the fold-0 tuning family only; no scoring-family rows
  enter `w` selection; no outcomes/increments from other roots enter.
- **Objective:** minimize the **task-equal mean RPS** of `p_mix(w)` against the soft label on
  tuning rows. RPS is the repository metric (`0.5*(Brier_0 + (1-y_0)*ordinal_RPS)`).
- **Weighting:** equal rows within a root, equal roots within a task, tasks equally (same as
  §4F aggregation); tuning roots = 24 (3/task).
- **Search grid:** `w ∈ {0.00, 0.05, 0.10, …, 1.00}` (21 values, exact fractions `i/20`).
  All pure forecasts are retained; the grid includes both endpoints.
- **Tie rule:** values within `1e-12` of the minimum are tied; ties are broken by **smaller
  `w`** (more History-only weight; conservative for the prior). No other tie-break.
- **Selection result frozen:** once chosen on the tuning family, the single constant `w` is
  frozen before any phase metric or mixture comparison is computed; it is not re-tuned by phase,
  task, fold or outcome, and no sensitivity by re-tuning is reported as primary (any descriptive
  alternate grid would be labelled post hoc and cannot replace the frozen `w`).
- **Decaying comparator:** `w = 1-u` with per-row `u = charged runs spent before action / 20`
  from pre-action `budget_frac_left`; same selector, price and actions.
- **Comparison:** constant `w` vs `w=1-u` with paired RPS and decision metrics on identical
  scoring rows, paired root bootstrap; pure forecasts and Kev retained as comparators.

## 4. §4F lineage, training-only priors, past-only history

Verification checks (run on released projection; hashes in `sources_manifest.json`):

- **Training-only task prior:** per-task mean soft target over **SFT roots only** (fold
  manifests: 32 SFT roots/fold, 8 tasks × 4 roots; `training_prior.predictions` 733/693/715 rows).
  Held-out, early-stop and calibration roots never enter the prior. Verify SFT root sets are
  disjoint from held-out roots; per-task prior vector constant across its rows; prediction keys
  equal the soft held-out keys; task priors count 8 per fold; no held-out row/label is read into
  `training_prior`.
- **Past-only History-only baseline:** uses only the seven pre-action history features
  (`budget_frac_left`, `budget_index`, `keeps_so_far`, `trials_since_keep`, `recorded_gain_z`,
  `memory_on`, `invalid_so_far`), standardized on SFT roots only (population SD; constant/missing
  columns 0), `k=min(20,n)` nearest SFT rows by squared Euclidean distance with tie by
  `proposal_id`, predicts `(sum neighbor soft + 10*T)/(k+10)` normalized, with `T` the SFT task
  prior. It must not use current edit, edit class, candidate, forecast, held-out label, future
  row or any outcome field. Verify features list exactly; `unavailable_no_soft` 959/983/972;
  predictions 733/693/715; no current-edit feature in the history baseline code/rule.
- **Fold lineage:** `folds_sha256 = 88c52535…`, fold manifests `594d2590/f2474515/ed2ce856`,
  `fold_inputs_manifest` `244b37ed…`; inner role rule deterministic by SHA-256 of
  `paperb_kev_fold_inner/v1:<root>`; held-out roots 24/fold (3/task); fit roles disjoint; all 27
  Kev fits trained on their fold's SFT/early/calibration roots only and predict held-out; no
  held-out root in fit files.
- **Kev selection frozen:** settings from `attempt-03` as §2; no new model fitting, selection or
  calibration on phase rows; verify all 27 fit/prediction/report hashes and per-fold held-out
  root/role separation before any phase metric.
- **M1 exclusion:** no M1 model, row, prior or prediction is joined or substituted; Mac local
  M1 files are inventoried only in `sources_manifest.json` under `mac_local_excluded_m1`.
