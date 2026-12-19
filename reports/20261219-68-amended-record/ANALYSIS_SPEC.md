# compute/20261219-68 addendum 4 — analysis specification, code, schema and limits

**Status:** specification and synthetic-tested analysis code only. **No scoring, real data
read, tuning, host work, release or PLAN row** is authorized by this record; no file on a B host
was read for -68.

## 1. Phase variable

- `u = charged worker runs already spent before the action / 20` (original worker-run cap
  **W = 20**; trial backstop 40; W2 `R1-SEQ-BUDGET-FIELDS`, `W2_STOP_RULE_20261114.md`,
  `W2_BUDGET_FIELDS_20261109.md`).
- From row features: `budget_frac_left = 1 − worker_runs_used/20`, so
  `charged_runs_spent = round(20 * (1 − budget_frac_left))`, `u = spent/20`.
- **Verification:** finite `budget_frac_left ∈ [0,1]`; `20*(1−f)` within `1e-9` of integer
  `k∈{0..20}`; `budget_index` positive integer and `k ≤ budget_index−1`; within each campaign
  `(task, root_id, source, memory_mode)` ordered by `budget_index`, `k` nondecreasing with
  jumps 0/1 normally (verify rerun 2r; jump >2 STOP unless reconciled by released ledger);
  final `k ≤ 20`; cross-check against `row_worker_runs` if a released decision column is
  supplied. **Proposal/trial index is never used as runs spent.** Any ambiguity/non-integer is
  STOP.
- Pre-action state reported: `remaining_budget` (`budget_frac_left`), `remaining_runs=20−k`,
  `prior_keeps=features.keeps_so_far`, `trials_since_keep`, `incumbent_quality=
  features.recorded_gain_z` (pre-action current-best vs first metric in σ_node units; missing/NaN
  marked unsupported, never imputed), `pre_action_trial_index=budget_index`.
- **Cut points (fixed before scoring):**
  - Primary thirds: `early` if `3k < 20` (`u<1/3`), `middle` if `20 ≤ 3k < 40`
    (`1/3≤u<2/3`), `late` if `3k ≥ 40` (`u≥2/3`); boundaries to the later bin.
  - Sensitivity 25%/75%: `early` if `4k < 20` (`u<1/4`), `middle` if `20 ≤ 4k < 60`
    (`1/4≤u<3/4`), `late` if `4k ≥ 60` (`u≥3/4`); boundaries to the later bin.
  - Integer comparisons only (no float boundary ambiguity).

## 2. Frozen decision layer and scale

- Same `r1/c3/selector_ranking.py` rule (sha `2654d81d…`), `arms.py` (`4af42c43…`),
  `rules.py` (`308926c9…`), `labels.py` (`8f2d5569…`), `metrics.py` (`3c361096…`):
  no-op → inert/skip; duplicate → skip; otherwise prior moments on 12 bins
  (`tau_floor_z=0.15`), `g=0.1*sigma_node`, `sigma_cmp`; execute iff `V* >= g`; keep iff
  execute and `delta_hat > t*`; actions `skip` / `run_discard` / `run_keep`.
- Price fixed at `0.1 σ_node` per charged run; no retraining/calibration on phase rows.
- Local scale: `d_z = delta_label / sigma_node` (common task scale); raw `delta_label` units also
  reported. Per-row cost `c_z = 0.1 * 1[action != skip]`;
  `B = Σ_keep [d_z]_+`, `H = Σ_keep [-d_z]_+`, `M = Σ_discard [d_z]_+`,
  `C = 0.1 * charged_runs`, `U = B − H − C` (missed gain `M` describes the alternative and is
  never subtracted again). Raw-unit B/H/M/C/U reported alongside; identity `U = B−H−C` checked
  with residual 0 (floating tolerance 1e-9).
- Directional changes: paired action counts and switches for each forecast vs History-only and
  constant mixture vs `w=1-u`: execute 0→1 / 1→0 (skip↔run), keep 0→1 / 1→0
  (run_discard↔run_keep), agreements, action pair counts.

## 3. Endpoints, weighting and uncertainty

- **Aggregation:** equal rows within a root, equal roots within a task, tasks equally (eight
  tasks); report per-task counts/means and data-derived root counts. Task-equal means are
  primary; unweighted row sums/counts also retained.
- **Endpoint denominators:**
  - Phase coverage table: rows, roots, tasks, soft rows, known-increment rows, unsupported rows
    per phase (thirds and 25/75), from the 5,055 projected rows and 2,141 soft rows.
  - Forecast RPS/calibration: rows with valid 12-bin soft and all compared forecasts;
    unsupported/missing rows counted by reason, never imputed; pure forecasts reported on full
    72 roots and on the disjoint 48-root mixture scoring families.
  - Decision/B/H/M/C/U: rows with valid soft + known audited increment (`audit_measured` true,
    finite `delta_label`), finite positive `sigma_node`/`sigma_cmp`, finite `delta_hat` and the
    comparison forecast; denominator stated per phase and forecast.
  - Agreements, failures (missing/invalid/failed joins) and unsupported cells retained in
    counts/tables, not silently dropped.
- **Metrics:**
  1. paired RPS (per-row `RPS(method) − RPS(History-only)`; also pure forecasts pairwise),
     task-equal mean; reliability calibration on soft labels: predicted vs observed positive
     frequency (`P(Δ>0) = Σ_{b=7}^{11} p_b + 0.5 p_6`) and no-effect frequency (`p_0`), with
     10 equal-width bands, counts, mean predicted/observed, absolute gap and ECE all bins;
  2. paired execute/keep changes by direction vs History-only, and constant mixture vs decay;
  3. benefit `B`, harm `H`, missed gain `M`, local utility `U=B−H−C`, charged-run count `C`,
     execute/keep rates, raw and σ_node-scaled;
  4. phase coverage, endpoint denominators, prior keeps and incumbent quality summaries per
     phase (descriptive, missing marked).
- **Overlapping-root sensitivity:** report roots contributing eligible rows to more than one
  phase (root×phase matrix); report paired phase contrasts restricted to roots present in both
  compared phases (early vs late), with root counts; all roots remain in the primary phase
  table. Composition changes with stopping are disclosed; no causal/time/terminal claim.
- **Paired root resampling within task with descendants together:** resample whole `root_id`
  clusters within each task with replacement (all rows/descendants of a sampled root move
  together; same sampled roots for both methods in a paired contrast), equal task weights
  after task means, **2,000 draws, seed 20261219**, `python random.Random` (MT19937), 95% linear
  percentile interval; conditional on fixed fits, predictions, forecasts and projection. Report
  root counts per task, draws, seed, generator. No selection/multiplicity adjustment; earlier
  L1/M1 and selector results were exposed (development diagnosis only).

## 4. Outputs schema and code

- **Analysis code:** `phase_prior_analysis.py` (pure stdlib; SHA-256 appended to the report)
  implements validation, `budget_frac_left→runs` conversion, exact phase cuts, frozen decision
  layer, RPS/reliability, B/H/M/C/U, directional changes, constant-w selection on disjoint
  tuning roots, task-equal aggregation, paired root bootstrap, overlapping-root sensitivity and
  the full `analyze(rows, forecast_vectors, tuning_root_keys)` output builder. Companion
  `projection_checks.py` (SHA-256 appended) implements keys/edit keys, join/count checks,
  budget conversion checks and missingness report.
- **Tests:** `test_synthetic_68.py` — **70 synthetic checks, 0 failed** (synthetic rows only;
  no real outcome/label/increment/prediction read; CPU 0.15 s on the Mac; result in
  `synthetic_test_result.json`). Covers phase boundaries at exact 1/3,2/3,1/4,3/4 (later bin),
  invalid conversions STOP, mixture normalization, RPS identities, frozen-action noop/duplicate
  skip and valid actions, aggregation, deterministic paired bootstrap, calibration table,
  B/H/M/C/U identity, directional counts, constant-w selection and tie rule, full analysis
  output, key/edit-key determinism, full 5,055-row synthetic join counts, STOP on a short rows
  file, phase-conversion monotonicity and missingness reporting.
- **Outputs schema:** `outputs_schema.json` (`$id: paperb_phase_prior_analysis/v1`), matching
  `analyze()` fields: schema/task/settings, phase_coverage (thirds/quarters), forecasts per
  method (actions, rps_all, thirds/quarters phase results with rps, calibration tables,
  decisions per-row/counts/metrics), comparisons (paired RPS, directional changes,
  bootstrap_all, bootstrap_by_phase, overlapping_root_sensitivity, mixture constant vs decay),
  w_selection (chosen_w, objective, grid, tie tolerance/rule, tied_w, best_score, grid_scores,
  tuning rows/roots).
- **Constant-w selector:** grid `i/20` (21 values), objective minimum task-equal mean RPS on
  tuning family, tie tolerance `1e-12`, smaller `w` tie-break; output includes full grid table.

## 5. Mac CPU cap, retries, evidence and STOPs

- **Resource:** Mac CPU only (no B GPU/CPU, no host session, no remote job); **hard cap 10
  CPU-minutes** for one scoring run after release (measured synthetic build/test CPU 0.15 s;
  prior Paper C runs 52 s/147 s; no scoring run yet). No CPU-admission rule applies (no shared
  host). Record wall/CPU time, command, Python version, code/schema/input hashes.
- **Attempts/retries:** one scoring attempt; **one retry allowed only** for an infrastructure
  failure that occurs before any output file is written (new output path, prior attempt kept,
  failure recorded); never retry a semantic/STOP failure; no resubmission on uncertainty.
- **STOP conditions (fail closed, preserve scene, report):** input hash mismatch; any required
  host-only/unreleased file or unauthorised host access needed; missing/duplicate/mismatched
  row, root, fold, task, key or count; ambiguous `budget_frac_left` conversion or cap; invalid
  12-bin vector; missing required forecast/soft/increment for a declared endpoint after coverage
  accounting; M1 substitution or imputation; need to open a file outside the declared
  projection inputs; CPU cap reached; any ambiguity in phase cut, price, rule, weighting,
  bootstrap or denominator. Earlier STOPs, exposed L1/M1/selector results and closed reads are
  preserved.
- **Evidence retention:** code, tests, schema, input manifest, projection manifest, outputs,
  logs, hashes, timings, retries and STOPs retained under `reports/` on `coord/compute` and
  published only under the applicable Science scope/PLAN row; no protected read/release implied.
