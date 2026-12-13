---
task: writer/20261213-06
version: 2.0
date: 2026-12-13
approved: false
status: design and synthetic precision only
---

# Can we tell when to reverse a keep decision on digits?

At one decision, the controller sees how the candidate did against the incumbent. A seemingly poor
choice now might lead to better proposals later. We ask whether a rule trained on terminal outcomes
can predict a beneficial switch **before** choosing, with the same search policy after either action.

The [development study](../reports/paperc_digits_e2_fork_20261206/RESULT.md) forced both choices
at 24 states. Keep minus discard averaged +0.000168 accuracy immediately and +0.001114 at termination.
Only one reference decision kept the candidate. A rule that always keeps could therefore look good
without knowing when to switch. Neither difference estimates the value of the proposed rule.
This revision adds controls for that possibility and for a better fit to immediate gain.

**Recommendation.** Defer fresh forks. The late-half switch count, fitted rules and fresh effect
are **pending**. Neither costing scenario clears the precision screen across the assumptions below.
The next decision concerns a reviewed development freeze, with no collection.

## Scope and sources

This revises [the 10 December proposal](https://github.com/dowlingwong/Agent_paper_B/blob/40eb133df756cc69287c1c3cf7736cbe458bff2e/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_20261210.md)
at research base `9e44891ca0d98675095dc4ad465e47160c8616fe`. Use the published
[PLAN §10](../PLAN.md#10-open-decisions) including R1-PAPERC-ROWS-CONFIRMED, CORE-OPTION1,
E2-FORK-NEXT-A, RESTORE, ESTIMAND-GUARDS, OPE-SUPPORT, EQUIV-DESIGN and LOOKAHEAD-SCOPE,
[Paper C §3](../../../canon/PAPER_C_PLAN.md), [runbook §§2, 4D, 6](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md)
and [batch policy](../runbooks/BATCH_EXECUTION.md). The plans match `d24a0159`.
The [development screen](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)
found 889 of 1,200 digits decisions within half a noise unit of the cutoff. The
[restore check](../reports/paperc_aa_restore_20261205/SEALED_RESULT.md) passed 12/12.
The [fork review](../reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md) records 15/24
campaign measurement ties, 12/48 immediate audit ties and 10/48 terminal pairs tied on all ten seeds.
Keep these distinct. Of the 48 paired repetitions, 30 were late (15 roots), only two from a natural
keep. No early natural keep occurred. Reference actions alone cannot establish forecast-sign counts.

Use published summaries only for this design. No fit from sealed captures, no new seed assignments,
no evidence access, no launcher or deployment. Tabular and OpenML stay descriptive. Leave Q1 for fresh
whole campaigns versus a budget-aware comparator. Q3 retains R1-PAPERC-GONOGO. This one-decision
score cannot trigger RL training or demonstrate policy superiority.

## Lock the rules on development

A later, explicitly authorized desk freeze uses **all 24** development roots 54072–54095, one
selected state per root, including the early half. Require approved per-root features, immediate and
terminal paired summaries, both repetitions, selection probabilities and hashes. If only means are
available, stop the freeze and request a reviewed development export. Preserve the remaining fields
as unknown. Do not recover individual labels from summaries. Use the
[development definitions](../../../paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md)
and commit the exact conversion code, constants, units and rounding policy before fitting.

For each state compute the posterior immediate mean m from the G2 digits A1 constant prior with
the frozen moment conversion and 0.15σ floor. For observed paired increment H, use
m = μ + τ²(H−μ)/(τ²+σ²), σ = σ_cmp = 0.006613322803772441. The primary reference a0 keeps iff
m > 0. A zero mean discards. Only five ordered features enter the two trees.

1. m/σ.
2. Remaining worker credits divided by 20 after the candidate charge.
3. Remaining manager calls divided by 80 after the call charge.
4. Charged candidate count so far.
5. Exact equality of candidate and incumbent campaign measurements, coded 0 or 1.

Never use root identity, seed, future action or audit in a feature. Store a pre-action hash.
Use normalized weights (1/p_i)/Σ(1/p_j), recomputed in every fit. All published p_i are 1/20.
Fit each depth-one regression tree by exhaustive weighted squared-error reduction from its parent.
Scan midpoints between adjacent distinct values with left child ≤ midpoint, at least eight distinct
roots per child, ties by feature order then smaller midpoint. Use a constant weighted mean if no legal
split improves the loss. Fix comparison arithmetic by treating serialized finite feature and target
decimals as rationals, using exact midpoints and reductions. Freeze the same representation for scoring.
A positive leaf mean keeps, a negative one discards and zero copies a0.

| Rule | Target or action | What its comparison checks |
|---|---|---|
| a1 | Each root's mean terminal keep minus discard over two repetitions | Can a terminal target improve the immediate decision? |
| aI | Each root's mean audited immediate candidate minus incumbent over the same repetitions | Can fitting the same features to immediate rewards explain the gain? |
| aK and aD | Constant keep and constant discard | Can a global preference explain the gain? |

Fit aI independently with exactly the same roots, weights, feature list, capacity, search and tie
rules as a1. Only the target changes. Neither target includes a realized action multiplier. Freeze both
models, every candidate split and loss, leaf counts and means, row hashes, actions and directional
disagreements by phase and sign. Refit each tree 24 times, omitting one root each time. Publish split
frequencies, thresholds, changes to retained-root predictions, held-out actions, disagreement with
the full fit and late-half switch counts. Diagnose instability without tuning from it.

**Required before proceeding.** Verify 15 late development roots and at least eight distinct
late roots with a1 ≠ a0 on the full fit. Fewer means defer or redesign prospectively. If all switches
go one way, freeze that limitation. If a1 duplicates an attribution control, that comparison cannot
show added value on identical decisions. Reassess feasibility before paying for forks. Require an
independent accepted freeze and adequate precision before a later signed stage.

## Fresh sampling, masking and restoration

Use a fixed fresh digits cohort under `bayes_threshold/v1`, measured start separately charged,
Gemma 4 31B-it thinking off, append-only memory, structured single edits and execute-if-valid at E1.
Keep W = 20 candidate runs and N = 80 calls. Lock immutable root order and disjoint proposer, worker,
selection, replicate and audit streams. Check against all prior Paper C development, Paper B D.3,
both papers' test registries and future reserved blocks. The old harness reference is
`a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` in the harness repository. A new stage needs its own
reviewed bindings.

- Record all natural actions, propensities and reasons. A point qualifies after a valid, finite,
  effectively changed candidate is observed against a recorded incumbent on the campaign seed,
  both actions are legal and **0–10** credits remain after charging it. Include a final decision
  with no suffix. Apply the same validity rule to a guarded first trial before the late filter.
  Exclude invalid, divergent, repeated incumbent, no-op, forced and failed precondition cases explicitly.
- Lock the complete list per root before sampling. Check all five features on every otherwise eligible
  late point. Missing or nonfinite features generate a separate coverage-failure receipt before draws.
  Do not silently drop a point. Hold for review on unexpected extractor failures. If m_i = 0 eligible
  points, issue an empty receipt with exclusions, charges, reference digest and zero branch runs.
  No replacement, score or imputation. Never confuse an empty root with an agreement.
- For a complete root with m_i > 0, select one point uniformly in trial order using an independently
  keyed integer draw. Store list hash, index, RNG version, p_i = 1/m_i and all action predictions
  before any fork outcome. Do not preferentially select switches or ties. Seal the reference roster.
- Before any opposite-action branch, use the first 12 eligible roots in immutable order. Replay the
  recorded action twice from independent restores under the original reference behavior and cursors.
  Compare both copies with the original through termination. Require identical ledger, workspace,
  pending action, memory, budgets, RNG positions, cache state, edit hashes, decisions, incumbent and
  bitwise deterministic metrics. Fewer than 12 roots defers the stage. Any divergence is a fidelity
  STOP with the first mismatch preserved. No A/A copy enters the score.
- From the same pre-action snapshot independently force keep and discard under two matched repetitions
  per selected root, including agreements. Randomize branch order in advance. Use fixed N0/default
  (`default/v1`) thereafter, identical debited caps and final selection, paired proposer and worker
  streams within repetition, independent keys between repetitions. Permit history-dependent proposals.
  Log cursor divergence and validate each consumption against its own ledger. Cap exhaustion is an
  observed outcome. Never resume from the other branch.
- Within repetition use ten common, independent fresh validation seeds for the two terminal
  incumbents and the immediate candidate and incumbent. Use separate blocks between repetitions.
  Cache only identical configuration bytes in the same seed block with a recorded digest. Audit
  access is external to the policy. Require both finite paired records even on agreements.

## Estimate the benefit of switching

For each root and repetition j, average the ten paired terminal accuracy differences, keep minus
discard, to get q_ij. For any comparator c form

    Z_i(c) = (a1_i − c_i) × (q_i1 + q_i2)/2
    estimate(c) = sum of Z_i(c) / number of eligible feature-complete roots.

In particular, switching to discard reverses the sign. Agreements contribute zero even if q is large.
Keep losses and exact ties. The primary comparison uses c = a0. Uniform within-root sampling makes
the target the equal-root average over eligible states within each supported root. Report cohort,
eligible, empty, incomplete, A/A, selected, forced, missing, switched by direction, tied and agreement
counts, plus switch fraction, payoff among switches and unconditional mean on eligible roots.
Show natural, randomized behavior (none planned) and forced counts separately by forecast sign and
budget. The forced contrasts cannot fill natural OPE support (30 training observations per action
per applicable cell and FQE ESS ≥ 200). Early keep support needs a separate stage or continued exclusion.

Report immediate contrasts and residual q minus immediate gain descriptively. Include visit-weighted
switch rate using weights m_i and ESS (Σm_i)²/Σm_i² as sensitivity only. Primary ESS is the number
of eligible roots. Flag subgroups under 30 changed roots as sparse. Never count seeds or repetitions
as additional roots.

Use 9,999 complete-root bootstrap-t resamples, shared across comparisons, under a seed locked in the
analysis manifest. With standard error s/√n over root scores, take the .025 and .975 linear quantiles
of (resample mean − original mean)/resample SE. Subtract them in reverse order times the original SE
from the estimate. Report undefined draws. Omit at most 1% zero-SE draws, otherwise mark unresolved,
also if original SE is zero or n < 2. Use the same procedure within changed roots for a descriptive
interval and a percentile sensitivity. Require zero missing pairs and zero between-action truncation
imbalance in every occupied stratum. A broken join, missing audit or integrity STOP suspends inference.

**Decision order.** Use a fixed sequence of directional tests, each requiring the lower end of its
two-sided 95% interval above zero. Test a1 against a0, then aI, then aK, then aD. Stop confirmatory
interpretation at the first unmet or unavailable test. The remaining estimates remain descriptive.
This controls the chance of any false positive at nominal 2.5% if the individual tests are valid.
Require all four for attribution to useful state-dependent continuation predictions under N0.
If aI suffices or a constant action explains the result, report that limitation. The primary prediction
is contradicted by an upper bound below zero, unresolved if zero is covered, no actions change or
the interval is unavailable. No post hoc rescue. Show ±0.002 raw accuracy as practical context.
No equivalence claim. A later equivalence design needs its own signed rule and ≥80% zero-effect
TOST power for the full procedure.

## Precision experiment on synthetic roots

The switch directions are unknown. Use a hypothetical **eight of 15, one direction** at the
development threshold. Draw p from Beta(9,8) per simulated experiment. Use Beta(k+1,16−k)
for the additional k = 1, 4 and 12 examples. These are sensitivity scenarios, never an estimate
of the actual changed count. With zero changes there is no test. Once frozen, for two directions
use Dirichlet(counts + 1) over both directions and agreement, include direction-specific gains
and losses and repeat the validation. Measure control disagreements too. This grid sizes only the
a1 versus a0 comparison. Power for the full attribution sequence remains unknown.

For each of 96 and 192 assigned roots, cross eligibility 1 or .88265384 with terminal tie
probability 0, 10/48 or .40, continuation variance multiplier .5, 1 or 2 and within-pair correlation
0, .5 or .75. The lower eligibility scenario uses the 24/24 lower-bound analogy from the older
proposal. It is an assumption for late support. Empty roots are independent in this model.
Conditioning on eligibility, draw one state per root by its marginal switch probability p.
This integrates uniform selection under exchangeable points. No extra sample size comes from
visits. Dependence of eligibility, tie mass or switch value on history would need new assumptions.
Branch loss after assignment suspends inference. For example, with 170 eligible roots and even
0.1% independent loss per branch, the probability of retaining all 680 is only 0.999^680 ≈ 51%.
The table assumes no post-selection loss.

For each switch, simulate two signed terminal differences. Each repetition is exactly zero
with probability t, independently. Otherwise use a shared Gaussian root term of variance b,
an independent Gaussian repetition term of variance V and mean shift δ/(1−t). Thus δ is the
expected gain per changed decision **including ties**. Reversing the predicted direction also
reverses the raw keep-minus-discard mean. Agreements have zero score. With j non-tied repeats the
root score has mean jδ/[2(1−t)] and variance (j²b+jV)/4. Sampling group means and within-group
sums of squares by normal and chi-square draws gives the exact sample moments for this model.
The bootstrap validation generates the individual scores instead.

Calibrate at zero effect to the published variance of root means B = 5.33008998×10⁻⁶ and
within-root variance U = 1.01449094×10⁻⁵. Subtract U/2 before assigning between-root variance.
At t₀ = 10/48, b = (B−U/2)/(1−t₀)² and v = U/(1−t₀) − t₀b. Split v equally between continuation
noise and paired audit noise at the center. For multiplier f and correlation ρ use
V = v[f/2 + (1−ρ)]. This integrates the mean of ten independent Gaussian paired seed differences
with single-arm per-seed variance 5v. It preserves within-root dependence without counting
ten seeds as ten independent decisions. This split is hypothetical. The two variances come from
all development points, without conditioning on a switch. Exact terminal ties have their own mass.
Immediate and observed campaign ties affect the eventual frozen rules, with no assumed equivalence
to terminal ties. Large overall shifts at tiny p are algebraic sensitivities only and can imply
implausible conditional effects under this unbounded noise model.

### Conditional planning results

Each cell uses 50,000 synthetic experiments. Below, widths are median null 95% half-widths in
raw accuracy. Power is the fraction with a positive lower bound at a gain per switch of .001,
using the normal approximation. Brackets give Wilson 95% Monte Carlo intervals. E1 here denotes
the lower eligibility scenario in the prior proposal, unrelated to the execute decision.

| Roots | Setting | k | Mean eligible | Mean changed | Half-width | Detection [Monte Carlo interval] |
|---:|---|---:|---:|---:|---:|---|
| 96 | Center, all eligible | 8 | 96 | 50.85 | .000333 | .837 [.834, .840] |
| 96 | Center, E1 | 8 | 84.73 | 44.84 | .000354 | .790 [.787, .794] |
| 192 | Center, E1 | 8 | 169.45 | 89.83 | .000252 | .966 [.965, .968] |
| 192 | Center, E1 | 1 | 169.43 | 19.93 | .000110 | .390 [.385, .394] |
| 192 | Center, E1 | 4 | 169.47 | 49.83 | .000184 | .794 [.790, .797] |
| 192 | Center, E1 | 12 | 169.43 | 129.52 | .000304 | .997 [.996, .997] |
| 96 | No ties, f = 2, ρ = 0, E1 | 8 | 84.76 | 44.90 | .000556 | .444 [.440, .448] |
| 192 | No ties, f = 2, ρ = 0, E1 | 8 | 169.50 | 89.63 | .000395 | .724 [.720, .728] |

The center uses t₀, f = 1 and ρ = .5. At 192, center/E1 and k = 8, detection for .0005
is .525 and for .002 is above .999. With k = 1, about 79% have fewer than 30 switches.
An apparently narrow interval can reflect mostly zeros. At the center/E1 with 192 roots the
null rejection rate is .02560, coverage .94786 and the 97.5th percentile of half-width .000320.
At the worst-power 96-root setting the latter reaches .000729.

Keep the older §10.2 all-cell criteria. Require size ≤ .025 (Wilson upper ≤ .030), power ≥ .80
(lower ≥ .75), median and upper 97.5th percentile of half-width ≤ .00065 and .00070, coverage
.94–.96 with Wilson interval inside .93–.97, and ≤1% unavailable. When at least 60 changes are
expected, require corresponding changed-only widths ≤ .001 and .0011. In the 54 cells per size,
29 at 96 and 2 at 192 fall below the power point target. The size point target fails in 51 and
46 cells respectively. A near-boundary Monte Carlo miss can reflect simulation error. The large
power deficit survives that uncertainty. The normal zero-effect TOST diagnostic at ±.002 and
one-sided α = .025 exceeds .99 in this grid. This does not certify the full equivalence procedure.
Do not adopt a sample size or a favorable scenario after inspecting outcomes.

### Checking the approximation

Use 1,000 additional experiments per cell with 999 root resamples and 2,000 per named full
cell with 9,999. Compare the normal and reduced decisions for all 108 cells. Compare full versus
each alternative on the same simulated roots for cells 68, 41, 52 and 57 in the linked grid
(center/all/192, center/E1/96, .40/2/0/E1/96 and 0/.5/.75/all/192). The reduced draws are the
first 999 in each full run. Use the paired indicator difference for directional size, null coverage
and power at .001, in that order. Apply the previous 348-comparison family with critical quantile
1−.001/(2×348), paired normal SE or 9,999 experiment-level percentile resamples for fewer than 30
discordances or zero variance. Require the whole interval inside ±.03 for size and coverage and
±.05 for power. Sparse discordance and extreme quantiles make that fallback noisy. Preserve
failures. Any miss requires revision and revalidation or deferral. No normal-grid decision
can replace the final bootstrap-t.

### Validation result

Of 324 normal-versus-reduced comparisons, **53 missed tolerance** (20 coverage, 33 power).
One of 24 comparisons involving the full bootstrap missed tolerance. In cell 52 (96 roots,
lower eligibility, 40% ties, doubled continuation variance and zero pairing correlation),
full bootstrap power exceeded normal power by 0.047. Its simultaneous interval [0.0236, 0.0704]
crosses the 0.05 tolerance. The all-cell rule therefore rejects this approximation. These are simultaneous interval checks. A miss does
not by itself show that the underlying error exceeds the tolerance. Revalidate under the
reviewed switch counts or defer. The simulation includes 107,892,000 reduced resamples
and 79,992,000 full resamples, reusing indices for null and alternative and taking the first
999 of each full set for the paired reduced comparison. It draws 50,000 calibration experiments
together per cell and validates one experiment at a time. On this Mac the combined run took
321.34 seconds elapsed and 303.02 CPU-seconds with peak RSS 183.8 MiB. A separate 4.55-second grid
replay used the .025 one-sided critical value for the diagnostic TOST column. All other grid
fields were identical. The validation draws do not use that column.

## Costs and scheduling

Each eligible root has one reference, one selected state, two paired repetitions, four branches,
40 terminal seed evaluations and up to 40 immediate seed evaluations. The matched and constant
controls reuse the same potential outcomes. At 96/192 complete roots this gives 192/384 paired
repetitions, 384/768 branches and at most 7,680/15,360 audit fits before reuse.
Budget separate reference and A/A work. A/A uses 12 roots and **24** restored continuations.
The historical 110 calls and 110 CPU executions paid for one replay per root. Double that component
for two replays. Scaling the 24-root receipt (1,388 calls, 2,822 CPU executions including 1,410
audit fits and about 3.19 held L40S hours) gives these scenarios.

| Component | 96 assigned | 192 assigned |
|---|---:|---:|
| Calls including estimated A/A | 5,772 | 11,324 |
| CPU executions including estimated A/A | 11,508 | 22,796 |
| Audit fits included after assumed historical reuse | 5,640 | 11,280 |
| Held hours at 7 s/call plus 1 s/fit with 20% allowance | 17.30 | 34.02 |
| Conservative calls / CPU executions | 40,320 / 13,776 | 78,720 / 27,312 |
| Stress hours at 7 s/call plus 30 s/fit | 193.2 | 380.7 |

For n assigned roots conservatively allow 400n + 24×80 calls (reference and four suffixes,
each bounded by 80), and (21 + 4×10 + 80)n + 24×10 CPU executions. Each suffix inherits
its remaining credits. Never give it another 80 calls. Empty roots pay only reference costs.
No automatic retry. Keep failed attempts, transfer, training, calibration, deployment inference,
service, tokens, storage and audit expenses distinct. Fit on the desk only under later authorization.
No current device availability, token rates or dollar prices assumed. Compute must price scratch,
immutable snapshots, retained output, aborted work and verification, establish hard reservations
and notification thresholds and recheck the [hardware card](../../../canon/COMPUTE.md).
The prior deepthought2 L40S with CPU workers is a candidate subject to resource review and B priority.

One indivisible key per reference root includes selection, both actions, both repeats and all audits.
Use consecutive batches of four within task (24 or 48 batches), terminal short batch as-is, up to
two independent lanes after isolation tests. Freeze explicit reference and A/A barriers in the stage
manifest. First seal ordered reference batches and selections. Perform A/A before opening any paired
fork batch. Keep the same root keys and four-root boundaries through both phases. Reference receipts
are intermediate. Neither phase can close a nonempty root before its required children reconcile.
Require review of this two-phase schedule and durable storage for waiting snapshots. If the adapter
cannot enforce the barriers, block admission. Never split the branches between competing queues.

Local must replay seed and charge assignments, selection, empty receipts, restore, sibling isolation,
terminal validity, analytic signs, scoring masks and independent hash joins on synthetic fixtures.
Compute reconciles prior intents and job IDs, limits, leases and charges, proves serial and concurrent
isolation, reserves all pending costs and peak writes plus 5 GiB per volume and monitors every 60 s.
Permit refill and batch advance only within expressly approved phases on complete reconciliation,
without access to scores. Report thresholds once at crossing. Freeze on refusal, unexpected missing
receipt, conflicting charge, cross-talk, broken RNG or pin, ambiguous job, short storage or cap risk.
Reconcile read-only and preserve the failed attempt. No automatic transition to scoring, publication
or another stage. No wall-clock rule selects an outcome.

### Handoff and AUTHOR decision

- Local supplies a reviewed development freeze with hash-bound rows, features, weights, two trees,
  predictions, stability and support. Update the precision model with the actual switch and control
  patterns before re-review. No fresh outcomes may inform selection.
- Compute supplies resource receipts and, only under separate authorization, an ordered manifest
  with code, environment, state and seed digests. Require root eligibility and action records,
  A/A receipts, branch and audit joins by root/action/repetition/seed, job and cost ledger,
  truncation, invalid rates, repeated bad proposals, scope refusals, empty reasons and chained batch
  receipts. A separate authorized analysis must reconcile every assigned root before inference.
- Coordinator obtains fresh review, records concrete milestones on **both** B's A4/gate and C1
  tracks, verifies resources and seeks a separate signed stage only after support and precision pass.
  Writer reports reviewed estimates and costs for the locked population only.

**A, recommended.** Review the late digits design and identify the permitted development export for
a desk freeze. Defer fresh collection. No new device time or data collection. **B.** Defer Q2
entirely and retain the feasibility result, with no new cost or predictive claim. **C.** Design a
separate support study for earlier states. Requires fresh costing and separate approval and cannot
substitute for the proposed late test.

Proposed reply — “Approve Q2 option A for review and preparation of the desk freeze only.”

Proposed PLAN row, unsigned — **R1-PAPERC-Q2-REVISION-A**. Review the late-half digits E2
directional design and prepare a desk freeze on authorized development summaries only. Require
at least eight changed late development roots, the matched immediate tree and constant controls,
accepted precision validation and both B milestones before separate stage consideration.
Defer collection. No protected access, new cohort, launch, resource reservation, equivalence
claim, change to Q1 or change to the RL go/no-go.

## Reproduction and interpretation of the simulation record

Run the Python block below in a fresh process with Python 3.11.5 and NumPy 1.24.3.
It reads no files. The [complete numeric output](PAPERC_Q2_DIGITS_E2_PRECISION_20261213.txt)
starts with 108 scenarios in product order, last index fastest. Three additional center/E1/192
rows vary the hypothetical switch count. Each line gives the following space-separated fields.

| Columns | Meaning |
|---|---|
| 1–6 | Assigned n, eligibility probability, terminal tie mass, continuation multiplier, pairing correlation, hypothetical changed development roots |
| 7–10 | Mean eligible and changed counts, fraction with fewer than 30 changes, fraction with unavailable primary null interval |
| 11–15 | Null half-width percentiles 2.5/50/97.5 and changed-only 50/97.5 among defined intervals |
| 16–24 | Directional null size, null coverage, power at .001 per switch, each followed by Wilson lower and upper limits |
| 25–29 | Power at .0005 and .002 per switch, at overall means .001 and .002, and zero-effect normal TOST diagnostic |

The last 348 lines start with V, followed by one-based scenario number, estimator pair (0 normal,
1 reduced, 2 full), metric (0 size, 1 coverage, 2 power), positive and negative discordances,
mean difference, lower and upper limits and tolerance flag (1 passes). Undefined intervals contribute
neither rejection nor coverage. At extremely sparse support an increase in the imposed overall mean
can also raise the studentizing SE. In the one-switch sensitivity, the two overall power estimates
are .91638 and .91586. Their difference is too small to interpret. The switch floor already excludes
this case from collection.

~~~python
from itertools import product
import numpy as np

rng = np.random.default_rng(2026121306)
R = 50000
t0 = 10/48
b = (5.33008998087e-6 - 1.01449093925e-5/2)/(1-t0)**2
v = 1.01449093925e-5/(1-t0) - t0*b
assert b > 0 and v > 0

def variance(mult, rho):
    return v * (.5*mult + .5*(1-rho)/.5)

def wilson(p):
    z = 1.959964
    a = z*z/R
    d = z*np.sqrt(p*(1-p)/R + a/(4*R))
    return np.array([p, (p+a/2-d)/(1+a), (p+a/2+d)/(1+a)])

def simulate(n, elig, tie, mult, rho, k):
    # k of 15, one direction, hypothetical. Selection integrated out.
    m = rng.binomial(n, elig, R)
    p = rng.beta(k+1, 16-k, R)
    c = rng.binomial(m, p)
    two = rng.binomial(c, (1-tie)**2)
    one = rng.binomial(c-two, 2*(1-tie)/(2-tie))
    assert np.all((one+two <= c) & (c <= m) & (m >= 12))
    groups = []
    for j, count in [(1, one), (2, two)]:
        var = (j*j*b + j*variance(mult, rho))/4
        noise = rng.normal(size=R)*np.sqrt(var/np.maximum(count, 1))
        ss = rng.chisquare(np.maximum(1, count-1))*var*(count > 1)
        groups.append((count, noise, ss, j/(2*(1-tie))))

    def stats(delta, denom):
        total = sq = 0.
        for count, noise, ss, slope in groups:
            mu = noise + slope*delta
            total = total + count*mu
            sq = sq + ss + count*mu**2
        d = np.maximum(2, denom)
        se = np.sqrt(np.maximum(0, sq-total**2/d)/(d*(d-1)))
        se[(denom < 2) | (se == 0)] = np.nan
        return total/d, se

    mean, se = stats(0, m)
    h = 1.959964*se
    hc = 1.959964*stats(0, c)[1]
    def power(delta):
        x, e = stats(delta, m)
        return np.mean(x > 1.959964*e)
    size, cov, hit = map(wilson, [np.mean(mean > h),
                                   np.mean(abs(mean) <= h), power(.001)])
    row = [n, elig, tie, mult, rho, k, m.mean(), c.mean(), np.mean(c < 30),
           np.mean(~np.isfinite(h)), *np.nanquantile(h,[.025,.5,.975]),
           *np.nanquantile(hc,[.5,.975]), *size, *cov, *hit,
           power(.0005), power(.002), power(.001/p), power(.002/p),
           np.mean(abs(mean)+1.959964*se < .002)]
    print(' '.join(f'{x:.8g}' for x in row))

for cell in product([96,192], [1,.88265384], [0,t0,.4], [.5,1,2], [0,.5,.75]):
    simulate(*cell, 8)
for k in [1,4,12]:
    simulate(192, .88265384, t0, 1, .5, k)

# Compare normal, reduced and full intervals on explicit synthetic roots.
from statistics import NormalDist
critical = NormalDist().inv_cdf(1-.001/(2*348))

def decisions(x, e, scores=None):
    if scores is None:
        lo, hi = x-1.959964*e, x+1.959964*e
    else:
        lo, hi = x-np.nanquantile(scores, [.975,.025], axis=1)*e
        e = np.where(np.isfinite(scores).mean(axis=1) >= .99, e, 0)
    return np.array([lo[0]>0, lo[0]<=0<=hi[0], lo[1]>0]) & (e[[0,0,1]]>0)

def trial(cell, full):
    n, elig, tie, mult, rho = cell
    m = rng.binomial(n, elig)
    changed = rng.random(m) < rng.beta(9,8)
    j = rng.binomial(2, 1-tie, m)*changed
    a = rng.normal(size=m)*np.sqrt((j*j*b+j*variance(mult,rho))/4)
    y = np.array([a, a+.001*j/(2*(1-tie))])
    x, e = y.mean(1), y.std(1,ddof=1)/np.sqrt(m)
    result = [decisions(x,e)]
    # Share resamples across effects. The first 999 are the reduced check.
    idx = rng.integers(m,size=(9999 if full else 999,m),dtype=np.int16)
    scores = []
    for z, mu in zip(y,x):
        r = z[idx]
        se = r.std(1,ddof=1)/np.sqrt(m)
        scores.append((r.mean(1)-mu)/np.where(se>0,se,np.nan))
    scores = np.array(scores)
    result.append(decisions(x,e,scores[:,:999]))
    if full:
        result.append(decisions(x,e,scores))
    return result

def validate(number, cell, full):
    r = np.array([trial(cell,full) for _ in range(2000 if full else 1000)],int)
    for i,j in ([(2,0),(2,1)] if full else [(0,1)]):
        for metric, tol in enumerate([.03,.03,.05]):
            d = r[:,i,metric]-r[:,j,metric]
            pos, neg = (d>0).sum(), (d<0).sum()
            h = critical*d.std(ddof=1)/np.sqrt(len(d))
            l,u = d.mean()-h,d.mean()+h
            if pos+neg < 30 or h==0:
                x = rng.multinomial(len(d), [pos/len(d),neg/len(d),1-(pos+neg)/len(d)],9999)
                cut = .001/(2*348)
                l,u = np.quantile((x[:,0]-x[:,1])/len(d),[cut,1-cut])
            print('V',number,i,j,metric,pos,neg,round(d.mean(),7),
                  round(l,7),round(u,7),int(l>=-tol and u<=tol))

cells = list(product([96,192], [1,.88265384], [0,t0,.4], [.5,1,2], [0,.5,.75]))
for num, cell in enumerate(cells,1):
    validate(num,cell,False)
for num in [68,41,52,57]:
    validate(num,cells[num-1],True)
~~~
