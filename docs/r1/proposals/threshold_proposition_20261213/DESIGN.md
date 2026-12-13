# Does a large predicted loss identify decisions worth changing?

**Writer/20261213-29 · revision 2 of -15 · §4C.3–4 · design only**

Can a prediction made before training identify edits where changing the keep decision
will help? Both rules pay for one run and see the same result. Both use the same noise
scale for the edit kind. Only the full forecast varies with the particular proposal.
We predict that its audited advantage over a task prior will be larger where the fitted
model predicts a larger gain. The [known-parameter calculation](README.md) shows why
the upper bound alone can mislead. A fitted rule can even lose on average.

This revision addresses [review §5](https://github.com/dowlingwong/Agent_paper_B/blob/8cf2201389c5ed03c48e2730b925d859cf9ab2e2/docs/r1/reviews/THRESHOLD_PROPOSITION_REVIEW_20261213.md).
Only a separately authorized prospective sample could support the prediction.
No inventory, fitting, scoring or collection is authorized here.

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
  seeds 7001–7005 informed the observation, its endpoints or the search decision.
  **Stop** on any overlap or failure to prove separation. For prospective roots require
  a fresh audit seed registry disjoint from search and fitting. No gate, C1, test,
  evaluation block, sealed forecast or new label is eligible for development.
- Pin the [G2 constants](../../reports/d3_g2_20261127/d3_constants.json) SHA-256
  `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`
  and their source `results/r1/noise/D28_REPAIR_20261027/summary.json` SHA-256
  `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310`
  in the manifest. The [27 October binding](../../reports/DT_D28_NOISE_BINDING_20261027.md)
  traces the eight entries to earlier D21 noise-floor runs (four unchanged, three
  repaired, one climate). These measurements predate Sweep 2 development labels.
  Verify both digests and noise provenance before use. Reject any substitution from
  development labels. Read only the noise fields for this comparison.
- Target the **logged, executed, audited material edits** on this roster. Require a valid
  incumbent comparison and a single original observation, before any repeat. Exclude
  the first unconditional keep, invalid proposals, detectable no-ops, duplicates under
  [rule_skip](../../../../r1/c3/arms.py#L67-L69), unexecuted proposals and rows lacking
  an audit by design. Keep all eligible ties and harmful changes. Tabulate the waterfall
  in this order by task, mode and root, including empty roots. Count charged failures
  separately. A broken join, missing expected audit, nonfinite value, uncertain chronology,
  root shared by fitting and scoring, or unavailable feature stops scoring for review.
  Never replace or zero-fill it. This target does not cover unmeasured alternatives
  or later states.
- **Exclude repeated configurations before scoring.** For each fold compare the held-out
  edit against the fitting rows by task, incumbent hash and canonical candidate hash.
  Check the edit identity as well, so alternate encodings cannot evade a match. Exclude
  any matching triple across roots or modes. Compare development edits with the complete training
  fit. Keep the prior use of development for recipe selection explicit below.
  Compare fresh edits against both the complete fit and any rows used for selection
  or calibration.
  Reject an unverifiable key. Before joining outcomes, publish match fractions (numerators
  and eligible denominators) by task, fold, kind and mode, plus starts and edits left.
  Keep within-scoring repeats across roots visible. Never count them as extra starts.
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
2. **Task prior matched on noise.** Fit [RulesPrior](../../../../r1/c3/arms.py#L102-L130)
   on the same training rows. Write $d=\sigma_{\rm node}$ and
   $\sigma=\sigma_{\rm cmp}(X)$ for edit kind $X$ known before execution.
   Use the task prior's moments and set $c(X)=-\mu_2\sigma^2/\tau_2^2$.
   Use the same $\sigma$ for the full forecast. This holds the treatment of noise
   fixed when changing the forecast. Five tasks have different local and structural
   scales. For a secondary, deliberately fixed task cutoff use $c_0=-\mu_2 d^2/\tau_2^2$.
   Keep the full rule unchanged. These training-only refits differ from the
   development-fitted A2 policy, which can also verify in live search. Report
   operational LADDER separately with its first keep, fitted signed margin,
   observation and tuning provenance. A different observation, repetition or state
   puts that comparison outside the paired test.
3. **Primary prediction before the observation.** Use the [bin moments](../../../../r1/c3/labels.py#L189-L203)
   with the $0.15d$ floor for both prior and full standard deviations. For fitted
   full moments $\hat\mu,\hat\tau$ and inert mass $\hat\pi$, write
   $\hat t=-\hat\mu\sigma^2/\hat\tau^2$, $s^2=\hat\tau^2+\sigma^2$ and $c=c(X)$.
   Rank by the fitted exact Gaussian gap in task noise units, using
   [gap_exact](../../../../r1/c3/rules.py#L65-L78). Keep the quadratic bound $P$
   as a diagnostic only.

   $$
   \widehat L=\frac{1-\hat\pi}{d}
     [V(\hat t;\hat\mu,\hat\tau,\sigma)-V(c;\hat\mu,\hat\tau,\sigma)],
   \qquad
   P=\frac{(1-\hat\pi)\hat\tau^2(\hat t-c)^2}{2\sqrt{2\pi}\,s^3d}.
   $$

   Small fitted spread can inflate $P$ even if the exact gap is small. Check
   $0\le\widehat L\le P$ within a frozen numerical tolerance, including zero scores
   for certain no-ops. Stop on unexplained violations. Report floor hits by kind.
   Save both scores, parameters, feature and model digests, cutoff pair, root, kind
   and stratum before exposing $H$ to the scorer. Keep only when $H$ exceeds the rule's cutoff.
   Discard ties. Freeze both actions and the observation digest before joining
   the audit. No screening, pricing choice, verification, later ledger or audit
   enters either score. The run cost cancels.
4. **Grouped cutpoints.** Sort the six training start IDs per task by numeric seed.
   Assign zero-based rank modulo three to folds. Hold out both modes and the entire
   history of each assigned root together. Refit both rules on the other folds and
   score only omitted roots. Check that shared seed IDs across tasks have the same fold,
   otherwise pause for a grouped manifest. Within each task give each nonempty root
   equal mass and its eligible edits equal shares. Take the smallest score where the
   weighted empirical CDF reaches 1/3 and 2/3 respectively. Freeze those two numbers
   from out-of-fold training $\widehat L$ scores. Fit both rules on all training roots once for
   the 21 dev roots. Apply the fixed cuts to dev and retain these same fits and cuts
   for any separately approved prospective block. Low means ≤ lower cut, high means
   > upper cut. Show the middle and exact boundary masses. Collapsed cuts, missing
   train support in a fold or an empty extreme stratum on any task make the seven-task
   contrast unestimable. No new quantiles, borrowed tasks or outcome-based splits.
5. **Check drift before joining outcomes.** Report low, middle and high shares
   under the root weights, raw counts and boundary ties for each task. Compare
   development scores from the full training fit with the nominal one third in
   each training stratum. Any share outside [0.20, 0.47] in any task makes the
   seven-task reading descriptive only. Apply this same screen to any fresh block.
   Preserve stricter unestimable cases above. Do not recut or retune. A failed
   development screen requires a reviewed revision before prospective inference.
6. **Handoff.** Lock one manifest with the split, eligible IDs, exclusions, fold map,
   input and model digests, code, environment, task scales, cutpoints and analysis
   before any development outcomes enter scoring. Keep an append-only key chain
   linking each root and observation to the timestamped pre-execution predictions,
   action pair, audit provenance and signed score. In a retrospective replay enforce
   this ordering by process isolation and record it as reconstructed. On new roots
   the logged policy must make execution decisions without either study forecast.

## Primary estimate and interpretation

On each eligible edit report the raw signed payoff
$Z=(\mathbf{1}\{H>\hat t\}-\mathbf{1}\{H>c(X)\})\,\Delta_{\rm label}$, where $\Delta_{\rm label}$ is the independently measured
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

**Development is descriptive only.** Sweep 2 development data informed the choice
and calibration of the A3 recipe. No result here, of either sign, can support or
refute the prospective prediction. At the earlier replay's density, 181/21 edits per
start gives about 26 per task, nine per third and perhaps one or two switches per
extreme third at 24/158. These are planning illustrations. A switch may pay zero.
Report each task gradient and the aggregate as descriptive, or unestimable when
an extreme is absent or the training cuts fail. Show all leave-one-start-out and
leave-one-task-out estimates, including undefined ones, each task's share of the
sum of absolute task effects, and the range after removing a single task.

**Prospective proposal.** Require separately approved fresh independent starts from
the same seven tasks, proposer, logging policy, observation and audit design with disjoint
seed registries and model hashes fixed in advance. No selection on $\widehat L$, $P$ or either action.
For each task form the root influence

$$
I_{jr}=\frac{A(r,h)-M_{jh}B(r,h)}{\bar B_{jh}}
       -\frac{A(r,l)-M_{jl}B(r,l)}{\bar B_{jl}}.
$$

Use all assigned roots in the means of B. Under independent roots within and across
tasks estimate variance by the sum of task sample variances of I divided by their
respective root counts and by 49. Prespecify a two-sided 95% normal interval only
after calibration. Require independent randomization across tasks, or redesign for
shared seed blocks before collection.

**Support.** In each extreme of each task, a contributing start has at least one
eligible edit in that stratum ($B(r,k)>0$). Require at least 20 such distinct starts.
Also report distinct starts with a switch and with at least one nonzero signed payoff,
even when several payoffs cancel. These diagnostics never remove agreements from
the estimator. Retain all assigned starts, including empty ones, in support reporting.
Require positive estimated variance, calibrated intervals, adequate precision and
the drift screen above. Otherwise report the available estimates descriptively and
leave the prediction unresolved. With these checks passed, a wholly positive interval
for $G$ supports the directional prediction, a wholly negative interval contradicts
it and overlap with zero leaves it unresolved.

**Calibration and net gain.** For every task and stratum and the equal-task average,
show the means of $Z/d$, $\widehat L$ and $P$ with identical weights. Under correct
conditional forecasts, noise law and unbiased audits, mean realized payoff should
track the fitted exact gap in expectation and stay below or at the mean bound.
Give paired 95% intervals for $Z/d-\widehat L$ and $Z/d-P$ by substituting each
difference for normalized payoff in $A$. For one stratum use just its term in
$I_{jr}$. For the overall mean $Z/d$ treat all eligible edits as one stratum.
Use the same root variance method, support and precision checks. Require 20
contributing starts per task for each reported prospective interval, including
the middle stratum. If the denominator vanishes report unestimable. With positive
denominators but insufficient support show point estimates only. Show all intervals as pointwise diagnostics, with no additional
primary tests. A residual interval excluding zero signals miscalibration relative
to the exact gap. An interval wholly above zero against $P$ challenges the fitted
model or audit assumptions, leaving the mathematical inequality intact. An overall
interval wholly below zero means the full rule loses on average, even if $G>0$.
Show the signs of both extreme means. No conclusion extends to unseen tasks,
screening or terminal gain.

**Precision before collection.** For equal n per task and root influence RMS SD S across
tasks, approximate half-width is 1.96 S / sqrt(7n). At an illustrative 0.05 task SD
half-width, S = 0.25, 0.50 or 1 requires at least 14, 55 or 220 starts per task
before support constraints. These are scenarios. The first cannot meet the support
floor and none is a power claim. After a separate development decision, estimate the
influences, support and empty-root rates. Before any fresh block, simulate at least
10,000 entire seven-task rosters per scenario with all three strata clustered within root,
zero switches, sparse changes, observed heavy tails, adverse switches, doubled variance
and attrition. Require 94–96% interval coverage and at least 90% of draws meeting
the support floor, drift screen and target width under the agreed planning cases. Defer or revise
prospectively if infeasible. Never enlarge a block in response to its measured G.

## Sensitivities, cost and decision

- Decompose the bound within task and kind around the corresponding weighted
  mean cutoff, then average the within-kind results using the same edit weights.
  Give dispersion and squared offset separately. Use the zero contribution
  directly for an all-inert group. For the fixed $c_0$ comparison decompose over
  the whole task. As secondary references also use the weighted centre from
  out-of-fold training predictions and $c_0\pm0.5d$. Hold the primary strata
  fixed when recomputing payoffs against these references.
- Compare ranks of $\widehat L$ and $P$ within task and kind. Report Spearman
  correlation with midranks and any undefined ranks. To isolate threshold sensitivity
  in $P$, shrink $\hat t$ halfway to the training weighted centre within kind,
  pool it completely, or perturb it with independent Gaussian noise of SD $0.25d$
  (PCG64 seeds 0 through 99, canonical task/start/mode/index order). Hold weights
  and actions fixed. Compare each perturbed bound with the original bound by rank
  and by membership in its top and bottom thirds using the same weighted CDF rule.
  Set these secondary thresholds once from the original out-of-fold training
  bounds. Report collapsed cuts, ties and all migrations. No perturbation changes the
  primary prediction. Real smoothing can change both moments and weights.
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
- **Draft decision for coordinator review.** R1-THRESHOLD-INVENTORY (proposed).
  Approve only a CPU metadata inventory of the allowlisted seven-task Sweep 2 P3
  train/dev roots under the reviewed commit and receipt pins, up to one CPU-hour.
  Return counts, hashes, exclusions and feature timing checks. No target values,
  fitting, scoring, new labels, protected paths, retries or automatic follow-on.
  Alternatively defer if the existing records cannot establish audit independence.
  No current claim or manuscript number depends on accepting this proposal.
