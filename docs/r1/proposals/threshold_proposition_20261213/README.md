# How much can a better keep threshold buy?

**Paper B · writer/20261213-15 · 13 December 2026 · engineering validation and design**

Suppose two rules see the same training result. One requires the same improvement for every
edit on a task. The other sets a cutoff for each edit before training it. What can the
second rule gain by changing which results it keeps?

In the Gaussian example in the manuscript, moving the cutoff from +1 to the optimum
of −1 buys **0.24303 gain units per execution**. The upper bound is 0.28209.
In another example the bound is 36 times the loss. With biased observations the rule
that assumes unbiased noise even loses to the constant. These are synthetic comparisons.
Whether a fitted score predicts where the rule will help on real edits remains open.

[Pre-run specification](FREEZE.md) · [Calculation](validate.py) · [All types](output/types.csv) ·
[Weighted checks](output/groups.csv) · [Proposed development and prediction study](DESIGN.md)

## 1. Which result is being checked?

The reference is [paper_B_manuscript main at 31a0483b](https://github.com/dowlingwong/paper_B_manuscript/tree/31a0483b0d455125d9d62ebbebf0e57942f878bd).
See [the one-step rule](https://github.com/dowlingwong/paper_B_manuscript/blob/31a0483b0d455125d9d62ebbebf0e57942f878bd/sections/theory.tex#L6-L25),
[the gap and offset](https://github.com/dowlingwong/paper_B_manuscript/blob/31a0483b0d455125d9d62ebbebf0e57942f878bd/sections/appendix.tex#L56-L73)
and [the derivative and integration proofs](https://github.com/dowlingwong/paper_B_manuscript/blob/31a0483b0d455125d9d62ebbebf0e57942f878bd/sections/appendix.tex#L214-L230).
The research base is 99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a. The adopted
[plan](../../../../canon/PAPER_B_PLAN.md) and [§4C](../../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md)
match planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa.

**Status.** The appendix records prior checks of the per-edit source and separates them from
the later proof text and across-edit claim. See the [earlier mapping](../PAPER_B_THEORY_PROOF_CROSSWALK_20261201.md)
and [its review](../../reviews/PAPER_B_THEORY_CROSSWALK_REVIEW_20261201.md). This check prepares the latter for review.
Keep the existing placeholders. Independent proof review, application of any changes and
a recorded coordinator derivation and edge case under [R1-PROOF-POLICY](../../PLAN.md)
remain necessary. Promotion also needs interpretable held-out evidence under §4C.

### Conditional calculation

Condition on the ledger and proposal before execution. Both rules execute once and pay
the same price. Their cutoffs are finite and measurable at that time. The observation
can determine the action but cannot determine the cutoff. The objective here is retained
true increment, with zero for discard. No verification or later proposals enter it.

Write p for inert probability. The atom has D = H = 0 and contributes zero payoff under
either action. In the other component D has mean μ and variance τ² > 0, and H = D + η
with independent centered Gaussian noise of variance σ². Both D in this component and η
are Gaussian. Write s² = τ² + σ². The covariance of D and H is τ², so the conditional
mean at observation h in the continuous component is

$$
m(h)=\mu+\frac{\tau^2}{s^2}(h-\mu)=\frac{\tau^2}{s^2}(h-t),
\qquad t=-\mu\sigma^2/\tau^2 .
$$

Keep for h > t. At a tie either action has zero conditional gain. At the atom even a
negative cutoff that keeps H = 0 earns zero. The continuous formula for m(0) must not
be applied to that atom. With f the **conditional non-inert** normal density of H,
the oracle advantage over c is

$$
L=(1-p)\int_{\min(c,t)}^{\max(c,t)} |m(h)|f(h)\,dh
\le \underbrace{\frac{(1-p)\tau^2}{2\sqrt{2\pi}\,s^3}}_{w}(t-c)^2 .
$$

Only disagreements matter. Their sign cancels the sign of the conditional mean.
Replace f by its peak and integrate the triangle to get the upper bound. Equivalently,
the derivative of the non-inert value at c is −m(c)f(c). The plan's excess risk is
the manuscript's **oracle value minus static value**. Account for 1−p once.
The scales τ and σ are standard deviations of the signal and comparison noise.
The weight has inverse gain units. Thresholds, L and the bound have gain units.

### Why the center matters

Within a task fix one c and one opportunity distribution. Assume finite expected
absolute increment, 0 < E[w] < infinity and finite E[wt²]. Put b = E[wt]/E[w].
By Cauchy–Schwarz b exists. Expand t−c = (t−b)+(b−c). The cross term is
2(b−c)(E[wt]−bE[w]) = 0. Hence

$$
E[w(t-c)^2]=E[w]\{\mathrm{Var}_w(t)+(b-c)^2\},
\quad \mathrm{Var}_w(t)=E[w(t-b)^2]/E[w].
$$

This is a population variance. For a finite mixture use probability times w, including
any unequal type probabilities. Centering at b minimizes the **bound**. The exact best
constant need not be b since the density on the disagreement interval matters.
If E[w] = 0, nonnegativity forces w = 0 almost surely. With finite cutoffs the mean bound
is zero. Leave b and the weighted variance undefined. This extends to purely inert edits,
outside the strict p < 1 premise. At σ = 0 the observation is exact and t = 0.
At τ = 0 the formula is undefined. A known positive non-inert increment calls for
always keeping, a negative one for discarding, and zero gives indifference. Setting
w to zero while dividing by τ² would give an invalid extension.

## 2. Implementation and discrepancies to resolve before use

- [rules.py](../../../../r1/c3/rules.py#L24-L90) uses standard deviations, a strict
  inequality and a positive τ check. The signed value difference provides a check
  independent of the absolute value in gap_exact. The latter uses a closed-form CDF
  difference, which can lose relative precision in extreme tails. The numerical screen
  below tests absolute accuracy on the declared grid. The [figure code](https://github.com/dowlingwong/paper_B_manuscript/blob/31a0483b0d455125d9d62ebbebf0e57942f878bd/figures/render.py#L102-L116)
  uses displacement from −1. With μ = τ = σ = 1 and p = 0 the coefficient reduces
  to 1/(8 sqrt(π)), matching its dashed curve. The threshold proof on its own
  states positive σ. The one-step definition allows σ = 0 and the integration above
  covers it directly. No sign or factor discrepancy was found in the gap.
- [Bin moments](../../../../r1/c3/labels.py#L189-L203) condition on non-inert mass
  and use tail representatives ±4. [The fitted rule](../../../../r1/c3/arms.py#L187-L190)
  floors τ at 0.15 task noise units. An all-inert vector's fallback moments have no
  inferential meaning. The score for a fitted prior is a proxy. The tiny-τ synthetic
  check tests the mathematical function below that floor.
- **A constant forecast need not give a constant cutoff.** The [draft description](https://github.com/dowlingwong/paper_B_manuscript/blob/31a0483b0d455125d9d62ebbebf0e57942f878bd/sections/app_results_main.tex#L106-L107)
  and appendix table call A2's threshold constant. [The adapter](../../../../r1/c3/d3/adapter.py#L372-L393)
  passes two scales. [The controller](../../../../r1/c3/control.py#L218-L227) uses edit
  kind, as does [the logged row](../../../../r1/c3/dataset.py#L571-L578). Five of seven
  [G2 task entries](../../reports/d3_g2_20261127/d3_constants.json) have different local
  and structural scales. For climate they are 0.005472 and 0.064194. For fixed nonzero μ
  the two potential thresholds therefore differ. This checks configuration, without
  claiming both kinds occur on any given roster. Verify constancy on the proposed
  population, condition on kind, or use a genuinely fixed c. For varying c(X) the
  second moment is of t−c(X), including covariance. The fixed-c formula cannot be used
  with the average cutoff substituted.
- The same paragraph infers less room for improvement from smoothing. Dispersion
  alone cannot establish that. A fit can change weights and the center. Even at fixed
  weights, shrinking toward a point far from c can raise the bound. Keep the forecast-only
  descriptive table separate from the proposed signed outcome test. Multiplying by
  20 supplies a scale, with no claim about the states reached in a campaign.

## 3. Numerical results

[Freeze commit](https://github.com/dowlingwong/Agent_paper_B/commit/0dc21bcbc31e38d59cdfb9d2da7ae8ff6204b39f)
preceded implementation b5372d31384842fad5356855252651160ff92a1f and all new simulations.
Each of 151 streams used 500,000 independent draws. Simulation used the realized increment,
never its posterior expectation. The second moment integrates the conditional variance
plus squared conditional mean over the disagreement interval, with the mixture probability.
The table reports one theoretical Monte Carlo standard error beside each simulated mean.

| Example (type ID) | Quadrature | Simulation | SE | Quadratic proxy |
|---|---:|---:|---:|---:|
| Identical cutoffs (62) | 0 | 0 | 0 | 0 |
| Shared optimum 0, constant 1 (64) | 0.062399 | 0.062780 | 0.000541 | 0.070524 |
| No observation noise (144) | 0.138280 | 0.138194 | 0.000390 | 0.149603 |
| τ² = 1e−8 (145) | 1.383e−9 | 3.057e−8 | 7.156e−8 | 1.496e−9 |
| Constant +12 (146) | 0.282095 | 0.281770 | 0.000917 | 10.155413 |
| Constant −12 (147) | 0.282095 | 0.281415 | 0.000917 | 10.155413 |
| All inert, different actions (148) | 0 | 0 | 0 | 0 |
| Manuscript figure (149) | 0.243032 | 0.242723 | 0.000804 | 0.282095 |
| Biased noise, outside model (150) | −0.022299 | −0.022725 | 0.000311 | 0.282095 |

- **No unexplained violation.** All 149 in-scope streams and the all-inert extension
  passed. The largest quadrature error estimate was below 4.23e−14. Maximum absolute difference
  from the signed value calculation was below 6e−16. All 49 zero-loss rows were exactly
  zero. In 148 the rules disagreed on every draw. All 74 decomposition checks passed,
  including the unequal mixture and zero mass.
- The maximum absolute simulation error was 2.848 SE (type 8, rounded up). The sample
  means in types 96, 104, 120 and 145 exceeded the proxy within sampling error. No exact
  loss did. Types 20, 21, 44 and 45 had only 87, 80, 25 and 23 nonzero payoffs.
  For 44, 45 and 145 the exact positive signal was smaller than the six-SE tolerance.
  Simulation alone cannot resolve those losses. The CSV flags fewer than 100 nonzero
  draws and positive-SE signals within tolerance for description only.
- **Equal bounds, different losses.** In group 32 the thresholds coincide at zero
  and c = 1. Group 34 puts the thresholds at ±1 and c = 0. Both mean bounds are
  0.070524, entirely offset in one and dispersion in the other. The exact mean losses
  are 0.062399 and 0.045182. In the tails the bound grows quadratically while the loss
  approaches a finite limit. At ±12 the ratio is 36 to displayed precision.
- **Stress only.** Adding 2 to the observation moves the true optimum from −1 to +1.
  The nominal rule now keeps some harmful edits the constant correctly discards. Its
  expected advantage is negative even with the same positive nominal proxy. This is
  a failure of the assumed observation model.

## Reproduction

From the research root on Mac CPU with Python 3.11.5, NumPy 1.24.3 and SciPy 1.11.1,
use an unused output path. No dataset or server is needed.

~~~sh
d=docs/r1/proposals/threshold_proposition_20261213
PYTHONPATH=. python "$d/validate.py" /tmp/threshold-new-output
diff -u "$d/output/types.csv" /tmp/threshold-new-output/types.csv
diff -u "$d/output/groups.csv" /tmp/threshold-new-output/groups.csv
python -m pytest -q r1/tests/test_c3_rules.py
~~~

As a separate boundary check, at each recorded c evaluate H immediately below, at
and immediately above c with NumPy nextafter. The static comparison H > c and
rules.keep with μ = −c, τ = σ = 1 both returned discard, discard, keep in all 151 rows.

Type indices follow the freeze. group links the paired types to groups.csv. The unequal
pool sets a fresh common cutoff of 1 analytically. Its direct value uses the individual
weights and thresholds, independent of the original row cutoffs. The final stress row
uses nominal t and proxy and the true signed payoff under the shifted law.

## 4. Reconciliation with Local's earlier branch

The [reassigned card](https://github.com/dowlingwong/Agent_paper_B/blob/54d0277261e03af9903a2d8279b580db62a886ba/tasks/local/20261213-04-threshold-proposition.md)
has an earlier [Local package](https://github.com/dowlingwong/Agent_paper_B/tree/6e82a785c1b4507d6db3c836b0f3eddc8b06b34d/docs/r1/reports/threshold_gap_known_truth_20261213)
with an [accepted correction](https://github.com/dowlingwong/Agent_paper_B/blob/e6076a8b41ed1bb759899331384f6f849325b703/docs/r1/reviews/THRESHOLD_GAP_INDEPENDENT_REVIEW_20261213.md).
It used the same manuscript and a separate ten-case freeze. The shared identical case
gives zero and its miscentering case agrees with type 69 to within 1e−16 (0.04518168719).
The earlier narrow-signal and discrete stresses complement the fixed-dispersion grid
and shifted-observation stress here. Keep the two records and tolerances separate.
Both use 20261213 as a seed input. Do not pool draws or assume independent replications
across packages. The two checkers count different events. Here switches includes
zero-payoff no-ops, while nonzero counts only nonzero realized payoffs.

Recommend retaining Local's review with its exact candidate and reviewing this extension
separately. The [earlier design](https://github.com/dowlingwong/Agent_paper_B/blob/6e82a785c1b4507d6db3c836b0f3eddc8b06b34d/docs/r1/proposals/THRESHOLD_GAP_REAL_DATA_SPEC_DRAFT_20261213.md)
leaves the forecast, cutpoints and support to be chosen. The proposed design here fixes
those choices and separates two questions. A negative high-minus-low interval contradicts
the ordering prediction. Negative absolute payoffs can coexist with a positive ordering.
A reversal under task omission limits robustness. Neither secondary observation changes
the primary directional verdict. These proposals need review and a decision before use.
