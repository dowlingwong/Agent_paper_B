---
task: writer/20261213-08
date: 2026-12-13
approved: false
status: design only, defer collection
---

# Can a controller predict when keeping an edit pays off later?

**Paper C Q2 · digits E2 · v2 after independent review**

The controller has just measured a candidate. Should it replace the incumbent, given that
later proposals may depend on that choice? Compare a tree trained on terminal gains with
one trained on immediate gains. Give them the same information. Force both decisions on the
same state and measure final accuracy after the same continuation policy.

In the [published development forks](../reports/paperc_digits_e2_fork_20261206/RESULT.md),
keep minus discard averaged +0.000168 immediately and +0.001114 at termination. The reference
kept just once in 24 decisions. A controller that keeps every candidate would change 14 of
the 15 late decisions. It would clear the old eight-change check without distinguishing
a single useful switch from a harmful one. The [independent review](https://github.com/dowlingwong/Agent_paper_B/blob/b9da45a34ce1112d56ef4ab8127c652c3c7a287b/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)
found that even without state dependence, the fitted tree always kept on late roots in
71.3% of simulated fits and passed the old check in 87.1%.

**Defer fresh collection.** First find out whether the fitted rule ever rejects candidates
that always-keep would accept, and whether those rejections help. At 192 assigned roots in
one synthetic scenario, detection against the reference alone is 99.37%. The chance of
clearing all four comparisons is 75.60%. Neither percentage estimates actual performance.

This proposal replaces the [earlier design](PAPERC_Q2_DIGITS_E2_REVISION_20261213.md) at
`fdd72df7229d0ca615b1cead344a98327b72dfad`. Retain its failed validation record. Research main
`9e44891ca0d98675095dc4ad465e47160c8616fe` incorporates planning revision `d24a0159e`.
[PLAN §10](../PLAN.md#10-open-decisions) R1-PAPERC-E2-FORK-NEXT-A and LOOKAHEAD-SCOPE
limit this work to published summaries and design. Follow [Paper C §3](../../../canon/PAPER_C_PLAN.md),
[runbook §§2, 4D and 6](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) and
[batch policy](../runbooks/BATCH_EXECUTION.md). No export, freeze, cohort, deployment or scoring
has occurred for this proposal. Changes below are unsigned.

## What must be known before sizing

**Pending author decision.** Request one reviewed, read-only development export of the 24
already selected points s54072–s54095 and a development-only desk freeze. The aggregate record
cannot supply the following table. Never reconstruct individual outcomes from it.

| Development quantity | Published | Required from the reviewed freeze |
|---|---:|---|
| Selected points / late points before filtering | 24 / 15 | Reproduce all identities, charges and selection probabilities |
| Natural keeps / late natural keeps | 1 / 1 | Verify all 24 decisions, including the keep at s54090 |
| Fresh-eligible late roots and exclusions by reason | Pending | Count each selected point once, without resampling |
| Eight profile counts, ordered 000 through 111 for (a1, a0, aI) | Pending | Full fit and held-out predictions separately |
| Leave-one-out terminal means for discard and keep | Pending | Estimates, group counts, spread and sensitivity to each root |
| Qualifying size and fresh signed benefit | Pending | No substitution from the hypothetical grid |

Local would verify the approved source seal, export code, schema, file hashes and exact roster
against the signed development receipt. Require root and selected trial, original selection
probability, campaign increment H and exact measurement tie, validity, novelty, effective-change
and legal-action flags, charges, remaining budgets, forecast metadata, natural action, five
features, hashes and both repetitions' paired immediate and terminal audit means and tie flags.
Keep actions and targets in separate hash-joined tables. Bind code and environment. Missing
fields, a duplicate, a mismatched root or a changed comparison stop the freeze. No raw test
data, alternate points or new measurements.

### Reproduce the decision

Use the [G2 digits A1 vector](../reports/d3_g2_20261127/d3_constants.json)
(SHA-256 `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93`),
[Forecast.moments](../../../r1/c3/prior_model.py) and the [reference implementation](../../../paperC/src/paperc/e2_pilot.py).
The inert mass is zero. In raw accuracy units σ = σ_cmp = 0.006613322803772441,
the 0.15σ floor is 0.000991998420565866, μ = −0.00016994067669144936 and
τ = 0.008295351405661953. Recompute m = μ + τ²/(τ² + σ²) × (H − μ) in the reference
binary64 operation order. The reference a0 keeps iff m > 0. Compare with
`bayes_threshold/v1` on all 24 points before exclusions. Report every mismatch and stop.
A measurement tie does not by itself identify an unchanged configuration.

On every development point and every future candidate apply the same filter. Require a valid,
finite measurement against the recorded incumbent on the campaign seed, effective change and
both actions legal. Exclude failures of preconditions, divergence, incumbent repeats, effective
no-ops and forced actions with reasons. Apply this also to guarded first trials. Include
a last trial with no suffix. Missing features on otherwise valid points are coverage failures.
The target is the late subset with **0–10 worker credits left after charging**. Publish the
flow from 24 to the 15 originally late points to the surviving late set, and across early
points separately. The [reviewed tie counts](../reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md)
are 15/24 campaign measurements, 12/48 immediate audit pairs and 10/48 terminal pairs tied
on all ten audit seeds. Recount each on the filtered set.

### Fit once, assess support on late decisions

A late-only split needs at least 16 roots for two leaves of eight. At most 15 are available.
Keep the planned 24-root training frame with early observations as auxiliary examples.
Give ineligible observations zero weight and list them. Use the same valid training rows for
both trees. If a legal nonconstant fit cannot be supported, defer. Report early and late
counts and target means per leaf. Require at least four eligible late roots in **each**
leaf of each split tree. A split that only separates early from late fails. A constant
immediate fit remains a control and must be disclosed. Do not extrapolate training gains to
late roots. Only late predictions, held-out late outcomes and the later fresh late test
inform feasibility and the target claim. An exclusively late training design would need
a newly approved support study or changed leaf minimum.

Use a depth-one weighted regression tree for a1 targeting the mean terminal keep-minus-discard
difference over two repetitions. For aI change only the target to the corresponding audited
immediate candidate-minus-incumbent difference. Freeze the following order.

1. m/σ.
2. Remaining worker credits / 20.
3. Remaining manager calls / 80.
4. Charged trial index.
5. Exact campaign measurement tie.

Use post-charge values known before the action. With one debit per trial and no retries,
features 2 and 4 are affine and the earlier feature wins equivalent splits. Normalize
inverse selection probabilities in every fit. These target visits when probabilities vary.
Here all are 1/20, so valid training roots have equal weight. Recheck that fact. Use exact
rationals from round-trip serialized decimals after computing features. Choose the largest
positive weighted squared-error reduction among midpoints of adjacent distinct values,
left ≤ midpoint, at least eight distinct valid roots per child. Break ties by feature order
and then smaller midpoint. Otherwise take a constant mean. Positive predicts keep, negative
discard, zero copies a0. Save all candidate losses, weights, splits, hashes and actions.
aK always keeps and aD always discards.

**Late action gate.** Publish a row per eligible late root with all five actions, direction
of each disagreement, leaf, tie and held-out predictions. In the eight-cell table sum counts
where a1 differs from each comparator. Against aK this counts discards, against aD keeps.

- **STOP if a1 equals always-keep on late roots.** A constant preference explains the actions.
  Require both actions, at least eight differences from a0 as in §4D and at least four
  differences **each** from aI, aK and aD. Otherwise defer. Disclose one-direction switches.
- Leave out each of the 24 roots in turn and refit both rules including the filter. For
  each tree require the full-fit split feature (constant is a category) in ≥16/24 refits
  and ≤3 full-versus-held-out action changes on eligible late roots. Require at least four
  late held-out a1 predictions per action. Report thresholds, leaf means, changes on retained
  roots and held-out action counts. Show how many omissions of excluded rows leave the fit
  unchanged. Failure means defer without tuning or changing the split.
- For each eligible late root i, assign its observed terminal difference to the group predicted
  **without i**. Average the held-out differences separately for predicted discard and keep.
  These are the two effect inputs in `loo_inputs`. Also report the two averages of the
  corresponding out-of-fold leaf predictions and repeat sizing with those inputs, half
  effects and single-root omissions. Never size from in-sample winning leaves. A nonnegative
  discard mean or nonpositive keep mean gives no planning case for beating both constants.
  Defer in that case. Small groups, transfer from early states and selection on support
  can still bias planning. Require independent freeze review before any use.

## What a future paired experiment would measure

Use a fixed, independently registered digits cohort under a0 with Gemma 4 31B-it thinking off,
append-only memory, structured single edits and execute-if-valid at E1. Charge the measured
start separately. Allow 20 candidate runs and 80 manager calls. Check every stream against
prior development, both test registries, Paper B D.3 and reserved blocks. The future signed
manifest must bind all seeds, code, harness, costs and execution order.

1. Seal the ordered eligible late list per root. Missing or nonfinite features on a qualifying
   point require a coverage-failure receipt and review before draws. A genuinely empty list
   generates an empty-root receipt with exclusions, charges and zero branches. Never replace
   it or count it as agreement. Uniformly choose one point by an independent keyed draw in
   trial order. Bind list hash, index, RNG, probability 1/list length, features, all five
   actions and snapshot hash before observing any paired outcome.
2. **A/A checks.** On the first 12 eligible roots replay the natural action twice under original behavior
   through termination. Fewer than 12 defers. Then on the first two of those roots run
   separate forced-path checks under N0 (`default/v1`). Restore twice per action with identical
   dedicated keys, including ten terminal audit seeds per copy. Check workspace, pending
   action, memory, ledger, budgets, random cursors, caches, edits, decisions, selected incumbent
   and deterministic metrics bitwise against the original for reference replay and across
   copies for forced replay. Preserve first divergence and STOP. Exclude all checks from scoring.
3. For each selected point, including agreements, restore independently for both actions under
   two paired repetitions. Preassign branch order randomly. Force only the selected decision,
   then use N0 with the same remaining caps and final selection. Match proposer and worker
   randomness within repetition and separate keys across repetitions. Record history divergence
   and check consumption against each ledger. Exhausting either cap is an outcome.
4. In each repetition use ten independent fresh validation seeds shared by both terminal
   incumbents and the immediate candidate and incumbent. Keep audits outside the policy.
   Reuse only identical configurations in the same seed block with a digest. The mean paired
   terminal accuracy difference is q_ij, keep minus discard. For comparator c score

       Z_i(c) = (a1_i − c_i) × (q_i1 + q_i2)/2.

Switching to discard reverses the sign. Agreements contribute zero. Include losses and ties.
Average equally over eligible feature-complete roots, including known agreements. This samples
one decision uniformly within each supported root. Report list lengths, selection probabilities,
directional counts, conditional gain on switches, unconditional gain, immediate gain and residual
separately. Show visit-weighted estimates and (Σ length)²/Σ length² as sensitivity only.
Report natural behavior, randomized behavior (none), forced branches and checks separately by
sign and budget. Forced branches cannot supply natural support. Retain the 30-observation
per-action cell and ESS 200 OPE rules. Earlier states and missing support require separate work.

### Interval and decision order

Use the paired **Student t** interval on m eligible root scores, mean ± t(.975, m−1) s/√m.
Use the same method within switches descriptively and flag groups below 30. The former
equal-tailed bootstrap-t gave .031–.034 one-sided null rejection and .930–.944 coverage
in the independent review. This simulation applies the proposed t rule directly.
It is an approximation for mixtures with many zeros. Do not interpret an unavailable interval
as a negative result.

In order compare a1 with **a0 → aI → aK → aD**. Advance only on a strictly positive lower
limit. Stop the confirmatory sequence at the first unmet or unavailable comparison. Show the
rest descriptively. If each test is valid, rejecting any true null requires rejecting the
first true null at nominal one-sided .025. The upper limit below zero contradicts the primary
prediction against a0. Overlap with zero, no changes or unavailable inference leaves it
unresolved. A win over a0 alone can reflect better immediate fitting. Beating aK specifically
requires that rejected edits would on average hurt final performance. Beating aD requires
the converse among kept edits. Only four wins support useful state-dependent continuation
predictions at this decision under N0. They establish neither whole-policy benefit nor an
RL requirement. Keep Q1 and the Q3 go/no-go unchanged.

### Partial loss without deleting roots

Propose a narrow missingness code subject to explicit approval in any later stage. It covers
only independently verified pre-outcome infrastructure losses with intact assignment,
snapshot, actions, charges and terminal incident receipts. No retries. Unknown status,
undeclared loss, failed integrity or fidelity, invalid audits, operator refusal or broken
joins remain STOPs. Never reclassify a scientific failure. Keep the existing truncation
and governance guards. Report truncations and losses per arm and stratum, and require no
between-action truncation imbalance. Without an approved code, stop on missing branches.

Count a root once if any of its four branches is lost. For up to max(1, floor(.01m))
such roots, retain the original denominator and bound all completions. A lost agreement
still scores zero. For each affected switch allow the entire score in [−1, 1], even if
a partial pair survived. Let S and Q be the sum and sum of squares of known scores and L
the number of unknown switch scores. Report the identified sample-mean range
[(S−L)/m, (S+L)/m]. Expand both ends by

    t(.975, m−1) × sqrt((Q + L − max(0, |S|−L)²/m) / (m(m−1))).

Every completion has sum of squares ≤ Q+L and absolute sum ≥ max(0, |S|−L), so this
contains every completed t interval. No assumption of missing at random is needed for the
envelope. Its statistical calibration still depends on the underlying complete-data method.
Use this wider interval for the same decisions. Show complete-case summaries as sensitivity
only. Apply the formula to switch-only counts separately. If fewer than two observations,
known centered sum of squares ≤ 1e−20 or loss above the threshold, report bounds and
counts only, with no confirmatory verdict. Record losses even on agreements.

## Joint sizing experiment

**Synthetic inputs.** In lexicographic order (a1, a0, aI), take hypothetical counts
(2, 1, 1, 0, 3, 8, 0, 0). That gives 12 switches against a0 in both directions and
4, 4 and 11 against aI, aK and aD. This checks the minimum support for two controls.
It does not represent a fit. The fixture uses identical full and held-out predictions
with group means −.001 and +.001, respectively for discard and keep. The magnitude is
near the descriptive overall q mean and half the [digits practical margin](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)
.002. Opposite signs of that size have **no empirical support yet**. The all-state
between-root variance after subtracting half the within-root variance is only about
2.58 × 10⁻⁷. The corresponding SD is about .00051. Heterogeneity large enough to beat
always-keep may be absent.

For each of 10,000 experiments per cell draw eight profile probabilities from
Dirichlet(counts + 1), including hypothetical mass on unseen profiles. Draw eligible
roots independently with probability 1 or .88265384 (a sensitivity assumption), then
draw their joint profiles. This integrates the uniform draw under exchangeable points.
Use the **same** q and loss for all four contrasts per root. A branch disappears
independently with probability 0 or .001, giving root loss 1−(1−loss)⁴. Simulate all
threshold and interval consequences. Informative eligibility and correlated outages
would require additional modeling before adoption.

For each of two repetitions force an exact zero with probability t in {0, 10/48, .40}.
Otherwise generate raw q with mean δ/(1−t) for its a1 action, a shared root term of
variance b and independent repetition noise of variance V. Both noise terms are Gaussian.
Use the published all-state root-mean variance B and mean within-root variance U.
At t₀ = 10/48 set b = (B−U/2)/(1−t₀)², v = U/(1−t₀)−t₀ b and V = v(f/2 + 1−ρ).
Vary continuation multiplier f over .5, 1, 2 and paired audit correlation ρ over 0, .5, .75.
The latter models ten paired seeds with per-seed, per-arm variance 5v. This variance split
is assumed. The noise approximation has unbounded tails and is for design only.
With j non-tied repeats the mean of the two differences has conditional mean
jδ/[2(1−t)] and variance (j²b+jV)/4. For each profile and j draw its sum and residual
sum of squares using independent normal and chi-square variates. This preserves the
exact joint t statistics under this model, including zeros. No bootstrap surrogate.

### What the simulation shows

Each row below uses the lower eligibility assumption, t₀, f = 1, ρ = .5. The first
four probability columns are marginal tests without loss. The joint columns require
all four successes on the same roots. Brackets are pointwise 95% Wilson Monte Carlo
intervals. The stress column uses no ties, f = 2 and ρ = 0 without loss.

| Assigned | vs a0 | vs aI | vs aK | vs aD | Joint, no loss | Joint, .001 loss/branch | Stress joint |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 96 | .8879 | .5912 | .5927 | .8658 | .3519 [.3426, .3613] | .2540 | .0821 |
| 192 | .9937 | .8653 | .8623 | .9921 | .7560 [.7475, .7643] | .3848 | .2928 |
| 384 | 1 | .9827 | .9836 | .9998 | .9669 [.9632, .9702] | .2425 | .6684 |
| 768 | 1 | .9996 | .9996 | 1 | .9992 [.9984, .9996] | .0676 | .9382 |

At 192 (cell 189), the sequence reaches .9937, .8613, .7598 and .7560. Under a flat
+.001114 effect (cell 434), the reference comparison passes .7722 of the time and
**none** of 10,000 experiments beats always-keep. With opposite signs at .0005 or
.002 the joint rates are .1368 and .9976. With loss (cell 190), 0.676 roots on average
are affected and 14.73% of experiments exceed the threshold. For aK the 97.5th percentile
of null half-width rises from .000278 to .026809. More roots can make a lost switch
more likely. A worst-case accuracy bound dwarfs small effects, so increasing n alone
can reduce power. A reliable paired execution path matters more than a larger cohort here.

### Acceptance screen and limits

Keep all 54 eligibility, tie, variance and pairing combinations at each size and loss
level. At the global zero null check each marginal false-positive rate and the probability
of any false claim in sequence. Require each Wilson 95% upper limit ≤ .030. There is
no additional point cutoff at .025. Require coverage .94–.96 with Wilson interval
inside .93–.97, counting unavailable experiments as failures to deliver coverage.
Require availability ≥ .99 and median and 97.5th percentile half-widths ≤ .00065 and
.00070 for each contrast under null and alternative. For ≥60 expected switches under
the profile distribution require switch-only widths ≤ .001 and .0011 and ≥.99 defined
before applying the common loss stop. Require joint detection ≥ .80 with Wilson lower
limit ≥ .75 at the planning effect. Monte Carlo SE is about .00156 at .025 and .004
at .8. These checks are pointwise. One miss blocks adoption but does not prove a true
size distortion, especially across many cells. Predefine any higher-precision repeat
for the whole grid before seeing new results.

| n | No-loss null family error range | No-loss marginal coverage range | Joint power ≥ .80, cells / 54 | All checks pass, cells / 54 |
|---:|---:|---:|---:|---:|
| 96 | .0213–.0287 | .9449–.9578 | 1 | 1 |
| 192 | .0220–.0287 | .9455–.9566 | 21 | 12 |
| 384 | .0207–.0268 | .9451–.9555 | 51 | 40 |
| 768 | .0212–.0291 | .9434–.9583 | 54 | 36 |

At 192 in the center without loss the global-null family error is .0253 (Wilson
upper .0286), marginal coverage .9467–.9510. With loss **zero** cells pass all checks
at any size. Even at 768 without loss some error bounds fail. Under zero effect the
fraction with all four intervals inside ±.002 is ≥.9998 without loss and falls as low
as .0411 with loss. This is only a margin diagnostic. R1-PAPERC-EQUIV-DESIGN requires
a separate whole-procedure equivalence design with ≥80% zero-effect TOST power.
No equivalence claim or change to the practical margin.

**Sizing rule after approval.** Only after the action, stability and freeze checks,
replace the synthetic profile counts and effects in the entire factorial grid with
the locked late counts and held-out inputs. For both profiles pass columns (a1, a0, aI)
in the same late-root order to `loo_inputs(full, held, q)`, with q the observed two-repeat
means. After all external checks use its returned counts and effects in place of C and ef
in the grid calls. The fixture assertions test the synthetic example only. Retain the null,
flat and sensitivity checks and report each test and the full sequence. Use the smallest of the four sizes
clearing every required null and primary planning cell at both loss rates, subject to
independent review and affordability. Show out-of-fold prediction, half-effect and
omission stress results separately. An unsupported omission is a reported sensitivity
failure. A failure of the required grid means defer or redesign prospectively. Never
pick the best observed cell, widen a tolerance after inspection or issue a roster here.

## Cost and execution boundary

For n assigned roots with m eligible, charge n references, m selected points, 2m paired
repetitions, 4m branches and at most 80m audit fits (40 terminal and 40 immediate before
reuse). The 24 natural replay copies and eight forced replay copies are separate. Allow
80 calls per reference or suffix as an upper bound, always inheriting the actual remaining
budget. Reserve 21 CPU fits per reference, ≤10 per suffix and ten more per forced replay
for audits. This gives ≤400n + 2,560 calls and ≤141n + 400 CPU fits if all qualify.

| Assigned | Batches | Calls ≤ | CPU fits ≤ | Illustrative serial hours |
|---:|---:|---:|---:|---:|
| 96 | 24 | 40,960 | 13,936 | 195.8 |
| 192 | 48 | 79,360 | 27,472 | 383.2 |
| 384 | 96 | 156,160 | 54,544 | 758.2 |
| 768 | 192 | 309,760 | 108,688 | 1,508.0 |

The earlier 24-root receipt cost 1,388 calls and 2,822 CPU executions. Scaling that pace
plus 220 reference replay calls and executions, then adding up to 640 calls and 160 fits
for forced checks, gives about 6,412 calls and 11,668 fits at 96, or 11,964 and 22,956
at 192. The table instead prices the caps at 7 seconds per call and 30 per fit before
overhead. These are elapsed-time scenarios. Compute must verify actual devices, leases,
throughput, CPU limits, tokens, storage, overhead, audit and deployment charges separately.
No capacity is assumed. The prior deepthought2 L40S route is only a candidate.

Use one indivisible root key from reference through all checks, actions, repetitions and
audits. Freeze the ordered roster, four-root batches within task, final short batch,
reference seal and both replay barriers in a reviewed manifest. Keep keys and boundaries
across phases. Intermediate receipts cannot close nonempty roots. Use up to two independent
lanes only after isolation checks. Block if barriers cannot be enforced. Reconcile all
intents, IDs, siblings, hashes, charges, receipts and leases. Reserve worst-case charges
and writes plus peak and 5 GiB per volume. Monitor every 60 seconds. Report threshold
crossings, exclusions, empty roots, failures, lost or blocked children and all realized
costs. Freeze on cap risk, missing receipts or any batch exception. Preserve attempts,
reconcile read-only and seek review. No automatic retry or transition to analysis, release
or another stage. Require Local synthetic checks of all paths and independent verification
before any launch request.

## Author decision and handoff

Recommend **A**, the development export and desk freeze only. This costs review and desk
time, with no new model calls. It can rule out an uninformative comparison before any
fresh spending. **B** defers all work at zero incremental cost and leaves only feasibility.
A new support study needs separate scope and costing. Coordinator should route this
revision to the same reviewer. Local owns the later approved export checks and freeze.
Only after acceptance, precision, concrete progress on **both** Paper B A4/gate and C1,
resource review and a separate signed stage could a new cohort be considered.

**Proposed reply (NOT yet given by the author)**

> Approve a reviewed read-only export of per-root summaries for existing digits E2 development
> roots s54072–s54095 and a development-only desk freeze. Require the late eligibility recount,
> action table and leave-one-out stability. Stop on always-keep. Recheck all four comparisons
> jointly with Student t before any new stage request. No fresh cohort, launch, reservation
> or change to Q1 or RL.

**Draft PLAN row · unsigned · R1-PAPERC-Q2-DEV-FREEZE.** After independent review of the
export specification, allow one read-only per-root summary export from the 24 existing
digits E2 development forks s54072–s54095, restricted to the fields above. Review the export
before the desk freeze of a1, aI, aK and aD on development only. Require a0 reproduction,
fresh eligibility, late action support against all four comparators, STOP on late a1 ≡ aK,
leave-one-out stability and joint Student t sizing with loss before re-review. No other
protected access, new cohort, resource reservation, launch, retry, release or change to
Q1 or the RL go/no-go.

## Reproduction

Run the following standalone block in the stated versions with one BLAS thread. It reads
no files. The [space-delimited output](PAPERC_Q2_DIGITS_E2_V2_20261213.txt) has one header and 876 rows.
Cells 1–432 pair zero and switch effects on shared experiments. Cells 433–436 add three
diagnostics per size. Suffixes 0, I, K, D identify comparators in order. Values are
fractions unless counts or raw accuracy units are indicated.

- `eligible`, `lost` and `change*` are mean root counts. `over` is the frequency above the loss limit.
- `win*` ignores ordering. `seq*` requires all successes through that column.
  `jointLo/Hi` bound the final success probability. `false` counts any sequential rejection
  of a true nonpositive contrast given the drawn probabilities. `falseHi` is its Wilson upper limit.
- `cover*` and `valid*` give truth coverage with an available interval and availability.
  `med*` and `high*` summarize half-widths before the availability veto, including the
  partial-loss expansion. `switch*` repeats this within switches. `inside` is the joint
  margin diagnostic. Combine the two `screen` flags per cell by AND. Ignore diagnostic
  flags on cells 433–436.

~~~python
"""Synthetic design check only. No data access. Run in Python 3.11.5, NumPy 1.24.3, SciPy 1.11.1."""
from itertools import product
import numpy as np
from scipy.stats import t

R = 10000
seed = 2026121308
A = np.array(list(product([0, 1], repeat=3)))  # a1, a0, aI
D = A[:, :1] - np.column_stack((A[:, 1:], np.ones(8), np.zeros(8)))
C = np.array([2, 1, 1, 0, 3, 8, 0, 0])
T = 10/48
B, U = 5.330089980869569e-6, 1.0144909392500012e-5
b = (B - U/2)/(1-T)**2
v = U/(1-T) - T*b
crit = t.ppf(.975, np.arange(1, 769))

def support(count):
    return np.all(count @ abs(D) >= [8, 4, 4, 4])

def loo_inputs(full, held, q):
    # Already validated late cases only, arrays ordered by root. No I/O.
    full, held, q = map(np.asarray, (full, held, q))
    assert full.shape == held.shape == (len(q), 3) and q.ndim == 1
    assert np.isin([full, held], [0, 1]).all() and (abs(q) <= 1).all()
    assert np.array_equal(full[:, 1], held[:, 1])
    counts = np.bincount((full @ [4, 2, 1]).astype(int), minlength=8)
    assert support(counts) and ((full != held).sum(0) <= 3).all()
    group = [q[held[:, 0] == i] for i in [0, 1]]
    assert min(map(len, group)) >= 4
    return counts, np.array([x.mean() for x in group])

def bounds(n, S, Q, L):
    # S, Q are observed sum and sum of squares. L unknown switch scores.
    d = np.maximum(2, n)
    nearest = np.maximum(0, abs(S)-L)
    ss = np.maximum(0, Q+L-nearest**2/d)
    h = crit[d-2]*np.sqrt(ss/(d*(d-1)))
    ok = (n >= 2) & (ss > 0) & (Q-S*S/np.maximum(1, n-L) > 1e-20)
    return (S-L)/d-h, (S+L)/d+h, ok

def wilson(p):
    z = 1.95996398454
    r = z*np.sqrt(p*(1-p)/R+z*z/(4*R**2))
    return (p+z*z/(2*R)-r)/(1+z*z/R), (p+z*z/(2*R)+r)/(1+z*z/R)

def cell(k, n, elig, tie, f, rho, loss, count, effects):
    assert support(count) and 2 <= n <= 768
    rng = np.random.default_rng([seed, k])
    p = rng.dirichlet(count+1, R)
    m = rng.binomial(n, elig, (R, 1))
    # One multinomial over profiles per experiment, then root loss and non-tie count.
    c = rng.multinomial(m[:, 0], p)
    lost = rng.binomial(c, 1-(1-loss)**4)
    left = c-lost
    two = rng.binomial(left, (1-tie)**2)
    one = rng.binomial(left-two, 2*(1-tie)/(2-tie)) if tie else left-two
    assert (c.sum(1) == m[:, 0]).all() and (one+two <= left).all()
    L = lost @ abs(D)
    changed = (c @ abs(D)).astype(int)
    over = lost.sum(1, keepdims=True) > np.maximum(1, m//100)
    noise = []
    for j, g in [(1, one), (2, two)]:
        var = (j*j*b + j*v*(f/2+1-rho))/4
        noise.append((g, j/(2*(1-tie)), rng.normal(size=g.shape)*np.sqrt(var*g),
                      rng.chisquare(np.maximum(1, g-1))*var*(g>1)))
    for name, pair in effects.items():
        means = np.asarray(pair)[A[:, 0]]
        truth = (p*means) @ D
        s, q = np.zeros_like(p), np.zeros_like(p)
        for g, scale, err, resid in noise:
            total = err + g*scale*means
            s += total
            q += resid + total**2/np.maximum(g, 1)
        S, Q = s @ D, q @ abs(D)
        lo, hi, valid = bounds(m, S, Q, L)
        valid &= ~over
        win = valid & (lo > 0)
        seq = np.logical_and.accumulate(win, axis=1)
        false = (seq & (truth <= 0)).any(1).mean()
        coverage = ((lo <= truth) & (truth <= hi) & valid).mean(0)
        power = seq[:, -1].mean()
        w = (hi-lo)/2
        a, z = np.quantile(w, [.5, .975], axis=0)
        cl, ch, cv = bounds(changed, S, Q, L)
        need = n*elig*((count+1) @ abs(D))/(count.sum()+8) >= 60
        ca, cz = np.quantile((ch-cl)/2, [.5, .975], axis=0)
        width = ((a <= .00065) & (z <= .00070) &
                 (~need | ((ca <= .001) & (cz <= .0011) & (cv.mean(0) >= .99))))
        size = win.mean(0)
        # Keep coverage and availability separate. No positive verdict on unavailable trials.
        check = (valid.mean(0) >= .99) & width
        if name == 'zero':
            check &= ((wilson(size)[1] <= .030) & (wilson(false)[1] <= .030)
                      & (coverage >= .94) & (coverage <= .96)
                      & (wilson(coverage)[0] >= .93) & (wilson(coverage)[1] <= .97))
        else:
            check &= (power >= .8) & (wilson(power)[0] >= .75)
        vals = [m.mean(), lost.sum(1).mean(), over.mean(), *changed.mean(0),
                *size, *seq.mean(0), *wilson(power), false, wilson(false)[1],
                *coverage, *valid.mean(0), *a, *z, *ca, *cz,
                ((lo > -.002) & (hi < .002) & valid).all(1).mean()]
        print(k, n, elig, tie, f, rho, loss, name,
              *(f'{x:.8f}' for x in vals), int(check.all()))

if __name__ == '__main__':
    assert not support(np.array([0,0,0,0,14,0,1,0]))
    rows = np.repeat(A, C, axis=0)
    cf, ef = loo_inputs(rows, rows, np.where(rows[:,0], .001, -.001))
    assert np.array_equal(cf, C) and np.allclose(ef, [-.001, .001])
    fields = ['id','n','elig','tie','f','rho','loss','model','eligible','lost','over']
    def four(field):
        return [field+x for x in '0IKD']
    print(*fields, *four('change'), *four('win'), *four('seq'), 'jointLo','jointHi',
          'false','falseHi', *four('cover'), *four('valid'), *four('med'), *four('high'),
          *four('switchMed'), *four('switchHigh'), 'inside', 'screen')
    grid = product([96,192,384,768], [1,.88265384], [0,T,.4], [.5,1,2], [0,.5,.75], [0,.001])
    for k, args in enumerate(grid, 1):
        cell(k, *args, C, {'zero':[0,0], 'switch':ef})
    for k, n in enumerate([96,192,384,768], 433):
        cell(k,n,.88265384,T,1,.5,0,C,
             {'flat':[.001114,.001114], 'weak':[-.0005,.0005], 'strong':[-.002,.002]})
~~~
