# Independent review — threshold-gap proposition and known-truth validation

**Task:** `local/20261213-04`.  
**Exact candidate re-reviewed:** `6e82a785c1b4507d6db3c836b0f3eddc8b06b34d`.  
**Previous candidate:** `49dcca693b5b8a9045a668dcbf2501707f2a9318`.  
**Base:** `9e44891ca0d98675095dc4ad465e47160c8616fe`.  
**Frozen numerical spec:** `6f077f7c301e9aaaf31c5671230765024b9e04c1` (unchanged; SHA-256 `aa5f1d755a8a9e880ce82402f5e886f4665b3cadd0a1b8307fdf61ff8ee8c3f1`).  
**Manuscript pin:** `31a0483b0d455125d9d62ebbebf0e57942f878bd`.  
**Task card:** `origin/coord/coordinator:tasks/local/20261213-04-threshold-proposition.md` at `9f2733466ed9bb1e6302d4c1cb83cf2e1215d944` (the card cites planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`).

This re-review was read-only with respect to code and manuscript. I did not run the full `r1/tests` suite, launch background/host jobs, or read real label, test, gate, C1, evaluation, or sealed data. The new candidate was merged normally into the review branch; no force push or rebase was used.

## 1. Result summary

All five blocking findings from the review of `49dcca693` are resolved in `6e82a785c`:

1. The closed form now uses stable CDF/PDF differences, `_close` enforces the frozen absolute **and** relative criteria separately, and the tiny-variance relative error is `1.1509872564239512e-16`.
2. The Monte Carlo-bound criterion is computed and reported for every case.
3. The all-zero-weight population is evaluated through the same decomposition routine with `rhs: null`, no weighted mean, `lhs: 0`, and `pass: true`.
4. The positive tiny-variance tail ratio is reported as `1.00000000000025`.
5. Inert disagreements exclude inert draws; the frozen inert case reports `80319`.

The candidate also adds a labeled degenerate exact-tie check. Focused tests pass (**14 passed**), the million-draw rerun passes, and an independent 70-digit audit of all ten frozen Gaussian cases confirms the closed form, quadrature, and bound within the unchanged tolerances.

I found no remaining blocker to acceptance of this task's frozen-spec evidence package. This acceptance does not by itself authorize main-text promotion: the manuscript's coordinator spot check and held-out fitted-proxy conditions remain separate governance steps.

## 2. Materials and checks performed

- Re-read the corrected `r1/c3/threshold_gap_check.py`, `r1/tests/test_threshold_gap_check.py`, report README, worker proof check, and `known_truth.json`.
- Verified that the frozen spec is byte-for-byte unchanged from `6f077f7c3`; its SHA-256 remains `aa5f1d755a8a9e880ce82402f5e886f4665b3cadd0a1b8307fdf61ff8ee8c3f1`.
- Verified candidate artifact hashes: implementation `0029c8eb20c508c3978d0ca83f9af15c2ac0b36034abfb9cbd5a79b2a72ef52b`; tests `d1a9cf46e175ff116c3aec7fa295091fa277b14bdbe64d85f19a4a664dce19ec`; committed known-truth JSON `e68228b322a2eee1e707431482ffd54323c05469106e5f8bfbc4118ee9d1471b`.
- Ran the focused test file only: **14 passed in 0.43 s** with Python 3.11.5, NumPy 1.24.3, SciPy 1.11.1, and pytest 7.4.0. Temporary directory: `/tmp/pb-threshold-rereview-tests.OUlfza`.
- Reproduced the million-draw run in a new temporary output: `/tmp/pb-threshold-rereview-known-truth.PS5IOo/known_truth.json`. It reported `pass: true`, 10 cases, and `population_pass: true`.
- The reproduced JSON has SHA-256 `2a5aa38174b2c89f618eae68176daf1e907087e8739f6054fcbcb807131315da`. It is semantically identical to the committed JSON in all parameters, checks, counts, and pass flags. Fourteen floating fields differ only by roundoff: underlying loss/MC estimates differ by at most `8.88e-16`; the largest absolute difference in a derived relative-error field is `1.91e-13`.
- Independently recomputed all ten frozen Gaussian losses at 70 decimal digits with `mpmath`. Every closed-form and quadrature result meets the strict frozen tolerances; every bound holds. The largest closed-form relative error against high precision was about `2.14e-12` (low-noise), and the largest quadrature relative error was about `4.20e-14`.
- The previous result is preserved as `known_truth-superseded-49dcca693*.json`, so the failed/qualified earlier evidence was not overwritten or discarded.

## 3. Algebra, prerequisites, units, and edge cases

For the non-inert Gaussian component,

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

The oriented integral is nonnegative whether \(\tilde t<t^*\) or \(\tilde t>t^*\). Since \(f(u)\le 1/(s\sqrt{2\pi})\) and the integral of \(|t^*-u|\) between the thresholds is \((t^*-\tilde t)^2/2\), the stated quadratic upper bound follows. Multiplication by \(1-\pi\) is valid because inert decisions have zero value.

The manuscript correctly requires \(\tau_n>0\), \(\pi_n<1\), independent Gaussian observation noise with \(\sigma_n\ge0\), and a finite \(\tilde t\) measurable with respect to pre-execution information. Then \(s_n^2>0\), and the proof is conditional on the pre-execution sigma-field and holds almost surely. A cutoff depending on the current outcome would invalidate the comparison; the numerical cases use fixed constants.

\(\mu,\Delta,H,t,\tilde t,\tau,\sigma,s\) have outcome units. The factor \(\tau^2/s^2\) is dimensionless, \(f\) has inverse-outcome units, and the integral has outcome units. The weight \(w=(1-\pi)\tau^2/(2\sqrt{2\pi}s^3)\) has inverse-outcome units, so \(w(t-c)^2\) has outcome units, matching the weighted-decomposition right side.

- \(\sigma=0\) with \(\tau>0\) is valid: \(s=\tau\), \(t^*=0\), and the same proof applies.
- \(\tau=0\) and per-proposal \(\pi=1\) are outside `prop:app-gap`; the manuscript's other edge-case text covers known increments and all-inert value separately.
- A non-inert Gaussian \(H\) has no atom at a finite threshold, so exact ties have probability zero. A no-op has \(H=\Delta=0\), so a tie at threshold zero has zero value. The new numerical tie check is explicitly labeled as a degenerate convention check outside the \(\tau>0\) proposition.
- For \(0<\mathbb E[w]<\infty\) and finite \(\mathbb E[wt^2]\), the weighted mean and variance exist and the cross term vanishes, giving the stated decomposition. If all weights vanish, the left side is zero for finite \(c\) without defining a weighted mean.

No algebraic, prerequisite, unit, measurability, or manuscript-scope discrepancy was found.

## 4. Resolution of the five prior blockers

### B1 — Resolved: strict frozen tolerance and tiny-variance accuracy

`_close` now computes absolute and relative errors separately and requires both (`r1/c3/threshold_gap_check.py:117-121`). `loss_closed_form` evaluates the difference with stable `_cdf_diff` and `_pdf_diff` helpers rather than subtracting two nearly equal `V` values (`:33-54`, `:71-76`).

For the frozen tiny-variance case:

- closed form: `1.9947114020036725e-25`;
- quadrature: `1.9947114020036723e-25`;
- absolute error: approximately `2.42e-41` against 70-digit truth;
- reported relative error: `1.1509872564239512e-16`;
- frozen limits: `1e-12` absolute and `1e-10` relative.

The dedicated test at `r1/tests/test_threshold_gap_check.py:37-40` checks the relative error and positive tail ratio. The high-precision audit confirms that all other frozen cases also satisfy both legs.

### B2 — Resolved: Monte Carlo-bound criterion reported

`run_case` now computes `mc_bound_ok` and reports both `checks["monte_carlo_bound"]` and `monte_carlo_bound_ok` (`r1/c3/threshold_gap_check.py:131-150`). All powered frozen cases report `true`; underpowered cases are excluded from the MC criteria as prescribed. The focused test explicitly checks the MC-bound result (`r1/tests/test_threshold_gap_check.py:30-34`).

### B3 — Resolved: all-zero-weight limit evaluated

`_weighted_decomposition` now has a real zero-total branch (`r1/c3/threshold_gap_check.py:173-187`). `zero_weight_decomposition` calls it with five zero weights (`:200-201`). The output contains evaluated weights and thresholds, `lhs: 0.0`, `rhs: null`, no weighted mean, and `pass: true`. The focused test checks these values (`r1/tests/test_threshold_gap_check.py:48-57`).

### B4 — Resolved: positive tiny-variance tail ratio retained

`tail_ratio` is now `None` only when quadrature is nonpositive (`r1/c3/threshold_gap_check.py:147`). The tiny-variance case reports `1.00000000000025`, matching its positive bound/loss values.

### B5 — Resolved: inert disagreements exclude inert draws

The reported count is now `count_nonzero((oracle != static) & ~inert)` (`r1/c3/threshold_gap_check.py:114`). The frozen inert case reports `80319`, matching the independent reconstruction with inert \(\Delta=H=0\). The focused test asserts this exact count (`r1/tests/test_threshold_gap_check.py:43-45`).

## 5. Tie, misspecification, and governance checks

- `tie_check` constructs \(\Delta=H=c=t^*=0\), applies the strict `>` convention, and reports both actions tied with zero payoff (`r1/c3/threshold_gap_check.py:204-212`). It is explicitly labeled outside the \(\tau>0\) proposition and is included in `run_all`'s pass condition.
- The discrete and Student-t stresses remain explicitly labeled outside the Gaussian proposition and are not treated as proposition violations.
- The real-data/prospective draft remains `approved: false`, train/dev-only, grouped out-of-fold, locked before held-out read, and authorizes no run.
- The manuscript and worker proof check still identify the coordinator spot check and held-out fitted-proxy evidence as pending. This review accepts the proof/numerical task evidence; it does not close those separate promotion conditions.

## 6. Non-blocking residual observations

These do not fail any frozen case or change the verdict, but are worth recording for future hardening:

- `run_all` aggregates `population["pass"]` and the tie check but not the nested `population["zero_weight"]["pass"]` (`r1/c3/threshold_gap_check.py:239-246`). The zero-weight result is currently computed, reported, tested, and true, so acceptance is unaffected; a future overall-pass aggregation should include it explicitly.
- The MC comparisons retain a `+1e-12` numerical slack in addition to four standard errors (`r1/c3/threshold_gap_check.py:131`, `:137`). It does not affect any current result, but it is slightly more permissive than the literal frozen wording.
- `_cdf_diff` uses direct `ndtr(b)-ndtr(a)` when an interval crosses zero (`:44`). This is adequate for every frozen case, but extremely short unfrozen intervals crossing zero can still lose relative precision. If the module is later used as a general-purpose checker beyond the frozen cases, that branch should be exercised and hardened.

## 7. Focused test and reproduction results

```text
python -m pytest -q -p no:cacheprovider r1/tests/test_threshold_gap_check.py
14 passed in 0.43s

python -m r1.c3.threshold_gap_check \
  --out /tmp/pb-threshold-rereview-known-truth.PS5IOo/known_truth.json \
  --draws 1000000 --seed 20261213
{"cases": 10, "out": "/tmp/pb-threshold-rereview-known-truth.PS5IOo/known_truth.json",
 "pass": true, "population_pass": true}
```

The independent high-precision audit and focused tests confirm that the corrected candidate satisfies the unchanged frozen acceptance criteria. No blocker remains for this review scope.

FINAL VERDICT: ACCEPTED
