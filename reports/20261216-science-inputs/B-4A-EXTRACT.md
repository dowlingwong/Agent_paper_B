# Cleared extract for the §4A design case (Coordinator, 16 Dec 2026)

Verbatim source: main bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6, docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md §4A. Then operational facts. The extract adds no approval.

### A. Does the forecaster use the edit?

**Development on common histories.** First inventory proposal, pre-action ledger, forecast vector,
execution, audit and valid counterfactual fields by split and model hash. Freeze a common eligible
set, a common score and the transformation from prediction to action. Compare the full frozen Kev
distribution, training task mean, history-only forecast, a task-collapsed Kev distribution and shuffled
Kev. Keep A2 as the registered comparator. Include greedy and fitted LADDER for context. State which
arms keep the same rule layer, prior, temperature, price and verification access.

- Shuffle **whole predictive distributions** within prespecified task, proposer, edit class and budget
  strata, across independent roots. Draw repeated seeded permutations. Exclude self-matches and report
  unsupported strata, balance and effective donors. Keep the candidate observation and outcome on their
  original row. Never shuffle outcomes. Sparse cells require a predeclared coarsening or a narrower claim.
  This disrupts any unmatched context as well as edit identity. Use the context-only model to check it.
- Estimate aligned-minus-shuffled utility averaged over permutations, task prior minus aligned RPS,
  execution changes, positive and negative keep switches, signed gains and losses and saved runs. For
  keep-only attribution use the same executed set for both arms. Show unconditional and changed-only
  estimates. Restrict utility to rows with the required outcomes. Never score a missing run as zero.
  Pair within start, resample starts within task, and report permutation variability separately.
- If the validation model has no skill, report the failure to predict. If skill survives but actions
  coincide, report the small opportunity to change behavior. If actions change without payoff, report
  direction and error costs. A replay cannot measure what a saved run would have purchased.

**Proposed live intervention.** On fresh paired starts, compare
aligned Kev against the identical policy with a prediction independently drawn from a frozen, disjoint
development donor bank matched on available context. Include the strongest simple policy selected before
the run and task-mean reference. Reproduce the common rule, proposer, W, calls, legal actions and audit.
Log forecasts and donor IDs before action. No future donor, contemporaneous test pool or test outcomes
may be used. Call this a donor substitution, and test distribution shift before interpreting it.
Prespecify the contrast against the substituted forecast as primary and the operational threshold
comparison as secondary. Count both sidecar and training cost. An advantage over a weak prior alone
does not identify the value of proposal content. If donors cannot be matched, prefer the direct
history-only ablation and document the changed estimand before launch.


## Operational facts and constraints (Coordinator)

- Dates: abstract 14 Jan 2027 AoE, full paper 22 Jan 2027 AoE. Dates never change a sample size, end an attempt or unlock a read.
- If only one large new experiment fits, the owner wants this one, provided support and precision allow it.
- Released live result (D.3, 126 paired starts, seven T0 tasks, W = 20, at most 80 manager calls): A5 − A2 = +0.231 [+0.028, +0.433], Holm-adjusted p 0.129; A5 − LADDER = −0.006 [−0.187, +0.177] (post hoc). From those interval
  half-widths the SD of a paired start-level difference is about 1.15 and 1.06 node-SD units (Coordinator arithmetic: half-width × sqrt(126) / 1.98). An aligned-minus-donor contrast shares the rule and the forecaster, so its SD is
  unknown and may differ. With SD 1.1, about 105 / 237 / 420 paired starts give 80% power (two-sided 5%) at effects of 0.30 / 0.20 / 0.15.
- Development support: 72 train/dev roots per sweep over eight T0 nodes; seven-task roster of 757 train edits on 42 starts and 181 dev edits on 21 starts; three dev starts per task. Verified donor cells are not yet counted. Local's grouped manifest
  (local/20261216-01) and Compute's cost and seed table (compute/20261216-04) are in progress.
- The calibrated A5 dev vectors (parent 114ed39e…) live on Ada, which is unreachable at this moment (its jump host TASL-2 is down).
- Hosts now: TASL-7 (one RTX 4090, free), deepthought (40 CPUs, 4 TITAN X 12 GB free), deepthought2 (128 CPUs, 2 shared L40S), dual-v100 (40 CPUs, 2 × 16 GB, being qualified). All arms of one start must share a GPU model.
- Existing development design: PAPER_B_INFORMATION_ABLATION v1.1 + minors (7da6b322, reviewed ACCEPT). It freezes the replay matching rule and the context model X. It is not a live-campaign design.
- Closed: gate (non-pass), C1, D.3 families. Their outcomes may motivate, never tune, this test.
