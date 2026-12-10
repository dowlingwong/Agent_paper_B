---
stage: paperc_q2_digits_e2_real_fork_design
approved: false
task: local/20261210-03
base: 76533ec8866f54e401b30939d6b1781aa793debd
status: design-only; no collection authorized
---

# Paper C Q2 real-fork design: a directional digits E2 continuation switch

**Review draft, 10 December 2026.** This is a design handoff under
[`canon/PAPER_C_PLAN.md`](../../../canon/PAPER_C_PLAN.md) §3 and runbook §6, not a launch note.
It uses only released development evidence. **No collection is authorized or proposed for execution by
this document.** No test or evaluation label is read; no host, SSH session, job, resource reservation or
`main` push is part of this unit.

A later fresh-reference/fork/audit stage must wait for a recorded milestone on each of Paper B's A4/gate
and C1 tracks, a Coordinator resource check, independent review of the exact stage, and a separate author
signature under `R1-STAGE-APPROVAL`. The present decision is whether this design is ready for that review
path. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/926be7e6473fd76a2779c638fe0d561943cecf63/tasks/local/20261210-03-paperc-q2-design.md)
· [Runbook §2](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership)
· [Runbook §6](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#6-final-handoff-before-the-next-evidence-runbook)
· [Governing PLAN rows](../PLAN.md#10-open-decisions)

## 1. Recommendation and claim boundary

Recommend a **digits-only, late-budget E2, forced-paired-fork test of one directional prediction**:

> Under the fixed N0/default continuation, a low-capacity continuation-aware action rule frozen on the
> released development roots has a positive average audited terminal advantage over the frozen immediate
> one-step comparator on feature-complete fresh `digits_mlp` roots with at least one eligible late-budget E2 state, averaging
> those roots equally.

The comparator is fixed now: keep iff `m_hat > 0`, with `m_hat = 0` discarded. The proposed action is the
output of one predeclared one-split model of the terminal keep-minus-discard difference. The model,
its split and its leaf actions must be frozen in a desk-only development receipt before any fresh fork
outcome exists. Section 6.2 gives the deterministic fitting and freeze procedure; this document does not
pretend that a numeric split has already been selected.

The prediction is **directional**, not a Q1 whole-policy comparison, not an equivalence claim, and not a
claim about other continuations or nodes. Tabular and OpenML remain descriptive. E1, verification,
incumbent re-audit as an action, controlled final selection and RL remain outside this design. Q1 still
requires its own frozen complete policies and fresh paired campaigns.

## 2. Released evidence used

The source map in Appendix A gives exact file commits and SHA-256 values at the pinned base. The
following are the only empirical inputs to this design.

| Released fact | Design consequence |
|---|---|
| `digits_mlp` passed the E2 development relevance check: 889/1,200 eligible decisions within 0.5 `sigma_node`, 74.08%, 95% campaign-cluster interval [71.18%, 76.79%]; the stakes floor also passed. | Digits is the only real-node Q2 case. This is decision-prevalence and stakes evidence, not a Q2 effect estimate. |
| The separate A/A restore attempt passed 12/12. | Restore feasibility exists on the pinned CPU layout, but a fresh stage still needs its own binding and restore checks. |
| The paired-fork feasibility attempt completed 24 references and 48 root-by-replicate pairs, with both actions and two N0/default replicates at each selected point. | A forced-fork Q2 contrast is executable in principle. Forced actions are not natural behavior support. |
| Mean terminal `q = Y_keep - Y_discard` was 0.001114; mean immediate candidate-minus-incumbent difference was 0.000168; mean continuation residual `d = q - immediate` was 0.000946. | Motivation for testing a continuation correction. These small development means do not establish its sign or size on fresh roots. |
| Between-root variance of replicate means for `q` was 5.33009e-6; mean within-point replicate variance was 1.01449e-5. | Use as a planning proxy only. Q2's oriented score has a different variance and must be simulated directly. |
| Natural reference behavior kept once in 24 selected states. Completed pairs by reference action and budget were 28 `[discard, <= half]`, 18 `[discard, > half]`, 2 `[keep, <= half]`, and 0 `[keep, > half]`. The forecast-sign cross-tabulation is not published. | Do not equate reference action with the frozen forecast sign. Do not claim support for the sparse early-keep cell or for any forecast-sign stratum from these totals. |
| 10/48 terminal replicates tied on all ten audit seeds; 12/48 immediate comparisons tied; 15/24 reference candidates tied the incumbent. | Carry exact tie mass in the score and in precision scenarios. |
| The attempt used 1,388 manager calls, 2,822 CPU executions and about 3.19 held L40S-hours. | Use observed per-root charges for a measured-like cost anchor, not as a guaranteed future price. |
| The accepted support/precision design uses 96–192 paired roots as costing anchors and explicitly says its proxy grid does not certify whole-pipeline power. | Use the same range as a starting point only; require a Q2-specific simulation before authorizing a sample size. |

Sources: [core decision memo](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md),
[fork result](../reports/paperc_digits_e2_fork_20261206/RESULT.md),
[independent fork-result review](../reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md),
[support/precision design](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md),
and its [independent review](../reviews/PAPERC_DIGITS_E2_SUPPORT_PRECISION_REVIEW_20261206.md).

## 3. Supported population

### 3.1 Node and eligible decision

Use `digits_mlp` only, with the released SPT-1 setting: append-only memory, `gemma4_31b` with thinking off,
the structured single-edit proposal schema, `W = 20` charged candidate runs and `N = 80` manager calls.
An eligible E2 decision has a valid, finite, effectively changed candidate observed against a recorded
incumbent on the campaign seed, with both keep and discard legal. Include a qualifying guarded first trial
and a qualifying final-budget decision. Exclude precondition failures, invalid or divergent measurements,
incumbent repeats, effective no-ops and forced decisions, logging the reason. A missing forecast on an
otherwise eligible decision is a coverage failure. These are the released stage definitions, not new
eligibility rules. [Stage design §1](../../../paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md#1-pilot-setting-and-relevance-decision)

### 3.2 Recommended primary restriction: late budget half

The **primary population is eligible E2 states visited by the released reference behavior
`bayes_threshold/v1`, after the candidate charge with at most 10 worker runs remaining**
(`remaining_worker_runs <= W/2`). This is a prospective narrowing, not a post-outcome deletion. The
released feasibility record has 30/48 completed pairs in this half (28 from reference-discard roots
and two from reference-keep roots), versus 18 early pairs and no early reference-keep pair. Both legal
actions were forced at every selected point, so the late-half forced contrast has two-action outcome
coverage even though natural keep support is sparse.

This is a **conditional equal-root target**: the fresh cohort is fixed, but the estimand is the mean over
feature-complete fresh roots with at least one eligible late-half point (`m_i > 0`). Roots with no eligible
late-half point remain in the cohort, are reported as shortfall, and are not replaced or imputed. The target
is not a mean over all charged visits and makes no claim about empty roots. Within each eligible root, one
late-half point is selected uniformly before any fork outcome; each root then contributes one equally weighted
root-level estimate. The selection probability `p_i = 1/m_i` is retained as design metadata, but it is not a
multiplicity weight in the equal-root estimator.

The restriction supports a **late-half Q2 statement across the eligible-root population only**. It does not support an early-half claim, a
natural-support/OPE claim, or a claim for a particular forecast-sign cell. Within the late-half population,
report `m_hat > 0` and `m_hat <= 0` separately. All stratum and direction results are descriptive: report a
30-changed-root floor for interpretability, but do not make a stratum-specific confirmatory claim or open a
second family. The 30-root floor is not a power calculation and does not replace the signed OPE requirement
of 30 training observations per action per applicable stratum and FQE ESS >= 200.

An all-eligible-state or early-half confirmatory population would need a separately reviewed support
stage or a larger prospectively authorized design. It is not the recommended current target.

## 4. Decision-time information

Both rules receive the same frozen feature vector. The comparator reads only `m_hat`; the continuation
model may read the full vector. All features are determined before the E2 action and before any fork
outcome.

| Feature | Exact definition | Source at the pre-action snapshot |
|---|---|---|
| `z_immediate` | `m_hat / sigma_node` | Frozen C3 constant prior and observed paired campaign increment, as in the released stage |
| `worker_fraction` | Remaining charged candidate runs divided by 20 | Debited ledger counter |
| `manager_fraction` | Remaining manager calls divided by 80 | Debited call counter |
| `trial_index` | Number of charged candidate trials so far | Ledger / released selected-point metadata |
| `exact_tie` | 1 when candidate and incumbent campaign measurements are exactly equal, else 0 | Pending paired measurements |

The five-feature vector is deliberately limited to fields present in the released selected-point metadata or
derivable from it. `keep_fraction` and `incumbent_age` are not used: the released repository metadata for roots
54072–54095 does not contain the prefix action history needed to reconstruct them, and the task authorizes no
new collection or additional sealed read. The future live extractor may record richer history for diagnostics,
but the frozen Q2 rule uses only these five features.

The frozen immediate forecast remains the released C3 constant-prior calculation, with
`sigma_cmp = sigma_node = 0.006613322803772441` for digits and `h = 0`; no D.3 outcome or audit value
enters it. The feature extractor must record prior, conversion and comparison-scale hashes.

Excluded from the feature vector: terminal configurations or scores, either branch's future proposals,
fork outcomes, audit outcomes, test/evaluation values, root ID, root seed and any post-action field.
Missing or non-finite required features exclude the root from the freeze or primary fresh analysis with a
recorded reason; there is no imputation. In the fresh stage, completeness of all five features is decided
before point selection and before any fork outcome; a missing pre-action feature is a roster/coverage failure,
never a post-outcome analysis exclusion. Root ID and seed are retained only for pairing, clustering and
seed-collision checks.

## 5. Fixed continuation

After the forced E2 action, both branches use the released **N0/default `default/v1` continuation**:
E1 remains execute-if-valid, the proposer may react to the restored branch history, final selection is
common, and the same run and call caps apply. Do not substitute N1, N3, N4 or a budget-aware continuation
in this Q2 test. Use two predeclared matched replicates. Within a replicate, keep and discard share
proposer and worker stream keys and the same debited prefix; log any cursor divergence. Separate
replicates use reviewed deterministic namespaces.

Each branch is audited with `K = 10` common fresh validation seeds. Audit the immediate candidate and
pre-E2 incumbent as well as both terminal incumbents. The primary branch endpoint is the mean over the
ten seeds of terminal keep minus terminal discard. Budget or call-cap exhaustion is normal termination,
not censoring. This design estimates the effect of the E2 action under one named continuation only.
[Paired-fork decision](../../../paperC/docs/PAPERC_DIGITS_E2_PAIRED_FORK_DECISION_DRAFT_20261205.md)
· [Bound feasibility spec](../proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json)

## 6. Comparator and predicted switch

### 6.1 Comparator frozen now

For root `i`, let `a0_i = 1` keep and `a0_i = 0` discard. The comparator is

```text
a0_i = 1[m_hat_i > 0].
```

The tie is discard. It is not tuned on the 24 development roots and is not changed after fresh outcomes.

### 6.2 Proposed rule frozen on development roots

Use the 24 released development roots `54072–54095` only. Fit one **weighted depth-1 regression tree**
to the root-level mean terminal difference `q_i`, using the five features in §4 and normalized inverse
selection weights. The released selection probability was 1/20 at every selected point, so the weights
are equal there; the extractor must nevertheless carry the published weights rather than assume them.
The fit uses all 24 released roots, including the budget features, because the late-half restriction is
prospective; report the late-half development subset separately in the freeze receipt.

The fitting rule is deterministic:

1. Candidate split thresholds are midpoints between adjacent distinct observed feature values.
2. Choose the split with the largest weighted reduction in squared error, subject to at least eight
   development roots in each leaf.
3. Break exact ties by the feature order in §4, then by the smaller threshold.
4. If no split meets the leaf floor, use the weighted mean of `q_i` as a constant model.
5. Let `q_hat_leaf` be the weighted mean in the selected leaf. The proposed action is keep when
   `q_hat_leaf > 0`, discard when `q_hat_leaf < 0`, and the comparator action when `q_hat_leaf = 0`.

Thus the rule can switch only where its predicted terminal sign disagrees with the immediate sign. It
cannot use a future outcome at decision time. The tree has low capacity because only 24 independent
development roots are available; it is a testable proposed switch, not a claim to be the best sequential
controller.

The freeze receipt must contain the input file hashes, feature code commit and hash, weights, candidate
thresholds, selected split, leaf means and root counts, comparator and proposed action for every
development root, switch counts by direction and budget/forecast stratum, and a leave-one-root-out
refit sensitivity. The leave-one-root-out analysis diagnoses stability; it does not replace the fresh
fork test or permit choosing a different model after seeing fresh outcomes.

**Development stop rule.** If the frozen rule has no changed development action, do not collect fresh
forks. If only one switch direction occurs, label the prediction one-directional before collection. At
least eight changed **late-half** development roots are required to proceed; otherwise return a revised
design or defer. A fresh independent review must accept the freeze receipt before any fresh reference
or fork collection.

## 7. Future fresh paired-fork stage (not authorized here)

After the scheduling and signature conditions in the opening paragraph, the separately signed stage
would use a fixed cohort of **192 fresh reference roots** as the costing anchor. Exact seed blocks are
not assigned by this document. The launch registry must prove disjointness from the 24 development
roots, all prior Paper C development and audit blocks, Paper B D.3 and all prospective test namespaces.

1. Run the fixed reference behavior `bayes_threshold/v1` on each fresh root through the declared caps.
   Natural actions and propensities are logged but do not enter the Q2 score as behavior-support counts.
2. Form the complete late-half eligible roster. Sample one eligible late-half point uniformly within
   each root before inspecting any fork outcome. If `m_i` is the number of eligible late-half points on
   root `i`, publish `p_i = 1/m_i` as design metadata. A root with `m_i > 0` contributes one equally weighted
   root-level estimate; a root with `m_i = 0` contributes no point and is reported as shortfall. Do not
   substitute roots, add roots after seeing outcomes, or weight roots by `m_i`.
3. Perform 12 predeclared A/A restore checks on 12 distinct fresh reference roots before opposite-action
   forks. Restore the same action twice from the same selected-point snapshot and RNG positions. Require
   stepwise parity of the edit/action/keep sequence, debited budgets, next incumbent and bitwise key-metric
   values through termination. Require 12/12 matches; fewer than 12 qualifying roots is a reference shortfall
   and no opposite-action fork starts. Any parity divergence is `FIDELITY_STOP`, preserves the attempt and
   blocks pooled inference. A/A continuations are not scored as Q2 pairs.
4. At each selected point, restore both legal actions from the same snapshot and run two matched
   N0/default replicates with the common `K = 10` validation audits.
5. Seal the roster, selection record, feature/action freeze, branch outputs, audit joins and charge
   ledgers before the oriented score is read.

Forced keep/discard branches remain **intervention observations**. They do not count toward the signed
natural behavior training counts or FQE ESS. Report natural, randomized (if any) and forced counts
separately. This stage collects no test or evaluation label.

## 8. Scoring and root-level uncertainty

For root `i`, replicate `j`, define the audited terminal difference `q_ij = Y_keep,ij - Y_discard,ij`.
With actions coded 0/1, the proposed-minus-comparator terminal difference is

```text
s_ij = (a1_i - a0_i) * q_ij.
```

This is positive exactly when the frozen proposed action beats the immediate comparator in the
predicted direction. If `a1_i = a0_i`, then `s_ij = 0`: **agreements are zero and remain in the overall
denominator**. Average the two replicates within root, `s_i = (s_i1 + s_i2)/2`, so replicates are never
treated as independent roots.

The primary estimand is the equal-root mean over feature-complete fresh roots with at least one eligible
late-half point:

```text
theta_hat = sum_i s_i / n_eligible,  i = 1..n_eligible with m_i > 0.
```

The target is conditional on root eligibility. The fixed fresh cohort and all `m_i = 0` roots remain in the
coverage report; they are not imputed, replaced, or silently dropped from the denominator description. Within
an eligible root, uniform point selection estimates that root's eligible-state mean, and equal root weights
prevent roots with more eligible points from dominating. Report the number of roots with no eligible late-half
point and the eligibility rate beside the estimate. The published `p_i = 1/m_i` values document the within-root
design; they are not multiplicity weights.

Report:

- the overall equal-root estimate and 95% root-cluster interval;
- the changed-decision subgroup (`a1_i != a0_i`) with its own descriptive root-cluster interval;
- unweighted and visit-weighted switch rates, counts by `discard -> keep` and `keep -> discard`, and counts by
  late-half forecast stratum; the descriptive visit-weighted sensitivity uses `m_i = 1/p_i` and never replaces
  the equal-root primary;
- the number of roots, replicates, agreements, changed roots, exact ties and missing pairs;
- `m_i`, selection probabilities, eligibility/shortfall counts, the equal-root ESS `n_eligible`, and the
  visit-weighted sensitivity ESS `(sum m_i)^2 / sum m_i^2`;
- immediate and continuation-residual summaries as secondary mechanism diagnostics.

Use a prespecified 95% **root-cluster bootstrap-t interval with 9,999 root resamples**. For a root set of
size `n`, let `theta*_b` be the equal-root mean in resample `b` and let `se*_b` be the sample standard deviation
of that resample's root values divided by `sqrt(n)`. The studentized statistic is
`t*_b = (theta*_b - theta_hat) / se*_b`; the interval is
`theta_hat - q_(0.975)(t*) se_hat` to `theta_hat - q_(0.025)(t*) se_hat`, where `se_hat` is the original
sample standard deviation divided by `sqrt(n)` and quantiles use linear interpolation. Replicates are averaged
within root before resampling. For the changed-decision subgroup, apply the same procedure to changed roots
only and label the interval descriptive. If more than 1% of resamples have zero studentizing variance, mark
the interval unavailable and the result inconclusive; an unavailable interval is never treated as a rejection.
With 1% or fewer, omit only the undefined `t*` resamples from the quantile calculation, renormalize over the
defined resamples, and report the omitted count; if none remain, the interval is unavailable. A root-percentile
interval is a sensitivity analysis, not a substitute for the primary procedure.

There is one primary directional family. Stratum and direction intervals are descriptive; they do not
open additional confirmatory tests. Do not select a favorable stratum after the read.

## 9. What supports, contradicts or leaves the prediction unresolved

Let `[L, U]` be the primary 95% root-cluster interval for `theta`.

| Result | Interpretation |
|---|---|
| `L > 0` | Supports the frozen directional prediction for the locked late-half digits population and N0/default continuation. It does not establish Q1 policy superiority, equivalence, early-half behavior or transfer to another continuation. |
| `U < 0` | **Contradicts the directional prediction.** Report the signed result and preserve the frozen rule; do not rescue it by changing the population, comparator or score. |
| `L <= 0 <= U` | Inconclusive. Do not call the one-step rule sufficient. |
| Fewer than 30 changed roots | The overall interval may be reported, but no stratum-specific confirmatory claim is made; the changed-decision subgroup is descriptive. |
| No changed roots | The design did not test a switch. Report inconclusive, not evidence for sufficiency. |
| Protocol, restore, seal, join or truncation-integrity STOP | Suspend pooled inference and preserve the partial record under the signed stage's STOP procedure. |

The existing digits practical margin is `delta = 0.002` in raw validation units. Report it as context:
an interval wholly above `+0.002` supports a practically positive directional effect under that margin;
an interval wholly below `-0.002` is a practical contradiction. An interval inside `[-0.002, +0.002]`
does not establish equivalence. No equivalence claim is planned; adding one requires a prospective
zero-effect TOST power calculation of at least 0.80 and a separate signed analysis rule.

## 10. Sample size, precision and power

### 10.1 Proposed anchor

Use **192 fresh reference roots**, one uniformly selected late-half point per eligible root, two
continuation replicates and both actions. This is a costing anchor, not a certified confirmatory sample
size. A 96-root option may be considered only if the Q2-specific simulation below passes every target;
it is not selected automatically if 192 roots are unaffordable.

The released support/precision grid provides an analogy, not a Q2 power certificate. Under its center
proxy, 96 pairs had median zero-effect 95% half-width 0.00065 and superiority power 0.848 at +0.001;
192 pairs had half-width 0.00046 and power 0.989 at +0.001. At +0.002 both were essentially 1.000.
Those calculations use a different endpoint and do not include the frozen switch rate, agreement zeros,
late-half selection or Q2 audit/missingness structure. [Power table](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/power.tsv)

### 10.2 Required desk-only Q2 simulation before authorization

Using only the freeze receipt and released aggregate inputs, run a three-stage simulation that mirrors §§7–8:
the equal-root target, root eligibility and shortfall, uniform within-root point selection, frozen actions,
agreement zeros, two replicates, exact ties, `K = 10` audit noise, and the declared missing-pair rule. The
final analysis keeps the 9,999-resample bootstrap-t interval; the calibration stage uses a validated normal
approximation so the full grid is computationally feasible.

**Fixed grid and draw allocation.**

- **Measurement cells:** all 27 combinations of tie mass `{0, 10/48, 0.40}`, continuation variance multiplier
  `{0.5, 1, 2}` and pairing correlation `{0, 0.50, 0.75}`. The center cell is tie mass `10/48`, multiplier `1`
  and correlation `0.50`.
- **Sample sizes:** `n ∈ {96, 192}`. **Eligibility scenarios:** E0 makes all `n` roots eligible; E1 gives each
  root independent eligibility probability `0.88265384`, the one-sided 95% Clopper–Pearson lower bound for
  24/24 eligible development roots. Empty roots are reported and never replaced. Thus there are 108 cells.
- **Calibration draws:** 50,000 independent simulated experiments per cell (5,400,000 experiments total). Each
  experiment draws the root roster, actions and outcomes for all `n` roots. For the directional decision use
  `z = theta_hat / se_hat` and reject only when `z > 1.959964`; for the two-sided 95% interval use
  `theta_hat ± 1.959964 * se_hat` and report half-width `1.959964 * se_hat`. A zero standard error is unavailable:
  it counts as no rejection and non-coverage, is omitted from the half-width distribution, and is reported.
- **All-cell approximation validation:** in every one of the 108 cells, run 1,000 independent experiments with a
  reduced 999-resample bootstrap-t from §8. For each cell, form the paired experiment-level differences between
  normal and reduced-bootstrap estimates of one-sided size, coverage and power at +0.001. Use a two-sided 99.9%
  normal-approximation confidence interval for the mean paired difference with the Bonferroni critical value
  `z_(1 - 0.001/(2*348))`, covering 108 cells × 3 metrics plus 24 prespecified full-validation comparisons in one
  family; the entire interval must lie within `±0.03` for size/coverage and `±0.05` for power. This family-wise
  rule replaces noisy raw point-difference thresholds.
- **Full-bootstrap validation:** in four prespecified cells—center/E0/n=192, center/E1/n=96,
  tie=0.40/continuation=2/pairing=0/E1/n=96, and tie=0/continuation=0.5/pairing=0.75/E0/n=192—run 2,000
  experiments with the exact 9,999-resample bootstrap-t. Use the same 2,000 experiment seeds and root rosters for
  the normal, reduced and full estimators in each cell. Compare full directly with the normal calibration and
  also with the reduced bootstrap under the same 348-interval family-wise rule and `±0.03` size/coverage, `±0.05`
  power tolerances. Any interval outside tolerance rejects the approximation: revise and revalidate it, or defer;
  do not silently authorize from the normal grid.

For each paired experiment, encode rejection and coverage as binary indicators and form the paired difference
`D = I_first - I_second ∈ {-1,0,1}`. Report the mean difference, its normal interval, and the two discordance
counts. If fewer than 30 experiments are discordant or the paired-difference variance is zero, replace the normal
interval with a 9,999-resample experiment-level bootstrap percentile interval for the mean difference; zero
discordance gives the degenerate interval `[0,0]`. At zero effect, the coverage indicator is 1 exactly when the
two-sided interval contains zero; an unavailable interval counts as non-coverage. The directional size indicator
is 1 exactly for the prespecified one-sided rejection.

**Coherent switch-uncertainty hierarchy.** There are `n_late = 15` late-half development roots. Let
`k_discard_to_keep`, `k_keep_to_discard` and `k_agreement` be their frozen action-category counts, summing to
15. If both switch directions occur, draw category probabilities from
`Dirichlet(k_discard_to_keep + 1, k_keep_to_discard + 1, k_agreement + 1)` and then draw the `n_eligible` root
categories multinomially. If only one direction occurs, draw `p_changed ~ Beta(k_changed + 1, n_late -
k_changed + 1)`, draw the changed-root count binomially for `n_eligible`, and assign every changed root to the
observed direction. If no development root changes, the development stop rule already prevents collection; the
simulation records an all-agreement null rather than inventing a switch. Every count uses the late-half
denominator 15.

**Oriented effect and unresolved intervals.** For power at a conditional changed-decision benefit of
`+0.001`, every changed root has terminal difference `+0.001` in the frozen proposed action's predicted
direction; agreements remain exactly zero. Overall oriented-effect power curves use mean effects `+0.001` and
`+0.002` under the same draw-specific switch rate. Opposite-direction changes, if modeled in a sensitivity,
receive the opposite sign and are reported separately. A draw with more than 1% zero-studentizing-variance
bootstrap resamples counts as no rejection for size and power and as an unavailable interval for
coverage/precision reporting; with 1% or fewer, omit only the undefined resamples from the quantile calculation
and report their count.

**Predeclared Monte Carlo gates.** Report Wilson 95% intervals for size, power and coverage rates, and the
empirical 2.5th/97.5th percentiles of the simulated half-width distribution. More than 1% unavailable normal
intervals in any cell fails that cell. A cell passes only if all of the following hold:

- one-sided size point estimate `<= 0.025` and upper Wilson bound `<= 0.030`;
- zero-effect 95% half-width median `<= 0.00065` and 97.5th percentile `<= 0.00070`;
- power at the raw conditional changed-decision benefit of +0.001 has point estimate `>= 0.80` and lower Wilson
  bound `>= 0.75`;
- when at least 60 changed roots are expected, changed-subgroup half-width median is `<= 0.001` and its 97.5th
  percentile is `<= 0.0011`;
- interval coverage point estimate is in `[0.94, 0.96]` and its Wilson interval is within `[0.93, 0.97]`;
- if equivalence is later proposed, zero-effect TOST power at `delta = 0.002` is at least 0.80; otherwise the
  equivalence branch is declared untestable before collection.

Report all 108 cells and both eligibility scenarios; none is selected after the read. Record wall time, CPU time,
peak RSS, bootstrap-resample count, batch size and implementation versions for the roughly 188 million validation
resamples; the coordinator must accept the measured desk cost before the stage proceeds. The 96-root option is
admissible only if every target passes at 96 roots. If any target fails, the choices are a larger prospectively
authorized root count, a narrower population fixed before collection, or deferral. Do not change `n`, the rule,
the margin or the population after a fresh outcome. The simulation code, seed, inputs, approximation-validation
results and output hashes belong in the reviewed stage package.

## 11. Audit, integrity and stop conditions

- Use `K = 10` fresh **validation** seeds, common within each matched replicate, for the immediate
  candidate/incumbent and both terminal configurations. Audit seed blocks must be disjoint from training,
  proposer, worker and all prior registered uses. No test or evaluation seed is opened.
- Reuse an audit only for identical configuration bytes within the same replicate and seed block, with
  the earlier measured row and digest recorded. Charge every new audit execution and report measured
  versus reused counts.
- Independently verify snapshot digests, action masks, debited prefixes, RNG cursors, selection replay,
  branch joins, ten finite scores per required audit, charge continuity and final seal coverage before
  reading the oriented score.
- Require zero unrecovered missing pairs and zero between-action truncation imbalance in each occupied
  reported stratum, matching the released feasibility standard. Any protocol or integrity STOP suspends
  pooled inference. Cap exhaustion is normal termination. Preserve every attempt; no resume into an old
  directory.
- Report failed-invalid rates, repeated-bad proposal rates and scope rejections by branch as descriptive
  governance guards. They do not enter the primary directional family.
- Keep the scoring code, feature extractor, rule freeze and analysis commit immutable once the fresh
  stage is signed. A design change returns to the author.

## 12. Resource and cost estimates

These are planning estimates from released development receipts, not reservations or authorized caps.
The prior feasibility run used one deepthought2 L40S for the proposer and CPU workers; Paper B keeps
priority. No live capacity has been checked for this design.

### 12.1 Measured-like anchor

The 24-root feasibility attempt used 1,388 manager calls, 2,822 CPU executions and about 3.19 held
L40S-hours. Linear scaling gives the table below. The 12 A/A continuation checks add the 110 calls and
110 CPU executions observed in the released A/A attempt; their reference roots are already in the cohort.
Audit executions are shown separately as research-only audit cost.

| Item | 96 roots | 192 roots |
|---|---:|---:|
| Manager calls, scaled feasibility | 5,552 | 11,104 |
| CPU executions, scaled feasibility | 11,288 | 22,576 |
| A/A continuation calls / CPU | 110 / 110 | 110 / 110 |
| Total calls / CPU | 5,662 / 11,398 | 11,214 / 22,686 |
| Of which audit CPU executions | 5,640 | 11,280 |
| Audit CPU-core hours at 1 s / 30 s | 1.57 / 47.0 | 3.13 / 94.0 |
| Total CPU-core hours at 1 s / 30 s | 3.17 / 94.98 | 6.30 / 189.05 |
| Serial held L40S-hours at 7 s/call + 1 s/CPU | 14.18 | 28.11 |
| Same, with 20% contingency | 17.0 | 33.7 |

The observed 3.19-hour run scaled directly to 12.76 hours at 96 roots and 25.52 hours at 192 roots,
before the extra A/A continuations and overhead. A reasonable measured-like planning range is therefore
about **17–19 held L40S-hours for 96 roots** or **30–34 held L40S-hours for 192 roots**, including a
20% contingency but excluding fitting, transfer, host admission and failed-attempt overhead. Late-half
selection may reduce suffix cost relative to this conservative all-point scaling.

### 12.2 Stress ceiling and uncosted items

Scaling the signed feasibility ceilings of 9,600 calls and 4,344 CPU executions gives 400 calls and 181
CPU executions per root. With the A/A addition, the corresponding stress totals are 38,510 calls and
17,486 CPU executions at 96 roots, or 76,910 calls and 34,862 CPU executions at 192 roots. At the signed
planning rates of 7 seconds per call and 30 seconds per CPU execution, that is about 221 or 440 serial
held hours respectively. This is a ceiling extrapolation, not an expected bill and not the proposed new
cap. The later stage must set an exact hard cap from the late-half cost model and current host receipt.

No token counts, provider price, dollar rate or current lease cost are released for this workload, so
this document does not invent a monetary estimate. Report manager calls, CPU executions, held
device-hours, audit-only cost and any later measured tokens/rates separately. Fitting, simulation,
transfer, review time, retries and infrastructure-loss attempts require their own identifiable allowance.

## 13. Author decision and next owners

### 13.1 Decision requested now

**Recommendation:** approve this design for independent review and a desk-only development freeze,
with the late-half primary population, the fixed immediate comparator, N0/default continuation and the
192-root costing anchor. This approval would **not** authorize collection, a launch, a resource
reservation, a test/evaluation read, a Q1 comparison or an equivalence claim.

Alternatives:

1. **Recommended:** narrow late-half directional Q2 design; proceed to review and freeze only.
2. **All eligible E2 states:** requires a separately reviewed support stage or a larger design; not ready
   on the released support evidence.
3. **Defer real-fork Q2:** retain the completed feasibility record and pursue no new collection.

Material consequence: option 1 can produce a reviewable freeze and precision case without delaying
Paper B, but fresh Q2 evidence remains blocked until the later signed stage. Options 2 and 3 do not
remove that block.

**Proposed exact reply:**

```text
Paper C Q2 design: approve the late-half digits E2 directional fork design for review and desk-only freeze only; no collection; 192-root costing anchor, 96 only if the Q2 simulation passes; a separate signed stage is required.
```

**Proposed PLAN row wording (not adopted by this document):**

> R1-PAPERC-Q2-DESIGN-REVIEW — Approve the Paper C Q2 digits E2 real-fork design at the reviewed candidate commit named by the Coordinator for independent review and desk-only development freeze only. The primary population is late-budget eligible digits E2 states visited by `bayes_threshold/v1`; the comparator is keep iff `m_hat > 0`; the continuation is N0/default; the endpoint is the equal-root mean terminal proposed-minus-comparator difference over feature-complete fresh roots with at least one eligible late-half point, with agreements scored zero and empty roots reported as shortfall; 192 fresh roots is a costing anchor subject to Q2-specific precision and power. This row authorizes no collection, launch, resource reservation, test/evaluation read, Q1 comparison or equivalence claim. Any fresh reference/fork/audit collection requires a later separately reviewed and signed stage after recorded milestones on both Paper B A4/gate and C1 and a Coordinator resource check.

### 13.2 Next owners and done-when

| Owner | Next action | Done when |
|---|---|---|
| Local / Design | Extract the five features and root-level `q` from released development metadata; implement the deterministic tree and Q2-specific simulation; write the freeze receipt. | Inputs, code, split, actions, selection probabilities, simulation and hashes are committed; no fresh outcome or test/evaluation label was used. |
| Independent reviewer | Review this design and then the exact freeze/simulation package. | Review says accepted; all Level 2 choices and blockers are explicit. |
| Coordinator | Keep the task visible; wait for recorded A4/gate and C1 milestones; check resources; prepare the stage decision sheet. | Both milestones and the resource check are recorded, or the design is deferred with the concrete blocker. |
| Author | Decide the design now; later sign or decline the exact fresh-collection stage. | A PLAN §10 row records the decision and exact document version. |
| Compute | Act only after the separate signature and accepted launch package. | Fresh admission, exact pins, caps, seed collision checks and strict preflight pass before dispatch. |
| Writer | Keep Q2 separate from Q1 and from Paper B gate/C1 results. | No Q2 result or sufficiency claim appears before the signed release and accepted analysis. |

## Appendix A. Source map at the pinned base

Base used: `origin/main` **`76533ec8866f54e401b30939d6b1781aa793debd`**, unchanged by the fetch
performed for this task. Task card: `origin/coord/coordinator` at
**`926be7e6473fd76a2779c638fe0d561943cecf63`**, SHA-256
`bb19dd1d12efb7f4e5e663aaa48cf1024a6e2a54f58864fd5ae6190ee7b377a2`.

All repository paths below are at base `76533ec88`; “file commit” is the latest commit that changed the
file, and “release” is an explicitly recorded development release commit where applicable.

| Path | File commit / release | SHA-256 | Scope |
|---|---|---|---|
| `canon/README.md` | `dbf0080ccad5eacac71cc079094ec1bdb7ff230c` | `55137390568249fa334cb2c4109821bf79ef2fc993f1f150504ecff2da4fe9a7` | Authority and review rules |
| `canon/PAPER_C_PLAN.md` | `acde228263c8e77dd15ffe2fe383d909d66500c8` | `8e0cb21652c2f04fdb9ec27eae3bc9e227b43c1cca5a490d2b2213407fc5728c` | Q2 question, digits scope and no-collection boundary |
| `canon/agents/design/SOUL.md` | `4cb92b706c703f187c9294e4ee4fadd889e87c4f` | `544462f8dec6d4bcba42500c54ff90aa84122adb50a25c28afa962c56e41b719` | Design handoff requirements |
| `canon/agents/local_worker/SOUL.md` | `66e85e0b3d81d835cb35784f868e9e3997cbecdd` | `6da7813e12f1802df20fd3fb25aa420dd9cb3a3e6b059e4aeeeb256c74bcd937` | No signatures, sealed reads or main push |
| `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` | `acde228263c8e77dd15ffe2fe383d909d66500c8` | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` | §2/§6 Q2 work order and stage approval |
| `docs/r1/PLAN.md` | `7a1b9402e486e5a63206702badea8e79cfaf0608` | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` | Governing Paper C rows |
| `paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md` | `ddecdbf220a93ff64c1d90697a3d588bb8bdfbf4` | `377e069bba6f6e5f683ba9e1739a330c79444f4720011d85905d4454b16ef95e` | Digits-only development route and no-collection boundary |
| `paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md` | `8686b90dc84db195a7afd1b75244abbb05104e52` | `45b65e1cc6395c5eadf4e8f0aca3c1cfd222f319e047f098a3da2db9fdb91f37` | Eligible E2, forecast, restore and seed definitions |
| `paperC/docs/PAPERC_DIGITS_E2_PAIRED_FORK_DECISION_DRAFT_20261205.md` | `dc218498054f43a77a0227e00fd76c41081f7f97` | `b94d356b479ad6e04ff574c4453e68e46ec71081410a5167244f7200ca427c8c` | Fixed N0/default paired-fork design |
| `paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md` | `3fe3b4a063fc445332c1ab6cfc9a3f8fed73277e`; release `03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4` | `9660158dfe27f5afb6b6ed02968cd5358590b989b7d6551d088b70aa3b1b105d` | Support limits and precision proxy |
| `paperC/docs/proposals/digits_e2_support_precision_20261206/simulate.py` | `dc786942ecc95e67db24fcafc622c5f6c0922e7a` | `c0669c97910cc68c61523ee8c7c4dcfbdc0d8a603d875320f62e98d60292b37a` | Released planning simulation, not run for this design |
| `paperC/docs/proposals/digits_e2_support_precision_20261206/support.tsv` | `dc786942ecc95e67db24fcafc622c5f6c0922e7a` | `2e8742369d056888f31f2f95ff83e6f0f669186a0885d7f72e8a7b5c3d1f5672` | Released support sensitivity |
| `paperC/docs/proposals/digits_e2_support_precision_20261206/power.tsv` | `dc786942ecc95e67db24fcafc622c5f6c0922e7a` | `e12d93bdb3fe3674ed104152dc17bee2dd6ce9bd2556b5ebae82e29bdba3d419` | Released proxy power grid |
| `docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md` | `3b9f8f1b5d031fb7d050836fa07306e22e034482`; release `90af5ebaeeb07eec4d78360620827d8963a42b8e` | `5e7e467fdc4138e53650d72057e245558d1eb0fcadc2b299ed8cc480a9db822b` | Released development feasibility result |
| `docs/r1/reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md` | `02e6839afac52173198d9d98681778ce8285411b` | `1992d59cdbfa6b3da11444e1d004f88b705aaf8a57e8d0a7b543b36e1e6f5fcd` | Accepted-with-minors result review and tie/support disclosures |
| `docs/r1/reviews/PAPERC_DIGITS_E2_SUPPORT_PRECISION_REVIEW_20261206.md` | `207f6ad81d1a956ac559a9c4f665cf24d9630631` | `12d03f8700d79efdd69a9471797bf2330225232ea7030ab6d508b9abd80dc5f6` | Accepted support/precision design review |
| `docs/r1/proposals/PAPERC_DIGITS_E2_FORK_SPEC_20261205.json` | `64a448934b1715191d2194e9e09aca323a5abaa0` | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` | Bound `default/v1`, `K = 10`, caps and pins |

The fork executable `d5892031942b29b5b36e84011f6f3b2b29152466` and release commits `90af5eba…` and
`03f9b247…` are ancestors of the pinned base. The harness commit
`a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` belongs to the separate harness repository, as the released
records state; it is not an ancestor commit in this repository.
