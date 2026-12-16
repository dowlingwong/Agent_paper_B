# local/20261216-03 A (next part) — §4F Kev fold inputs, role splits and baselines DELIVERED (tier 1)

for: coordinator / compute (fold-refit lane) / science

## Stated before the work

- **Task ID.** `local/20261216-03` part A, next part (fold refits for Kev-Pred vs Kev-Decision; exploratory tier 1; handoff to Compute).
- **Pause and holder.** No pause block in fetched `STATE.md`; holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `9f95d503376dfefec4dd742b181ac0a71baf7237`; `origin/coord/local` `0d638912e995c3588539c846ee1e602754837a1e`.
- **Next action stated before the work.** Build deterministic per-fold SFT, early-stopping and calibration inputs for the three grouped folds of compute/20261216-05 (`folds.json` sha256 `88c52535…`), root-disjoint with held-out roots never in fitting/normalization/stopping/calibration/baselines; fixed Kev-4B base/recipe, 27 fits; leakage tests first; synthetic tests and handoff only (no training, no real rows read locally).

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-03-a-fold-inputs` @
  `6b6c4df9448ea9d03d2f308fba48a45beddd2f2c` (tree
  `cc578c16a34f0234eb0e2d0c0df8a6d4eebea21e`), based on `origin/main` `bb4ab18d3`; pushed
  fast-forward and advertised SHA verified. `r1/c3/kev_fold_inputs.py` sha256
  `832c2bda5ded83a471b612e0817c3bcd7d7cc4413bfbe71a7e1bcbc674bfc587`;
  `r1/tests/test_kev_fold_inputs.py` sha256
  `73c231dad83c399aaeed1cb976cac1c9c9b86b6f9be9c21b0968ac17756e1317`. No existing file,
  PIN, PLAN row or branch changed; no local branch created.
- **Root roles and counts.** Folds pinned by SHA `88c5253528367d5c40a2febd7426c4db1825d401f719db56339ce149ec90d984`:
  72 roots, eight T0 tasks, three folds of 24 held-out roots (three per task). For each fold the
  other 48 roots (six per task) are fit roots and split deterministically by root:
  sort by `sha256('paperb_kev_fold_inner/v1:' + root_id)`; first four = SFT, fifth = early-stop,
  sixth = calibration. Per task per fold: **3 held-out / 4 SFT / 1 early-stop / 1 calibration**;
  per fold: **24 held-out / 32 SFT / 8 early-stop / 8 calibration roots** (row counts by role are
  reported in each fold manifest when built). Per-fold files: `fold-0..2/{sft,early_stop,
  calibration,heldout}.jsonl`, `manifest.json`, `baselines.json`; summary
  `fold_inputs_manifest.json`.
- **Baselines and fits.** Fixed Kev-4B base and recipe: Qwen3.5-4B-Base base revision
  `1001bb4d…`, jaredpalmer/kev-4b adapter revision `591dcb5b…`, rps+ce, effective batch 16
  (micro 8), five-epoch budget, lr grid `{1e-5, 3e-5, 1e-4}` × seeds `{0, 1, 2}` = **27 fits**
  (`3 folds × 9`), listed with exact data directories. Baselines are leakage-free and fitted on
  SFT roots only: **training-prior** = per-task mean soft target over SFT rows; **history-only**
  = per-task standardized seven pre-action table history features (`budget_frac_left`,
  `budget_index`, `keeps_so_far`, `trials_since_keep`, `recorded_gain_z`, `memory_on`,
  `invalid_so_far`), k=min(20,n) nearest SFT rows, `(sum neighbor soft + 10T)/(k+10)`, no
  current-edit/class/candidate/held-out feature. Held-out roots/rows never enter any fitting
  file, normalization, stopping, calibration or baseline.
- **Leakage-first tests.** Focused synthetic lane
  `PYTHONDONTWRITEBYTECODE=1 python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_kev_fold_inputs.py`
  → **5 passed, 0 failed** (0.25 s, Python 3.14.5 venv). Covered root-disjoint role partition and
  per-task counts, deterministic inner hash split, 27 unique fit configurations, held-out rows
  only in heldout files, changing held-out labels/edit features leaves SFT/early/calibration
  files and both baselines byte-identical, tuning labels leave SFT/baselines byte-identical, SFT
  labels do change baselines, non-history edit features do not affect history baseline, and
  refusal of unknown roots, duplicate IDs, bad soft targets and nonempty output directories.
- **Handoff command (Compute).** The real rows bundle must be materialized on the data host
  from the cleared Sweep 1/2 train/dev reader and pinned prompt replay, never by Local from
  protected/test material. Each bundle JSONL row carries: `proposal_id`, `root_id` (from
  `instance`), `task`/`node`, `source`, `memory_mode`, `soft` (12-vector soft target or null),
  `noop`, `duplicate`, `features` (table row features), optional `prompt`, and optional scoring
  fields `delta_hat`, `sigma_node`, `sigma_cmp`, `audit_measured`, `label_kind`. From a full
  clone at `6b6c4df9448ea9d03d2f308fba48a45beddd2f2c`:

```sh
PYTHONDONTWRITEBYTECODE=1 /home/dwong/anaconda3/bin/python3 -B -m r1.c3.kev_fold_inputs build \
  --folds /work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json \
  --rows-jsonl <cleared Sweep1/2 train/dev rows bundle.jsonl> \
  --out /work/dwong/paperb/kev_fold_inputs_v1/attempt-01
```

  Fresh output directory; no automatic retries; preserve partial/refused attempts. The builder
  refuses a wrong folds digest, any root outside the pinned folds, missing task/root identity,
  duplicate proposal IDs, malformed soft targets and a nonempty output directory. No model fit,
  GPU job, prediction, ranking or real campaign was started by Local.

## Next / state

- **Next action.** Compute materializes the cleared rows bundle and runs the builder, then
  uses the fold directories for the 27 Kev-4B refits (re-costed/authorized by the Coordinator
  before any fit; tier 1 exploratory). Local owns no fit or model service.
- **Jobs / slots.** No Local job active; no remote job/submission/billing ID created by Local.
  Task slot carries this branch at `6b6c4df94`; report slot carries this report; matched card 04/
  09 full suite is reported separately; local branches remain 20/20; no inherited temp name.
