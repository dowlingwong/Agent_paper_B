# Paper B · When Does Better Prediction Improve Automated Research?

[Operating rule](SCIENTIFIC_AUTHORITY.md) · Owner pause applies until explicit restart. One Science agent handles design, scientific review, interpretation and within-scope frozen changes. Explore on development inputs, test engineering changes, use one stage record and one released verdict for evidence.

**ICML 2027 working plan · 15 December 2026.** A proposal is cheap to write, expensive to train and noisy
to evaluate. Should the controller use the content of this particular edit, or will a threshold fitted
once for the task deliver the same final result? We ask how much information about the current proposal
helps at three levels. The endpoint remains **fresh-seed audited terminal gain at matched
caps**. The framing follows the T0 readouts. It does not turn the new comparisons into preregistered tests.

[Decision record](../docs/r1/PLAN.md#10-open-decisions) · [Execution and figure specifications](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) · [Literature](../docs/r1/references/ICML_RESEARCH_POSITIONING_20261212.md) · [Paper C](PAPER_C_PLAN.md)

Use the [shared batch protocol](../docs/r1/runbooks/BATCH_EXECUTION.md) only for authorized future
multi-root work. Preserve complete paired starts, stage limits and independent audits.

## 1. One question, three measurements

| Where information could help | What to compare on the same units | What the answer supports |
|---|---|---|
| Before execution | Forecast the distribution of an independently audited increment. Compare ranked probability score (RPS, lower is better) against a training-only task distribution, then a context-matched control. | Incremental predictive accuracy for that proposer, model version and split. |
| At execute/skip and keep/discard | Freeze the decision rule. Report which actions change, their direction, runs consumed and priced one-step value. Retain the registered A3/A5 versus A2 gate. | A saved evaluation has a declared price. An accurate forecast can leave every action unchanged. |
| At the end of search | Compare independent terminal audits on paired starts. Show simple thresholds and actual cost alongside the declared contrasts. | The effect of deploying each whole policy, including future proposals reached with saved runs. Attribution to edit information requires the new intervention. |

A small improvement in a distributional score may occur far from the decision boundary. A large change near
the boundary can still have little value if the two choices are nearly tied. Conversely, an early choice
can alter the rest of the search. These are separately testable explanations. The three estimates use
different populations and counterfactuals. Do not multiply them, fit a mediation story to them or infer
that an improvement in the first must pass through the other two.

### LeadingOnes · When is it worth reading the proposal?

Under R1-BC-DACBENCH, use the [LeadingOnes experiment](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#e-dacbench-controls-and-transfer)
to test the execute/skip mechanism. A proposer offers radius $r$ for a uniform flip of $r$ distinct bits. Both controllers
know the length, current score, radius distribution and price. Only one sees the offered radius before
paying. Both retain an improvement after exact observation. Keep the forecasts fixed across prices.

Write $u_r$ for the expected retained increment given $r$ at this state. Observing the offer is worth
$E[(u_r-g)_+]-(E[u_r]-g)_+$ per proposal. It matters when offers fall on both sides of the price $g$.
With length 50, score 4 and equally likely radii 1 and 8, the predicted gain at prices 0.02, 0.10 and
0.20 is respectively 0, about 0.030 and 0 in fitness units. Treat these as known checks. On new
instances compare exact and learned forecasts, changed actions and net gain, including agreements.

Paper C uses the same transition law to **choose** a radius. Here the radius is offered. This check
isolates screening. The threshold study addresses noisy retention, and fresh matched autoresearch
campaigns address how saved runs affect terminal gain. Keep these estimates and units separate.
See the [study and derivations](../docs/r1/references/DACBench_study.md).

### December development results and controller choice

- Keep Gemma 4 31B-it as proposer and direct supervised learning on measured labels for Kev.
  [Teacher and SFT comparisons](../docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md) concern implementation.
  Improvement over an untrained base answers a different question from beating a task prior.
- Earlier Sweep 1 models transferred to Sweep 2 dev. Across 124 common edits, task mean RPS was 0.0231
  versus 0.0285 for Kev-4B. The expanded 181-edit check covers 21 starts. Explain the missing teacher
  coverage and selection overlap. Substitution changed 23 execution choices and 24 keep decisions among
  158 jointly run edits. Kev saved 21 runs. Priced utility changed by −0.0336 per edit
  [−0.1035, +0.0084] with start-level resampling. Show the influential Kev-only run.
  [Development decision analysis](../docs/r1/reports/kev_decision_value_20261207/REPORT.md)
- In the [later training and selection study](../docs/r1/reports/p4_phase2_learning_readout_20261207/README.md), uncalibrated Kev-4B showed +0.147 pooled RPS skill on 371 dev
  edits. Give the exact training data, model selection, normalization and temperature for each row.
  Never splice the earlier replay into the later frozen A5 result. The registered gate tests A2.
  The [A4 supplement](../docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md) fits constant no-effect (0) and conditional positive (0.475) probabilities. Only predicted size varies. Explain this calibration collapse per R1-A4-CALIBRATION-DISCLOSURE.
- For C1 report false and missed keeps, selection bias and wasted evaluations with each sweep's eligible
  denominator and label uncertainty. Show when the decision can actually be changed. Do not infer the
  fraction correct among never-executed edits without independent outcomes.

### Selection bias and budget accounting

Search feedback selects the incumbent. Evaluate it against the start on ten independent paired seeds in
D.3. This separates selection on search noise from measured gain on new seeds of the same task.
A claim about unseen tasks requires held-out tasks. Five of seven primary nodes share an OpenML family.
Report raw task units and the declared normalized outcome together. Count charged training attempts,
verification, manager calls, tokens, sidecar service and audit cost separately. Mark missing counters
as unmeasured, including A0 duplicates until coverage is established.

**Simple comparator.** LADDER runs each valid proposal once, keeps the first valid result and subsequently
keeps if the observed increment $H>c_d\sigma_d$. Its task coefficient maximizes retained logged label gain
on a 121-point development grid from −3 to +3 by 0.05. Five of seven [fitted thresholds](../docs/r1/reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md) are negative.
There is no learned proposal score, skip screen or repeat verification. At $c_d=-0.8$, a result of
$-0.3\sigma_d$ is kept while a strict positive-gain rule discards it. Report calibration data and costs.
This signed-margin adaptation does not inherit the original Ladder leaderboard guarantee.

| Released comparison on 126 common starts | Estimate in node SD units | Reading |
|---|---|---|
| [D.3a](../docs/r1/reports/d3a_analysis_20261201/RECORD.md), 882 campaigns | A2 − A0 = −0.040 [−0.183, +0.103] | 0/8 Holm rejections |
| [D.3b](../docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md), 252 additional campaigns | A5 − A2 = +0.231 [+0.028, +0.433], adjusted p = 0.129. A5 − A0 = +0.191 [−0.007, +0.388] | 0/5 Holm rejections |
| [Same-proposer context](../docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) | LADDER mean 0.702 with 20.23 calls versus A5 mean 0.695 with 26.15 calls | Descriptive marginal means. Neither equivalence nor superiority follows. |
| [HPO references](../docs/r1/reports/hpo_ref_final_20261211/RECORD.md), 252 additional campaigns | RS − A0 = −0.209 [−0.656, +0.237]. SMAC3 − A0 = +0.053 [−0.330, +0.436] | Changing the proposer changes the system being compared. |

Intervals above are unadjusted 95% paired t intervals. Campaign counts do not increase the number of
independent tasks. Preserve both full contrast families and [coverage limits](../docs/r1/reports/D3A_MECHANISM_COVERAGE_20261201.md).
Keep rev 7 §7.4 verbatim with the R1-D3A-READING-B qualification in the appendix. A failure to reject
leaves both equivalence and the bottleneck question open.

**Exploratory heterogeneity.** Subtract the [released node means](../docs/r1/reports/d3b_final_20261210/analysis.json)
within each task. Keep all seven in the figure. The two large A5 − A2 effects motivated this check
after inspection. They do not define a target population for a confirmatory claim.

| Task or sensitivity summary | A5 − A2 | A5 − LADDER |
|---|---:|---:|
| Digits | −0.030 | −0.136 |
| Breast-w | +0.000 | −0.014 |
| Climate | +0.566 | +0.065 |
| Credit approval | −0.075 | −0.040 |
| Ionosphere | +0.025 | +0.101 |
| Sonar | −0.033 | +0.005 |
| Tabular | +1.163 | −0.026 |
| Mean excluding both tabular and climate, post hoc | −0.023 | −0.017 |
| Range of seven means omitting one task at a time | +0.076 to +0.282 | −0.024 to +0.015 |

These are differences of means in node SD units. The last row is a sensitivity range, not a confidence
interval. Even tasks where A5 improves on A2 can be competitive under a simple margin. To test the
mechanism, hold the decision rule fixed and change its access to edit-specific information.

### When one-step decisions suffice

Under no feedback and no information (NF/NI) with a fixed run price, the one-step calculation has an exact
interpretation. Distinguish that setting from a hard cap, for which a saved run has state-dependent value.
In [the finite control](../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md), both prices give action
agreement on all 32 paired seeds. With three credits, a signal accurate with probability 3/4 changes
planner value from 3/8 to 9/16 when delivered before the next choice. Late delivery leaves both at 3/8.
Label these exact synthetic values. Credit Paper C once. It owns new evidence on continuation effects.

**Candidate proposition for the main text.** For a non-inert Gaussian increment with mean $\mu$, variance
$\tau^2>0$, independent Gaussian observation noise of variance $\sigma^2$, and inert mass $\pi$, set
$s^2=\tau^2+\sigma^2$. The keep threshold is $t^*=-\mu\sigma^2/\tau^2$. Excess expected loss from
a task threshold $\tilde t$ at the same execution opportunity satisfies

$$
0\le R(\tilde t)-R(t^*)\le
\frac{(1-\pi)\tau^2}{2\sqrt{2\pi}\,s^3}(\tilde t-t^*)^2 .
$$

Check notation against the manuscript proof. Across edits the bound depends on weighted dispersion **and**
offset from the weighted center. A tight cluster around the chosen threshold limits potential benefit.
A loose upper bound permits either outcome. It gives no lower bound, execution benefit or campaign guarantee.
Estimated conditional parameters give a proxy. They never certify an oracle bound on real data.
Promote only after the independent proof review and coordinator spot check, controlled numerical checks
and an out-of-sample empirical test specified in runbook §4C. Report discrepancies and negative tests.
If evidence is weak, keep the full proposition in the appendix and explain the limitation in the text.

### What this evidence establishes for Paper C

Paper B estimates the value of current-edit information, including its whole-policy consequences. No
D.3 arm identifies the value of anticipating future search. Paper C needs alternative continuations
and a prediction made **before** choosing the action. SFT, distillation and model size are ways to
implement a predictor. Do not label B's forecaster a trajectory learner.

## 2. Design

| Part | Content | Rows |
|---|---|---|
| LeadingOnes | CPU, offered radii, matched context-only and proposal-aware decisions across prices. Report forecast error, action switches and priced gain separately. | R1-BC-DACBENCH |
| T0 | Eight CPU nodes, single-parameter edits; seven in the primary set, `openml_wdbc` a sensitivity row. Two sweeps (7B manager; `gemma4_31b` thinking off), 18 instances per node, W = 20 | R1-MAIN-PROPOSER, PRE-WDBC |
| T1 | Eight GPU nodes from MLAgentBench, MLGym and autoresearch, with code-level diffs and 12 instances per node. Eligible expansion nodes join G.5 through an addendum after G.1b determinism PASS. For the expansion, the MLGym nodes enter the arms and primary gate and the 1GC nodes are reported separately. | R1-T1-D21-SCOPE, R1-STEP-ORDER, R1-G5-S9 |
| Arms | A0 default; A1 index policy; A2 A1 + rule layer; A3 tabular forecaster; A4 calibrated size-only self-assessment; A5 fine-tuned small LM; A6 after the gate only | R1-C3 (ladder), R1-ARMS-DECISIONS |
| Offline gate | A3 and A5 against A2: IQM of gap closed and probability of improvement, Holm; split 1/3 : 1/6 : 1/2; price 0.1 σ_node; simulated power 0.36 at effect 0.3 (0.26 for T1 × 6) | R1-BX-D8-V3-A/B, R1-BX-D8-CONFIRM-V31 |
| D.3a | T0, seven nodes × 18 new instances, W = 20, 80 LLM calls; arms A0, A0R, A1, A2, FIXR3, EGATE, LADDER; Y = audited final-vs-start gain / σ_node, K = 10 | R1-D3-MIN, R1-MINSUB-CHOICES (4), R1-D3-DECOMP |
| D.3b | A3, A5 as frozen, on D.3a's instances; contrasts against A2, A0 and A5 − A3; not conditional on the gate | R1-D3B-UNCONDITIONAL |
| D.3c | T1 pilot nodes `mlab_cifar10`, `mlgym_fmnist`, `mlgym_breakout_minatar`; A0, A2, A3, A5; descriptive | R1-D3-ORDER |
| Secondary outcomes | Budget curve Y(w), compute per campaign, runs-to-match, mechanism counts, offline–online agreement, learning by tier | R1-D3-OUTCOMES2 |
| Reference rows | Random search with de-duplication and SMAC3 as the proposer on T0 | R1-D3-HPO-REF |

Cut from the submission (R1-SUBMISSION-CUTS): tier T2, the API proposer, arm R-B, the aggregation round, the
debiased-memory A/B, the information-matched TabPFN comparison. Optional work enters if it is complete and reviewed
when the four required parts are, and never delays them (R1-STEP-ORDER).

## 3. Evidence and release order

The minimum package stays C1, C2, the single registered C3 read and T0 D.3. See R1-SUBMISSION-MIN,
R1-PROOF-POLICY and R1-STEP-ORDER together. The [C1 read](../docs/r1/reports/c1_full_20261213/README.md)
and primary gate read are complete. R1-GATE-PRIMARY-READ-COMPLETE records non-pass with limited power.
Use the published records and preserve the original interpretation. Keep DACBench outside these families.

## 4. Order of steps (R1-STEP-ORDER)

1. Start the shared CPU checks and the LeadingOnes price sweep alongside the existing information
   ablation. Freeze validation instances before evaluating new policies. Keep closed reads closed.
2. Prioritize a matched information ablation and the threshold mechanism study on authorized development
   data. A frozen common-policy live comparison requires a new declaration. Until then, scope the title
   and abstract to the evidence available. Budget randomization follows the feasibility review.
3. Keep D.3c descriptive. The deadline never cuts a required step. Optional studies do not delay the
   four required parts. If identification remains open, report a comparison of policies and explicitly
   leave the value of proposal content unresolved. Avoid promising a causal mechanism in the title.
4. Review the manuscript against runbook §3, including the discussion, actual figures, references,
   anonymous reproducibility and outcome-specific limitations. The ICML target does not authorize submission.

## 5. Time, sharing and GPU-hours (R1-CARD-SHARE, R1-NO-TIMEOUT)

- A job may share a card with another process when its memory fits. Speed is not a result. An attempt lost to the
  card or the host is retried only as an authorized infrastructure failure within its allowance; the author accepts that risk.
- No wall-clock limit decides a check or an outcome. The run budget of a proposal (T1: 3 × the slowest census record;
  T0: 600 s) stays part of the task, and it decides only on an attempt that had its card to itself.
- GPU-hour figures are reporting thresholds: expansion G.1b 40; G.5 425; P.4 phase 1 40 (the probe counts); D.3a's
  projection 140. Reaching one is reported to the author at once and does not stop the work unless a defect is found.

## 6. Next actions by owner

Local owns input provenance and analysis checks. Compute owns authorized execution and full cost records.
Science specifies the information, threshold and cap contrasts before new data. Writer works in the
standalone manuscript repository. Coordinator reviews, reconciles launch pins and records the reviewed
manuscript commit. See [the work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership).

## 7. Author decisions

Use the [live decision list](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/AUTHOR.md) for
reserved author decisions. Science handles within-scope designs and protected-operation decisions under the operating rule.
