# Qwen4 and Kev development readout for Papers B and C

Tasks `local/20261206-04` and `local/20261206-05`. Published base
`a951e25c430c5626786829f87417dbf76c32fe60` includes the [accepted scoring record][scoring]
and the [independent delta review][review] at `6d5c46e41a788c47c3f502b7470f18fbc6ad8f68`.
The table reads the already accepted aggregate development results.

| Development experiment | Result | Observed cost |
|---|---|---|
| 1 · Immediate-gain forecast | On 124/181 dev rows from 21 starts, pooled RPS was 0.02310 for train mean, 0.02795 for Qwen4, 0.02847 for Kev-4B and 0.04101 for Kev-0.8B. Qwen4 − train mean was +0.004854 [0.003185, 0.006424]. Qwen4 − Kev-4B was −0.000512 [−0.004351, 0.003868]. Lower RPS is better. Equal-task scoring also put train mean first. | 0.2528 GPU-h for all forecast files, of which 0.1979 GPU-h was Qwen4. Qwen4 used 668,631 train/dev request tokens, plus 394 smoke tokens. CPU scoring used 0 GPU-h. [Inference record][exp1] |
| 2 · Qwen4-to-Kev-0.8B distillation | On 181/181 dev rows, mean across seeds 0–2 for distill − direct was −0.000104 RPS [−0.000688, 0.000471]. The equal-task difference was −0.000171 [−0.000712, 0.000432]. Both arms trained on the same 540 rows with valid teacher forecasts. | 0.1589 GPU-h across all six student runs. The shared Qwen4 train+dev inference run is already charged in Exp 1. Direct ran first for each seed, so the recorded setup-inclusive −24.81 s mean difference cannot isolate incremental training cost. [Training record][exp2] |
| 3 · CIFAR-10 code proposer | Pending. Ada attempt `qwen4_35b_a3b-33110101-a1` stopped in sandbox setup before any baseline, proposer call, candidate execution or audit. | The STOP record reports about 0.33 GPU-h held for the two servers and about 0.007 GPU-h active in smoke. [STOP record][exp3] |

In Exp 1, Qwen4 produced 124/181 valid dev forecasts. The 57 missing forecasts include 56 invalid outputs and one
truncation. Task coverage ranged from 7/16 to 31/38. The common set is therefore selected by teacher validity.
The post-hoc 181-row sensitivity keeps train mean first at 0.02134, followed by Kev-4B at 0.02407 and Kev-0.8B at
0.03669. All 21 dev starts also occurred in Kev Phase 1 selection data. No exact key overlaps survived PRE-DUP,
and the Phase 1 training rows did not include these starts. Each task contributes only three starts. Under the
fixed decision rule, Qwen4 versus train mean changed 9/124 run decisions and 20/114 keep decisions among rows
where both would run. These are disagreement counts. The per-task results, uncertainty and complete diagnostic
tables remain in the [scoring record][scoring].

Keep task train mean as the forecast reference. The observed RPS and coverage give no basis for promoting this
Qwen4 teacher configuration. The paired student interval gives no measurable development advantage for its
auxiliary KL term, so retain direct SFT as the reference. Defer the proposer decision until Compute returns the
independently reviewed paired audited gains and costs under `compute/20261206-05`. At that point the coordinator
can present all three development results together for an author decision on canonical use.

[scoring]: qwen4_kev_scoring_20261206/REPORT.md
[review]: ../reviews/QWEN4_KEV_SCORING_REVIEW_20261206.md
[exp1]: qwen4_kev_exp1_20261206/REPORT.md
[exp2]: qwen4_kev_exp2_20261206/REPORT.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/b2a7c1face4b4ac09da6a11ceb62873b34a26b9d/docs/r1/reports/qwen4_cifar10_exp3_20261206/REPORT.md
