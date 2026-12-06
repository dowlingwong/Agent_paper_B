# Qwen4 / Kev Exp 1 and Exp 2 — frozen development scoring on the data host

Task `compute/20261206-03` and `compute/20261206-04` (scoring handoffs `local/20261206-04`,
`local/20261206-05`, cleared by `local/20261206-29`). Development only. Scoring base
`f43b8e6b7a1167230f76da8b557a55d90cfc0dde`; base of this branch `6631a0b3808ebc65b7f5fceadb99e031232fe122`.

## Result (five lines)

- **PASS, CPU only, no GPU and no new model run.** The three frozen scorers ran at the scoring base on
  `deepthought` with the released Sweep 2 train/dev roster; exit 0, 0 GPU-hours.
- **Exp 1 primary three-model intersection: 124/181 dev rows, 21 search starts.** Pooled RPS
  `qwen4 − kev-0.8b = −0.013057` (95 % start-bootstrap CI `[−0.021860, −0.001562]`) and
  `qwen4 − kev-4b = −0.000512` (`[−0.004351, 0.003868]`). Train mean has the **lowest RPS** of the four arms on these rows: `qwen4 − train_mean = +0.004854` and both Kev arms are worse (`kev-0.8b − train_mean = +0.017912`, `kev-4b − train_mean = +0.005366`).
- **Exp 1 full-roster Kev sensitivity: 181/181 rows.** `kev-0.8b − kev-4b = +0.012616`
  (`[0.006928, 0.018073]`); `kev-4b − train_mean = +0.002732` (`[0.000179, 0.005268]`).
- **Exp 2 paired distillation: 181/181 rows, three seeds.** Mean seed difference
  `distill − direct = −0.000104` (95 % CI `[−0.000688, 0.000471]`); per seed `+0.000018`,
  `−0.000049`, `−0.000279`. The student contrast is centred on zero at this sample size.
- **Deliverable is aggregate-only.** Private scorer outputs (`01fa832a…`, `49a17a44…`, `51b28295…`)
  contain per-proposal diagnostics and stay on the data host; the committed JSONs drop
  `decision_disagreements` and proposal IDs. The Qwen4 coverage loss is carried as reported
  (`56 invalid_output`, `1 truncated` on dev; task range 13/19 to 31/38).

## What ran

Host `deepthought` (ETP), CPU only, as `dwong`; fresh checkout
`/ceph/dwong/qwen4_20261206/repo-score` at the scoring base; Python
`/home/dwong/anaconda3/bin/python3` 3.12.2 with NumPy 1.26.4. The data host holds the released
roster and the private targets; only aggregate JSON left the host.

| Command | Output | SHA-256 |
|---|---|---|
| `python -m r1.c3.train.qwen4_pilot score` | `exp1-score.private.json` | `01fa832aa51f952a1270154ed4be65fdda365ea6bb1b35ef27a6dab3d594be05` |
| `python -m r1.c3.train.kev_distill_pilot score` | `exp2-score.private.json` | `49a17a441320ca898aebce37ddfcf4e588e8c0a3714dcb5365338baa56b39d82` |
| full-roster Kev/train-mean check | `exp1-kev-full-roster.json` (sanitized in place) | `51b282950f1e3ae972f3919c3f63119ea45a01de2948b86f6ef93c5d6b91f2fd` |

Public (committed) digests: `exp1-score.json` `9f038de1eb104ba87fd5f0f31ec022cefb65b35ec83152dc8e35a07588d0c2d0`,
`exp2-score.json` `6357cab437392dc26dec63f696c07cd261892b7d3e33f1b0622933f8f7667caf`,
`exp1-kev-full-roster.json` `f4d3ff6ae058b41812741d8756e77d39dac4ab56a426a2eaad41b5bd1668c0ad`.

Exact command lines are in `COMMANDS.md`; the roster, prediction and fit digests are repeated there.

## Exp 1 — primary three-model intersection

`common_rows=124`, `roster_rows=181`, `roster_search_starts=21`. Contrasts are
`RPS(left) − RPS(right)`: lower RPS is better, so a negative value favours the left arm.

| Contrast | Pooled estimate | Pooled 95 % CI | Equal-task estimate | Equal-task 95 % CI |
|---|---:|---|---:|---|
| qwen4 − kev-0.8b | −0.013057 | [−0.021860, −0.001562] | −0.008320 | [−0.013974, −0.001639] |
| qwen4 − kev-4b | −0.000512 | [−0.004351, 0.003868] | +0.000576 | [−0.002520, 0.004954] |
| qwen4 − train_mean | +0.004854 | [0.003185, 0.006424] | +0.004507 | [0.002440, 0.005918] |
| kev-0.8b − kev-4b | +0.012546 | [0.003482, 0.020148] | +0.008896 | [0.003398, 0.015087] |
| kev-0.8b − train_mean | +0.017912 | [0.006010, 0.026733] | +0.012826 | [0.005911, 0.018652] |
| kev-4b − train_mean | +0.005366 | [0.001361, 0.008827] | +0.003931 | [−0.000056, 0.006482] |

Coverage: Qwen4 124/181 valid (56 `invalid_output`, 1 `truncated`); Kev-0.8B and Kev-4B 181/181.
Qwen4 valid rows by task: digits_mlp 13/19, openml_breast_w 7/16, openml_climate 16/29,
openml_credit_approval 21/29, openml_ionosphere 15/23, openml_sonar 21/27, tabular_mlp 31/38.
The 124-row comparison is therefore teacher-selected; the full-roster check below excludes Qwen4.

## Exp 1 — full-roster Kev and train-mean sensitivity

181/181 rows, 21 starts, no Qwen4 row. Pooled estimates and CIs:

| Contrast | Pooled estimate | Pooled 95 % CI | Equal-task estimate | Equal-task 95 % CI |
|---|---:|---|---:|---|
| kev-0.8b − kev-4b | +0.012616 | [0.006928, 0.018073] | +0.010417 | [0.006524, 0.014954] |
| kev-0.8b − train_mean | +0.015347 | [0.008183, 0.021755] | +0.012306 | [0.007314, 0.017666] |
| kev-4b − train_mean | +0.002732 | [0.000179, 0.005268] | +0.001889 | [−0.000564, 0.004059] |

`dev_starts_also_present_in_kev_phase1_count = 21`: **all 21 dev search starts also occur in the Kev Phase 1
fit/selection exposure**. The roster manifest excludes the exact overlapping proposal keys, but the
start-level exposure remains; the 124-row primary is conditional on Qwen4's task-dependent valid
coverage and on this exposure control, not a fresh-start estimate. The IDs remain private.

## Exp 2 — paired distillation

181/181 dev rows in every seed and arm; 2,000 paired-start bootstrap draws, seed 20261206.
Contrast is `distill RPS − direct RPS` (negative favours distillation).

| Seed | Pooled estimate | Pooled 95 % CI |
|---|---:|---|
| 0 | +0.000018 | [−0.000551, 0.000559] |
| 1 | −0.000049 | [−0.000777, 0.000671] |
| 2 | −0.000279 | [−0.000787, 0.000230] |
| mean seed difference | −0.000104 | [−0.000688, 0.000471] |

Equal-task mean difference `−0.000171` (95 % CI `[−0.000712, 0.000432]`). The setup-inclusive
`distill − direct` training seconds are `−24.81`, `−25.06`, `−24.55` per seed (mean `−24.81 s`),
with `direct` run first as recorded in the Exp 2 report.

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
| Sweep 2 release receipt | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| Test/evaluation rows read | **0** |

## Tests and review

- Focused scorer suite on this branch: `test_qwen4_pilot.py` + `test_kev_distill_pilot.py`
  → **11 passed in 3.44 s** (Mac, NumPy 2.5.5; no code in this branch changes the scorer).
- No repository code, scorer, prediction, receipt, roster or target was changed. The only
  committed artefacts are the three aggregate JSONs, this report, the commands and the two
  data-host helper scripts (`score_full_roster.py`, `sanitize.py`).
- **Independent review required; not self-approved.** The Local readout and the coordinator's
  merge remain pending this record. Publication to `main` is the coordinator's.

## Attempt record

`attempt-20261206-a` on `deepthought`. Exp 1 and Exp 2 were written at `17:12:33` and `17:12:37`
CET. The first tmux invocation exited 22 after those two outputs because the full-roster helper
had not been copied into the attempt directory; no output was recomputed and a second tmux
(`qwen4-kev-score-deepthought-20261206-b`) ran only the full-roster check, sanitization and
hashing at `17:13:32` CET (`STATUS_FINISH` EXIT=0). The first invocation is disclosed here; it
did not change any scorer input or output.
