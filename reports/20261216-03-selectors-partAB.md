# local/20261216-03 parts A/B — P0 · Kev-Pred vs Kev-Decision outer selection (tier 1) — CODE + SYNTHETIC TESTS DELIVERED; B INVENTORY

for: coordinator / compute

## Stated before the work

- **Task ID.** `local/20261216-03` parts A and B (part C was delivered separately at `c46f957a8`;
  this branch is based on `origin/main` and adds only the selector module/tests). Queue order at
  `origin/coord/coordinator` `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5` puts `local/20261216-02`
  and `-04` ahead; `-04` waits for `local/20261216-01`'s actual support counts, so this independent
  code/synthetic part was started while the counts run is pending (card: "Start the code and synthetic
  tests now; real scoring needs local/20261216-01's folds").
- **Pause and holder.** Owner restart active in fetched `STATE.md`; holder names session
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`;
  `origin/coord/coordinator` `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`;
  `origin/coord/local` `25ec448d829fd63ec41ec39b79a726619043c54f`.
- **Next action stated before the work.** Implement the frozen two-selector development ranker with
  planted agree/differ synthetic tests, and answer the Kev out-of-fold prediction inventory without
  running a refit or touching real development scoring.

## Result (five lines)

- **Part A code + synthetic tests delivered on its own remote branch**, based on `origin/main`
  `bb4ab18d3`: `local-20261216-03-selectors` @
  `b9672e35d11cd745ada104b8de55fcd765a244cd` (tree `b1cdf3fb68c974336bdfb6c62d5698258de3836d`).
  Added `r1/c3/selector_ranking.py` sha256
  `3c69bbff1e7e201fd7e969114791a50f63f32dbd6b33a0d1df821555fa052078` and
  `r1/tests/test_selector_ranking.py` sha256
  `693c6c8c5f01f8415d278f34879a13fa31195d2b7e852970892515773f1a4f2a`. Advertised SHA verified;
  no existing file, PIN, PLAN row or branch changed; no local branch created.
- **Frozen selector specification in code (`FROZEN_SPEC`).** Price `0.1 sigma_node` per charged
  evaluation; verification access **none** for this offline development ranking (one charged
  evaluation per executed decision; no routine verification); decision rule = the frozen offline
  A5 rule layer: no-op forced inert/skip, duplicate forced skip, else `arms.prior_moments(P, sigma_node,
  tau_floor_z=0.15)` + `rules.decide` with `g=0.1*sigma_node` and `sigma_cmp` (`execute iff V* >= g`,
  `keep iff execute and delta_hat > t*`). Task scale = `sigma_node`; utility is
  `(retained_increment - 0.1*sigma_node*charged)/sigma_node`: skip known gain / 0 charged; run+keep
  `delta_label/sigma - 0.1`; run+discard `-0.1`; support requires `skip_known` for skip and
  `audit_measured` + finite `delta_label` for executed actions. Kev-Pred uses mean audited-soft-label
  RPS (lower is better; higher-is-better score = `-mean_rps`); Kev-Decision uses mean normalised
  utility. One candidate pool and the same prediction vector per candidate/row feed both criteria.
- **Averaging / output.** Equal rows within root, equal scored roots within task, tasks equally. The
  ranker returns per-fold (0/1/2) and overall scores, ordinal ranks with frozen tie rule (higher score
  within `1e-12` tied; deterministic score-desc/candidate-key-asc order), winners, Spearman of
  higher-is-better scores, winner stability across folds, paired selector switch directions/action
  pairs, signed value (agreements at zero difference; unsupported rows counted as unmeasured, never
  zero-imputed), coverage (rows/roots/tasks scored vs missing), and 2000-draw root-bootstrap 95%
  intervals within task conditional on fixed fits (`BOOTSTRAP_SEED=20261216`, PCG64). A missing
  audited label or unsupported action appears in coverage and never enters a score.
- **Part B inventory — no existing grouped-fold OOF Kev predictions.** Under the §4F grouped root
  folds (three folds per task, six other roots for fitting), **none** of the existing Kev predictions
  are out-of-fold: Phase-1 Kev (kev-0.8b/kev-4b) trained on sweep-1 P3 train and used sweep-1 P3 dev
  for early stopping/selection/calibration; P4 phase-2 full-grid Kev (bases kev-0.8b/kev-4b, variants
  pooled and sweep2_only, lr {1e-5, 3e-5, 1e-4}, seeds 0/1/2) trained on P3 train and used P3 dev for
  selection/calibration (their dev predictions are exposed, not OOF); the published phase-2 node/suite
  fold models are leave-one-node/suite-out, not within-task root-grouped folds, and are not cleared
  OOF forecasts for this selector comparison. No independent "step" grid exists beyond the P4
  row/learning points (250/500/1,000/full rows) and the fixed five-epoch planning cap. No refit was
  run.
- **Refit list (no refit yet; for a later authorized stage).** Refit per grouped fold f∈{0,1,2} on
  the six other roots per task from the card-01 fold file, with the fixed Kev recipe/base and
  learning-rate × seed candidate grid prelisted before ranking: for the primary Kev-4B pool, lr
  `{1e-5, 3e-5, 1e-4}` × seeds `{0,1,2}` = 9 settings × 3 folds = **27 fits** (and if both bases are
  retained, Kev-0.8B + Kev-4B = 54 fits); step budget fixed at the published five-epoch/full-rows
  training plan, or add preselected step/row points only before freeze. Published cost basis:
  P4 phase-2 grid 396 sealed cells used **82.693946 step GPU-h** (0.208823 step GPU-h/cell average)
  and the phase-2 fold planning estimate was **155.44 step GPU-h / 324 fold jobs** (0.479753
  step GPU-h/job). Indicative refit cost: 27 fits ≈ **5.64 step GPU-h** (7.05 with 25% allowance) or
  ≈ **12.95 step GPU-h** at the fold-planning rate (16.19 with 25%); 54 fits ≈ **11.28 step GPU-h**
  (14.10) or ≈ **25.91 step GPU-h** (32.38). These are published-rate estimates only, not a
  reservation or authorization; Compute must re-cost the actual roster/environment.
- **Tests / review.** Focused synthetic lane in the Python 3.14.5 / NumPy 2.5.5 / SciPy 1.18.1 /
  threadpoolctl 3.8.0 / pytest 9.2.0 venv:
  `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_selector_ranking.py` → **6 passed,
  0 failed** (0.88 s). Planted fixtures cover selectors agreeing with identical lexical-tie winners,
  selectors differing with execute switches and positive signed value, equal-task/root/row averaging,
  missing outcomes reported as coverage (never imputed zero, unranked when no support), deterministic
  tie rule, reproducible bootstrap intervals, no-op/duplicate rule layer and malformed inputs failing
  closed. Tier 1: no Science review/signature; real development scoring remains pending card-01
  folds and cleared candidate predictions.

## What remains / blockers

- **Card `local/20261216-03` A real development table:** blocked on the Compute run of
  `local/20261216-01` (grouped folds/counts) and on cleared candidate prediction vectors; once
  available, run `selector_ranking.rank_candidates` with the fold file, candidate pool and shared
  predictions, label the result exploratory and report per-fold/overall ranks, coverage, winners and
  switches. The planted tests already prove the two selectors can agree and differ.
- **Card `local/20261216-04`:** placed before A/B in STATE, but its stated precondition ("after
  local/20261216-01's support counts are out") is not met yet — Compute has not delivered the
  deepthought counts as of this report. It remains pending; do not start its real-data part until the
  counts are out.
- **Active jobs / changed blockers.** Local background job `bash-aed6dfde9b7a4881` is running the
  matched full suite for `local/20261216-02` at base `b517f2e6` in the base slot (fresh TMPDIR,
  Python 3.14.5 venv, thread limits); no remote job/submission/billing ID was created or changed.
  This is the only Local job active; the tip suite follows after the base suite completes.

## What happens next / state

- **Coordinator:** accept the technical code delivery; carry the branch until the real development
  table is produced after card-01 folds; no main publication requested by Local.
- **Local:** finish `local/20261216-02` full suites and report, then take the next ready card
  (`local/20261216-04` if counts are out, otherwise continue independent code work and keep it
  pending), then the A development table and `local/20261216-05` last. D.3c remains P2.
- **Slot state:** task slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213`
  is clean and detached at `b9672e35d11cd745ada104b8de55fcd765a244cd` after pushing this branch, no
  remote-data dependency; base slot is busy with the card-02 base suite; report slot is at the
  previous `coord/local` tip and now carries this report. No inherited temporary local name; no new
  local branch (20/20 maintained).
