# Qwen4 / Kev priority experiments — combined summary (6–7 Dec 2026)

**Status.** All three author-directed development experiments are complete, independently reviewed and on
`main`. Development evidence only: no canonical plan was changed, no test or evaluation data was read, and
nothing here is a gate input. Authority: runbook §2 "Qwen4 and Kev priority experiments (6 Dec 2026)" in
[`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md)
(merged `1171f19f`). Prepared by the coordinator (Claude Code session ca57c183) for the author's planning;
the decision on canonical use is the author's.

## One-line results

| # | Question | Result | Recommendation |
|---|---|---|---|
| 1 | Does Qwen4-35B-A3B forecast immediate edit gain better than Kev and the task baseline? | **No learned forecaster beats the task's mean training-label distribution.** Qwen4 ≈ Kev-4B; Kev-0.8B worst. | Do not promote the Qwen4 teacher; keep train mean as the forecast reference. |
| 2 | Does adding Qwen4 soft targets (KL) to Kev-0.8B SFT help? | **Null**: distill − direct −0.0001 RPS [−0.0007, 0.0005] over 3 seeds. | Keep direct SFT; no distillation in the mainline. |
| 3 | Is Qwen4 a better code-edit proposer than Gemma 4 31B on MLAgentBench CIFAR-10? | **No**: Qwen4 − Gemma audited gain −0.053 (Gemma higher on 6/8 starts). Weak evidence (8 seed replicates). | Keep Gemma 4 31B as the proposer. |

**Overall:** change nothing in the canonical plan; mark the runbook §2 Qwen4/Kev subsection complete.
Optional development follow-ups: fix the teacher output contract (see Exp 1 limitation) and Gemma's
docstring-quote copy loop (see Exp 3).

## Exp 1 — teacher comparison (immediate-edit gain forecasts)

Released Sweep 2 train/dev partition; frozen protocol and scorer; 12-bin forecasts scored by RPS
(a loss: lower is better); start-level bootstrap.

| Forecaster | dev RPS, 124-row common set (pooled / equal-task) | dev RPS, all 181 rows |
|---|---|---|
| Task train-mean | **0.0231** / 0.0209 | **0.0213** |
| Qwen4-35B-A3B (Q4_K_M) | 0.0280 / 0.0254 | — (coverage 124/181) |
| Kev-4B (Phase 1) | 0.0285 / 0.0248 | 0.0241 |
| Kev-0.8B (Phase 1) | 0.0410 / 0.0337 | 0.0367 |

Key contrasts (pooled, 95 % CI): Qwen4 − train-mean +0.00485 [0.00319, 0.00642]; Qwen4 − Kev-4B
−0.0005 [−0.0044, 0.0039]; Qwen4 − Kev-0.8B −0.0131 [−0.0219, −0.0016]; Kev-4B − train-mean
+0.0054 [0.0014, 0.0088] (124 rows), +0.0027 [0.0002, 0.0053] (181 rows). Decision diagnostic:
Qwen4 instead of train-mean flips 9/124 run and 20/114 keep decisions.

Limitations: Qwen4 returned 56 invalid + 1 truncated of 181 dev outputs (216 + 1 of 757 train), so the
124-row set is teacher-selected (task coverage 7/16 to 31/38); the likely cause is the ±0.001 sum
tolerance against two-decimal outputs, not truncation. All 21 dev starts also appear in Kev's Phase 1
selection data (not its training data; exact key overlaps were excluded), which could only favour Kev.
Only three starts per task. The 181-row check was not pre-registered.

## Exp 2 — Qwen4 → Kev-0.8B distillation

Same initial weights, the same 540 paired training rows (those with a valid teacher forecast), same steps
(68), seeds 0–2, order and selection; only the 0.5 × KL(teacher ‖ student) term differs (fixed before scoring).

| Seed | distill − direct dev RPS (pooled, 95 % CI) |
|---|---|
| 0 | +0.000018 [−0.000551, 0.000559] |
| 1 | −0.000049 [−0.000777, 0.000671] |
| 2 | −0.000279 [−0.000787, 0.000230] |
| **Mean** | **−0.000104 [−0.000688, 0.000471]** (equal-task −0.000171 [−0.000712, 0.000432]) |

Limitations: neither arm is a full-roster fine-tune (both restricted to 540 rows); the ~25 s per-seed
training-time difference is an ordering artefact (direct ran first), not a saving.

## Exp 3 — paired CIFAR-10 proposer pilot

MLAgentBench CIFAR-10 development harness; one frozen controller; 8 fresh paired starts
(33110101–33110108); 20 experiment runs / ≤ 80 manager calls per search; start and final configurations
audited on the same 10 fresh validation seeds outside the search budget. Both arms: same prompt,
llama.cpp binary and flags (32k context, reasoning off, q8_0 K/V, one sequence), Q4_K_M, temperature 0.2,
max 4,096 tokens; requests differ only in the model name.

| Start | Qwen4 gain | Gemma 4 gain | Q − G |
|---|---:|---:|---:|
| 33110101 | 0.13508 | 0.27346 | −0.13838 |
| 33110102 | 0.31452 | 0.32846 | −0.01394 |
| 33110103 | 0.33694 | 0.31816 | +0.01878 |
| 33110104 | 0.24272 | 0.30694 | −0.06422 |
| 33110105 | 0.34034 | 0.26912 | +0.07122 |
| 33110106 | 0.19992 | 0.28580 | −0.08588 |
| 33110107 | 0.14184 | 0.30524 | −0.16340 |
| 33110108 | 0.23020 | 0.27728 | −0.04708 |
| **Mean** | | | **−0.0528625** |

Percentile bootstrap interval [−0.1030, −0.0015] (10,000 paired-start resamples); the reviewer notes it is
too narrow for 8 pairs (t-test p ≈ 0.098, Wilcoxon p ≈ 0.148, sign test 2/8). On the five starts where both
arms reached 20 runs, Gemma was higher on all five (mean −0.093; descriptive, not pre-registered).

| Arm | Calls | Valid | Executed | Crashed runs | Kept | Duplicates | Prompt / completion tokens |
|---|---:|---:|---:|---:|---:|---:|---|
| Qwen4-35B-A3B | 194 | 171 (88 %) | 160 | 60 | 39 | 11 | 273,026 / 125,379 |
| Gemma 4 31B | 360 | 156 (43 %) | 146 | 14 | 75 | 10 | 483,569 / 153,950 |

Gemma's low valid rate is mostly one repeated copy error (a docstring's closing triple quote reproduced as
two quotes; 188 of 204 refusals), which looped in its three call-capped campaigns. Budget is matched by the
SPEC's first-cap rule, not by realised runs (160 vs 146), which works against Gemma. The eight starts are
seed replicates of one baseline script, not different starting configurations.

## Cost

| Item | GPU-h | Other |
|---|---:|---|
| Exp 1 inference (Qwen4 0.1979 on deepthought2 L40S; Kev 0.0549 on Ada) | 0.25 | Qwen4 668,631 tokens (all rows) |
| Exp 2 training (3 seeds × 2 arms, Ada) | 0.16 | ~676,520 student prompt tokens (2 epochs) |
| Exp 1/2 scoring (deepthought, CPU) | 0 | — |
| Exp 3 (Ada) | 13.64 held | worker held 4.36 (active 2.72), proposers 8.95, preserved first STOP 0.33; 756,595 + 279,329 tokens |
| **Total** | **≈ 14.1 held** | ≈ 1.7 M LLM tokens + student tokens |

## Records (all on `main`)

- Exp 1: protocol [`docs/r1/proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md`](../proposals/QWEN4_KEV_EXP1_PROTOCOL_20261206.md); run record [`qwen4_kev_exp1_20261206/`](qwen4_kev_exp1_20261206/REPORT.md); review [`QWEN4_KEV_EXP1_EXP2_RUN_REVIEW_20261206.md`](../reviews/QWEN4_KEV_EXP1_EXP2_RUN_REVIEW_20261206.md).
- Exp 2: package [`docs/r1/proposals/QWEN4_KEV_EXP2_DISTILLATION_20261206.md`](../proposals/QWEN4_KEV_EXP2_DISTILLATION_20261206.md); run record [`qwen4_kev_exp2_20261206/`](qwen4_kev_exp2_20261206/REPORT.md).
- Exp 1 + 2 scoring: [`qwen4_kev_scoring_20261206/REPORT.md`](qwen4_kev_scoring_20261206/REPORT.md); review [`QWEN4_KEV_SCORING_REVIEW_20261206.md`](../reviews/QWEN4_KEV_SCORING_REVIEW_20261206.md) (round 1 caught a sign error in the narrative; the numbers were always correct); Local readout [`QWEN4_KEV_DEVELOPMENT_READOUT_20261206.md`](QWEN4_KEV_DEVELOPMENT_READOUT_20261206.md).
- Exp 3: spec [`docs/r1/proposals/qwen4_cifar10_pilot_20261206/`](../proposals/qwen4_cifar10_pilot_20261206/PROTOCOL.md); first-attempt STOP (harness `mount(2)` defect, fixed in the dev-only patch) [`qwen4_cifar10_exp3_20261206/`](qwen4_cifar10_exp3_20261206/REPORT.md); sealed rerun [`qwen4_cifar10_exp3_r2_20261206/REPORT.md`](qwen4_cifar10_exp3_r2_20261206/REPORT.md); independent review [`QWEN4_CIFAR10_EXP3_INDEPENDENT_REVIEW_20261206.md`](../reviews/QWEN4_CIFAR10_EXP3_INDEPENDENT_REVIEW_20261206.md).

Side note for Paper B planning: the evidence harness pin `cbf7a003` carries the same four-argument
`mount(2)` call in `ar_isolated.py`; any future sandboxed evidence run on Ada would hit it.
