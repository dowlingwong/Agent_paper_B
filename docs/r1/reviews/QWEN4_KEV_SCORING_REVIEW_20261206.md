# Independent tier-E review: Qwen4/Kev Exp 1 and Exp 2 frozen dev scoring

Reviewer: independent tier-E reviewer (scratch clone; committed bytes only; no host access).
Date: 6 Dec 2026. Development-only evidence.

| | Value |
|---|---|
| Candidate branch | `compute-20261206-03-04-scoring` |
| Candidate tip | `2fe01d530c3d5d1168801f815e5c72860982d874` |
| Files reviewed | `docs/r1/reports/qwen4_kev_scoring_20261206/` (REPORT.md, COMMANDS.md, STATUS.txt, exp1-score.json, exp1-kev-full-roster.json, exp2-score.json, sanitize.py, score_full_roster.py, MANIFEST.sha256) |
| Frozen scorers | `r1/c3/train/qwen4_pilot.py` (Exp 1), `r1/c3/train/kev_distill_pilot.py` (Exp 2), plus `r1/c3/train/metrics.py::rps` |
| Authorities | `docs/r1/proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md`, `docs/r1/proposals/QWEN4_KEV_EXP2_DISTILLATION_20261206.md`, runbook `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` (Experiments 1-2 table) |
| Run records | `docs/r1/reports/qwen4_kev_exp1_20261206/`, `docs/r1/reports/qwen4_kev_exp2_20261206/` |

**Bottom line.** The numbers are sound. The record's own headline sentence reads them backwards. In the
committed JSONs, **the task train-mean baseline has the lowest (best) RPS of every forecaster.** That holds
on the 124-row intersection and on the 181-row full roster. Neither Kev arm beats it, and neither does
Qwen4. REPORT.md says "both Kev arms beat train mean on the same rows". That is a sign error in the
narrative, and it inverts the main Exp 1 conclusion (B1). The runbook asks for the run/keep-decision
diagnostic. It is in the JSON but is not reported or interpreted in REPORT.md (M1).

## Correct reading of the results

### What each number is (from the code)

- `metrics.rps` is the ranked probability score, a **loss**. Lower is better. No skill score is
  computed anywhere in these outputs.
- `qwen4_pilot.score` builds `arms = (qwen4, kev-0.8b, kev-4b, train_mean)` in that order (the
  `ARMS` zip in `main`, then `train_mean` appended). The first columns are the **mean RPS of each arm**.
  The column named `"A - B"` is the per-row `RPS(A) − RPS(B)`, averaged (`scores[i] - scores[j]` over
  `combinations`). **A positive value means A is worse than B.** The committed columns check out
  arithmetically, for example 0.027954 − 0.041011 = −0.013057. The full-roster helper calls the same
  `score()` with only the two Kev arms, giving `(kev-0.8b, kev-4b, train_mean)`.
- `kev_distill_pilot.score_pairs` computes per row `RPS(distill) − RPS(direct)` for each seed and their
  mean. **Negative favours distillation.** REPORT.md states this correctly.
- CIs are percentile 95 % intervals from 2,000 draws (seed 20261206) that resample whole search starts
  within each task, jointly across arms or seeds (`_estimate`). Pooled weights rows equally.
  Equal-task averages the seven task means.

### Exp 1 (a): 124-row three-model intersection (Qwen4-valid rows, 21 starts, 7 tasks)

Mean RPS (lower is better), pooled [95 % CI] / equal-task [95 % CI]:

| Arm | Pooled | Equal-task |
|---|---|---|
| **train mean** | **0.02310** [0.01609, 0.02992] | **0.02085** [0.01420, 0.02521] |
| Qwen4 | 0.02795 [0.02004, 0.03547] | 0.02536 [0.01750, 0.03000] |
| Kev-4B | 0.02847 [0.02061, 0.03646] | 0.02478 [0.01623, 0.02960] |
| Kev-0.8B | 0.04101 [0.02880, 0.05087] | 0.03368 [0.02593, 0.03827] |

Ranking: **train mean best; Qwen4 and Kev-4B tied behind it; Kev-0.8B worst.**

- Qwen4 is worse than train mean: +0.00485 [0.00319, 0.00642] pooled; +0.00451 [0.00244, 0.00592]
  equal-task.
- Kev-4B is worse than train mean: +0.00537 [0.00136, 0.00883] pooled. Equal-task it is +0.00393
  [−0.00006, 0.00648], so the interval just includes zero.
- Kev-0.8B is worse than train mean: +0.01791 [0.00601, 0.02673] pooled; +0.01283 [0.00591, 0.01865]
  equal-task.
- Qwen4 beats Kev-0.8B: −0.01306 [−0.02186, −0.00156] pooled; −0.00832 [−0.01397, −0.00164] equal-task.
- Qwen4 and Kev-4B cannot be told apart: −0.00051 [−0.00435, 0.00387] pooled; +0.00058 [−0.00252,
  0.00495] equal-task.
- Kev-4B beats Kev-0.8B: 0.8B − 4B = +0.01255 [0.00348, 0.02015] pooled; +0.00890 [0.00340, 0.01509]
  equal-task.
- By task (point estimates only), train mean has the lowest RPS in 3 of 7 tasks: breast_w, climate
  and tabular_mlp. Kev-4B is lowest on sonar and on credit_approval (by 0.0001). Kev-0.8B is lowest on
  ionosphere, where all four are within 0.0015. Qwen4 is lowest only on digits_mlp. The pooled gap
  against train mean comes mainly from tabular_mlp and climate, the two largest-RPS tasks.
- This subset is selected by teacher validity: 124 of 181 rows, with per-task Qwen4 coverage from
  7/16 (breast_w) to 31/38 (tabular_mlp). Train mean scores 0.02310 here against 0.02134 on the full
  roster, so the retained rows are slightly harder than average.

### Exp 1 (b): 181-row full roster (Kev and train mean only; a post-hoc sensitivity, not pre-registered)

| Arm | Pooled | Equal-task |
|---|---|---|
| **train mean** | **0.02134** [0.01600, 0.02627] | **0.01976** [0.01461, 0.02353] |
| Kev-4B | 0.02407 [0.01890, 0.02925] | 0.02165 [0.01688, 0.02484] |
| Kev-0.8B | 0.03669 [0.02932, 0.04307] | 0.03206 [0.02730, 0.03549] |

Ranking: **train mean best, then Kev-4B, then Kev-0.8B.**

- Kev-4B is worse than train mean: +0.00273 [0.00018, 0.00527] pooled. Equal-task it is +0.00189
  [−0.00056, 0.00406], which includes zero.
- Kev-0.8B is worse than train mean: +0.01535 [0.00818, 0.02176] pooled; +0.01231 [0.00731, 0.01767]
  equal-task.
- Kev-0.8B is worse than Kev-4B: +0.01262 [0.00693, 0.01807] pooled; +0.01042 [0.00652, 0.01495]
  equal-task.
- By task, Kev-4B is slightly better than train mean on sonar, credit_approval, ionosphere and climate.
  It is clearly worse on tabular_mlp (0.0474 vs 0.0331) and digits_mlp, and slightly worse on breast_w.

Plain language: no learned forecaster beats the task's mean training-label distribution at this sample
size. The best of them (Kev-4B, Qwen4) are about 0.003-0.005 RPS worse. On the equal-task weighting,
Kev-4B is roughly tied with train mean. Qwen4 matches Kev-4B and clearly beats Kev-0.8B.

### Run/keep decision diagnostic (in the JSONs, missing from REPORT.md)

Common price 0.1 × node noise. The keep check uses the logged trial delta, conditional on both arms
running.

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

These counts are descriptive. They show how often swapping forecasters would flip a decision. They do
not show whether the flip helps.

### Exp 2: paired distillation (181/181 rows, three seeds)

`RPS(distill) − RPS(direct)`, negative favours distillation:

| | Pooled [95 % CI] | Equal-task [95 % CI] |
|---|---|---|
| seed 0 | +0.000018 [−0.000551, 0.000559] | −0.000036 [−0.000591, 0.000501] |
| seed 1 | −0.000049 [−0.000776, 0.000671] | −0.000170 [−0.000827, 0.000575] |
| seed 2 | −0.000279 [−0.000787, 0.000230] | −0.000307 [−0.000761, 0.000270] |
| mean of seeds | **−0.000104 [−0.000688, 0.000471]** | **−0.000171 [−0.000712, 0.000432]** |

Plain language: adding Qwen4 soft targets has no detectable effect on Kev-0.8B student dev RPS. The
interval rules out effects larger than about ±0.0007 RPS. That is an order of magnitude smaller than
the 0.003-0.005 gap between the forecasters and train mean. Per task, the mean-seed effect favours
distillation on tabular_mlp (−0.00085 [−0.00162, −0.00041]) and favours direct on sonar (+0.00098
[0.00034, 0.00136]). These are 2 of 7 unadjusted task intervals, so do not read them as an effect.
The intervals cover search-start variation only, conditional on the three fixed seeds. The distill
arm's setup-inclusive training time is about 24.8 s shorter per seed. That is an order effect, since
direct ran first, and not a cost saving.

### Overlap and exclusions: what they mean for Kev

- **Field meaning (code).** `_kev_exposure` collects every verified Kev Phase 1 Stage S row:
  `train`, `val` and `val_seen`. It **requires** that `train` rows sit on P3-train starts and that
  `val`/`val_seen` rows sit on P3-dev starts. Otherwise preparation raises, so test starts are also
  impossible. `select_rosters` returns `overlap = dev instances ∩ kev_starts`. So
  `dev_starts_also_present_in_kev_phase1_count = 21` means that **every one of the 21 dev search
  starts contributed Sweep 1 rows to the Kev checkpoints' selection data**. Selection data here means
  `val`, used for LR choice, best-checkpoint choice and temperature, plus the secondary `val_seen`.
  Code-enforced: **none contributed training rows.** Because the count equals the whole dev roster,
  the undisclosed identity list is just the full dev start set. Withholding it hides nothing.
- **Exclusion applied.** Yes. `select_rosters` drops any dev row whose configuration-pair key is in
  `kev_keys`. Every such row was also a PRE-DUP train-start repeat. That gives the 10
  `pre_dup_train_repeat+kev_phase1_repeat` exclusions, with zero `kev_phase1_repeat`-only rows. So the
  Kev key filter removed no row beyond PRE-DUP. No retained dev row repeats a configuration pair Kev
  saw in fit or selection.
- **Interpretation.** Kev's dev scores are not clean "unseen search start" generalisation. Each Kev
  checkpoint was selected on audited Sweep 1 outcomes from the same 21 starts, so Kev has start-level
  familiarity. Qwen4 and train mean do not. Any bias from this would favour Kev, which strengthens
  rather than weakens the reading that Kev does not beat train mean. Kev-0.8B and Kev-4B are equally
  exposed, so their contrast is less affected. "Qwen4 ≈ Kev-4B" holds against an exposure that favours
  Kev. In Exp 2 both students start from the same Kev-0.8B checkpoint, so the paired contrast cancels
  this to first order.

## Verification performed

- **Candidate tip.** `2fe01d530c3d5d1168801f815e5c72860982d874`, one commit on `6631a0b38`. The diff
  touches only the nine files in `docs/r1/reports/qwen4_kev_scoring_20261206/`.
- **Frozen code.** The scoring base `f43b8e6b` is an ancestor of `main`. `qwen4_pilot.py` sha256 is
  `c8c8779d…4ab7` and `kev_distill_pilot.py` is `06b62af9…68c7`, identical at the scoring base, on
  `main` and at the tip. The values hard-coded in `_meta` match.
- **Frozen inputs.**
  - Roster `dd10715a…eb9b` matches the Exp 1 run record and receipts.
  - The Qwen4, Kev-0.8B and Kev-4B dev prediction digests (`a6b40e7f…`, `74e7be62…`, `429bdea0…`)
    match the Exp 1 REPORT, `run-record.json` and the dev receipts.
  - The Exp 2 fit digests `33899cde…`, `8aa7018b…`, `1282a3ff…` equal the sha256 of the committed
    `fit-seed-{0,1,2}.json`. Each has seed = index, roster `dd10715a…` and teacher `69620f09…`.
  - `training_seconds_difference` recomputes exactly from the committed fit files.
- **Test/evaluation rows.** The scorers read only `manifest.json`, `{train,dev}.targets.jsonl`,
  `exclusions.jsonl`, the predictions and the fit records. All pass `_safe_path`, which refuses
  test/eval/audit/sealed path components, symlinks and evidence trees. The full-roster helper reads the
  same files through the same guards. "0 test/evaluation rows read" is consistent with the code. It
  cannot be checked on the host.
- **Manifest.** `shasum -a 256 -c MANIFEST.sha256` gives 8/8 OK. The committed JSON digests match
  REPORT.md.
- **Sanitisation.**
  - The three public JSONs contain no proposal IDs or start IDs. The only string values are digests,
    task names and a scope label.
  - `decision_disagreements`, the per-proposal list, is absent. The start list is replaced by its
    count.
  - `by_task` keys are task names only.
  - `exp2-score.json` never had per-proposal content.
- **Helpers do what they claim.**
  - `sanitize.py` pops `decision_disagreements`, replaces the start list with its count and adds
    `_meta` with the private-source digest. It changes no number.
  - `score_full_roster.py` re-verifies the roster manifest and receipt, then calls the frozen
    `pilot.score` on the two Kev forecasts. It asserts 181 rows and 21 starts, drops disagreements
    and writes with `xb`.
  - The bytes that ran were the attempt-directory copy `full_roster.py`. Their identity with the
    committed file is asserted, not evidenced (n2).
- **Internal consistency.**
  - For all three JSONs, pooled = row-weighted mean of `by_task` estimates and equal-task =
    unweighted mean, to below 1e-19.
  - Every task keeps all 3 starts in the 124-row intersection, so no task is lost.
  - Coverage (56 `invalid_output`, 1 `truncated`, 124 valid) matches the run record.
- **Bootstrap.** By whole search start within task, joint across arms (Exp 1) and across seeds and
  arms (Exp 2), 2,000 draws, seed 20261206, percentile. This is as the protocols specify.
- **Tests.** `r1/tests/test_qwen4_pilot.py` + `r1/tests/test_kev_distill_pilot.py` at the tip on this
  Mac (Python 3.11): 7 passed, 1 skipped (the torch-dependent Exp 2 test; torch is absent here). Compute
  reported 11 passed in its environment. Nothing in the candidate changes code.

## Findings

### BLOCKING

**B1. Headline sign error: REPORT.md says Kev beats train mean, and the data say the opposite.**
In "Result (five lines)", bullet 2 says "both Kev arms beat train mean on the same rows". REPORT.md's
own convention is `RPS(left) − RPS(right)`, with positive meaning the left arm is worse. The
committed `kev-0.8b − train_mean = +0.017912` [0.006010, 0.026733] and `kev-4b − train_mean = +0.005366`
[0.001361, 0.008827] therefore mean that **train mean beats both Kev arms**. The per-arm RPS columns in
`exp1-score.json` confirm it: train mean 0.02310, Kev-4B 0.02847, Kev-0.8B 0.04101. The same applies to
the full roster, where Kev-4B − train mean = +0.002732 and REPORT.md gives no direction. The summary also
leaves out that `qwen4 − train_mean = +0.004854` [0.003185, 0.006424]: Qwen4 is worse than train mean.
This misstates the central Exp 1 finding in the record that Local will read out.

Remedy, text only, with no rerun and no change to any JSON:
- Correct bullet 2 to say that train mean has the lowest RPS and beats Qwen4, Kev-4B and Kev-0.8B on
  the 124 rows.
- State the direction for bullet 3.
- Add the per-arm mean RPS rows (already in the JSON) to both Exp 1 tables, so the ranking can be read
  directly.

### MAJOR

**M1. The run/keep-decision diagnostic required by the runbook and the Exp 1 protocol is not
reported.** Runbook Experiment 1 asks to "Report where forecasts would change a run or keep decision
under the same fixed rule". The protocol requires run-decision disagreement at 0.1 × node noise and
keep disagreement given both run. The aggregate counts are committed in
`exp1-score.json`/`exp1-kev-full-roster.json` (`decision_diagnostics`). REPORT.md neither tables nor
mentions them, and it mentions `decision_disagreements` only as something removed. Remedy: add the two
tables above, or equivalent, with the caveat that they are descriptive.
- The per-proposal "where" stays private on the data host, which is the correct choice.
- State that the private file `01fa832a…` holds the per-row list for Local.

### MINOR

**m1. Wrong Qwen4 coverage range in the summary.** Bullet 5 gives the "task range 13/19 to 31/38".
Those are just the alphabetically first and last tasks. The actual range is **7/16 (openml_breast_w,
44 %) to 31/38 (tabular_mlp, 82 %)**, and climate is 16/29 (55 %). The body table is correct.

**m2. Start-level overlap not interpreted.** REPORT.md gives `dev_starts_also_present_in_kev_phase1_count
= 21` and says "the IDs remain private", with no further explanation. It should say three things:
- 21 is the entire dev roster.
- The overlap is through Kev's Sweep 1 selection data (`val`/`val_seen`) only, never Kev training rows.
- The key-level Kev filter removed no row beyond PRE-DUP (10 joint exclusions, 0 Kev-only).

Without this, the protocol's instruction to separate start overlap from configuration-pair overlap is
left to the reader. The interpretation is under "Overlap and exclusions" above. Because the set is the
whole dev roster, "IDs remain private" withholds nothing. Say so, rather than implying a hidden subset.

**m3. By-task results and the bootstrap's resolution are not in the narrative.** The runbook
deliverable is "paired dev RPS by task, with row and search-start counts". `by_task` is in the JSONs,
but REPORT.md has no by-task table. The pooled Kev/Qwen4 deficit is concentrated in tabular_mlp (and
climate on the intersection). Also, every task has exactly 3 starts, so a within-task start bootstrap
has 10 distinct resamples per task, and percentile intervals over 21 clusters tend to be narrow. The
intervals whose edges sit close to zero should be read as fragile rather than decisive:
- Kev-4B − train mean, pooled [0.00018, 0.00527] and equal-task [−0.00006, 0.00648].
- Qwen4 − Kev-0.8B upper bound −0.00156.

The method is protocol-conformant, so the remedy is a sentence plus a by-task table.

**m4. The full-roster check is post-hoc.** The 181-row Kev/train-mean scoring is not in either
protocol. Its helper is sound and uses the frozen `score()`, but REPORT.md should label it an
unregistered sensitivity.

### NIT

- n1. Rounding: the equal-task `kev-0.8b − train_mean` is 0.0128266, which rounds to 0.012827, but
  REPORT.md has 0.012826. The Exp 2 seed-1 pooled lower bound is −0.00077635, which rounds to
  −0.000776, but REPORT.md has −0.000777.
- n2. "The three frozen scorers ran": only two scorers are frozen. The third run is an uncommitted-path
  helper (`full_roster.py` in the attempt directory). REPORT.md asserts it equals `score_full_roster.py`
  but gives no digest of the bytes that ran.
- n3. "exp1-kev-full-roster.json (sanitized in place)": `sanitize.py` writes a new file under
  `public/` and does not edit in place. The helper had already dropped the disagreements.
- n4. The `_meta` scorer hashes in `sanitize.py` are hard-coded constants, not measured at run time.
  They do match `main`.
- n5. Exp 2's −24.8 s training-time difference is best labelled an order/setup artefact (direct ran
  first), not an incremental training cost.

## Summary

Scoring ran at the frozen code on the frozen predictions and fits. The aggregation and bootstrap are as
specified, the deliverable leaks nothing, and the manifests verify. The committed numbers can be used.
REPORT.md's interpretive summary cannot be used as written. It reverses the Kev-vs-train-mean comparison
and leaves out that train mean beats every forecaster (B1), and it omits the required decision
diagnostic (M1). Both fixes are text-only edits to REPORT.md and its manifest line. No rerun is needed.

FINAL VERDICT: NOT ACCEPTED @ 2fe01d530c3d5d1168801f815e5c72860982d874
