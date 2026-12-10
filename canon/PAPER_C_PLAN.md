# Paper C (working name) — when does autoresearch reduce to a contextual bandit?

> **Binding rows (27 Nov 2026, R1-PAPERC-ROWS-CONFIRMED).** The 18 R1-PAPERC rows of 15/19/22 Nov are in force. G3 of 22 Nov supersedes the older addendum §A.4 wording. The node-value stakes floor is met by either criterion: median retained increment ≥ 0.5 σ_d, or decision regret ≥ 0.1 σ_d. Each experiment's eligibility check follows.

**Scope at 10 December 2026.** Under R1-PAPERC-CORE-OPTION1, digits E2 is the real-task development
case. Tabular and OpenML are descriptive. Under R1-PAPERC-E2-FORK-NEXT-A the current stage covers
support and precision design only. Prepare the Q2 real-fork design in parallel with Paper B's
A4/gate, C1 and manuscript work. New collection follows the scheduling and authorization conditions
in §5. A future Q1 comparison needs a separately reviewed declaration.
[Signed decisions](../docs/r1/PLAN.md#10-open-decisions) · [Core decision memo](../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)

## 1. Research question

When can a governed AutoML research loop be controlled with contextual one-step decisions under a hard worker-run
budget and manager-call cap, and when does modeling how actions change future search give a practically meaningful
gain? The proposer and controller are separate. The controller screens a proposal before spending a run (E1) and,
after observing its result, chooses whether to keep the candidate (E2). Verification and incumbent re-audits use
the declared action set and are charged to the same budget.

Paper B provides the exact fixed-price reduction under no feedback and no information, and tests one-step
controllers in live campaigns. Paper C tests the boundary of that reduction. Supervised fine-tuning or
distillation from a stronger teacher implements a decision model. The scientific comparison holds the available
information and immediate-value estimates fixed while changing which consequences the controller models.

**Digits E2 development update, 7 December.** At 24 sampled states, both keep and discard were
followed to the end of the search under the same default continuation, with two paired repetitions
per state. The mean immediate keep-minus-discard difference was 0.000168 in validation accuracy.
The mean terminal difference was 0.001114. Across the 24 selected states the reference chose keep
once, with no observed keep above half the remaining budget. These data describe the two branches
under that continuation. Q1 compares whole policies on new paired campaigns. The reviewed
[support and precision design](../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
uses 96–192 pairs for costing and a practical margin of 0.002. Full-pipeline power and support
remain prerequisites for a confirmatory comparison. [Fork measurements](../docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md)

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

1. **Exact reduction at a fixed price.** Reuse Paper B's one-step keep/execute rule and NF/NI as sufficient
   conditions. A positive synthetic control should reproduce the reduction.
2. **Budget pressure with exogenous proposals.** Build a reference controller that values the immediate proposal
   and prices the next run using remaining worker runs, proposal opportunities and an exogenous reference
   process. In the specified exogenous model, use finite-budget DP for the price. This isolates gains from
   budgeting alone. Keep the forecaster, legal actions and available observations matched in the key comparisons.
3. **Action-dependent continuation.** Derive a condition under which the difference in continuation value can
   exceed the immediate decision margin after accounting for budget. Seek a measurable bound or a testable
   prediction expressed through a channel such as edit interaction, policy-induced proposal changes or the
   informational value of a run. A continuation-value identity and existence examples establish the setup.
   The theory deliverable is a quantitative prediction that can be checked against controls or data.

**Q2 design to prepare now.** On development roots, use the same E2 decision-time
information and a named continuation (e.g. the default for the existing forks). Define a binary
recommendation from the conditional immediate keep-minus-discard gain; estimate the terminal
keep-minus-discard advantage under that continuation separately. Lock a proposed switching rule,
tie handling, supported population and uncertainty procedure on development data. On fresh paired
forks, predict positive average terminal benefit from the proposed changes: orient each paired
terminal difference toward the predicted action versus the immediate action (zero on agreements),
using the declared selection weights and uncertainty clustered by root. Report both the overall
estimate and the changed-decision subgroup. An interval wholly below zero contradicts this
directional prediction; an interval spanning zero is inconclusive. Keep forced forks separate from
natural action support. Q1 independently tests the frozen complete policies on fresh campaigns.
Deliver the design with the proposed sampling and audit budgets, a precision calculation, and the
decision that would follow each outcome. The feasibility sample cannot establish the sign
of the conditional advantage by counting noisy per-fork sign changes.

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
| CPU census and digits E2 relevance | The guarded census selected digits for E2 development; tabular and OpenML are descriptive. On digits, 889/1,200 eligible decisions from 60 roots fell within the declared 0.5 σ_node band. This measures proximity to the decision threshold. [Core readout](../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md) |
| Restore and forks | All 12 A/A restore checks passed. The 48 paired repetitions at 24 sampled states estimate fixed-continuation contrasts. Natural behavior kept once in 24 states. See §1 for the measured gains and the [support design](../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md) for natural, randomized and forced counts. |
| Fixed-memory E-INT | At 2176 MiB the proposed feasibility boundary failed to replicate on both confirmation seeds: A+B also ran out of memory on seed 61007. Keep the result descriptive. [Cap-check record](../docs/r1/reports/paperc_eint_cap_check_20261130/RECORD.md) |
| Whole-policy Q1 and RL Q3 | No confirmatory real-task result. The digits design uses a raw gain margin of 0.002; 96–192 paired roots are costing scenarios. Whole-pipeline power, adequate support, frozen comparators and an affordable authorized design are needed for Q1. Q3 additionally follows the existing RL go/no-go. |

Send the Q2 design for review while Paper B advances. Revisit new Paper C collection after the
coordinator records concrete progress on both B's A4/gate and C1 tracks and checks resource
availability. Collection requires its own reviewed scope and authorization. Follow the
[runbook work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership)
and the [reviewed support and precision design](../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)
when deciding whether to collect a separately scoped support block, narrow the population
prospectively, or defer a comparison that cannot reach the needed coverage or precision.
