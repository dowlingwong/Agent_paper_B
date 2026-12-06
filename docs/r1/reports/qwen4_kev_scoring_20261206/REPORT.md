# Qwen4 / Kev Exp 1 and Exp 2 — frozen development scoring on the data host

Task `compute/20261206-03` and `compute/20261206-04` (scoring handoffs `local/20261206-04`,
`local/20261206-05`, cleared by `local/20261206-29`). Development only. Scoring base
`f43b8e6b7a1167230f76da8b557a55d90cfc0dde`; base of this branch `6631a0b3808ebc65b7f5fceadb99e031232fe122`.
This revision corrects the narrative of the scoring record (independent review
`QWEN4_KEV_SCORING_REVIEW_20261206.md`, NOT ACCEPTED at `2fe01d53`); no number, prediction, fit,
roster, target or scorer changed.

## Result (five lines)

- **PASS, CPU only, no GPU and no new model run.** Two frozen scorer modules ran at the scoring base
  on `deepthought` with the released Sweep 2 train/dev roster (plus one uncommitted-path helper that
  calls the same frozen Exp 1 scorer); exit 0, 0 GPU-hours, 0 test/evaluation rows read.
- **Exp 1 primary 124-row intersection: the task train-mean baseline has the lowest RPS.** Mean RPS
  (lower is better): **train mean 0.02310**, Qwen4 0.02795, Kev-4B 0.02847, Kev-0.8B 0.04101.
  Qwen4 and Kev-4B are tied; Kev-0.8B is worst. Contrasts are `RPS(left) − RPS(right)`, so a
  positive value means the left arm is worse: `qwen4 − train_mean = +0.004854`
  [0.003185, 0.006424], `kev-4b − train_mean = +0.005366` [0.001361, 0.008827] and
  `kev-0.8b − train_mean = +0.017912` [0.006010, 0.026733]. **No learned forecaster beats train
  mean**; Qwen4 beats Kev-0.8B (`−0.013057` [−0.021860, −0.001562]) and is indistinguishable from
  Kev-4B (`−0.000512` [−0.004351, 0.003868]).
- **Exp 1 full-roster Kev sensitivity (181/181 rows; post-hoc, not pre-registered).** Train mean
  0.02134 is again lowest, then Kev-4B 0.02407, then Kev-0.8B 0.03669. `kev-4b − train_mean =
  +0.002732` [0.000179, 0.005268] (equal-task `+0.001889` [−0.000564, 0.004059], includes zero);
  `kev-0.8b − kev-4b = +0.012616` [0.006928, 0.018073].
- **Run/keep decision diagnostic (descriptive).** Under the common fixed rule, swapping Qwen4 for
  train mean flips 9/124 run decisions and 20/114 keep decisions given both run; swapping Kev-4B for
  train mean flips 14/124 and 18/110. These counts say how often a forecast change would change a
  decision, not whether the change helps.
- **Exp 2 paired distillation: null at this sample size.** 181/181 rows, three seeds; mean seed
  `distill − direct = −0.000104` (95 % CI [−0.000688, 0.000471]); per seed `+0.000018`, `−0.000049`,
  `−0.000279`. The interval rules out effects larger than about ±0.0007 RPS, an order of magnitude
  below the 0.003–0.005 gap to train mean. The deliverable is aggregate-only.

## What ran

Host `deepthought` (ETP), CPU only, as `dwong`; fresh checkout
`/ceph/dwong/qwen4_20261206/repo-score` at the scoring base; Python
`/home/dwong/anaconda3/bin/python3` 3.12.2 with NumPy 1.26.4. The data host holds the released
roster and the private targets; only aggregate JSON left the host.

Two scorer modules are frozen: `r1.c3.train.qwen4_pilot` (Exp 1) and
`r1.c3.train.kev_distill_pilot` (Exp 2). The 181-row Kev/train-mean check is a third run through an
uncommitted-path helper, `full_roster.py` in the attempt directory; its bytes that ran have SHA-256
`3f32d2d42928286565ae2e97686c17308ad8b57c96d74c4c1fc69d7013ebe42a`, identical to the committed
`score_full_roster.py`. The helper calls the frozen Exp 1 `score()` with the two Kev forecasts only.
The finish script is `823d69f857e31d8cbffd76518375bae96ab5c4db092bd3f15d8334471754c9eb`.

| Command | Output | SHA-256 |
|---|---|---|
| `python -m r1.c3.train.qwen4_pilot score` | `exp1-score.private.json` | `01fa832aa51f952a1270154ed4be65fdda365ea6bb1b35ef27a6dab3d594be05` |
| `python -m r1.c3.train.kev_distill_pilot score` | `exp2-score.private.json` | `49a17a441320ca898aebce37ddfcf4e588e8c0a3714dcb5365338baa56b39d82` |
| full-roster Kev/train-mean helper | `exp1-kev-full-roster.json` | `51b282950f1e3ae972f3919c3f63119ea45a01de2948b86f6ef93c5d6b91f2fd` |

Public (committed) digests: `exp1-score.json` `9f038de1eb104ba87fd5f0f31ec022cefb65b35ec83152dc8e35a07588d0c2d0`,
`exp2-score.json` `6357cab437392dc26dec63f696c07cd261892b7d3e33f1b0622933f8f7667caf`,
`exp1-kev-full-roster.json` `f4d3ff6ae058b41812741d8756e77d39dac4ab56a426a2eaad41b5bd1668c0ad`.
The sanitizer writes new files under `attempt-20261206-a/public/`; it does not edit the private
outputs in place. Its `_meta` scorer hashes are hard-coded constants (they match `main`), not values
measured at run time.

Exact command lines are in `COMMANDS.md`; the roster, prediction and fit digests are repeated there.

## Exp 1 — primary three-model intersection

`common_rows=124`, `roster_rows=181`, `roster_search_starts=21`. Mean RPS per arm (lower is better),
pooled and equal-task with 95 % start-bootstrap intervals:

| Arm | Pooled RPS | Pooled 95 % CI | Equal-task RPS | Equal-task 95 % CI |
|---|---:|---|---:|---|
| **train mean** | **0.02310** | [0.01609, 0.02992] | **0.02085** | [0.01420, 0.02521] |
| Qwen4 | 0.02795 | [0.02004, 0.03547] | 0.02536 | [0.01750, 0.03000] |
| Kev-4B | 0.02847 | [0.02061, 0.03646] | 0.02478 | [0.01623, 0.02960] |
| Kev-0.8B | 0.04101 | [0.02880, 0.05087] | 0.03368 | [0.02593, 0.03827] |

Ranking: **train mean first; Qwen4 and Kev-4B tied behind it; Kev-0.8B last.** Contrasts are
`RPS(left) − RPS(right)`: a negative value favours the left arm.

| Contrast | Pooled estimate | Pooled 95 % CI | Equal-task estimate | Equal-task 95 % CI |
|---|---:|---|---:|---|
| qwen4 − kev-0.8b | −0.013057 | [−0.021860, −0.001562] | −0.008320 | [−0.013974, −0.001639] |
| qwen4 − kev-4b | −0.000512 | [−0.004351, 0.003868] | +0.000576 | [−0.002520, 0.004954] |
| qwen4 − train_mean | +0.004854 | [0.003185, 0.006424] | +0.004507 | [0.002440, 0.005918] |
| kev-0.8b − kev-4b | +0.012546 | [0.003482, 0.020148] | +0.008896 | [0.003398, 0.015087] |
| kev-0.8b − train_mean | +0.017912 | [0.006010, 0.026733] | +0.012827 | [0.005911, 0.018652] |
| kev-4b − train_mean | +0.005366 | [0.001361, 0.008827] | +0.003931 | [−0.000056, 0.006482] |

Coverage: Qwen4 124/181 valid (56 `invalid_output`, 1 `truncated`); Kev-0.8B and Kev-4B 181/181.
Qwen4 valid rows by task: digits_mlp 13/19, openml_breast_w 7/16, openml_climate 16/29,
openml_credit_approval 21/29, openml_ionosphere 15/23, openml_sonar 21/27, tabular_mlp 31/38.
The 124-row comparison is therefore teacher-selected; the full-roster check below excludes Qwen4.

## Run/keep decision diagnostic

The runbook asks where the forecasts would change a run or keep decision under the same fixed rule.
The common price is 0.1 × node noise; the keep check uses the logged trial delta, conditional on
both arms running. These counts are **descriptive**: they do not show whether a flipped decision
improves the campaign.

| Pair (124-row intersection) | Run disagreements | Both run | Keep disagreements given both run |
|---|---:|---:|---:|
| Qwen4 vs Kev-0.8B | 30/124 | 86 | 4/86 |
| Qwen4 vs Kev-4B | 19/124 | 103 | 4/103 |
| Qwen4 vs train mean | 9/124 | 114 | 20/114 |
| Kev-0.8B vs Kev-4B | 31/124 | 84 | 5/84 |
| Kev-0.8B vs train mean | 35/124 | 88 | 14/88 |
| Kev-4B vs train mean | 14/124 | 110 | 18/110 |

| Pair (181-row full roster) | Run disagreements | Both run | Keep disagreements given both run |
|---|---:|---:|---:|
| Kev-0.8B vs Kev-4B | 44/181 | 123 | 9/123 |
| Kev-0.8B vs train mean | 49/181 | 131 | 19/131 |
| Kev-4B vs train mean | 23/181 | 158 | 24/158 |

The per-row "where" stays private on the data host: `01fa832a…` carries the per-proposal list for
Local. Only these aggregate counts are published.

## Exp 1 — full-roster Kev and train-mean sensitivity

181/181 rows, 21 starts, no Qwen4 row. **This 181-row check is a post-hoc, unregistered sensitivity
requested after the primary intersection; it is not a pre-registered analysis.** Mean RPS:

| Arm | Pooled RPS | Pooled 95 % CI | Equal-task RPS | Equal-task 95 % CI |
|---|---:|---|---:|---|
| **train mean** | **0.02134** | [0.01600, 0.02627] | **0.01976** | [0.01461, 0.02353] |
| Kev-4B | 0.02407 | [0.01890, 0.02925] | 0.02165 | [0.01688, 0.02484] |
| Kev-0.8B | 0.03669 | [0.02932, 0.04307] | 0.03206 | [0.02730, 0.03549] |

Contrasts (positive means the left arm is worse):

| Contrast | Pooled estimate | Pooled 95 % CI | Equal-task estimate | Equal-task 95 % CI |
|---|---:|---|---:|---|
| kev-0.8b − kev-4b | +0.012616 | [0.006928, 0.018073] | +0.010417 | [0.006524, 0.014954] |
| kev-0.8b − train_mean | +0.015347 | [0.008183, 0.021755] | +0.012306 | [0.007314, 0.017666] |
| kev-4b − train_mean | +0.002732 | [0.000179, 0.005268] | +0.001889 | [−0.000564, 0.004059] |

## By-task results

Both JSONs carry `by_task`; the runbook deliverable is paired dev RPS by task with row and
search-start counts. **Every task has exactly 3 search starts**, so a within-task start bootstrap
has 10 distinct resamples per task, and percentile intervals over 21 clusters tend to be narrow.
Intervals whose edges sit close to zero should be read as fragile rather than decisive: in
particular Kev-4B − train mean pooled [0.00018, 0.00527] and equal-task [−0.00006, 0.00648], and
the Qwen4 − Kev-0.8B upper bound −0.00156.

Exp 1 (124-row intersection; RPS point estimates, lower is better):

| Task | Roster rows | Qwen4 valid | Starts | Qwen4 | Kev-0.8B | Kev-4B | Train mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| digits_mlp | 19 | 13 | 3 | 0.022864 | 0.044060 | 0.031959 | 0.025493 |
| openml_breast_w | 16 | 7 | 3 | 0.005074 | 0.001304 | 0.001282 | 0.000493 |
| openml_climate | 29 | 16 | 3 | 0.068755 | 0.068653 | 0.063759 | 0.058807 |
| openml_credit_approval | 29 | 21 | 3 | 0.006595 | 0.004162 | 0.003599 | 0.003664 |
| openml_ionosphere | 23 | 15 | 3 | 0.013611 | 0.012081 | 0.012493 | 0.012604 |
| openml_sonar | 27 | 21 | 3 | 0.018802 | 0.013365 | 0.004974 | 0.006927 |
| tabular_mlp | 38 | 31 | 3 | 0.041804 | 0.092121 | 0.055411 | 0.037972 |

Train mean is lowest in 3 of 7 tasks (breast_w, climate, tabular_mlp). Kev-4B is lowest on sonar and
on credit_approval (by 0.000065). Kev-0.8B is lowest on ionosphere, where all four arms lie within
0.0015. Qwen4 is lowest only on digits_mlp. The pooled deficit comes mainly from tabular_mlp and
climate, the two largest-RPS tasks.

Exp 2 mean-seed `distill − direct` by task (negative favours distillation; 95 % start-bootstrap CI):

| Task | Rows | Starts | Mean seed difference | 95 % CI |
|---|---:|---:|---:|---|
| digits_mlp | 19 | 3 | −0.002084 | [−0.003966, 0.001421] |
| openml_breast_w | 16 | 3 | +0.000022 | [−0.000609, 0.000240] |
| openml_climate | 29 | 3 | +0.002040 | [−0.000295, 0.004734] |
| openml_credit_approval | 29 | 3 | −0.000450 | [−0.001520, 0.000155] |
| openml_ionosphere | 23 | 3 | −0.000852 | [−0.001455, 0.001431] |
| openml_sonar | 27 | 3 | +0.000976 | [0.000342, 0.001358] |
| tabular_mlp | 38 | 3 | −0.000851 | [−0.001616, −0.000414] |

The task intervals are unadjusted; tabular_mlp and sonar are 2 of 7, so do not read them as effects.

## Coverage, overlap and exclusions

The Qwen4 coverage range is **7/16 (openml_breast_w, 44 %) to 31/38 (tabular_mlp, 82 %)**;
openml_climate is 16/29 (55 %). The 124-row primary is conditional on that teacher-valid subset.

`dev_starts_also_present_in_kev_phase1_count = 21` is **the entire 21-start dev roster**, not a
hidden subset. All 21 starts contributed Sweep 1 rows to the Kev checkpoints' *selection* data
(`val`/`val_seen`, used for LR choice, best-checkpoint choice and temperature, plus the secondary
`val_seen`); code-enforced, **none contributed Kev training rows**. The Kev key filter removed no row
beyond PRE-DUP: the 10 `pre_dup_train_repeat+kev_phase1_repeat` exclusions are all also PRE-DUP, and
there are zero Kev-only exclusions. No retained dev row repeats a configuration pair Kev saw in fit
or selection. The start-level familiarity would favour Kev, so it strengthens rather than weakens
the reading that Kev does not beat train mean; both Kev arms are equally exposed, and Exp 2's paired
contrast cancels it to first order. Because the set is the whole roster, keeping the identity list
private withholds nothing.

## Exp 2 — paired distillation

181/181 dev rows in every seed and arm; 2,000 paired-start bootstrap draws, seed 20261206.
Contrast is `distill RPS − direct RPS` (negative favours distillation).

| Seed | Pooled estimate | Pooled 95 % CI | Equal-task estimate | Equal-task 95 % CI |
|---|---:|---|---:|---|
| 0 | +0.000018 | [−0.000551, 0.000559] | −0.000036 | [−0.000591, 0.000501] |
| 1 | −0.000049 | [−0.000776, 0.000671] | −0.000170 | [−0.000827, 0.000575] |
| 2 | −0.000279 | [−0.000787, 0.000230] | −0.000307 | [−0.000761, 0.000270] |
| mean seed difference | −0.000104 | [−0.000688, 0.000471] | −0.000171 | [−0.000712, 0.000432] |

The setup-inclusive `distill − direct` training seconds are `−24.81`, `−25.06`, `−24.55` per seed
(mean `−24.81 s`). **This is an order/setup artefact, not a cost saving:** the direct arm ran first,
so the subtraction does not estimate an incremental training cost.

## Pins, inputs and environment

| Item | SHA-256 / value |
|---|---|
| Scoring base | `f43b8e6b7a1167230f76da8b557a55d90cfc0dde` |
| `qwen4_pilot.py` scorer | `c8c8779d2495048e0f7434d31566c3130895091f37f1fb7d5a3a268d14384ab7` |
| `kev_distill_pilot.py` scorer | `06b62af986cd779008e194b206803f0e00301c8f804f00dffa3c26e66cb068c7` |
| Roster manifest | `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b` |
| Qwen4 dev predictions | `a6b40e7f647805b74d8384cf3b6a98d7de066584b557cc75edfd5152919a7e71` |
| Kev-0.8B dev predictions | `74e7be62098f6a16935dece5dc7f437a8d378a914f2efeace653808d750dd5f8` |
| Kev-4B dev predictions | `429bdea08c2bfc3806b980e27a106f319001105928ebe94cd4078fc3df0a8ded` |
| Exp 2 fit seeds 0/1/2 | `33899cde…`, `8aa7018b…`, `1282a3ff…` |
| Exp 1 full-roster helper that ran | `3f32d2d42928286565ae2e97686c17308ad8b57c96d74c4c1fc69d7013ebe42a` |
| Sweep 2 release receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Test/evaluation rows read | **0** |

## Tests and review

- Focused scorer suite on this branch: `test_qwen4_pilot.py` + `test_kev_distill_pilot.py`
  → **11 passed in 3.44 s** (Mac, NumPy 2.5.5; no code in this branch changes the scorer).
  The independent reviewer saw 7 passed, 1 skipped with torch absent.
- No repository code, scorer, prediction, receipt, roster or target was changed. The only
  committed artefacts are the three aggregate JSONs, this report, the commands and the two
  data-host helper scripts (`score_full_roster.py`, `sanitize.py`).
- **Independent review required; not self-approved.** This revision answers B1, M1, m1–m4 and
  n1–n5 of `QWEN4_KEV_SCORING_REVIEW_20261206.md`; the coordinator routes a delta re-check. The
  Local readout and the coordinator's merge remain pending this record. Publication to `main` is
  the coordinator's.

## Attempt record

`attempt-20261206-a` on `deepthought`. Exp 1 and Exp 2 were written at `17:12:33` and `17:12:37`
CET. The first tmux invocation exited 22 after those two outputs because the full-roster helper
had not been copied into the attempt directory; no output was recomputed and a second tmux
(`qwen4-kev-score-deepthought-20261206-b`) ran only the full-roster check, sanitization and
hashing at `17:13:32` CET (`STATUS_FINISH` EXIT=0). The first invocation is disclosed here; it
did not change any scorer input or output.
