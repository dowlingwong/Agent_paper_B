# compute/20261219-68 — Paper B prior reliability by phase: coverage check (tier 1)

for: coordinator / science · 19 Dec 2026 · **STOP at Step 0: needed per-decision records are not released or covered; no phase computation run**

## Task, base and next action

- **Task ID.** `compute/20261219-68` (P1, Paper B per addendum 1; Mac CPU only; tier 1).
  Card `tasks/compute/20261219-68-paperc-prior-reliability-by-phase.md` from fetched
  `origin/coord/coordinator` **`06d3e0c769be7d7f2484bbed18c58a8f55ecb910`** (addendum 1 read:
  card is Paper B P1, no price changed; compare task prior vs Kev vs History-only under the
  same fixed price and decision rule, per phase: RPS, calibration reliability table, execute
  and keep rates, utility). Authority/changed inputs: `origin/main`
  **`36bf9ed9e7091449a436b42dcdff83ed3a423636`**, `canon/SCIENTIFIC_AUTHORITY.md`,
  `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` §4F/§4H, and the released records
  listed below.
- **Pause and holder checked first and again before delivery.** Owner pause marker
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING
  under the 16 Dec owner restart. No pause or holder blocker.
- **Next action stated before work.** Do Step 0 only: inventory which released or permitted
  records can answer phase-wise task prior vs Kev vs History-only comparison (phase per
  decision, prior prediction, realised outcome, price), with commit and path and coverage
  status. If any needed record is not released, stop and report the coverage table; do not
  read unreleased host records, open a host session or run a remote job. `-63` stays first.
- **Result of Step 0.** **Coverage is incomplete → STOP at Step 0.** No phase-wise
  computation was run; no uncommitted host data was opened; no new collection, canonical edit,
  release, protected read, host session or remote job. `-68` remains pending for Coordinator /
  Science coverage decision; `-69` (independent Mac-CPU Paper C design) is next.

## Coverage table

**Candidate populations examined** (both are cleared development data from the existing
L1/M1 work, not new data):
- **M1:** 181 development edits, 21 starts, 7 tasks; L1/M1 reading reports `coord/coordinator`
  `590bd85e0` (`reports/20261217-l1-m1-reading/RECORD.md`) and Science ruling
  `cab422907` (`SCIENCE_RULING.md`).
- **L1:** 2,141 soft-labelled edits, 72 starts, 8 tasks (fold bundle attempt 4; fold manifests
  `594d2590…`, `f2474515…`, `ed2ce856…`; bundle `244b37ed…`).

| Needed element | Released / committed record (commit and path) | Covered by release or permission? | Status / gap |
|---|---|---|---|
| **Price and fixed decision rule** | `origin/main` `r1/c3/m1_table.py` sha256 `d3a56669…` (`PRICE_UNITS = 0.1`, utility definition); `r1/c3/selector_ranking.py` sha256 `2654d81d…` (`PRICE_UNITS = 0.1`, `FROZEN_SPEC`, `DECISION_RULE`); `docs/r1/reports/kev_decision_value_20261207/REPORT.md`; runbook §4F/§4H | **Yes — published on main** | Two published decision-layer definitions exist: M1 utility under frozen A5 rules (`skip=0, run_discard=-0.1, run_keep=retained/sigma_node-0.1`); L1 selector `rules.decide` with `g=0.1*sigma_node`, tau floor 0.15. Science must fix which single rule applies to all three forecasts before computing. |
| **Search phase per decision** | M1 rows: `coord/compute` `f5dd92c714ea10a061d6bd7321b757c6be2e3d5d` path `reports/20261216-10-m1/cpu/d3ultra/d3ultra_rows.jsonl` (sha256 `f6782708…`); `8bbe73f39…` path `reports/20261216-06-m1-models/d3mini/d3mini_rows.jsonl` (`fbde1750…`); `3a8160d4c…` path `reports/20261216-12-glide-cpu-scoring/glide_rows.jsonl` (`f72c4eef…`). L1 baselines: `232ed42348800b224d38b79845a57d6c148b29b0` paths `reports/20261216-12-fold-bundle/remote/folds/baselines_fold{0,1,2}.json` (`bf6d366c…`, `fa0ef912…`, `11ff5f76…`) | **Available in committed report rows on `coord/compute`** (not on `main`) | `proposal_id` ends in `:tNNN`; parseable for all 181 M1 rows (trial 3–21, 19 values) and all 2,141 L1 soft rows (trial 2–27, 24 values). No phase cut points are fixed in a published protocol; Science must fix early/middle/late cut points before computing. Raw `dev.inputs.jsonl` (`6e9f4355…`) is a local cleared copy, not committed (not needed if trial index is taken from `proposal_id`). |
| **Task prior prediction** | Fold per-row `training_prior` vectors: `232ed4234…` `reports/20261216-12-fold-bundle/remote/folds/baselines_fold{0,1,2}.json` (733/693/715 rows; SFT-only task prior; covers all 2,141 L1 soft rows and all 181 M1 rows, overlap 60/49/72). M1 `task_training_mean`/`rule_adjusted_prior`: derived from `train.targets.jsonl` sha256 `eaa243ce…`; local cleared copies exist at `local/.scratch/m1-card15-data/train.targets.jsonl` and `compute/.qwen4-exp1-20261206/train.targets.jsonl` with that hash; committed output `coord/compute` `d4ff65ae1…` path `reports/20261216-18-increments-m1-evidence/m1-card16-attempt-01.json` (`8457926c…`) carries vector hashes `4e317f2f…`/`fcbb8e10…` and aggregates only | **Partial.** Fold `training_prior` is committed on `coord/compute`; M1 757-row task-mean per-row vectors are **not committed** (only local cleared copy + hashes) | Need Science/Coordinator decide which task prior is the common reference (fold SFT-only prior iff L1 setup, or M1 757-row prior); if M1 per-row vectors are required, release/stage the cleared `train.targets.jsonl` or confirm the local copy read. |
| **Kev prediction** | M1 supervised Kev-4B: `pred-kev-4b-dev.jsonl` sha256 `429bdea0…`; local cleared copies at `local/.scratch/m1-card15-data/pred-kev-4b-dev.jsonl` and `compute/.qwen4-exp1-20261206/preds/pred-kev-4b-dev.jsonl`; main has receipt `docs/r1/reports/qwen4_kev_exp1_20261206/receipts/pred-kev-4b-dev.receipt.json` (`833768a0…`) and report, **no per-row file**. L1 fold Kev: 1/27 fit rows committed at `coord/compute` `3a8160d4c…` path `reports/20261216-12-kev-fit-f0/heldout_predictions.jsonl` (`c79a84aa…`; 1,692 rows, 733 soft); selector result `62d73b3cf…` path `reports/20261217-27-part2-rehearsal-and-selector/evidence/selector-third/attempt-03.json` (`3d50bb07…`) is aggregate/ranking only | **No for L1 (26/27 fits missing); M1 Kev only via local cleared copy, not committed** | **Needed record not released:** 26/27 Kev fold per-row prediction files exist only on hosts (example `/home/dowling/r1_tracks/pbc-20261216-12-kev-fold-fit/runs/pbc-20261216-12-kev-fit-f0-1e-4-s0-attempt01`; copy `/work/dwong/kev-fold-fits-20261217/runs` per `coord/compute` report `20261217-27`), not in Git and not on Mac. Base Kev-4B and LightGBM vectors are also missing from the accepted M1 table. |
| **History-only prediction** | `232ed4234…` `reports/20261216-12-fold-bundle/remote/folds/baselines_fold{0,1,2}.json` (`history_only.predictions`; 733/693/715 rows = 2,141 unique; all 181 M1 rows included); rule documented in `kev_fold_inputs.py` sha256 `832c2bda…` on `origin/main`; fold manifests `594d2590…` etc. | **Available in committed report rows on `coord/compute`** (not on `main`); part of accepted L1/M1 development delivery | Fits with the fold task prior; not published as a main data release. Science's L1/M1 ruling (`cab422907`, `SCIENCE_RULING.md`) says development interpretation only and **"No pilot v4 ruling, execution, expenditure, protected read or release authorized."** New phase-wise read not explicitly authorized by a main PLAN row. |
| **Realised outcome** | Soft labels `y`: `dev.targets.jsonl` sha256 `2c68f5a2…`; local cleared copies at `local/.scratch/m1-card15-data/dev.targets.jsonl` and `.compute-supervisor/m1-20261216/dev.targets.jsonl`; not committed. Audited scalar increment `delta_label`: sidecar `increments.jsonl` sha256 `ab772e7b…` at host `/work/dwong/paperb/kev_fold_increments_v1/attempt-01/increments.jsonl`; manifest committed at `coord/compute` `d4ff65ae1…` path `reports/20261216-18-increments-m1-evidence/increments_manifest.json` (`50c2376c…`); **rows not committed and no Mac copy found**. L1 fold `heldout.jsonl` role files (sha `8293b0fe…`, `8b86a0da…`, `7c2e3f3f…`) and `increments.jsonl` rows also not committed and no Mac copy found | **No for utility/increments; soft labels only as local M1 copy** | **Needed record not released:** audited increments rows and fold heldout soft/audit rows are only on deepthought host paths; the committed evidence contains counts/hashes/manifests, not rows. Utility explicitly requires audited scalar increment (M1 report: "0 supported rows" without sidecar). Under this card's Mac-CPU-only / no-host-session rule, utility cannot be computed. Soft-label RPS/calibration for M1 can read the local cleared `dev.targets.jsonl`, but fold 2,141-row outcomes are not a Mac copy. |
| **Other released B result records checked** | `main`: `docs/r1/reports/d3b_final_20261210/results.json` (`a6e88397…`), `analysis.json` (`91d50b8c…`); `docs/r1/reports/c1_full_20261213/attempt-02/c1_rates.json` (`736b67fc…`); `docs/r1/reports/kev_decision_value_20261207/kev-decision-value.json` (`73638fdf…`); `docs/r1/reports/release_20261212/RELEASE_20261212.md` (`770fb231…`) | Published on main, but **aggregate/receipt only** | Contain arm/paired summaries, per-node rates, direction counts, or release receipts; none carries per-decision phase, prior/Kev/History-only predictions, realised outcome and price rows. They cannot answer the phase-wise comparison. |
| **Release/permission for this phase read** | `origin/coord/coordinator` `590bd85e0` `reports/20261217-l1-m1-reading/RECORD.md`; `cab422907` `SCIENCE_RULING.md`; accepted M1 table report `coord/local` `35795f2d0` `reports/20261216-15-m1-table-and-selector.md`; increments report `coord/local` `264024767` `reports/20261216-16-audited-increments.md`; no phase-wise row on `main` PLAN | **Not covered for the new phase-wise read** | Existing cards authorized the L1/M1 development reading; Science ruling explicitly authorizes no new release/protected read. No main PLAN row names a phase-wise read of the uncommitted per-row files. Card -68 Step 0 therefore stops. |

## What would clear the coverage hold (for Coordinator / Science)

1. **Release or authorize the missing per-row files with hashes:** the 26/27 Kev fold
   `heldout_predictions.jsonl` files (`predictions_sha256` in selector attempt-03), the fold
   `heldout.jsonl` role files (`8293b0fe…`, `8b86a0da…`, `7c2e3f3f…`) and `increments.jsonl`
   (`ab772e7b…`), and either the M1 `train.targets.jsonl`/`pred-kev-4b-dev.jsonl` per-row
   vectors or a confirmed Mac read of the already-cleared local copies (hashes verified above).
   Alternatively narrow the analysis to a population whose all four inputs are committed.
2. **Fix the exact protocol before computing:** early/middle/late cut points for a fixed
   trial index field (`proposal_id` `:tNNN`), and one fixed price/decision rule for all three
   forecasts (M1 frozen A5 rule layer vs L1 `rules.decide` with `g=0.1*sigma_node`), plus
   whether the task prior is the SFT-only fold prior or the 757-row M1 task mean.
3. Then `-68` can run on Mac CPU (descriptive, no B host, no new collection) and report RPS,
   reliability tables, execute/keep rates and paired utility by phase.

## Running work preserved (`compute/20261218-63`)

- Live as of 2026-12-19T00:17Z: deepthought2 tmux `pbc-20261218-63c-continuation` (%2 PID
  2646823), `pbc-20261218-63c-watch-2` (%4 PID 2664232), `pbc-a4c-anchor-2` (%0 PID 2633041);
  Mac `pbc-20261218-63c-relay` (%77 PID 77734). No STOP; continuation rc absent.
- Latest watcher line `2026-12-19T00:15:54Z`, iteration 47: `complete_attempts=136`,
  `attempt_dirs=137`, `pair_checks_pass=45`, `pair_checks_nonpass=0`, `retried_arms=0`,
  `stopped_terminals=0`, `last_verified_campaign=digits_mlp__s11100045`,
  `pair_hours_used=7.967237281468179` of `243.313125`, `services_alive=2`,
  `return_code=null`; relay latest `00:13:52Z SHARED_VERIFIED files=69`.
- `-63` untouched: no audit started, no file read/written, locks/budget/blinding/analysis/
  resources/watch/pins/STOPs/attempts/limits/remote jobs preserved. Handoff file remains
  `reports/20261218-63-a4-confirmation-handoff.md` (updated at 00:11Z commit `533e68bb2`).

## Slots, branches and inherited temporary name

- **Report slot reused:** `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip; `tools/worktree_budget.py
  --check-reuse` passed before reuse. Pushed from detached HEAD to
  `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** Shared counts unchanged: worktrees
  **321/32** (inherited excess, additions frozen, reserve from 24); local branches **24/20**
  (inherited over-limit; Compute created none). No prune, delete, branch creation or detach of
  another worker.
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` on `compute-20261209-round155`
  at full SHA `b787b04b9bc52df53fcedafec55c928a1e639bcf` (pre-existing staged/WIP changes
  preserved untouched). Remaining dependencies for Coordinator collection after acceptance:
  pre-existing worker-home staged/WIP state and live `-63`; this task delivered no code branch.
- **Tier/review.** Tier 1 development coverage check; no science review, technical acceptance
  or author signature required. Report on `coord/compute`. Next: `-69` (independent Mac-CPU
  Paper C design) while `-68` waits for coverage decision; `-63` always first.
