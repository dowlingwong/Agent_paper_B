# Paper C · When Is Looking Ahead Worth It?

[Operating rule](SCIENTIFIC_AUTHORITY.md) · Owner pause applies until explicit restart. One Science agent handles design, scientific review, interpretation and within-scope frozen changes. Explore on development inputs, test engineering changes, use one stage record and one released verdict for evidence.

> **Binding rows (27 Nov 2026, R1-PAPERC-ROWS-CONFIRMED).** The 18 R1-PAPERC rows of 15/19/22 Nov are in force. G3 of 22 Nov supersedes the older addendum §A.4 wording. The node-value stakes floor is met by either criterion: median retained increment ≥ 0.5 σ_d, or decision regret ≥ 0.1 σ_d. Each experiment's eligibility check follows.

**ICML research plan · 15 December 2026.** Can we predict, before a search decision, when the
effect on later search reverses the action preferred by immediate gain? Does following the prediction
improve the independently audited result at the end of the search?

[Decisions](../docs/r1/PLAN.md#10-open-decisions) · [Runbook](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) · [Related work](../docs/r1/references/ICML_RESEARCH_POSITIONING_20261212.md) · [Paper B](PAPER_B_PLAN.md)

**Current scope.** R1-BC-DACBENCH adds exact controls and a neural training transfer study.
Start with the paired bit-string problems and modified ToySGD, then test the prediction in SGD-DL.
The existing autoresearch study remains a separate application test. The digits E2 development
freeze stopped under R1-PAPERC-Q2-FREEZE-STOP. The proposed late digits collection stays closed.
Tabular and OpenML retain their descriptive roles.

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
| Q2 — When is a one-step controller sufficient? | Test a prediction about where the sign or size of an action's value changes. Vary the budget and the information or transition channel in synthetic worlds with an exact or certified oracle. Estimate the corresponding diagnostics before looking at real-task test campaigns. |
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
| DACBench controls and SGD-DL | Added to the programme on 15 December. The worked examples are known design cases. Independent validation and SGD-DL branches remain to be run. |
| CPU census and digits E2 relevance | The guarded census selected digits for E2 development; tabular and OpenML are descriptive. On digits, 889/1,200 eligible decisions from 60 roots fell within the declared 0.5 σ_node band. This measures proximity to the decision threshold. [Core readout](../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md) |
| Restore and forks | All 12 A/A restore checks passed. The 48 paired repetitions at 24 sampled states estimate fixed-continuation contrasts. Natural behavior kept once in 24 states. See §1 for the measured gains and the [support design](../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md) for natural, randomized and forced counts. |
| Fixed-memory E-INT | At 2176 MiB the proposed feasibility boundary failed to replicate on both confirmation seeds: A+B also ran out of memory on seed 61007. Keep the result descriptive. [Cap-check record](../docs/r1/reports/paperc_eint_cap_check_20261130/RECORD.md) |
| Whole-policy Q1 and RL Q3 | No confirmatory real-task result. The digits design uses a raw gain margin of 0.002; 96–192 paired roots are costing scenarios. Whole-pipeline power, adequate support, frozen comparators and an affordable authorized design are needed for Q1. Q3 additionally follows the existing RL go/no-go. |

Next, lock the CPU comparison matrix and qualify the SGD-DL restore and cost design in parallel.
For new collection, record B’s A4/gate and C1 milestones and available resources under the existing
priority rule. The coordinator handles each stage after review.
Use the [work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership)
for dependencies. Preserve the [support and precision principles](../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
when assessing a new population. If precision is inadequate, narrow the population
prospectively, or defer a comparison that cannot reach the needed coverage or precision.
