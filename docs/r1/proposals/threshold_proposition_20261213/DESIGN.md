# Does a large predicted loss identify decisions worth changing?

**Writer/20261213-15 · §4C.3–4 · proposal for review only · no real-data run**

The [calculation](README.md) says how much a constant cutoff could lose under a known
model. A large upper bound can accompany a tiny loss. A fitted rule can also make a
bad change. Predict **before execution** that switching to the fitted threshold buys
more audited gain on high-score edits than on low-score edits. Then let both rules
see exactly the same observation and charge both for the same single run.

## Available evidence and missing inputs

The [earlier replay](../../reports/kev_decision_value_20261207/REPORT.md) reported 181
Sweep 2 development edits on 21 starts, five label seeds each. It found 24 different
keep choices on the 158 edits both rules would execute. That comparison used an earlier
Kev and a training mean with a run price. Neither 158 nor 24 sets the population or
switch count below. There is no estimate yet of the high-minus-low effect.

- Use only the seven T0 tasks in the [G2 development record](../../reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md)
  and the Gemma 4 31B Sweep 2 P3 train/dev split. The split SHA-256 is
  `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569`.
  [R1-S2-LABELS-TRAINDEV-RELEASE](../../PLAN.md) governs use. Establish the matching
  release receipt `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c`
  and exact reviewed reader before any access. The [existing inventory](https://github.com/dowlingwong/Agent_paper_B/blob/750bb50a/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md)
  gives six train and three dev starts per task. The [join correction](../../reports/theory_diagnostics_20261211/ADDENDUM_20261211.md)
  explains why an allowlist must precede any path lookup. No bulk ledger scan.
- Keep the 42 training roots and 21 dev roots separate. A root is one task and starting
  seed with both memory modes, every attempt and all audit seeds. Match the task, start,
  mode, proposal ID, chronological index, incumbent and candidate hashes. Confirm the
  actual observation was the candidate minus incumbent on the search scale. Verify that
  its two endpoints match the independent paired audit and that none of the five label
  seeds 7001–7005 informed the observation or the proposed action. No gate, C1, test,
  evaluation block, sealed forecast or new label is eligible.
- Target the **logged, executed, audited material edits** on this roster. Require a valid
  incumbent comparison and a single original observation, before any repeat. Exclude
  the first unconditional keep, invalid proposals, detectable no-ops, duplicates under
  [rule_skip](../../../../r1/c3/arms.py#L67-L69), unexecuted proposals and rows lacking
  an audit by design. Keep all eligible ties and harmful changes. Tabulate the waterfall
  in this order by task, mode and root, including empty roots. Count charged failures
  separately. A broken join, missing expected audit, nonfinite value, uncertain chronology,
  cross-split match or unavailable feature stops scoring for review. Never replace or
  zero-fill it. This target does not cover unmeasured alternatives or later states.
- **Unknown before inventory** are the eligible counts, pre-action feature fidelity,
  audit independence, duplicate status across modes, kind-specific noise support,
  attainable strata and root variance. The same seeds recur across sweeps. Do not
  add Sweep 1 or count modes as extra starts. Disclose repeated configurations across
  roots and any prior selection on these tasks. No fresh holdout is currently authorized.

## Proposed freeze before scoring

1. **Forecaster.** Use a new training-only fit of the [A3 recipe](../../../../r1/c3/arms.py#L140-L190)
   at research revision 99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a, default parameters,
   80 rounds, seed 0, temperature 1, no search. Fit pooled across the seven tasks.
   Use [E1 features](../../../../r1/c3/features.py#L92-L101) reconstructed strictly before
   this run. Check hashes against a replay with current and future outcomes masked.
   Fit only eligible rows using the published training weights and pooled-node v2
   soft labels on the five-seed mean. Lock the exact feature order, training rows,
   weights, software, pre-action counts and model hashes. Do not reuse a checkpoint
   chosen on the scoring roots. This tests a proposed A3-style rule, with no inference
   about deployed A5.
2. **Constant.** Fit [RulesPrior](../../../../r1/c3/arms.py#L102-L130) on the same
   training rows. For each task use its moments and one fixed noise SD, sigma_node,
   to obtain c = −μ₂ sigma_node² / τ₂². This is a deliberately static reference.
   Separately evaluate the training-only A2-style cutoff using sigma_cmp by edit kind
   on the same observations. In both comparisons use sigma_cmp for the full rule.
   Neither refit is the registered A2 vector fitted on development. Do not use any
   dev-fitted policy to assert held-out performance on its own tuning roots.
   Report operational LADDER separately with its first keep, fitted signed margin,
   observation and tuning provenance. Any distinct observation, repeated measurement
   or different state makes it a policy comparison outside this paired test.
3. **Proxy and timing.** Use the [bin moments](../../../../r1/c3/labels.py#L189-L203),
   τ floor 0.15 sigma_node and released task scales from G2. Verify the noise source
   predates the scoring targets. With the full fit, set t = −μ sigma_cmp² / τ²,
   s² = τ² + sigma_cmp² and
   P = (1−p) τ² (t−c)² / (2 sqrt(2π) s³ sigma_node).
   Save P, parameters, feature and model digests, cutoff pair, root, kind and stratum
   before exposing H to the scoring routine. Keep on strict H > cutoff, discard ties.
   Freeze both actions and H digest before joining the audit. No screening, pricing
   choice, verification, later ledger or audit enters P. The run cost cancels.
4. **Grouped cutpoints.** Sort the six training start IDs per task by numeric seed.
   Assign zero-based rank modulo three to folds. Hold out both modes and the entire
   history of each assigned root together. Refit both rules on the other folds and
   score only omitted roots. Check that shared seed IDs across tasks have the same fold,
   otherwise pause for a grouped manifest. Within each task give each nonempty root
   equal mass and its eligible edits equal shares. Take the smallest score where the
   weighted empirical CDF reaches 1/3 and 2/3 respectively. Freeze those two numbers
   from out-of-fold training scores. Fit both rules on all training roots once for
   the 21 dev roots. Apply the fixed cuts to dev and retain these same fits and cuts
   for any separately approved prospective block. Low means ≤ lower cut, high means
   > upper cut. Show the middle and exact boundary masses. Collapsed cuts, missing
   train support in a fold or an empty extreme stratum on any task make the seven-task
   contrast unestimable. No new quantiles, borrowed tasks or outcome-based splits.
5. **Handoff.** Lock one manifest with the split, eligible IDs, exclusions, fold map,
   input and model digests, code, environment, task scales, cutpoints and analysis
   before any development outcomes enter scoring. Keep an append-only key chain
   linking each root and observation to the timestamped pre-execution predictions,
   action pair, audit provenance and signed score. In a retrospective replay enforce
   this ordering by process isolation and record it as reconstructed. On new roots
   the logged policy must make execution decisions without either study forecast.

## Primary estimate and interpretation

On each eligible edit report the raw signed payoff
Z = (1[H > t] − 1[H > c]) × delta_label, where delta_label is the independently measured
candidate-minus-incumbent mean. Normalize by sigma_node for averaging across tasks.
An agreement earns zero, including when both discard.
Interpret this as a difference in expected true gains only if the independent audit
is conditionally unbiased for the same increment given the history and search observation.
Shared audit seeds across edits do not create extra replicates. A wrong switch can cost value.
Keep the same root weights as for the cutpoints. For root r with m eligible edits set
A(r,k) to the sum of normalized Z in stratum k divided by **m**, and B(r,k) to that
stratum's count divided by **m**. Empty roots contribute zero to both totals, with their
status retained. For task j define

$$
M_{jk}=\frac{\sum_{r\in j} A(r,k)}{\sum_{r\in j} B(r,k)},\qquad
G=\frac{1}{7}\sum_{j=1}^7 (M_{j,high}-M_{j,low}).
$$

This samples a root, then an edit, before conditioning on stratum. A root can contribute
to both strata. Avoid counting visits as independent. Report both denominators, distinct
contributing starts, observed zeros, threshold distances, empirical disagreement by
direction, mean signed payoff conditional on each direction and unconditional payoff.
Show raw per-task gains and normalized effects. Compare full and task-prior RPS on
the same rows using [the repository score](../../../../r1/c3/train/metrics.py#L52-L63) with the pooled-node v2 soft targets and show
signed forecast bias and residual spread. Neither forecast skill nor switching alone
answers the question.

**Development.** The grouped check is exploratory even with held-out roots because of
prior exposure. Show all leave-one-start-out estimates and leave-one-task-out estimates,
including undefined ones. Give each task's share of the sum of absolute task effects.
Show all seven tasks even if one dominates. Display the full range after removing a
single task. No significance claim from three dev starts per task.

**Prospective proposal.** Require separately approved fresh independent starts from
the same seven tasks, proposer, logging policy, observation and audit design with disjoint
seed registries and model hashes fixed in advance. No selection on P or the actions.
For each task form the root influence

$$
I_{jr}=\frac{A(r,h)-M_{jh}B(r,h)}{\bar B_{jh}}
       -\frac{A(r,l)-M_{jl}B(r,l)}{\bar B_{jl}}.
$$

Use all assigned roots in the means of B. Under independent roots within and across
tasks estimate variance by the sum of task sample variances of I divided by their
respective root counts and by 49. Prespecify a two-sided 95% normal interval only
after calibration. Require independent randomization across tasks, or redesign for
shared seed blocks before collection. Require at least 20 contributing starts per
extreme per task and positive estimated variance for inference. If support or precision
fails, show the available estimates and label the prediction unresolved. With adequate
support and calibration a wholly positive interval supports the prediction, a wholly
negative interval **contradicts** it, and overlap with zero leaves it unresolved. A
positive gradient can occur even if both gains are negative. Report their signs. No
claim of benefit on unseen tasks, improved screening or terminal gain follows.

**Precision before collection.** For equal n per task and root influence RMS SD S across
tasks, approximate half-width is 1.96 S / sqrt(7n). At an illustrative 0.05 task SD
half-width, S = 0.25, 0.50 or 1 requires at least 14, 55 or 220 starts per task
before support constraints. These are scenarios. The first cannot meet the support
floor and none is a power claim. After a separate development decision, estimate the
influences, support and empty-root rates. Before any fresh block, simulate at least
10,000 entire seven-task rosters per scenario with both strata clustered within root,
zero switches, sparse changes, observed heavy tails, adverse switches, doubled variance
and attrition. Require 94–96% interval coverage and at least 90% of draws meeting both
the support floor and target width under the agreed planning cases. Defer or revise
prospectively if infeasible. Never enlarge a block in response to its measured G.

## Sensitivities, cost and decision

- Report the two weighted terms in the bound within task. As secondary analyses replace
  c with the weighted center from out-of-fold training predictions, then with c ± 0.5
  sigma_node. Recompute the corresponding static decisions. Hold primary strata fixed
  for these payoff comparisons. For the kind-specific comparison decompose t−c(kind)
  or condition on kind. Do not label its variation an offset from one task constant.
- Compare original proxy ranks to ranks after shrinking t halfway to the training
  weighted center and, separately, perturbing it by independent N(0, 0.25²) noise in task SD
  units (100 fixed PCG64 seeds 0 through 99, canonical task/start/mode/index order).
  Keep w fixed to isolate ranking sensitivity. Report Spearman correlation with
  midranks, high/low migrations at the original cuts, undefined ranks and gradient
  under reclassification with original actions. Show full pooling to the center as
  a collapse control. Constant t can still leave different weights. Never select
  the perturbation giving the strongest result.
- Recommend **metadata feasibility first**. Local supplies a reviewed allowlist and
  masked-feature test. Compute verifies counts and hashes only with a reviewed reader
  on an authorized CPU host. Proposed ceiling for that stage is one CPU-hour, no GPU,
  no calls or new training runs. Preserve the receipt and stop on discrepancies or
  exhausted scope. A later replay would require four paired fits and one frozen scoring
  pass. Measure CPU, storage and supported roots before pricing it. A prospective
  roster would require 7n complete paired starts with separate accounting for mode
  histories, worker runs, calls and paired audits. No fresh cap, budget or launch is
  proposed for approval here. Apply [batch rules](../../runbooks/BATCH_EXECUTION.md)
  only to an authorized collection manifest. No automatic scoring, retry or transition.
- **Draft decision for the author after review.** R1-THRESHOLD-INVENTORY (proposed).
  Approve only a CPU metadata inventory of the allowlisted seven-task Sweep 2 P3
  train/dev roots under the reviewed commit and receipt pins, up to one CPU-hour.
  Return counts, hashes, exclusions and feature timing checks. No target values,
  fitting, scoring, new labels, protected paths, retries or automatic follow-on.
  Alternatively defer if the existing records cannot establish audit independence.
  No current claim or manuscript number depends on accepting this proposal.
