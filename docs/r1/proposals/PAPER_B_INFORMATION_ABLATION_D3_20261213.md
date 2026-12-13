# Where did the calls go?

**Paper B · writer/20261213-11 · v1.1 · 13 December 2026 · post hoc, descriptive**

Companion to [the design, §3](PAPER_B_INFORMATION_ABLATION_20261213.md#3-what-did-the-live-policies-achieve).
The [D.3a table](../reports/d3a_g7_20261201/r1_d3_outcome_v2.json) supplies A0
(default), A2 (task index) and LADDER (fitted threshold). The [D.3b table](../reports/d3b_final_20261210/r1_d3_outcome_v2.json)
supplies A5 (Kev). The design binds both digests. Each task contributes the same
18 starts, one campaign per arm per start. All means and totals below use the 126
starts across seven tasks unless a checkpoint is missing. The four arms account
for 504 campaigns. No new campaign, audit or registered contrast enters these tables.

On Tabular, A2 logged 317 duplicate proposals and executed none of those flagged.
A5 logged 92 and executed none. The 225 fewer rule skips came with 86 additional
value skips. A5 used 126 fewer calls and seven more runs. The policies could see
different proposals long before reaching a cap. A paired difference in spending
therefore describes how the searches unfolded. It cannot explain what would have
happened had both policies followed the same trajectory.

## Calls and charged runs

Count rule skips, value skips, logged duplicates proposed (Dup. P) and executed
(Dup. E), manager calls, charged worker runs and unused credits (20 minus runs)
by summing campaign fields. Calls/run is the mean of per-campaign calls divided
by charged runs. Cap counts campaigns ending at the 80-call cap before 20 runs.
Every other campaign ended on worker runs, so the reached-20 count is the number
of starts less Cap. Both counts simultaneous caps, classified under worker runs.
A dash marks [unmeasured A0 duplicates](../reports/D3A_MECHANISM_COVERAGE_20261201.md),
including differences involving A0. The other arms count logged flags on
featurized proposals. A rule skip can also reflect a no-op. Calls include requests
that never reached a decision. Counts of flags and skips can overlap.

| Task | Arm | Rule | Value | Dup. P | Dup. E | Calls | Runs | Calls/run | Unused | Cap | Both |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digits | A0 | 0 | 0 | — | — | 360 | 360 | 1.000 | 0 | 0 | 0 |
| Digits | A2 | 9 | 0 | 9 | 0 | 369 | 360 | 1.025 | 0 | 0 | 0 |
| Digits | A5 | 76 | 56 | 76 | 0 | 491 | 359 | 1.376 | 1 | 1 | 0 |
| Digits | LADDER | 0 | 0 | 23 | 23 | 360 | 360 | 1.000 | 0 | 0 | 0 |
| Breast-w | A0 | 0 | 0 | — | — | 377 | 360 | 1.047 | 0 | 0 | 0 |
| Breast-w | A2 | 64 | 110 | 64 | 0 | 547 | 360 | 1.519 | 0 | 0 | 0 |
| Breast-w | A5 | 45 | 0 | 45 | 0 | 424 | 360 | 1.178 | 0 | 0 | 0 |
| Breast-w | LADDER | 0 | 0 | 106 | 106 | 369 | 360 | 1.025 | 0 | 0 | 0 |
| Climate | A0 | 0 | 0 | — | — | 362 | 360 | 1.006 | 0 | 0 | 0 |
| Climate | A2 | 84 | 86 | 84 | 0 | 527 | 356 | 1.519 | 4 | 1 | 0 |
| Climate | A5 | 47 | 160 | 47 | 0 | 566 | 358 | 1.597 | 2 | 1 | 0 |
| Climate | LADDER | 0 | 0 | 130 | 130 | 362 | 360 | 1.006 | 0 | 0 | 0 |
| Credit approval | A0 | 0 | 0 | — | — | 364 | 360 | 1.011 | 0 | 0 | 0 |
| Credit approval | A2 | 80 | 0 | 80 | 0 | 446 | 360 | 1.239 | 0 | 0 | 0 |
| Credit approval | A5 | 111 | 0 | 111 | 0 | 477 | 360 | 1.325 | 0 | 0 | 0 |
| Credit approval | LADDER | 0 | 0 | 55 | 55 | 362 | 360 | 1.006 | 0 | 0 | 0 |
| Ionosphere | A0 | 0 | 0 | — | — | 366 | 360 | 1.017 | 0 | 0 | 0 |
| Ionosphere | A2 | 20 | 0 | 20 | 0 | 390 | 360 | 1.083 | 0 | 0 | 0 |
| Ionosphere | A5 | 20 | 0 | 20 | 0 | 385 | 360 | 1.069 | 0 | 0 | 0 |
| Ionosphere | LADDER | 0 | 0 | 50 | 50 | 364 | 360 | 1.011 | 0 | 0 | 0 |
| Sonar | A0 | 0 | 0 | — | — | 363 | 360 | 1.008 | 0 | 0 | 0 |
| Sonar | A2 | 54 | 0 | 54 | 0 | 420 | 360 | 1.167 | 0 | 0 | 0 |
| Sonar | A5 | 44 | 5 | 44 | 0 | 417 | 360 | 1.158 | 0 | 0 | 0 |
| Sonar | LADDER | 0 | 0 | 106 | 106 | 361 | 360 | 1.003 | 0 | 0 | 0 |
| Tabular | A0 | 0 | 0 | — | — | 363 | 360 | 1.008 | 0 | 0 | 0 |
| Tabular | A2 | 317 | 0 | 317 | 0 | 661 | 344 | 2.089 | 16 | 4 | 0 |
| Tabular | A5 | 92 | 86 | 92 | 0 | 535 | 351 | 1.668 | 9 | 1 | 0 |
| Tabular | LADDER | 0 | 0 | 17 | 17 | 371 | 360 | 1.031 | 0 | 0 | 0 |
| All | A0 | 0 | 0 | — | — | 2555 | 2520 | 1.014 | 0 | 0 | 0 |
| All | A2 | 628 | 196 | 628 | 0 | 3360 | 2500 | 1.377 | 20 | 5 | 0 |
| All | A5 | 435 | 307 | 435 | 0 | 3295 | 2508 | 1.339 | 12 | 3 | 0 |
| All | LADDER | 0 | 0 | 487 | 487 | 2549 | 2520 | 1.012 | 0 | 0 | 0 |

### Paired differences in spending

Subtract within start in the displayed order, then sum count differences and
average differences in calls/run. The change in reached-20 count is minus the
change in Cap. Compute before rounding throughout.

| Task | Arms | Rule | Value | Dup. P | Dup. E | Calls | Runs | Calls/run | Unused | Cap | Both |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Digits | A5 − A2 | +67 | +56 | +67 | +0 | +122 | −1 | +0.351 | +1 | +1 | +0 |
| Digits | A2 − A0 | +9 | +0 | — | — | +9 | +0 | +0.025 | +0 | +0 | +0 |
| Digits | A5 − LADDER | +76 | +56 | +53 | −23 | +131 | −1 | +0.376 | +1 | +1 | +0 |
| Breast-w | A5 − A2 | −19 | −110 | −19 | +0 | −123 | +0 | −0.342 | +0 | +0 | +0 |
| Breast-w | A2 − A0 | +64 | +110 | — | — | +170 | +0 | +0.472 | +0 | +0 | +0 |
| Breast-w | A5 − LADDER | +45 | +0 | −61 | −106 | +55 | +0 | +0.153 | +0 | +0 | +0 |
| Climate | A5 − A2 | −37 | +74 | −37 | +0 | +39 | +2 | +0.077 | −2 | +0 | +0 |
| Climate | A2 − A0 | +84 | +86 | — | — | +165 | −4 | +0.514 | +4 | +1 | +0 |
| Climate | A5 − LADDER | +47 | +160 | −83 | −130 | +204 | −2 | +0.591 | +2 | +1 | +0 |
| Credit approval | A5 − A2 | +31 | +0 | +31 | +0 | +31 | +0 | +0.086 | +0 | +0 | +0 |
| Credit approval | A2 − A0 | +80 | +0 | — | — | +82 | +0 | +0.228 | +0 | +0 | +0 |
| Credit approval | A5 − LADDER | +111 | +0 | +56 | −55 | +115 | +0 | +0.319 | +0 | +0 | +0 |
| Ionosphere | A5 − A2 | +0 | +0 | +0 | +0 | −5 | +0 | −0.014 | +0 | +0 | +0 |
| Ionosphere | A2 − A0 | +20 | +0 | — | — | +24 | +0 | +0.067 | +0 | +0 | +0 |
| Ionosphere | A5 − LADDER | +20 | +0 | −30 | −50 | +21 | +0 | +0.058 | +0 | +0 | +0 |
| Sonar | A5 − A2 | −10 | +5 | −10 | +0 | −3 | +0 | −0.008 | +0 | +0 | +0 |
| Sonar | A2 − A0 | +54 | +0 | — | — | +57 | +0 | +0.158 | +0 | +0 | +0 |
| Sonar | A5 − LADDER | +44 | +5 | −62 | −106 | +56 | +0 | +0.156 | +0 | +0 | +0 |
| Tabular | A5 − A2 | −225 | +86 | −225 | +0 | −126 | +7 | −0.421 | −7 | −3 | +0 |
| Tabular | A2 − A0 | +317 | +0 | — | — | +298 | −16 | +1.081 | +16 | +4 | +0 |
| Tabular | A5 − LADDER | +92 | +86 | +75 | −17 | +164 | −9 | +0.637 | +9 | +1 | +0 |
| All | A5 − A2 | −193 | +111 | −193 | +0 | −65 | +8 | −0.039 | −8 | −2 | +0 |
| All | A2 − A0 | +628 | +196 | — | — | +805 | −20 | +0.364 | +20 | +5 | +0 |
| All | A5 − LADDER | +435 | +307 | −52 | −487 | +746 | −12 | +0.327 | +12 | +3 | +0 |

## How much audited gain had search achieved at each run?

The numbered columns give the mean of `y_raw_w[str(w)] / sigma_node[node]`
among starts that reached run w. Parentheses give **missing starts** out of
18 per task or 126 overall. Final uses `y_raw` on all starts, including campaigns
stopped by the call cap. Every policy was given 20 runs. Checkpoints describe
progress under that announced budget. They do not measure changing the budget.

| Task | Arm | 5 | 10 | 15 | 20 | Final |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Digits | A0 | 1.844 (0) | 2.143 (0) | 2.209 (0) | 2.207 (0) | 2.207 |
| Digits | A2 | 1.844 (0) | 2.143 (0) | 2.216 (0) | 2.214 (0) | 2.214 |
| Digits | A5 | 1.989 (0) | 2.218 (0) | 2.157 (0) | 2.126 (1) | 2.183 |
| Digits | LADDER | 2.040 (0) | 2.511 (0) | 2.567 (0) | 2.319 (0) | 2.319 |
| Breast-w | A0 | 0.037 (0) | 0.041 (0) | 0.045 (0) | 0.043 (0) | 0.043 |
| Breast-w | A2 | 0.037 (0) | 0.037 (0) | 0.045 (0) | 0.043 (0) | 0.043 |
| Breast-w | A5 | 0.032 (0) | 0.009 (0) | 0.027 (0) | 0.044 (0) | 0.044 |
| Breast-w | LADDER | 0.058 (0) | 0.058 (0) | 0.058 (0) | 0.058 (0) | 0.058 |
| Climate | A0 | 0.510 (0) | 0.402 (0) | 0.440 (0) | 0.153 (0) | 0.153 |
| Climate | A2 | 0.510 (0) | 0.521 (0) | 0.557 (0) | 0.633 (1) | 0.561 |
| Climate | A5 | 1.119 (0) | 1.078 (0) | 1.129 (0) | 1.160 (1) | 1.127 |
| Climate | LADDER | 1.278 (0) | 1.115 (0) | 1.115 (0) | 1.062 (0) | 1.062 |
| Credit approval | A0 | −0.241 (0) | −0.244 (0) | −0.167 (0) | −0.104 (0) | −0.104 |
| Credit approval | A2 | −0.240 (0) | −0.242 (0) | −0.169 (0) | −0.070 (0) | −0.070 |
| Credit approval | A5 | −0.240 (0) | −0.237 (0) | −0.252 (0) | −0.145 (0) | −0.145 |
| Credit approval | LADDER | −0.269 (0) | −0.136 (0) | −0.131 (0) | −0.105 (0) | −0.105 |
| Ionosphere | A0 | −0.405 (0) | −0.320 (0) | −0.235 (0) | −0.230 (0) | −0.230 |
| Ionosphere | A2 | −0.405 (0) | −0.327 (0) | −0.237 (0) | −0.236 (0) | −0.236 |
| Ionosphere | A5 | −0.380 (0) | −0.288 (0) | −0.208 (0) | −0.211 (0) | −0.211 |
| Ionosphere | LADDER | −0.351 (0) | −0.254 (0) | −0.308 (0) | −0.312 (0) | −0.312 |
| Sonar | A0 | −0.067 (0) | −0.046 (0) | 0.048 (0) | 0.238 (0) | 0.238 |
| Sonar | A2 | −0.076 (0) | −0.152 (0) | −0.031 (0) | 0.166 (0) | 0.166 |
| Sonar | A5 | −0.067 (0) | −0.154 (0) | −0.007 (0) | 0.134 (0) | 0.134 |
| Sonar | LADDER | −0.157 (0) | −0.172 (0) | −0.091 (0) | 0.129 (0) | 0.129 |
| Tabular | A0 | 0.093 (0) | 0.445 (0) | 0.891 (0) | 1.226 (0) | 1.226 |
| Tabular | A2 | 0.067 (0) | −0.073 (0) | 0.479 (1) | 0.870 (4) | 0.573 |
| Tabular | A5 | 0.093 (0) | 0.521 (0) | 1.319 (1) | 1.890 (1) | 1.736 |
| Tabular | LADDER | −0.517 (0) | 0.137 (0) | 1.332 (0) | 1.762 (0) | 1.762 |
| All | A0 | 0.253 (0) | 0.346 (0) | 0.461 (0) | 0.505 (0) | 0.505 |
| All | A2 | 0.248 (0) | 0.272 (0) | 0.408 (1) | 0.504 (5) | 0.464 |
| All | A5 | 0.364 (0) | 0.450 (0) | 0.589 (1) | 0.689 (3) | 0.695 |
| All | LADDER | 0.297 (0) | 0.466 (0) | 0.649 (0) | 0.702 (0) | 0.702 |

### Differences on the same starts at the same run

For each checkpoint average the paired differences over starts where both entries
exist, weighting observed pairs equally in All. Parentheses give missing pairs.
Neither zero-fill nor carry forward a missing value. For example, on Tabular the
two arm means at 20 use 17 and 14 starts. Their difference would use different
populations. Comparing the same 14 gives +1.249. Final includes all 18 and gives
+1.163. See [the reviewer's independent calculation](https://github.com/dowlingwong/Agent_paper_B/blob/4d29ebb8282f3ca8dbfcc4bc1f11540dbd57ac6d/docs/r1/reviews/information_ablation_review_20261213/run_matched_yw.out).

| Task | Arms | 5 | 10 | 15 | 20 | Final |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Digits | A5 − A2 | +0.145 (0) | +0.075 (0) | −0.059 (0) | −0.057 (1) | −0.030 |
| Digits | A2 − A0 | +0.000 (0) | +0.000 (0) | +0.007 (0) | +0.007 (0) | +0.007 |
| Digits | A5 − LADDER | −0.051 (0) | −0.292 (0) | −0.409 (0) | −0.149 (1) | −0.136 |
| Breast-w | A5 − A2 | −0.005 (0) | −0.027 (0) | −0.019 (0) | +0.000 (0) | +0.000 |
| Breast-w | A2 − A0 | +0.000 (0) | −0.004 (0) | +0.000 (0) | +0.000 (0) | +0.000 |
| Breast-w | A5 − LADDER | −0.025 (0) | −0.048 (0) | −0.031 (0) | −0.014 (0) | −0.014 |
| Climate | A5 − A2 | +0.610 (0) | +0.557 (0) | +0.572 (0) | +0.635 (2) | +0.566 |
| Climate | A2 − A0 | +0.000 (0) | +0.120 (0) | +0.117 (0) | +0.253 (1) | +0.408 |
| Climate | A5 − LADDER | −0.159 (0) | −0.037 (0) | +0.014 (0) | +0.069 (1) | +0.065 |
| Credit approval | A5 − A2 | +0.000 (0) | +0.005 (0) | −0.083 (0) | −0.075 (0) | −0.075 |
| Credit approval | A2 − A0 | +0.001 (0) | +0.002 (0) | −0.002 (0) | +0.034 (0) | +0.034 |
| Credit approval | A5 − LADDER | +0.029 (0) | −0.101 (0) | −0.121 (0) | −0.040 (0) | −0.040 |
| Ionosphere | A5 − A2 | +0.025 (0) | +0.040 (0) | +0.029 (0) | +0.025 (0) | +0.025 |
| Ionosphere | A2 − A0 | +0.000 (0) | −0.008 (0) | −0.002 (0) | −0.006 (0) | −0.006 |
| Ionosphere | A5 − LADDER | −0.029 (0) | −0.033 (0) | +0.099 (0) | +0.101 (0) | +0.101 |
| Sonar | A5 − A2 | +0.009 (0) | −0.002 (0) | +0.024 (0) | −0.033 (0) | −0.033 |
| Sonar | A2 − A0 | −0.009 (0) | −0.106 (0) | −0.078 (0) | −0.071 (0) | −0.071 |
| Sonar | A5 − LADDER | +0.091 (0) | +0.018 (0) | +0.085 (0) | +0.005 (0) | +0.005 |
| Tabular | A5 − A2 | +0.026 (0) | +0.594 (0) | +0.841 (1) | +1.249 (4) | +1.163 |
| Tabular | A2 − A0 | −0.026 (0) | −0.517 (0) | −0.476 (1) | −0.553 (4) | −0.652 |
| Tabular | A5 − LADDER | +0.611 (0) | +0.385 (0) | +0.019 (1) | +0.179 (1) | −0.026 |
| All | A5 − A2 | +0.116 (0) | +0.177 (0) | +0.181 (1) | +0.212 (7) | +0.231 |
| All | A2 − A0 | −0.005 (0) | −0.073 (0) | −0.059 (1) | −0.034 (5) | −0.040 |
| All | A5 − LADDER | +0.067 (0) | −0.016 (0) | −0.050 (1) | +0.021 (3) | −0.006 |
