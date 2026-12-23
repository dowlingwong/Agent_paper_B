# Paper C · When Is Looking Ahead Worth It?

**23 Dec 2026 · [R1-BC-QUALITY-EXPANSION-DEC23 & R1-BC-QUALITY-X2-X1-DEC23](../docs/r1/PLAN.md#10-open-decisions).** Under the [quality-first expansion](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#quality-first-six-experiment-expansion): **(E4 · `<= 5.5 GPU-h`, `<= 4 CPU-h`)** advance `CIFAR-10 SGD-DL` beyond the completed 64-root feasibility pilot (37/64 empirical epoch-6 vs. epoch-10 LR switches) to multi-stage (`epoch in {3, 5, 7}`) predictor/Kev-trigger fitting, prospective held-out Q2 fork scoring on 192 fresh roots (raw validation loss and accuracy pp), and a 12-epoch, 3-checkpoint, 1-call Q1 online timing test on 128 fresh roots; **(E3 · `<= 18 GPU-h`, `<= 7 CPU-h`)** execute the paired `2×2` single-fork E2 test (`Kev-4B-NoEdit` vs. `Kev-4B-Full` × continuation estimator) on 140 fresh T0 roots; **(X1 · `<= 65 GPU-h`, `<= 15 CPU-h`, after X2)** deploy all four `2×2` policies end-to-end across 168 fresh T0 starts (672 campaigns) to measure trajectory state shift and whole-policy planning interaction; and clarify the `G_full = 0.00147344` grid arithmetic and `56.41%` observable-gain share in `decomposition.tex`. Protect `deepthought2` `§4A` audit first.

**22 Dec 2026 · R1-BC-JOINT-DESIGN.** Design the [joint B+C candidate](PAPER_BC_PLAN.md) first while retaining this standalone manuscript. Use the immediate versus continuation margin at E2 (`E3` above). Keep prospective timing, a single fork and a whole policy separate. Preserve author review, stopped digits collection and the original scope of Q1–Q3. See the [paired 2×2 protocol and merge criteria](../docs/r1/runbooks/PAPER_BC_PREDICTION_PLANNING.md).

[Operating rule](SCIENTIFIC_AUTHORITY.md) · Check the [current queue](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/STATE.md), holder and local pause flag before dispatch. One Science agent handles design, scientific review, interpretation and within-scope frozen changes. Explore on development inputs, test engineering changes, use one stage record and one released verdict for evidence.

> **Binding rows (27 Nov 2026, R1-PAPERC-ROWS-CONFIRMED).** The 18 R1-PAPERC rows of 15/19/22 Nov are in force. G3 of 22 Nov supersedes the older addendum §A.4 wording. The node-value stakes floor is met by either criterion: median retained increment ≥ 0.5 σ_d, or decision regret ≥ 0.1 σ_d. Each experiment's eligibility check follows.

**ICML research plan · 19 December 2026.** When does a contextual bandit suffice for a long
search? Can Kev identify, before acting, the steps where looking ahead improves the final result?
When it helps, does learning from trajectory returns improve on strong non-RL alternatives?

[Decisions](../docs/r1/PLAN.md#10-open-decisions) · [Runbook](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) · [Related work](../docs/r1/references/ICML_RESEARCH_POSITIONING_20261212.md) · [Paper B](PAPER_B_PLAN.md)

**R1-BC-RESEARCH-QUESTIONS · [Shared research questions](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#the-three-research-questions).**
Paper C owns the boundary of one-step control and the training of Kev to recognize critical steps.
Use [B's transfer design](PAPER_B_PLAN.md#generalization-across-starts-stages-and-tasks) to check
whether Kev can locate these steps on unfamiliar starts, optimization stages and tasks. A useful
selective policy would justify testing how to learn it. The comparison with trajectory RL stays
conditional on Q3 eligibility.

**Experimental scope.** R1-BC-DACBENCH adds exact controls and a neural training transfer study.
Start with the paired bit-string problems and modified ToySGD, then test the prediction in SGD-DL.
The existing autoresearch study remains a separate application test. The digits E2 development
freeze stopped under R1-PAPERC-Q2-FREEZE-STOP. The proposed late digits collection stays closed.
Tabular and OpenML retain their descriptive roles.

**19 December · [R1-BC-PARALLEL-DEC19](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#parallel-experiments-and-budgets).**
Use 2.25 GPU-h on TASL-7 for the SGD-DL restoration test and up to 64 balanced development
roots. This is the sole GPU exception for C during B's confirmation. Keep official test data
closed, reserve the TASL pair for ready D.3c work and separate engineering from evidence.

**Scope frozen · R1-BC-ICML-FOCUS.** Stay with the three shared questions. In parallel with B,
continue the reduction argument, counterexamples and low-cost checks of action gaps and critical
steps on spare CPU capacity. Start with the shared bit-string kernels and small ToySGD instances.
During B's submission work, defer expensive collection, training and trajectory RL. Leave B's
compute, inference services and audit capacity available under the [resource priority](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#research-scope-and-resource-priority).
Retain Q2 → Q1 → Q3 and separate C roots.

Use the [shared batch protocol](../docs/r1/runbooks/BATCH_EXECUTION.md) only for authorized future
multi-root work. Preserve complete paired starts, stage limits and independent audits.

## 1. Research question

Paper B changes information about the present edit. Here the key intervention holds the current
information, immediate forecast, legal actions, proposer and budget fixed and changes how the controller
values the remaining search. In autoresearch, study keep/discard **after observing the candidate but before choosing**
(E2). Execute/skip before training (E1) has a different information set and opportunity cost.

Follow the scientific sequence **Q2 → Q1 → Q3**. First predict a beneficial switch and test it using
paired continuations. Then deploy frozen policies from the start. Only then ask if learning from
trajectory returns improves on strong cheaper methods. Preserve the existing question IDs and primary
whole-policy outcome. A fixed-continuation improvement can disappear when a policy changes the states
it visits. A gain from planning does not establish a need for trajectory RL.

## 2. Comparisons and claims proposed for the core

| Question | Comparison and evidence |
|---|---|
| Q1 — Does the longer horizon matter? | **Proposed primary contrast.** The strongest eligible frozen sequential controller versus a strong budget-aware one-step controller, selected on development campaigns and tested on fresh, paired campaigns. In the proposed digits E2 comparison, retain the tuned static rule as a secondary reference. The budget-aware reference prices remaining runs under an exogenous proposal model. |
| Q2 — When is a one-step controller sufficient, and can Kev locate the exceptions? | Vary budgets, information and transitions in exact controls. Train Kev on paired development continuations. Compare predicted intervention gains with signed outcomes on independent forks. Test the frozen trigger in Q1. |
| Q3 — Is RL useful within sequential control? | Compare the best eligible RL method with the strongest eligible non-RL sequential method at matched information, interaction data and budgets. Keep the existing go/no-go for training RL. |
| Q4 — What does a small decision model add? | With the decision target and evaluation fixed, compare the tabular or rule implementation with a small model. Direct supervision and distillation are implementation variants. The on-policy distillation question stays open under P10. |
| Q5 — Which mechanisms explain the difference? | Measure budget allocation, information revealed by execution, proposer feedback, edit dependence on the incumbent and shared incumbent error. Isolate channels in controls and describe their measured contribution in real tasks. |

**Outcome.** Compare fresh-seed audited terminal improvement over the start under the same worker-run and
manager-call caps. Use the campaign instance as the paired unit and charge every evaluation available to the
controller, including verification or re-audit. Report the paired effect and its interval against the adopted
practical margin `delta_n`. Preserve the existing superiority and equivalence procedures where applicable.
An imprecise comparison is inconclusive. State equivalence for the locked comparators and tested regimes.
The existing E-T0 margin is `delta_n = max(0.002, 0.25 * s_tilde_n)` on the paired raw terminal gain,
using Paper B’s frozen paired noise scale `s_tilde_n`. The approved core row and the pre-declaration will bind
the exact contrast family, power and analysis.

## 3. Theory and the experimental test

### When one-step control suffices

Separate three claims under R1-BC-GENERALIZATION. [Paper B](PAPER_B_PLAN.md#generalization-across-starts-stages-and-tasks)
tests whether predictive skill transfers to decisions and trajectories. Here test when actions affect
later opportunities, whether we can locate those decisions, and which training method is needed.

1. **Structural reduction.** With additive net increments, fixed prices, no coupling through a
   shared cap and no action effect on future opportunities or useful information, the continuation
   term is common to all current actions. Maximizing conditional immediate gain solves each step.
   A hard cap can couple steps even with exogenous proposals. Include a budget-aware comparator.
2. **Policy sufficiency.** In a finite exact control, let $b$ be the frozen one-step policy and
   $x_t$ include the horizon, budget and sufficient history. For the same initial distribution,
   terminal objective and information, telescoping optimal values gives

   $$J^*-J^b = \mathbb{E}_{b}\sum_t [V_t^*(x_t)-Q_t^*(x_t,b(x_t))].$$

   Use the same terminal boundary on both sides and zero future gaps after termination. Thus even
   with feedback, $b$ can be optimal if it always chooses an optimal action on its own visits.
   Check the identity by enumeration. Report how much total regret lies in the largest gaps.
   In real campaigns test equivalence within the specified margin against named policies only.
3. **Learning method.** A useful lookahead policy can be obtained by planning or supervised
   learning. Only Q3 compares trajectory RL against eligible alternatives. A win is scoped to
   those methods, tasks, data and budgets. It cannot establish universal necessity.

### A prediction that could fail

For decision-time information $x$ including remaining budgets, let $m(x)$ be the conditional immediate
true keep-minus-discard gain. Let $q^\pi(x)$ be the corresponding conditional terminal difference if both
branches follow the same named continuation $\pi$. Write $q^\pi=m+C^\pi$. With keep coded 1 and
discard 0, the immediate comparator keeps iff $m>0$. Its conditional loss relative to the better
single intervention followed by $\pi$ is

$$
|q^\pi(x)|\,\mathbf{1}\{\mathbf{1}[m(x)>0]\ne\mathbf{1}[q^\pi(x)>0]\}.
$$

If $|C^\pi|<|m|$ the immediate action is unchanged. Large continuation effects alone need not reverse
a choice. The identity only defines the target. An empirical contribution requires an out-of-sample
prediction using available information and a terminal gain measured independently of the prediction.
A disagreement with a noisy estimated immediate value can also reflect an error in the immediate model.

1. Reproduce the fixed-price NF/NI reduction. In an exogenous hard-cap world use finite-budget dynamic
   programming to price a run given both remaining budgets. This is the strong horizon-one reference.
2. Vary information arrival, dependence of proposals on the ledger and edit interactions separately in
   oracle worlds. Precompute where the continuation can change the sign. Include late or useless signals
   and exogenous proposals. Show true margins, predicted switches, missed opportunities and realized value.
3. Test the frozen direction on new real forks. A signed payoff, including losses on bad switches, is
   informative even when individual sign labels from two repeats are noisy.

### How much of the opportunity can a controller see?

**R1-BC-EFFECT-SIZE · [Runbook §4I](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#i-effect-sizes-and-information-limits).** At a single keep decision,
hold the immediate margin, budgets and continuation fixed. Compare four expected terminal values.
The myopic rule uses the immediate margin. The full-information rule also knows the environment
law. The best observable rule sees only the learner's pre-action inputs and knows their joint law.
The fitted rule must learn how to act. None sees future realizations. Decompose

$$
V_{\rm full}-V_{\rm myopic}
=(V_{\rm full}-V_{\rm obs})+(V_{\rm obs}-V_{\rm fit})+(V_{\rm fit}-V_{\rm myopic}).
$$

**P0.** Separate what hidden information costs, how far the fitted rule falls short given
its inputs and what the rule actually gains. Compare the same mixture of 37 synthetic profiles
under the [existing cue law](../docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md).
Retain opposing effects, cancellations and harmful switches in null worlds. The observable rule
must pool indistinguishable histories before choosing. Conditioning its choice on a hidden group
would inflate its value. Report signed gains and misses alongside fractions of positive headroom.

The [19 December review](https://github.com/dowlingwong/Agent_paper_B/blob/d71b1d31ec8fd5e7d2858c108eabd168c9bad463/reports/20261219-c-decomposition-reading/SCIENCE_RULING.md)
keeps the first calculation exploratory. Check discard on zero, weights, frozen choices and
the separation of beneficial, harmful and missed switches in §4I. Pair an independent
reproduction with the reliability design for one prospective evidence review on spare CPU.
That review cannot turn the original calculation into a prediction made in advance.
Keep the original failed joint test and its marginal intervals in the manuscript.
The proof check and permission to report new numerical evidence are separate decisions.

**P1.** Vary only cue reliability from no information to disclosure of the environment. Compare
the attainable gain curve with the frozen learner under the same change. A low observable ceiling
limits what a better fit can achieve. A wide gap below that ceiling motivates checking the fit.
Only the optimal observable value must increase weakly under nested signals. The frozen
learner can deteriorate. Neither comparison establishes that a trained policy improves
whole searches.

**P2.** Use B's descriptive first disagreements to design an independent, low-cost test under
[§4G](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#g-learning-when-to-look-ahead).
Compare one action change with matched alternatives and a shared continuation before asking
whether a policy can find these opportunities online. Leave the stopped digits design closed.
For this autoresearch question, keep work on spare CPU. Defer new forks and training.

### DACBench · Can we locate decisions that benefit from planning?

Use [runbook §4E](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#e-dacbench-controls-and-transfer)
and the [archived study](../docs/r1/references/DACBench_study.md). Paper C changes the horizon with the
same current information. Paper B varies access to an offered move. Share the LeadingOnes kernel once.

| Experiment | Falsifiable prediction | Scope of the reference |
|---|---|---|
| LeadingOnes and OneMax | With identical flip choices, the best immediate radius stays optimal on LeadingOnes but can lose terminal value on OneMax. Check where the difference disappears as well. | Exact finite-budget action values on the observed score. OneMax extends DACBench. |
| Modified ToySGD | Holding the first gradient fixed, raising momentum can reverse the preferred first learning rate. In the two-step fixture the boundary is $3/8$. | Enumerate complete sequences for a verified scalar quadratic and finite actions. Recompute the boundary when the dynamics or horizon change. |
| SGD-DL | On unseen training starts, do switches predicted before branching outperform a matched immediate choice? | Restore checkpoints, vary the first learning rate, follow one frozen continuation and estimate paired validation gains. These are estimates for the tested choices. |

Report ties, strict reversals, regret by state and how often a deployed policy reaches those states.
Keep all-state calculations separate from gains averaged over natural starts. For SGD-DL estimate
$Q_h^\pi$ under the named continuation. Exact $Q_h^*$ is available in the discrete controls only.
The fork test answers Q2. A whole-policy comparison still needs Q1, and learning-method claims need Q3.

### Can Kev identify critical decisions before acting?

**Core study under Q2 and Q1.** A decision can have high stakes and still be handled correctly by $b$.
In exact controls, measure avoidable loss by the gap above. For deployment, fix a feasible
lookahead alternative $\ell$ and a common continuation $\pi$. The target for Kev is the signed
advantage $G^\pi(x)=Q^\pi(x,\ell(x))-Q^\pi(x,b(x))$. For binary E2 it equals
$(\ell-b)q^\pi$. Agreements have zero gross gain. Wrong interventions can have negative gain.
An expensive invocation may lose value even when its recommendation is correct. At a fixed price
$c(x)$ a step warrants intervention if $G^\pi(x)>c(x)$. With a shared cap, the remaining allowance
and its opportunity cost matter. Test the online allocation rule in complete campaigns.

**Why specify the continuation?** In the [OneMax development check](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#g-learning-when-to-look-ahead)
with 20 bits and ten moves, the first decision accounts for 96.7% of the expected sum of optimal
action gaps along greedy paths. Taking the optimal first action and then reverting to greedy
recovers only 54.3% of the terminal shortfall. At initial score eight even the sign changes.
The best first move depends on who takes the remaining nine. Use the actual downstream policy
when labeling a one-off intervention. Neither percentage measures Kev performance.

Train Kev to estimate this advantage from the history available **before** invoking the alternative.
Generate targets from independent paired branches on training roots, with frozen or cross-fitted
recommendations. Compare a simple rule and a matched small tabular model. A switch caused by
correcting an immediate forecast error alone gives weak evidence for planning. Hold that forecast
fixed for attribution. [Runbook §4G](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#g-learning-when-to-look-ahead)
defines costs, the online trigger, independent fork tests and whole-policy checks.

Carry L1–L3 across the supported controls. Start with fresh SGD-DL runs at epoch five under v1.1.
Use a separate block with different checkpoint epochs for L2. The single-decision design can
assess signed intervention value. Learning **when** to spend a call within one trajectory requires
multiple eligible decisions per run. Keep [B's model selection](PAPER_B_PLAN.md#does-the-selection-objective-matter)
separate from learning this new target. In Q1, give Kev, a random trigger and a simple stage or
uncertainty rule the same lookahead routine and allowance. At one call, include the first eligible
step. Include $b$ alone and always looking ahead where feasible. If Kev cannot beat a simple
timing rule, report the remaining uncertainty about learned timing even if both improve on $b$.
Preserve the digits STOP and the separate Q3 eligibility test.

### Critical-step teachers

Under R1-BC-MODEL-STUDIES, [M4](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#h-four-experiments-on-model-choice-and-teaching)
asks whether a teacher can reduce the paired supervision required for Kev to identify valuable
interventions. Reuse M1's adapters for D3-Mini, D3-Ultra, GLiDE-27B and Nemotron 3.5 Lightning.
Qualify them separately on this target. Success at immediate forecasting is neither required nor
sufficient. M2 and M3 need not finish first. Super is a costed follow-up only.

Use known action values under the specified continuation in exact controls and signed paired
returns in SGD-DL. Compare direct training and teacher assistance at nested, equal sets of training
roots. Require independent branch outcomes, allow harmful switches and charge teacher calls.
Compare how many measured pairs each student needs for a prespecified held-out utility target.
If neither reaches it, report the curves and uncertainty. Only Q1 can establish an online timing
benefit. No inference about RL follows from teacher quality alone.

### Q2 · One decision under a fixed continuation

**Digits history, closed 13 December.** The [development review and readout](../docs/r1/proposals/paperc_icml_outline_20261213/README.md)
record that all 15 late recommendations matched always-keep. This leaves the value of looking ahead
unresolved. The earlier criteria below document the stopped design. They do not schedule new digits
forks or set the sample size for SGD-DL.

The [feasibility sample](../docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md) had 24 roots,
48 replicate pairs and 96 branches. Mean immediate and terminal differences were +0.000168 and
+0.001114 in accuracy. Only one natural keep occurred. The difference of means is neither a count
of reversals nor the benefit of a deployable rule. Twelve of 48 immediate comparisons tied.

- The original design called for freezing a weighted depth-one tree on all 24 development roots. Use standardized immediate
  forecast, worker and manager fractions, charged trial index and exact measurement tie. Carry selection
  weights, the eight-root leaf minimum, deterministic tie rules and leave-one-root-out stability. The
  comparator $a_0$ keeps iff $\hat m>0$. A zero terminal leaf prediction copies $a_0$. Require at least eight changed late-half
  development roots, independent freeze review and an adequate precision design before a fresh block.
- **Proposed attribution checks.** Fit a second tree using identical features, capacity, training roots
  and selection procedure, targeting audited immediate differences. Include a constant-action or
  development-rate-matched, feature-blind comparison. If a global preference for keep explains the gain,
  report that. Require added value over the matched immediate model before attributing an improvement
  to continuation information. Freeze comparison roles and multiplicity before collection.
- Under the proposed reference policy, uniformly sample one eligible late E2 decision per fresh digits
  root with at most ten worker credits remaining. Record feature failures and empty roots without
  replacement. Save actions and input hashes before outcomes. Restore both actions, run two paired
  repetitions under N0/default, use the same remaining caps and ten independent paired terminal audit
  seeds. Check A/A fidelity, tie mass, failed branches and forced versus natural coverage.
- On eligible roots score $Z_i=(a_{1i}-a_{0i})\overline{(Y_{keep}-Y_{discard})}_i$.
  Average equally by root, agreements contributing zero. Keep the point-selection probability for audit.
  Do not multiply by visits or treat repeats as independent roots. Show changed fraction and direction,
  conditional payoff and unconditional mean with root-level uncertainty. A wholly positive interval
  supports the directional prediction, a wholly negative one contradicts it, overlap with zero leaves
  it unresolved. If support fails, narrow prospectively or defer. Do not select a favorable subgroup.
- Simulate the full design with sparse switches, exact ties, intra-root variation, attrition and
  alternative effect sizes. The 96/192 costing scenarios for Q1 cannot establish power for this score.

### Q1 and Q3 · Whole campaigns

Q1 requires fresh paired starts, a tuned static secondary comparator and a strong budget-aware reference.
Match immediate estimates to isolate continuation modeling. Lock policies on development and rerun from
the start. Report the difference from Q2 including policy-induced state shift. Retain the distinct
superiority and equivalence rules in §2. For Q3 compare trajectory RL with eligible non-RL planning,
imitation including DAgger, and contextual-bandit training when feasible. Match information, interactions,
tuning and deployment budgets. Keep Q4 model scale and teacher choices secondary.

**Q3 cost comparison.** Conditional on the existing RL go/no-go, compare the eligible RL and
non-RL sequential methods at matched information, interaction and tuning budgets. Alongside the
paired audited gain and interval, report training interactions (including paid continuations),
training/tuning device-hours, and incremental inference, verification runs and manager calls per
deployed campaign. Compare gain and these costs side by side. A break-even deployment count requires
an explicit value per gain unit and a common cost unit; report any such assumptions. Keep the
study's audit and data-collection budget identifiable separately from deployment cost.

Use E-SYN for isolated channels and oracle checks. Use the proposer of record (`gemma4_31b`,
thinking off) for matched real-policy comparisons. The completed CPU census led to digits E2.
E1 can enter only after its own decision-relevance screen; verification or incumbent re-audit
as additional real-task actions require matched access, charges and support. Track S's identical
pilot actions motivated screening for decision stakes before scaling.

The author selected **fixed-memory, variable-length sequence training** for the E-INT development census on
26 Nov. Test whether a batching edit makes a longer-context follow-up feasible or more valuable under a fixed
VRAM cap. The [next-phase runbook](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#5-fixed-memory-variable-length-sequence-census)
specifies the four-cell comparison, fixed loss-bearing token count, independent evaluation, and reporting.
Keep E-INT descriptive. The workload, host, launch limits and seed block are fixed in its execution note.

Report feasibility, held-out quality and resource use separately. If B fails for memory and A+B fits under
the same cap, that paired result shows that A made B reachable on those seeds. Estimate the quality
interaction where all four cells have comparable outcomes. Carry the paired coverage with the estimate.

### Completed development study of verification value

The [exact study](../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md) varied verification
cost, delivery time and signal quality with matched action sets, caps and initial information.
Paper B uses the fixed-price NF/NI control to illustrate its theorem, then the early/late
hard-cap contrast to show its boundary. Paper C owns the full mechanism sweep and its link to
prospective tests. Paper B may cite the published Sweep 1 recorded-versus-fresh audit as a
descriptive example of selection; the guarded census, relevance pilot, forks, support design
and evidence about whole sequential policies stay with Paper C.

### ICML narrative and figures

Open with one E2 state where both options are available and the remaining budget is explicit. Present
the margin condition and the prediction before any observed forks. Show an oracle map over immediate
margin and continuation difference, a paired-fork diagram with the information cutoff and the distribution
of root-level oriented gains including its zero mass. A separate figure should compare full policies
under matched budgets once Q1 is complete. Use the discussion to distinguish forecasting error,
near ties, missing support, information timing and state shift. State whether a cheap immediate rule,
budget-aware control or genuine lookahead is supported within the tested regime. Reserve RL claims for
Q3. If Q2 fails, report what failed and remove any title suggesting predictable beneficial switches.
Never present development forks or synthetic controls as a win in real whole-policy search.

## 4. Data and training

- **Reuse Paper B for immediate outcomes.** The two audited T0 sweeps support immediate forecasts, audit-based
  one-step references and development diagnostics. D.3's value-skip counts, proposal diversity and budget curves
  are useful for choosing which mechanisms to investigate. Reuse any labels within the declared split and
  authorization, with source and purpose recorded.
- **Collect action and continuation outcomes for the core contrast.** Default sweep logs follow the default
  actions and only observe their realized continuation. Keep the planned behavior mixture and repeated forks,
  using the recorded support and restore-fidelity checks. Live randomized action assignment with a fixed
  continuation is another design option for review if restore fidelity or cost makes it preferable. Separate
  E1 execute/skip observations from E2 keep/discard observations and use an independent terminal audit.
- **Train in stages.** First lock the immediate predictor and simple one-step, budget-only and non-RL
  sequential references. Then fit a small decision model or a teacher-based variant to the declared target.
  Evaluate frozen policies on fresh paired campaigns. Use the Paper C seed registry to exclude Paper B D.3
  instances and seeds from the Paper C test. A future-value label must specify the action, downstream policy,
  remaining budgets and audit outcome.

## 5. Current evidence and next decision

| Stage | Result and scope |
|---|---|
| Critical decisions | Core question under R1-BC-RESEARCH-QUESTIONS. The OneMax calculation checks the target. Kev training, held-out fork scoring and whole-policy validation remain separate planned stages. |
| DACBench controls and SGD-DL | [Exact grid, 17 Dec](../docs/r1/reports/paperc_exact_controls_20261217/score/REPORT.md). OneMax tied the first possible call, so its strict timing claim failed. ToySGD beat all five timing controls. LeadingOnes had no gap. [SGD-DL 64-root pilot, 19 Dec](../docs/r1/reports/c_sgddl_pilot_20261219/README.md) passed feasibility (64/64 roots, 0 divergences, rank 9; 37/64 empirical epoch-6 vs. epoch-10 LR switches). **E4** authorizes prospective multi-stage held-out Q2 forks (192 roots) and 12-epoch Q1 online timing (128 roots) within `<= 5.5 GPU-h` after Science stage ACCEPT. |
| CPU census and digits E2 relevance | The guarded census selected digits for E2 development; tabular and OpenML are descriptive. On digits, 889/1,200 eligible decisions from 60 roots fell within the declared 0.5 σ_node band. This measures proximity to the decision threshold. [Core readout](../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md) |
| Restore and forks | All 12 A/A restore checks passed. The 48 paired repetitions at 24 sampled states estimate fixed-continuation contrasts. Natural behavior kept once in 24 states. See §1 for the measured gains and the [support design](../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md) for natural, randomized and forced counts. |
| Fixed-memory E-INT | At 2176 MiB the proposed feasibility boundary failed to replicate on both confirmation seeds: A+B also ran out of memory on seed 61007. Keep the result descriptive. [Cap-check record](../docs/r1/reports/paperc_eint_cap_check_20261130/RECORD.md) |
| Whole-policy Q1 and RL Q3 | No confirmatory real-task result. The digits design uses a raw gain margin of 0.002; 96–192 paired roots are costing scenarios. Whole-pipeline power, adequate support, frozen comparators and an affordable authorized design are needed for Q1. Q3 additionally follows the existing RL go/no-go. |

Reuse the completed exact controls. Next resolve the Q2 information limits in §4I on spare CPU.
Lock the comparison matrix, L1–L3 splits and exact regret checks before scoring. Run the bounded SGD-DL
restoration and development pilot under the parallel order. Defer any extension that competes with B. Check the
prevalence and size of correctable losses before training a Kev trigger. If support is weak,
report the limitation at Q2.
For new collection, record B’s A4/gate and C1 milestones and available resources under the existing
priority rule. The coordinator handles each stage after review.
Use the [work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership)
for dependencies. Preserve the [support and precision principles](../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
when assessing a new population. If precision is inadequate, narrow the population
prospectively, or defer a comparison that cannot reach the needed coverage or precision.
