# Independent tier-E R4 review: Paper C Q2 digits E2 real-fork design

| Item | Value |
|---|---|
| Task | `local/20261210-03` |
| Exact R4 candidate tip reviewed | `e39e9b7ec5b41821932326e5190147e050200f21` |
| Candidate file | `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_20261210.md` |
| Prior reviews preserved | R1 `08dae1178`; R2 `f0cbd1da7`; R3 `684629215` |
| Review worktree merge commit | `368e4a91c409fe715db91d1491b327e95509e7c0` |
| Scope | R4 delta recheck; docs only; no candidate edits, tests, collection, host access, or push |

## Verdict summary

**NOT ACCEPTED.** R4 fixes all three R3 major findings at the wording/design level: directional
normal rejection is now one-sided, half-width gates use empirical distribution quantiles, and
all 108 cells receive reduced-bootstrap validation with four full-bootstrap checks. Simulated
experiment units and unavailable-normal-draw handling are also explicit.

Two new major validation problems remain. The 500-experiment all-cell comparison with an
any-failure rule has a high Monte Carlo false-failure probability, and the full 9,999-resample
validation compares the exact bootstrap to the reduced bootstrap rather than to the normal
calibration that will actually authorize the grid. These issues prevent a reproducible
approximation-acceptance decision. One minor runtime/cost disclosure remains.

**Data boundary.** R4 used the candidate design, released reports/reviews, repository metadata,
and arithmetic checks. I opened no test/evaluation label, prospective test namespace, live host
seal, credential, or uncommitted payload, and did not repeat raw development-outcome inspection.

## 1. Checks performed

- Merged `local-20261210-03-paperc-q2-design` into the review worktree with `--no-edit`; no conflict.
  The candidate file is byte-identical to exact tip `e39e9b7ec`.
- Confirmed the R4 fix changes only the candidate design file and that, against current main, the
  candidate branch still adds only that file.
- Rechecked all 17 Appendix A source hashes and latest-file-commit labels at base `76533ec88`: all
  match. The task-card SHA-256 remains
  `bb19dd1d12efb7f4e5e663aaa48cf1024a6e2a54f58864fd5ae6190ee7b377a2`.
- Rechecked all 14 document links/fragments: all resolve. `git diff --check` passes.
- Verified the R4 workload arithmetic: 5,400,000 normal experiments; 108 × 500 × 999 =
  53,946,000 reduced-bootstrap resamples; 4 × 2,000 × 9,999 = 79,992,000 full-bootstrap resamples;
  133,938,000 bootstrap resamples total, about 19.29 billion root values at an average `n = 144`.
- Calculated the approximate Monte Carlo false-failure probabilities for the 500-experiment
  all-cell validation under independent normal/reduced-bootstrap experiments: about 4.3% for
  size at 0.025, 14.7% for coverage at 0.95, and 23.6% for power at 0.80 when the true difference
  is zero. The 999-resample intervals add further resampling noise.

## 2. R3 findings disposition

| R3 finding | R4 disposition |
|---|---|
| MAJOR-1: two-sided normal rejection vs one-sided primary | **Resolved.** Calibration now rejects only `z > 1.959964`; coverage remains two-sided. |
| MAJOR-2: Wilson bounds on half-widths | **Resolved.** Half-width gates now use empirical medians and 97.5th percentiles. |
| MAJOR-3: center-only normal-approximation validation | **Substantially improved, but not resolved.** All 108 cells now have reduced-bootstrap checks and four cells have full-bootstrap checks; the new validation decision rules have the major defects below. |
| MINOR: draw units/unavailable normal draws | **Resolved.** The candidate now specifies simulated experiments and zero-SE handling. |
| MINOR: validation uncertainty/runtime reporting | **Partially resolved.** Runtime/memory and validation-decision uncertainty remain insufficient; see MAJOR-1 and MINOR-1. |

## 3. Findings by severity

### MAJOR

#### MAJOR-1 — The 500-experiment all-cell validation has a high false-failure probability under its any-failure rule

Candidate §10.2 validates every cell with only 500 independent reduced-bootstrap experiments and
requires absolute normal-versus-reduced differences of at most 0.02 for size/coverage and 0.03 for
power (lines 345–347). Any failed validation rejects the approximation (lines 350–352).

With 500 independent experiments per method, the standard error of a difference in a proportion
`p` is approximately `sqrt(2p(1-p)/500)`. At power 0.80 this is about 0.0253, so a 0.03 tolerance is
only 1.19 standard errors: a correct approximation has roughly a 24% chance of failing the power
check in a single cell. At coverage 0.95 the approximate false-failure probability is 15%, and at
size 0.025 it is 4%. Requiring every one of 108 cells to pass makes at least one noise-driven failure
overwhelmingly likely. Using only 999 bootstrap resamples per experiment adds further tail/interval
Monte Carlo noise. The 2,000-experiment full validation also lacks a Monte Carlo decision rule.

**Required change:** make the validation comparison uncertainty-aware. Options include paired/common
random experiments with a prespecified confidence or equivalence bound on the difference, larger
validation sample sizes, or a combined validation statistic with an explicit multiplicity/error rule.
Account for both experiment-level and 999-resample bootstrap noise. State whether the reduced
bootstrap comparator in the four full cells is reused from the all-cell run or independently
regenerated. Do not use a raw any-failure rule across 108 noisy 500-experiment comparisons.

#### MAJOR-2 — Full-bootstrap validation compares exact versus reduced bootstrap, not normal versus exact

The four full-bootstrap cells run the exact 9,999-resample procedure, but the candidate compares
its size/coverage/power **with the reduced 999-resample bootstrap** (lines 348–352). The normal
calibration is never directly compared with the exact final analysis procedure.

This leaves the approximation that actually authorizes the grid unvalidated against the final
method. By the triangle inequality, normal-versus-reduced differences up to 0.02/0.03 plus
reduced-versus-exact differences up to 0.02/0.03 allow normal-versus-exact discrepancies of 0.04
for size/coverage and 0.06 for power. That can admit a normal grid whose exact-bootstrap size is
far outside the declared gate.

**Required change:** in the four full-bootstrap cells, compare the normal calibration directly with
the exact 9,999-resample bootstrap using a prespecified total error budget for one-sided size,
coverage, and power. A reduced-versus-exact comparison may remain as a diagnostic, but it cannot
substitute for normal-versus-exact validation. If the direct comparison fails, revise/revalidate or
defer.

### MINOR

1. **Simulation runtime/memory/cost remains unidentified.** R4 requires about 133.94 million
   bootstrap resamples in addition to 5.4 million normal experiments. Section 12 still lists
   simulation only as an uncosted allowance. The freeze/simulation package should report expected
   runtime, memory/batching strategy, and identifiable desk-compute cost. This is non-blocking for
   the scientific design but should be closed before the package is accepted.

## 4. What remains correct

- The R4 one-sided normal rejection now matches the directional primary, while two-sided interval
  coverage is correctly kept separate.
- The empirical half-width median/97.5th-percentile gates are defined without misusing Wilson
  intervals, and the >1% unavailable-normal rule is explicit.
- The conditional equal-root estimand, agreement-zero score, comparator, N0/default continuation,
  contradiction/inconclusive rules, and one-primary-family boundary remain correct.
- The late-half Dirichlet-multinomial/Beta-binomial hierarchy remains coherent with `n_late = 15`.
- The five-feature freeze, pre-outcome completeness rule, visit-weighted sensitivity, ESS formulas,
  A/A contract, audit/seal/STOP conditions, source map, released facts, resource arithmetic, and
  no-collection/authorization boundary remain correct.

## 5. Required changes before acceptance

1. Replace the raw 500-experiment any-failure validation rule with an uncertainty-aware,
   multiplicity-aware approximation-acceptance rule that accounts for experiment and bootstrap
   resampling noise.
2. Validate the normal calibration directly against the exact 9,999-resample bootstrap in the
   prespecified full-validation cells, with a total error budget; retain reduced-versus-exact only
   as a diagnostic.
3. Report simulation runtime, memory/batching, and identifiable desk-compute cost in the
   freeze/simulation package.

The minor finding is non-blocking individually. MAJOR-1 and MAJOR-2 block acceptance because they
make the approximation-acceptance decision unstable or misdirected.

FINAL VERDICT: NOT ACCEPTED
