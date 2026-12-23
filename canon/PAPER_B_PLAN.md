# Paper B · When Does Better Prediction Improve Automated Research?

**23 Dec 2026 · [R1-BC-QUALITY-EXPANSION-DEC23 & R1-BC-QUALITY-X2-X1-DEC23](../docs/r1/PLAN.md#10-open-decisions).** Execute the [quality-first expansion (E1–E6, X2, X1)](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#quality-first-six-experiment-expansion) within **100 GPU-h / 100 CPU-h for E1–E6** plus **125 GPU-h / 30 CPU-h for X2 and X1** after protecting `deepthought2` through the `R1-B-4A-REPEAT-1878` audit and single-use `§4A` release: **E1** exact C1/L1 negative-keep severity, audit-SE, parameter-family × phase attribution and dev incumbent-poisoning replay; **E2** `compute-68` phase calibration plus closed-loop zero-task-tuning `A2-PriorDecay` on D.3's 126 starts; **E3** same-backbone `Kev-4B-NoEdit` ablation and 140-root `2×2` E2 fork; **E5** streamlined `D.3c-Core` (24 starts × `A0 / A2 / A5` on T1 GPU code-editing tasks, ~46 GPU-h); **E6** `§4B-Core` (`W = 5` vs. `W = 40` budget interaction, ~16 GPU-h); **X2** `L3` LONO zero-shot unseen-task deployment (where per-task `LADDER` tuning is unavailable) plus `M3` `Nemotron 3.5 Lightning` proposer transfer (~55 GPU-h); and **X1** full end-to-end `2×2` closed-loop factorial deployment (168 fresh starts = 672 campaigns, ~60 GPU-h). Right-size `§4F` at the 24 Dec checkpoint (`N <= 84` starts, `<= 60 GPU-h`, or offline fallback) so `E3–E5`, `X2` and `X1` take GPU priority.

**22 Dec 2026 · R1-BC-JOINT-DESIGN.** Design the [joint B+C candidate](PAPER_BC_PLAN.md) first while retaining this standalone manuscript. Keep pre-execution forecasts, priced actions and whole-policy outcomes distinct. The proposed E2 interaction uses fresh paired roots (`E3` above). Neither §4A nor §4F supplies its factorial cells. See the [paired 2×2 protocol and merge criteria](../docs/r1/runbooks/PAPER_BC_PREDICTION_PLANNING.md).

[Operating rule](SCIENTIFIC_AUTHORITY.md) · Check the [current queue](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/STATE.md), holder and local pause flag before dispatch. One Science agent handles design, scientific review, interpretation and within-scope frozen changes. Explore on development inputs, test engineering changes, use one stage record and one released verdict for evidence.

**ICML 2027 working plan · 19 December 2026.** Does predictive generalization translate into
decision and trajectory generalization in automated research? On unfamiliar starts, does reading
the proposed edit improve on a task threshold or a controller that sees the history alone?
The endpoint remains **fresh-seed audited terminal gain at matched caps**. The new questions follow
the T0 readouts. Preserve the original analyses and label the new tests prospectively.

[Decision record](../docs/r1/PLAN.md#10-open-decisions) · [Execution and figure specifications](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) · [Literature](../docs/r1/references/ICML_RESEARCH_POSITIONING_20261212.md) · [Paper C](PAPER_C_PLAN.md)

**R1-BC-RESEARCH-QUESTIONS · [Shared research questions](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#the-three-research-questions).**
Paper B owns the transfer question. Hold the decision horizon fixed and vary what the predictor
learns about the current proposal. Paper C holds that immediate information fixed, tests when
one-step control suffices and trains Kev to identify where looking ahead pays off. B supplies
the immediate comparator and split definitions. C needs its own continuation labels and test roots.

**19 December · [R1-BC-PARALLEL-DEC19](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#parallel-experiments-and-budgets).**
Keep §4A on deepthought2. Advance §4F on independent hardware and disjoint starts now,
including single-card H200 qualification and an A100 fallback. Resolve the D.3c engineering
failure and restore the TASL pair for the separate descriptive comparison. Neither waits for
§4A results. Preserve every stage's own resource limits, analysis and decision.

**Scope frozen · R1-BC-ICML-FOCUS.** Keep the three shared questions fixed. Paper B has first
claim on compute for the matched edit comparison, paired terminal audits and submission checks.
On independent starts, report forecast skill, priced action value and terminal gain separately,
including failures to transfer. L2–L3 and the model studies serve that question. They cannot delay
the L1 comparison. Apply the [resource priority](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#research-scope-and-resource-priority)
to all work below.

**ICML 2027 priority.** The missing evidence concerns the value of the current edit on new starts.
First measure whether a strong forecaster uses it, changes decisions and improves priced outcomes.
Then test the most informative feasible whole-policy contrast on fresh starts. Keep the existing
T0 results visible regardless of the outcome. The [submission work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#paper-b-submission-priorities)
protects time for this comparison and the manuscript. The live confirmation follows R1-B-4A-CONFIRMATION.
It compares Kev (F) with history alone (X) on 329 new starts across seven familiar tasks, with
LADDER (L) as the simple reference. The 56 pilot pairs contributed sizing information only.
Keep the frozen ±0.20 task-SD region, direction test, conditional secondary, audit and
single-use release exactly as specified. This comparison cannot isolate edit alignment.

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

### How much does a wrong decision cost?

**R1-BC-EFFECT-SIZE · [Runbook §4I](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#i-effect-sizes-and-information-limits).** A count gives each error
the same weight. Pair it with the gain kept, the loss accepted, the improvement missed and the cost
of obtaining the feedback. Test whether a few decisions account for most of the loss and whether
a simple threshold reaches similar terminal quality at lower cost. An interval spanning zero
can leave practically important differences unresolved.

- **P0 · Acceptance and rejection.** In [C1, Sweep 2, seven primary tasks](../docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md#31-pooled-rows),
  188 of 520 accepted edits had nonpositive audited increments. Another 162 improved by less
  than the task margin (350 − 188) and 170 reached it (520 − 350). Of 1,695 discards, 617 had
  positive increments and 174 reached the margin. The 1,446 near-zero cases come from the full set of 2,215 edits.
  These totals leave the severity of the 188 unresolved. Separate exact ties, small losses and
  losses at least as large as the margin wherever eligible records permit. Keep unsupported
  amounts open. The 181-edit development replay below has its own model, population and price.
- **P0 · Search.** Show all 126 paired A5 and A2 outcomes with both tails, task labels, cost
  and first identifiable disagreement. On Tabular the difference of +1.163 task SD corresponds
  to +0.414 accuracy percentage points. On Climate +0.566 task SD means +0.00310 AUC.
  Keep the adjusted result and all seven tasks. Compare A5, A2 and LADDER on the same starts.
  Did one policy gain more above its starting score, lose less below it, or both? Separate
  those contributions from the number of wins and the influence of a handful of starts.
  A difference after two paths diverge motivates a paired fork in C but cannot identify
  which action caused it.
- **P1 · Phase and selection.** On common development histories ask whether a training task
  prior remains calibrated as budget runs down, and whether Kev or history alone changes
  priced decisions for the better. Keep these exploratory comparisons separate from §4F's
  four-policy comparison on new starts and from the running confirmation. Check coverage
  for a constant mix of the prior and the history forecast and a declining prior weight.
  Stage comparisons on logged histories cannot establish a need for trajectory RL.

### Generalization across starts, stages and tasks

Under R1-BC-GENERALIZATION, cross each held-out population with all three measurements.
For a fixed comparison, orient differences so positive means better. Report reference minus Kev
RPS, Kev minus reference priced utility and Kev minus reference audited terminal gain. Compare
the pattern across levels. If RPS improves and utility is imprecise, leave decision transfer
unresolved. Claim a practically negligible difference only against a declared margin.

| Level | Held out | What it tests |
|---|---|---|
| L1 · New instances | Independent initializations and data splits within a known task, with comparable starting quality and stage coverage | Does Kev generalize across runs of the same problem? |
| L2 · New initial states | Entire optimization stages on disjoint runs. Compare all stages → fresh runs as a control, early + middle → late, middle + late → early, and early + late → middle. | Does performance survive a shift in remaining room for improvement? The last split tests interpolation. |
| L3 · New tasks | One entire task or underlying dataset at a time. Separate zero-shot transfer from equal-budget few-shot calibration. | Can the controller transfer without fitting the target task? A new task family is a stronger, separate claim. |

For each supported level report the same three columns from §1, with separate denominators,
paired uncertainty and costs. Train and tune on source groups only. Keep each parent run and all
its descendants together. Use starting performance measured **before** the decision for stratification.
T0 varies training and split seeds together from a common task configuration. A seed split alone
cannot establish L2. C's SGD-DL v1.1 design samples one epoch, so it addresses L1 only. Use its
restore checks for a separate multi-stage design, then test B's frozen policies on independent
autoresearch starts. Keep the populations and outcomes separate.

### Does the selection objective matter?

Train one pool of Kev candidates by supervised fine-tuning. Hold the base, inputs, training roots,
candidate list, calibration procedure, price and action rule fixed. Change only the validation
criterion for choosing a candidate. **Kev-Pred** minimizes ranked probability score. **Kev-Decision**
maximizes supported one-step utility after evaluation costs. **Kev-Return**, a costed extension,
maximizes independently audited final gain on development campaigns. This is discrete outer
selection. A validation split alone provides no evidence about the benefit of bilevel optimization.

The [development reading](https://github.com/dowlingwong/Agent_paper_B/blob/cab4229075c657d6e36bf667f25e11609cf2c22b/reports/20261217-l1-m1-reading/SCIENCE_RULING.md)
separates a new start from an unfamiliar edit. Lead with the 940 rows without an exact
training match. Retain all 2,141 labelled rows used for selection, including 1,201 exact
matches. Of the 940, 405 repeat the edit on that task under a different configuration and
535 have no same-task edit match. Both subsets are post hoc. Show the lookup baseline.
Neither a match nor a fresh seed establishes whether the model memorized an outcome.

Reuse the three-fold development ranking check in [runbook §4F](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#f-generalization-and-outer-model-selection).
If the first two criteria choose different policies with measurable action disagreement, compare
their audited terminal gains on **new paired starts**, alongside fitted LADDER and a history-only
control. If both select the same policy, record the tie in behavior and avoid duplicate campaigns.
Keep this contrast separate from the F versus X confirmation in §4A.
Report a reversal in rankings, a failure to transfer or an imprecise result as observed.

### Four experiments on model choice and teaching

R1-BC-MODEL-STUDIES adds [four linked experiments](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#h-four-experiments-on-model-choice-and-teaching).
The first tests whether a weak forecaster could explain the earlier results. The others address
distinct questions and may proceed independently when their own prerequisites hold.

| Study | Comparison | Decision it informs |
|---|---|---|
| M1 · Forecast and decision quality | D3-Mini, D3-Ultra, GLiDE-27B and Nemotron 3.5 Lightning on the same edits as Kev, the task prior and LightGBM. Compare full edits with matched context alone. | Does a stronger model extract useful edit information? Include a near-size comparison with Kev-4B. Separate zero-shot, calibrated and supervised rows. |
| M2 · Teacher quality | Direct Kev-0.8B SFT versus adding one qualified teacher's soft distribution at a time. Vary the teacher weight on grouped development folds. | Does a better teacher help a student on new starts at fixed measured-label count? Evaluate prediction and action utility separately. |
| M3 · Proposer transfer | Gemma 4 31B-it and Nemotron 3.5 Lightning as generators. Train on each source, test on each target and add a size-matched mixed source. | Does Kev transfer to edits from a new proposer? Pilot coverage and actual edit diversity before collecting a sweep. |
| M4 · Critical-step teaching | [Paper C](PAPER_C_PLAN.md#critical-step-teachers) compares direct paired supervision with teacher-assisted Kev at matched fork counts. | Can teachers reduce the real branches needed to learn when to plan? C owns the continuation evidence. |

Use measured outcomes for training and evaluation. A teacher prediction is an auxiliary input to
training only. Keep Gemma as the incumbent proposer, the existing direct-SFT controller and all
frozen arms intact. M1 can end in a useful negative finding. It never automatically triggers a
third sweep, distillation, a model replacement or a closed-loop claim.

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

Apply [R1-BC-CONTINUOUS-DISPATCH](SCIENTIFIC_AUTHORITY.md#continuous-dispatch). Keep optional
engineering off the launch path. Use the [parallel work list](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#parallel-work)
for Local and Writer during §4A and §4F. Do not wait for final estimates to complete independent work.

[R1-BC-EXPERIMENT-TIME](SCIENTIFIC_AUTHORITY.md#protect-experiment-time)
The pilot is complete. For the confirmation preserve the existing deployment and analysis pins.
Use §4I for independent analysis and writing. The following preparation steps need no repeat
where already complete. Defer teacher expansion and label sweeps behind §4I.

1. **P0.** Finish the approved §4A F versus X comparison (`R1-B-4A-REPEAT-1878` terminal audit, `local-60` single-use release, Science result verdict and 114 manuscript fields).
   Reuse the grouped input audit, §4F development ranking and §4H M1 screen. Keep the
   confirmation independent of all §4I and E1–E6 choices.
2. **P0 parallel (Wave 1, 0 GPU).** Under `R1-BC-QUALITY-EXPANSION-DEC23`, run **E1** (read-only C1/L1 five-class loss severity, audit-SE drop check, parameter-family × phase table and dev incumbent-poisoning replay off `deepthought2`), reconcile C1, C2, the gate, D.3, costs and §4C proof checks, and prepare the 11-slide dual-unit standalone deck. Reuse
   [LeadingOnes and its price sensitivity](https://github.com/dowlingwong/Agent_paper_B/blob/cff51624c163f2009eb54d79316f4b1c9b20807c/reports/20261216-leadingones-b-scoring-stage-v8/SCIENCE_RESULT_VERDICT.md)
   as an auxiliary check within the 96 states studied.
3. **P1 (Wave 2/3, quality & stretch envelopes).** Immediately after §4A releases `deepthought2` and qualified GPUs are free, prioritize **E3** (same-backbone `Kev-4B-NoEdit` + 140-root `2×2` E2 fork), **E5** (`D.3c-Core` 24 starts × `A0 / A2 / A5` on T1 code-editing), **E2** (`compute-68` + closed-loop `A2-PriorDecay` on 126 starts) and **E6** (`§4B-Core` `W = 5` vs. `W = 40`), followed in order by **X2** (`L3` LONO zero-shot unseen-task & `M3` `Nemotron 3.5 Lightning` proposer transfer) and **X1** (168-start / 672-campaign end-to-end `2×2` closed-loop deployment), ahead of large `§4F` runs (right-sized at Dec 24 to `N <= 84` or offline fallback). D.3c-Core stays descriptive unless powered in its stage record.
   Optional model/teacher extensions do not hold up the core evidence or erase an unfavorable result.
4. Review the manuscript against §3 of the runbook, including figures, references, anonymity,
   reproducibility, independent proof checks and limitations. The ICML target grants no submission authority.

## 5. Time, sharing and GPU-hours (R1-CARD-SHARE, R1-NO-TIMEOUT)

The rules below yield to stricter stage-specific caps and leases. In particular, §4A's
pair-hour and audit limits are hard ceilings. Its reserved pair stays dedicated.

- A job may share a card with another process when its memory fits. Speed is not a result. An attempt lost to the
  card or the host is retried only as an authorized infrastructure failure within its allowance; the author accepts that risk.
- No wall-clock limit decides a check or an outcome. The run budget of a proposal (T1: 3 × the slowest census record;
  T0: 600 s) stays part of the task, and it decides only on an attempt that had its card to itself.
- GPU-hour figures are reporting thresholds: expansion G.1b 40; G.5 425; P.4 phase 1 40 (the probe counts); D.3a's
  projection 140. Reaching one is reported to the author at once and does not stop the work unless a defect is found.

## 6. Next actions by owner

Local reconciles published C1 counts and D.3 trajectories, then uses the existing development
ranking to prepare §4F. Science handles any new evidence design and checks the scope of each claim.
Compute protects the live confirmation, audit and accounting before attempting spare-CPU work.
Writer updates scales, uncertainty and costs in the standalone manuscript repository. Coordinator reviews, reconciles launch pins and records the reviewed
manuscript commit. See [the work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership).

## 7. Author decisions

Use the [live decision list](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/AUTHOR.md) for
reserved author decisions. Science handles within-scope designs and protected-operation decisions under the operating rule.
