# local/20261216-15 — paired M1 development table and §4F fold-fit selector loader (tier 1 analysis, tier 2 code)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-15` (P0; the only Local card in the fetched 16 Dec queue; tier 1 development analysis and tier 2 code).
- **Pause and holder.** No `.work-edits/paperbc-flow/PAUSED`; `ENABLED` holds session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md` says RUNNING under the explicit owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `218bf1daaad0fb51d788d930e55b1c5b5d7558af`; task base = that commit; `origin/coord/local` `b7b948ae4e0b41af49b5dd8cf4ce986898dc45ad`. Latest fetched `origin/coord/coordinator` at completion `8556d795a5d7fd3432167c4649ad172ab3c8c551`.
- **Next action stated before the work.** Build the §4F selector loader from the 27 Kev fold fits/fold rows and the paired M1 table with cross-fitted source calibration on the cleared 181-edit development roster; test synthetically, run the available cleared data, run one full suite on final code, push the detached task branch and report.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-15-m1-table-and-selector` @ `b753323f236328810e1975caa87fff3840df3df0` (tree `d7b4795417cb71fa07e41009f446c9f5abc002bb`), parent `218bf1daaad0fb51d788d930e55b1c5b5d7558af`; pushed fast-forward, advertised SHA verified. No local branch was created; no remote job, submission, protected/test read or model call by Local.
- **M1 paired table produced on the 181 cleared Sweep 2 development edits (21 starts, 7 tasks)** from the cleared dev inputs/targets/folds and delivered model rows; pooled RPS reproduces the accepted Compute values (`d3-mini` 0.034384, `d3-ultra` 0.028976, `glide-27b-cpu` 0.025573, `supervised_kev_4b` 0.024069, `task_training_mean` 0.021338). Task-equal (rows within start → starts within task → tasks equally) with within-task start bootstrap is in the tables below. Model coverage 181/181 each; LightGBM and base Kev-4B vectors are missing for exactly these rows; Lightning has no repaired run and its invalid digest is refused; signed priced utility is not computed because the dev targets carry no audited scalar increment.
- **Selector loader delivered, actual ranking blocked on the in-flight fits.** Only 1 of the 27 Kev fold fits existed in fetched records when this round ran (`f0/lr=1e-5/s0`, complete 09:43Z; remaining 26 active as Compute job `pbc-20261216-12-kev-fits-rest26` on TASL-7, untouched). The loader refuses a missing fit; it validates every fit report/fold digest, held-out root/role separation and row uniqueness before calling the frozen `selector_ranking.rank_candidates` with calibrated vectors and the fold training-prior/history-only baselines. A separate materialization gap is reported below for Kev-Decision if fold rows do not carry a scalar audited increment.
- **Affected tests.** Python 3.14.5 venv `venv-bc-20261216`, `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_kev_fold_selector.py r1/tests/test_m1_table.py r1/tests/test_selector_ranking.py r1/tests/test_kev_fold_inputs.py` → **31 passed, 0 failed** (1.27 s). Planted cases include a model that ignores the edit (zero contrast), a lucky single seed (averaged and rejected), a start leaking into its own calibration (refused), invalid-run digests, missing fits, digest mismatches, duplicated rows and missing baselines.
- **Review verdict / tier.** Tier 1 finding + tier 2 engineering: no Science review, formal review loop or author signature; Coordinator technical acceptance owns the verdict. D.3c remains P2 untouched; no frozen/pinned file, PLAN row, STOP, attempt, limit or existing accepted code changed.

## Delivered files and hashes

| File | SHA-256 at `b753323f` |
|---|---|
| `r1/c3/kev_fold_selector.py` | `caedb06fd865039c65ed1c0d0aad9e1fa52320aa72473990cfbee81b8d342cc6` |
| `r1/c3/m1_table.py` | `b075425d25cbc3ac76dafa1da7e21d6f3012e78884aaf99e4e4c06e9fe2f8205` |
| `r1/tests/test_kev_fold_selector.py` | `0e7343d1cb86bd32f2da29edca69f8f5b4ed3d6716f5b3b2285d5759b65ecf0e` |
| `r1/tests/test_m1_table.py` | `a49293041bea8df913889ada0bca64fedc37bbb091a3f73e18d37990442ba7d0` |

## M1 table (development-only, exploratory; no paper claim or model/teacher choice)

**Inputs and digest checks.** Dev inputs `6e9f4355…664580`, targets `2c68f5a2…680dae`, folds `88c52535…90d984`, train targets (757 rows) `eaa243ce…ca782d`; all four pins verified. 181 rows, 21 starts (3 per task), folds 0/1/2 = 6/7/8 starts (60/49/72 rows). Rule-skipped training rows: 0.

### Baselines / vector availability (exactly these 181 rows)

| Baseline | Status | Rows | Source path / file SHA-256 | Vector SHA-256 | Note |
|---|---|---:|---|---|---|
| `task_training_mean` | exact | 181 | `train.targets.jsonl` (cleared copy) `eaa243ce…ca782d` | `4e317f2f1728f5deca77261ea4f1452a605032e1d677fba2809593259d237909` | per-task mean of the 757 training soft targets |
| `rule_adjusted_prior` | exact | 181 | `train.targets.jsonl` `eaa243ce…ca782d` | `fcbb8e104501e1e01a56e7e13876267c07f342b0e7db3ec2220b0785b6ebd66f` | task mean after rule skips with bin 0 zeroed; equals task mean on this all-material roster (0 rule-skipped rows) |
| `lightgbm` | **missing** | 0 | — | — | no cleared 181-row vector present in accessible workspace/committed records; existing A3 predictions are host-only |
| `base_kev_4b` | **missing** | 0 | — | — | no cleared 181-row vector present; released-base forecasts were not written to the repository |
| `supervised_kev_4b` | exact | 181 | `pred-kev-4b-dev.jsonl` (cleared copy of Qwen4 Exp 1 Kev-4B Phase 1 seed 0 Stage S best) `429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded` | `0b064cf59ed684e88537de09f542123151cccb2309515faa98e37ef2b58b82c1` | matches the accepted Qwen4/Kev prediction digest |

Related but not used as the training prior: frozen C3 rule-arm constants exist on main at `docs/r1/reports/arms_t1_20261206/a1_a2_constants.json` (sha256 `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`); those A2 vectors are fitted on the dev label block, not on the 757 training labels.

Models supplied: `d3-mini` rows `fbde1750…686dfc`, `d3-ultra` rows `f6782708…c8218fc`, `glide-27b-cpu` rows `f72c4eef…d15822`; 181/181 coverage, 0 failures. Refused invalid digests: Lightning rows `c5105667…c41d28a` and patched two-card GLiDE rows `cfcfca4a…a202731` (both from `reports/20261216-m1-four-models-acceptance.md`). `nemotron-lightning` is listed missing: no repaired run exists yet.

### Task-equal metrics (rows within start → starts within task → tasks equally; 95% CI over within-task starts, 2000 draws, seed 20261216)

| Forecast (variant, stage) | Rows | RPS total [95% CI] | RPS no-effect | RPS conditional | Brier | ECE all / top-1 | Exec / keep | Changed vs supervised Kev (exec / keep) | Latency mean s |
|---|---:|---|---:|---:|---:|---|---:|---|---:|
| `task_training_mean · with edit · unadapted` | 181/181 | 0.018654 [0.014341, 0.023254] | 0.000000 | 0.018654 | 0.108298 | 0.0067 / 0.0240 | 180 / 54 | 23 / 27 | — |
| `rule_adjusted_prior · with edit · unadapted` | 181/181 | 0.018654 [0.014341, 0.023254] | 0.000000 | 0.018654 | 0.108298 | 0.0067 / 0.0240 | 180 / 54 | 23 / 27 | — |
| `supervised_kev_4b · with edit · unadapted` | 181/181 | 0.020097 [0.016589, 0.024095] | 0.000000 | 0.020097 | 0.116989 | 0.0120 / 0.0421 | 159 / 33 | — | — |
| `d3-mini · with edit · unadapted` | 181/181 | 0.030121 [0.024158, 0.036459] | 0.001433 | 0.028687 | 0.183346 | 0.0257 / 0.1262 | 181 / 72 | 22 / 43 | 0.104 |
| `d3-mini · with edit · calibrated` | 181/181 | 0.025832 [0.021254, 0.030739] | 0.000000 | 0.025832 | 0.150751 | 0.0021 / 0.0190 | 181 / 70 | 22 / 41 | 0.104 |
| `d3-mini · without edit · unadapted` | 181/181 | 0.224287 [0.214342, 0.234975] | 0.201745 | 0.022542 | 0.596196 | 0.1084 / 0.6343 | 150 / 37 | — | 0.097 |
| `d3-mini · without edit · calibrated` | 181/181 | 0.021522 [0.017699, 0.025661] | 0.000000 | 0.021522 | 0.148934 | 0.0114 / 0.0592 | 180 / 43 | — | 0.097 |
| `d3-ultra · with edit · unadapted` | 181/181 | 0.026242 [0.022283, 0.029855] | 0.001968 | 0.024275 | 0.276682 | 0.0534 / 0.2988 | 126 / 32 | 45 / 25 | 9.386 |
| `d3-ultra · with edit · calibrated` | 181/181 | 0.019484 [0.016094, 0.022581] | 0.000000 | 0.019484 | 0.131359 | 0.0122 / 0.0614 | 180 / 39 | 23 / 22 | 9.386 |
| `d3-ultra · without edit · unadapted` | 181/181 | 0.476427 [0.471328, 0.481499] | 0.445214 | 0.031212 | 1.137552 | 0.1576 / 0.9457 | 0 / 0 | — | 8.801 |
| `d3-ultra · without edit · calibrated` | 181/181 | 0.021552 [0.018089, 0.025233] | 0.000000 | 0.021552 | 0.146533 | 0.0125 / 0.0641 | 180 / 39 | — | 8.801 |
| `glide-27b-cpu · with edit · unadapted` | 181/181 | 0.023302 [0.019400, 0.026641] | 0.000597 | 0.022705 | 0.252010 | 0.0491 / 0.2705 | 161 / 33 | 28 / 22 | 9.267 |
| `glide-27b-cpu · with edit · calibrated` | 181/181 | 0.019337 [0.016071, 0.022448] | 0.000000 | 0.019337 | 0.132033 | 0.0110 / 0.0650 | 181 / 38 | 22 / 19 | 9.267 |
| `glide-27b-cpu · without edit · unadapted` | 181/181 | 0.078437 [0.072489, 0.084992] | 0.054661 | 0.023776 | 0.312438 | 0.0824 / 0.2657 | 162 / 30 | — | 8.445 |
| `glide-27b-cpu · without edit · calibrated` | 181/181 | 0.020825 [0.017342, 0.024608] | 0.000000 | 0.020825 | 0.139150 | 0.0089 / 0.0612 | 180 / 32 | — | 8.445 |

- **Coverage/latency.** Each model 181/181 scored, 0 failures; latency is per-row mean (with/without-edit respectively) from the delivered rows: D3-Mini 0.104/0.097 s, D3-Ultra 9.386/8.801 s, GLiDE-CPU 9.267/8.445 s. `changed vs supervised Kev` is on 181 common rows and uses the supervised Kev-4B with-edit actions; without-edit rows have no supervised without-edit vector (`—`).
- **Calibration by probability band.** The JSON output carries the 10-band reliability table for every forecast (count, mean probability, mean outcome, absolute gap per band). Aggregate ECE all bins / top-1 is in the table; maximum band gaps fall from e.g. D3-Mini with-edit 0.4975 (`[0.7,0.8)`, n=3) to 0.1728 (`[0.4,0.5)`, n=3), D3-Ultra with-edit 0.5681 to 0.2444, GLiDE with-edit 0.5657 to 0.2772; without-edit unadapted top-band collapse (`0.9523` gap in `[0.9,1.0)`, n=168 for D3-Ultra) is removed by calibration (max gap 0.1475).
- **Signed priced utility.** Not computed: `dev.targets.jsonl` has `y`, `sigma_node`, `sigma_cmp`, `delta_hat` but no audited scalar `delta_label`/`audit_measured`; 0 supported rows, no imputation from the soft label or `delta_hat`.

### Calibration (cross-fitted on whole starts; other folds only)

Definition: per model and variant, fold f's rows are calibrated using parameters fitted on rows whose whole starts lie in the other two folds. One temperature on the 11 effect bins (soft-label cross-entropy of the conditional distribution) and one logit shift for bin 0 (Bernoulli soft-label cross-entropy) are fitted separately for with-edit and without-edit. Fitted `T` ranges by model/variant: D3-Mini with 1.881–1.923, without 1.953–2.154; D3-Ultra with 2.253–2.339, without 3.216–3.434; GLiDE with 1.965–2.046, without 2.144–2.355. All bin-0 shifts hit the lower bound `-30.0` because every development target has `y[0] = 0` (all 181 edits material); this sets calibrated `p0` to machine-tiny values (~1e-22), removing the spurious no-effect mass. Per-fold calibration rows: 121/132/109 for target folds 0/1/2 (15/14/13 calibration starts; calibration roots disjoint from target roots).

### With-minus-without-edit contrasts (task-equal; 95% start-bootstrap CI)

| Model / stage | RPS total [95% CI] | RPS no-effect | RPS conditional | Brier | Execute / keep switches |
|---|---:|---:|---:|---:|---:|
| `d3-mini:unadapted` | -0.194167 [-0.201911, -0.186382] | -0.200312 | +0.006145 | -0.412850 | 31 / 53 |
| `d3-mini:calibrated` | +0.004309 [+0.002993, +0.005676] | -0.000000 | +0.004309 | +0.001817 | 1 / 37 |
| `d3-ultra:unadapted` | -0.450184 [-0.454125, -0.446539] | -0.443247 | -0.006937 | -0.860870 | 126 / 32 |
| `d3-ultra:calibrated` | -0.002068 [-0.003325, -0.000802] | -0.000000 | -0.002068 | -0.015174 | 0 / 16 |
| `glide-27b-cpu:unadapted` | -0.055135 [-0.060332, -0.050127] | -0.054064 | -0.001071 | -0.060428 | 21 / 11 |
| `glide-27b-cpu:calibrated` | -0.001488 [-0.002793, -0.000123] | -0.000000 | -0.001488 | -0.007117 | 1 / 10 |

These are zero-shot/unadapted vs cross-fitted calibrated contrasts on the same 181 rows; after calibration D3-Mini's with-edit conditional score is worse than its without-edit score, while D3-Ultra and GLiDE retain a small favorable conditional difference. No model beats the task training mean; no interpretation, teacher choice or paper wording is decided here (one Science reading owns that). Full machine-readable output (per-forecast band tables, every CI and parameter): local path `.scratch/m1-card15-data/m1_table_result.json` sha256 `5951185b3fb48b8d8bdc5bb9aca23a84af8c414d3a2e93de5f72a7469d7e9500`; raw cleared dev data were read only from the cleared local copies and were not committed.

## Selector loader on the 27 Kev fold fits (§4F)

- `r1/c3/kev_fold_selector.py` loads `fold_inputs_manifest.json`, the three fold manifests/`heldout.jsonl`/`baselines.json`, and all 27 `fit_report.json` + `heldout_predictions.jsonl` fit directories. It refuses: a missing fit, duplicate fit keys, a fit-report digest differing from the fold inputs manifest/fold manifest/role file hashes, altered predictions differing from the fit report's heldout metrics or an explicit prediction digest, a held-out root occurring in another role of its fold, duplicated held-out/prediction rows, invalid 12-bin vectors, and missing baseline vectors. It passes `predictions_by_candidate[lr][seed][proposal_id]` (calibrated `probabilities`) plus the fold training-prior and history-only `skill_baselines` to frozen `selector_ranking.rank_candidates` (unchanged spec). Synthetic tests cover all refusals, the planted lucky-single-seed average, and skill baselines.
- **Actual ranking not run:** only `reports/20261216-12-kev-fit-f0/` (fold 0, lr 1e-5, seed 0; complete 09:43Z) is present in fetched records; the remaining 26 fits were active in Compute job `pbc-20261216-12-kev-fits-rest26` on TASL-7 (not touched by Local). No selected setting is claimed. Once the 26 fits finish and are copied into fit directories, run from the accepted task commit:

```sh
python -B -m r1.c3.kev_fold_selector \
  --fold-inputs /work/dwong/paperb/kev_fold_inputs_v1/attempt-04 \
  --fit-dir <each of the 27 .../runs/pbc-20261216-12-kev-fit-f{fold}-{lr}-s{seed}-attempt01 dirs> \
  --expected-fold-inputs-sha256 244b37ed2231990960ba804a8e4e6d7b355d3d581d52bcbbcc1d002fc892ee86 \
  --out <fresh.json>
```

- **Finding for the handoff.** `r1/c3/kev_fold_materialize.py` materializes `soft`, `audit_measured`, `label_kind`, `delta_hat`, `sigma_node`, `sigma_cmp`, but no scalar `delta_label`. The loader uses a finite `delta_label` when a fold row carries one and otherwise leaves the audited increment missing (never imputes); on rows without it, `selector_ranking` reports `missing_audited_increment` and Kev-Decision common support would be empty/unranked while Kev-Pred still ranks from soft labels. If Kev-Decision ranking is required, supply the audited increment without changing the frozen selector spec or imputing from the soft label/delta_hat.

## Tests and review

- **Affected tests** (final code `b753323f`): `python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_kev_fold_selector.py r1/tests/test_m1_table.py r1/tests/test_selector_ranking.py r1/tests/test_kev_fold_inputs.py` → **31 passed, 0 failed** (1.27 s, Python 3.14.5 venv, thread limits 1). New tests: 10 selector-loader and 7 M1-table synthetic cases.
- **Full suite on final code `b753323f`** (`AR_HARNESS_ROOT` = released D.3b harness `9bb41680`, fresh `TMPDIR=/tmp/pb-local-card15-suite.qC9BrT`, Python 3.14.5 venv, thread limits 1, LightGBM off path, `--continue-on-collection-errors`, one run at a time): **136 failed / 5,392 passed / 169 skipped / 56 errors / 61 subtests passed in 1,222.62 s** (job `bash-944224a887564f32`; log `.scratch/card15-suite-20261216/final-b753323f.log` sha256 `eed4b4e3a987b256ca0cd5fec8b598548982ea43b537671759b2c78f3d195976`). Sorted unique FAILED/ERROR IDs: **192**, sha256 `c18ed17764d8661dd5bfc5c279ff6468dd407ad16952281edca1c4a731d819e6`; against the card-14 base list (194 IDs, sha256 `ba6c4a9830a32f0b4e5eb45696423859181108f4ab729b855b648f632c1c2e5a`): **new 0, missing 2** (both now pass: `r1/tests/test_d3_adapter.py::test_harness_chunk_runs_eighteen_a0_campaigns_and_resolves_ended_on`, `r1/tests/test_gemma_context_pilot.py::test_pinned_context_patch_is_narrow`). Two earlier invocations are preserved and are not receipts: no `AR_HARNESS_ROOT` collection refusal (`collection-no-harness.log`, no tests run) and an in-worktree `TMPDIR` run whose batch-root tests refused paths inside the Git work tree (`tmp-inside-worktree.log`).
- **Review verdict.** Tier 1/2: no Science review, formal review loop or author signature; Coordinator technical acceptance owns acceptance. No D.3c work (P2), no frozen/pinned/PLAN edit, no protected/test/gate/C1/predict-only/T1 read, no real model/service/campaign launch, no remote job or billing ID created or changed by Local.
- **What decided alone.** Calibration family and fitting objective (temperature on the 11 effect bins, bin-0 logit shift, soft-label cross-entropy on other folds only, separate per variant, boundary `-30` disclosed); task-equal pairing order and within-task start bootstrap; defining missing baselines/models as missing rather than substituting vectors; refusing invalid digests; using the cleared local copies of the dev roster and delivered model rows (pinned hashes); not running the selector before all 27 fits exist; reporting the materialization delta_label gap.

## State, slots, jobs, next

- **No active Local job after this report.** Final full-suite job id `bash-944224a887564f32` (completed, rc 1 from the 192 known failing/error IDs; see above); earlier environment-refusal jobs `bash-3b77c7f1211f4501`, `bash-3ed831353cfa4a2d`, `bash-03a89c9ee0164a01` all completed and their logs are preserved under `.scratch/card15-suite-20261216/`. No remote job/submission/billing ID created or changed by Local; Compute job `pbc-20261216-12-kev-fits-rest26` (remaining 26 Kev fold fits on TASL-7) is active and untouched.
- **Slots.** Task slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` is clean/detached at full SHA `b753323f236328810e1975caa87fff3840df3df0`; `--check-reuse` passed; dependency: Coordinator technical acceptance and publication of the task branch. Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report on `coord/local`. No worktree added/removed/pruned; local branches **20/20**, worktrees **321/32**; suite caches preserved outside slots (`.scratch/preserved-pycache-…` if any).
- **Inherited temporary local name.** Assigned local worktree remains on `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` with old WIP preserved/untouched; dependency for Coordinator collection after acceptance; no other inherited local name. Subsequent cards in the same round/state report open: none ready at the last fetched queue (only `local/20261216-15` was runnable). Quiet round ends without an idle report.
- **Next.** Coordinator technical acceptance/publication of `local-20261216-15`; when the 26 remaining Kev fold fits complete, Compute (or a follow-up Local card) runs the selector loader on all 27 fits and the accepted fold rows, keeping the Kev-Decision audited-increment question visible; Science later reads the M1 table as exploratory development evidence only. D.3c stays P2; all pins/STOPs/attempts/limits preserved. Publication to `main` belongs to the Coordinator.
