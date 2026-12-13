# Independent review — threshold-gap proposition and known-truth validation

**Task:** `local/20261213-04`.  
**Candidate reviewed:** `49dcca693b5b8a9045a668dcbf2501707f2a9318` on `review-20261213-04-threshold-proposition`.  
**Base:** `9e44891ca0d98675095dc4ad465e47160c8616fe`.  
**Frozen numerical spec:** `6f077f7c301e9aaaf31c5671230765024b9e04c1` (the candidate's parent).  
**Manuscript pin:** `31a0483b0d455125d9d62ebbebf0e57942f878bd`.  
**Task card:** `origin/coord/coordinator:tasks/local/20261213-04-threshold-proposition.md` at `9f2733466ed9bb1e6302d4c1cb83cf2e1215d944` (the card cites planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`).

This was a read-only manuscript review. I did not edit code or manuscript, run the full `r1/tests` suite, launch background/host jobs, or read real label, test, gate, C1, evaluation, or sealed data.

## 1. Result summary

The manuscript proposition, its Gaussian closed-form prerequisite, the weighted decomposition, and the stated scope are algebraically sound. I found no mathematical discrepancy in `prop:app-gap` or `app:offset`.

The numerical evidence package is **not conformant to the frozen acceptance spec**, however. In particular, the tiny-variance case fails the spec's relative-error requirement as written, and the implementation masks that failure with a combined absolute/relative tolerance. The checker also omits the required Monte Carlo-bound check, hard-codes the all-zero-weight result instead of verifying it, omits a required positive-loss tail ratio, and reports an incorrect disagreement count for the inert mixture. These are acceptance blockers for the validation task, not counterexamples to the proposition.

## 2. Materials and checks performed

- Read the task card, `canon/PAPER_B_PLAN.md` candidate proposition, runbook §4C, the committed frozen spec, `r1/c3/threshold_gap_check.py`, its focused tests, the worker proof check, the real-data draft, the report README, and `known_truth.json`.
- Read manuscript `sections/appendix.tex` (`prop:app-gap`, `app:offset`, and the gap proof), `sections/theory.tex` (closed form), and `sections/app_theory_main.tex` (proof status) at the pinned manuscript commit.
- Verified artifact hashes against the report README. The frozen spec, implementation, tests, and committed known-truth JSON all match their stated SHA-256 values.
- Ran the focused test file only: **11 passed in 3.52 s** with Python 3.11.5, NumPy 1.24.3, SciPy 1.11.1, and pytest 7.4.0. Temporary directory: `/tmp/pb-threshold-review-tests.dAHtJx`.
- Reproduced the million-draw run in a new temporary output: `/tmp/pb-threshold-review-known-truth.hYb5Nh/known_truth.json`. It reported `pass: true`, 10 cases, and `population_pass: true`.
- The reproduced JSON is semantically identical to the committed JSON in all parameters, checks, counts, and pass flags. Its SHA-256 is `fe0673e7367175549f9ac26689cd0561eb920f5ffbb3debcdb846af4b7bc7ff3`, versus committed `029676765d56a713d25ab62383572476ae9f7770c6dec822ad21c29c595babb0`; the byte difference is only floating-point roundoff in ten reported MC/stress fields, with maximum absolute difference `8.88e-16`.
- Independently recomputed the tiny-variance loss at 80 decimal digits with `mpmath`, and independently reconstructed the inert mixture with `H=Delta=0` on inert draws using the same random stream.
- `git diff --check` reported only three Markdown hard-break trailing-whitespace warnings in added documentation; no code whitespace error was found. The worktree was clean before this review file was written.

## 3. Algebra, prerequisites, units, and edge cases

### Closed form and gap identity

For the non-inert component,

\[
m(h)=\mathbb E[\Delta\mid H=h]=\mu+\frac{\tau^2}{s^2}(h-\mu),
\qquad
t^*=-\frac{\mu\sigma^2}{\tau^2}.
\]

Thus \(m(h)\) has the sign of \(t^*-h\). The closed form is

\[
V(t)=\mu\Phi\!\left(\frac{\mu-t}{s}\right)
     +\frac{\tau^2}{s}\phi\!\left(\frac{t-\mu}{s}\right),
\]

and differentiation gives

\[
V'(t)=-f(t)m(t)=\frac{\tau^2}{s^2}f(t)(t^*-t).
\]

Consequently,

\[
V(t^*)-V(\tilde t)
=\frac{\tau^2}{s^2}\int_{\tilde t}^{t^*}f(u)(t^*-u)\,du
=\frac{\tau^2}{s^2}\left|\int_{\tilde t}^{t^*}f(u)(t^*-u)\,du\right|.
\]

The oriented integral is already nonnegative whether \(\tilde t<t^*\) or \(\tilde t>t^*\). Since \(f(u)\le 1/(s\sqrt{2\pi})\) and the integral of \(|t^*-u|\) between the thresholds is \((t^*-\tilde t)^2/2\), the stated quadratic upper bound follows. Multiplication by \(1-\pi\) is valid because inert decisions have zero value.

### Prerequisites and measurability

The manuscript correctly requires \(\tau_n>0\), \(\pi_n<1\), independent Gaussian observation noise with \(\sigma_n\ge0\), and a finite \(\tilde t\) measurable with respect to pre-execution information. Then \(s_n^2=\tau_n^2+\sigma_n^2>0\), and \(t_n^*\) is a function of the conditional parameters. The proof is conditional on the pre-execution sigma-field and holds almost surely. Allowing the cutoff to depend on the current outcome would invalidate the comparison; the numerical cases use fixed constants.

### Units

\(\mu,\Delta,H,t,\tilde t,\tau,\sigma,s\) all have outcome units. The factor \(\tau^2/s^2\) is dimensionless, \(f\) has inverse-outcome units, and the integral has outcome units. The weight \(w=(1-\pi)\tau^2/(2\sqrt{2\pi}s^3)\) has inverse-outcome units, so \(w(t-c)^2\) has outcome units, as does \(\mathbb E[w]\{\operatorname{Var}_w(t)+(\mathbb E_w[t]-c)^2\}\).

### Degenerate, zero-weight, and tie cases

- \(\sigma=0\) with \(\tau>0\) is valid: \(s=\tau\), \(t^*=0\), and the same derivative/density proof applies.
- \(\tau=0\) and per-proposal \(\pi=1\) are outside `prop:app-gap`; the manuscript's other edge-case text covers known increments and all-inert value separately.
- A non-inert Gaussian \(H\) has no atom at a finite threshold, so strict `>` versus `>=` ties have probability zero. A no-op has \(H=\Delta=0\), so a tie at threshold zero also has zero value. The manuscript's treatment is mathematically sound.
- For \(0<\mathbb E[w]<\infty\) and finite \(\mathbb E[wt^2]\), the weighted mean and variance exist and the cross term vanishes, giving the stated decomposition. If all weights vanish, the left side is zero for finite \(c\) without defining a weighted mean.

### Proof status and real-data draft

The manuscript still labels the cross-edit use of `prop:app-gap` as pending independent proof review, coordinator spot check, controlled numerical checks, and a held-out fitted-proxy test. The worker proof check explicitly does not close those governance conditions. The real-data draft is marked `approved: false`, is limited to authorized train/dev data, requires grouped out-of-fold fitting and locked populations/cutpoints, treats the positive gradient as an empirical hypothesis, and authorizes no run. No overclaim was found in those documents.

## 4. Blocking findings

### B1. The frozen closed-form/quadrature tolerance is not implemented, and the tiny-variance case fails its relative leg

The frozen spec requires absolute error \(\le10^{-12}\) **and** relative error \(\le10^{-10}\) (`THRESHOLD_GAP_KNOWN_TRUTH_SPEC_20261213.md:53`). The implementation instead uses the single combined test

```python
abs(a - b) <= abs_tol + rel_tol * max(abs(a), abs(b))
```

at `r1/c3/threshold_gap_check.py:87-88`. The focused test uses the same combined `pytest.approx(abs=..., rel=...)` semantics at `r1/tests/test_threshold_gap_check.py:24`, so it cannot detect the discrepancy.

For the frozen tiny-variance case, `known_truth.json:71-91` reports

- closed form: `1.9942403683987178e-25`;
- quadrature: `1.9947114020036723e-25`;
- absolute error: `4.7103360495445174e-29` (passes);
- relative error: `2.3614123049645283e-4` (fails \(10^{-10}\) by about six orders of magnitude).

An independent 80-digit calculation gives the true loss as `1.99471140200367264474622283363141490904871814545140142009595e-25`. The quadrature value is correct to floating-point precision; the closed-form subtraction suffers cancellation. Therefore the README's statement that closed form and quadrature agreed within both frozen tolerances, and the same statement in the worker proof check, are not correct as written. If a combined tolerance was intended, that is a different spec and would need to have been frozen before seeing results; it cannot be substituted after the fact.

### B2. The required Monte Carlo-bound check is absent

The frozen spec explicitly requires a Monte Carlo bound check with four-standard-error tolerance when the paired-disagreement count is at least 100 (`THRESHOLD_GAP_KNOWN_TRUTH_SPEC_20261213.md:57-60`) and requires pass/fail for each criterion (`:64-68`). `run_case` computes only:

- closed form versus quadrature;
- nonnegativity of closed form and quadrature;
- bound on closed form and quadrature;
- oracle zero;
- Monte Carlo loss versus quadrature.

There is no `monte_carlo_bound` check or reported pass/fail. All committed powered cases would satisfy `MC loss <= bound + 4 SE`, so this is a missing required verification/diagnostic rather than an observed bound violation.

### B3. The all-zero-weight case is hard-coded, not verified

`population_decomposition` returns

```python
"zero_weight_lhs": 0.0, "zero_weight_pass": True
```

at `r1/c3/threshold_gap_check.py:152`. It does not construct an all-zero-weight population or evaluate its left side. The test at `r1/tests/test_threshold_gap_check.py:38-42` merely asserts those same constants. This is circular and does not satisfy the frozen requirement to verify the all-zero-weight limit separately while avoiding a weighted mean.

### B4. A required tail ratio is suppressed for a positive loss

The spec requires \(B/L\) whenever \(L>0\) (`THRESHOLD_GAP_KNOWN_TRUTH_SPEC_20261213.md:67-68`). The implementation sets `tail_ratio` to `None` whenever `quadrature <= 1e-15` (`r1/c3/threshold_gap_check.py:110`). The tiny-variance case has positive loss `1.9947114020036723e-25` and bound/loss ratio `1.00000000000025`, but `known_truth.json:88` reports `null`. A numerical display cutoff cannot override the frozen `L>0` rule.

### B5. The inert-case disagreement count is not the count for the stated mixture

The Monte Carlo sampler draws a Gaussian \(H\) for every draw and only then zeroes the payoff on inert draws (`r1/c3/threshold_gap_check.py:71-79`). Payoff masking is valid, but the reported disagreement count is taken before masking and therefore counts fictitious Gaussian decisions for inert opportunities (`:84`). In the actual mixture an inert opportunity has \(\Delta=H=0\).

Using the same million-draw random stream for the frozen inert case, the implementation reports `160503` disagreements. Reconstructing the stated mixture with inert \(\Delta=H=0\) gives `80319` decision disagreements and `80319` nonzero paired payoff differences. The loss and standard error are unchanged (`0.022507615371763597` and `0.0002176653494719767`), and the case remains powered, but the required diagnostic is wrong.

## 5. Additional coverage and spec-fidelity observations

- The task card asks for tied decisions separately from identical thresholds. The frozen cases include identical thresholds (`c=t*`) but no exact observation/threshold tie. The discrete stress uses \(\Delta\in\{-1,+1\}\) and \(c=2\), so it has no tie either. The analytic manuscript argument covers Gaussian ties, but the requested numerical tie case is not present if “ties” means exact \(H=t\) events.
- The Monte Carlo comparison adds an extra `+1e-12` to the frozen four-standard-error tolerance (`r1/c3/threshold_gap_check.py:103`). It does not change any reported powered-case result, but it is not the literal frozen criterion.
- The population decomposition also uses the combined `_close` tolerance rather than separate absolute and relative \(\le10^{-12}\) tests. Its reported errors are exactly zero, so there is no observed failure.
- `loss_quadrature` returns `abs(integral)` (`r1/c3/threshold_gap_check.py:62-63`). The oriented integral is already nonnegative under the proposition, so the `abs` is redundant and makes the quadrature nonnegativity check unable to detect a sign error.
- The checker does not validate general input prerequisites such as `0 <= pi < 1` or finite thresholds. This does not affect the fixed valid frozen cases, but the module should not be treated as a validated general-purpose proposition checker without those guards.

## 6. Focused test and reproduction results

```text
python -m pytest -q -p no:cacheprovider r1/tests/test_threshold_gap_check.py
11 passed in 3.52s

python -m r1.c3.threshold_gap_check \
  --out /tmp/pb-threshold-review-known-truth.hYb5Nh/known_truth.json \
  --draws 1000000 --seed 20261213
{"cases": 10, "out": "/tmp/pb-threshold-review-known-truth.hYb5Nh/known_truth.json",
 "pass": true, "population_pass": true}
```

The passing tests and reproduced `pass: true` do not clear B1–B5 because the tests share the combined-tolerance semantics and do not exercise the missing or hard-coded checks.

## 7. Acceptance decision

The mathematical proposition can be accepted under its stated assumptions. The candidate's frozen-spec numerical validation cannot be accepted in its current form. Required changes are to report or eliminate the tiny-variance relative-error failure without post hoc tolerance reinterpretation, implement and report the MC-bound criterion, compute the zero-weight limit rather than hard-code it, report every positive-loss tail ratio, correct the inert disagreement diagnostic, and resolve the exact-tie coverage gap. No manuscript change is required by the algebra review itself.

FINAL VERDICT: CHANGES REQUIRED
