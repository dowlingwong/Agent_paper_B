# Independent tier-E R3 review: Paper C Q2 digits E2 real-fork design

| Item | Value |
|---|---|
| Task | `local/20261210-03` |
| Exact R3 candidate tip reviewed | `47325a92f3c623657d96a59ad6d2743646fd1093` |
| Candidate file | `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_20261210.md` |
| Prior reviews preserved | R1 `08dae1178dceadbf017124470a77ab0dbdf75c7c`; R2 `f0cbd1da7411e0c03ff19e13b1334cf27347ecea` |
| Review worktree merge commit | `6dc203f618997f1b8508002297a52aa06410962c` |
| Scope | R3 delta recheck; docs only; no candidate edits, tests, collection, host access, or push |

## Verdict summary

**NOT ACCEPTED.** R3 resolves both R2 major findings and all R2 minor findings. The late-half
Dirichlet-multinomial/Beta-binomial hierarchy is now coherent, the simulation scale is materially
reduced, and the descriptive weights, ESS formulas, claim wording, and zero-variance handling are
correct.

Three new major statistical inconsistencies remain in the calibration/gate specification: the
normal calibration rejects two-sided while the primary rule and size gate are one-sided; Wilson
bounds are applied to continuous half-widths; and the normal approximation is validated only in
four center cells although all 108 cells use it for authorization. These directly affect the
precision/power decision and block acceptance. The remaining findings are minor and non-blocking
individually.

**Data boundary.** R3 used the candidate design, released reports/reviews, repository metadata,
and arithmetic checks. I opened no test/evaluation label, prospective test namespace, live host
seal, credential, or uncommitted payload, and did not repeat raw development-outcome inspection.

## 1. Checks performed

- Merged `local-20261210-03-paperc-q2-design` into the review worktree with `--no-edit`; no conflict.
  The candidate file is byte-identical to exact tip `47325a92f`.
- Confirmed the R3 fix changes only the candidate design file and that, against current main, the
  candidate branch still adds only that file.
- Rechecked all 17 Appendix A source hashes and latest-file-commit labels at base `76533ec88`: all
  match. The task-card SHA-256 remains
  `bb19dd1d12efb7f4e5e663aaa48cf1024a6e2a54f58864fd5ae6190ee7b377a2`.
- Rechecked all 14 document links/fragments: all resolve. `git diff --check` passes.
- Verified the R3 grid arithmetic: 27 measurement cells × 2 sample sizes × 2 eligibility scenarios
  = 108 cells; 50,000 draws per cell = 5,400,000 calibration draws; four validation cells × 2,000
  draws × 9,999 resamples = 79,992,000 bootstrap resamples, about 11.52 billion root values at
  `n = 96/192`. This is materially smaller than R2 and is feasible only with batched/vectorized
  implementation, but it is no longer intrinsically implausible.
- Checked the R3 switch hierarchy against the released late-half count: `n_late = 15` is correct,
  and the Dirichlet-multinomial and Beta-binomial branches now use that denominator consistently.

## 2. R2 findings disposition

| R2 finding | R3 disposition |
|---|---|
| MAJOR-1: wrong late-half denominator and mixed Beta/Dirichlet count hierarchy | **Resolved.** `n_late = 15`; both-direction uses Dirichlet probabilities plus multinomial counts; one-direction uses Beta probability plus binomial count; no-change case defers. |
| MAJOR-2: infeasible/ambiguous draw allocation and no Monte Carlo gate | **Partially resolved.** Draw allocation, 108 cells, Wilson rate gates, generic `n`, and approximation validation are now specified. New gate/approximation errors below block acceptance. |
| MINOR: visit-weighted sensitivity used `p_i` | **Resolved.** It now uses `m_i = 1/p_i`. |
| MINOR: claim omitted feature-complete; ESS undefined; zero-variance edge unclear | **Resolved.** Claim includes feature-complete; both ESS formulas are stated; undefined `t*` handling is explicit. |

## 3. Findings by severity

### MAJOR

#### MAJOR-1 — Normal calibration rejects two-sided while the primary rule and size gate are one-sided

Candidate §10.2 says each calibration draw “rejects two-sided at `|z| > 1.959964`” (lines 340–342),
but the primary directional decision is `L > 0` from the lower bound of a 95% interval (§8), and
the gate is explicitly **one-sided size** `<= 0.025` (line 371).

Under a zero mean, `|z| > 1.959964` has probability about 0.05, not 0.025. It counts both
`L > 0` support and `U < 0` contradiction as rejections. The full-bootstrap validation then
compares “one-sided size” between procedures that use different rejection events. This is an
internal contradiction that will either fail the validation or, if misinterpreted, double the
nominal size.

**Required change:** for the directional primary, calibrate rejection as
`theta_hat - 1.959964 * se_hat > 0`, equivalently `z > 1.959964`. Keep `|z|` only if a separate
two-sided diagnostic is explicitly labeled and excluded from the one-sided size/power gate. The
normal and bootstrap validation must use the same rejection event.

#### MAJOR-2 — Wilson bounds are applied to continuous half-widths

Candidate §10.2 correctly proposes Wilson intervals for rates, but then requires an “upper Wilson
bound” on zero-effect half-width `<= 0.00070` and on changed-subgroup half-width `<= 0.0011`
(lines 368–376). A 95% half-width is a continuous scale parameter, not a binomial proportion.
Wilson intervals do not apply to it, so these gates are not statistically defined.

**Required change:** use a prespecified confidence procedure for the simulated half-width
distribution (for example, a bootstrap or distribution-free interval over the 50,000 simulated
half-widths, or an analytic delta-method interval), with a Monte Carlo error rule. Reserve Wilson
intervals for size, power, coverage, and category proportions. State the half-width summary being
bounded (mean, median, or quantile) and its confidence level.

#### MAJOR-3 — The normal approximation is validated only in center cells but used for all-cell authorization

The full-bootstrap validation covers only the center measurement cell, crossed with E0/E1 and
`n = 96/192` (lines 343–347). The normal approximation is then used for all 108 cells, including
tie mass 0.40, continuation variance multipliers 0.5/2, pairing correlations 0/0.75, and E1
shortfall. Those are precisely the cells where zero inflation, sparse changed-root counts, and
non-normal studentized statistics are most likely to invalidate a normal approximation.

Passing four center validation cells does not establish that the normal calibration preserves
one-sided size, power, coverage, or half-width in the extreme cells that determine the all-cell
gate.

**Required change:** either (a) validate the normal approximation in a prespecified stratified
subset covering the grid extremes and both eligibility scenarios/sample sizes, with the same
size/coverage/power discrepancy rules, or (b) use the exact bootstrap-t calibration for all cells
with a feasible draw/resampling allocation. If any validation cell fails, revise/revalidate or
defer; do not authorize the full grid from center-only evidence.

### MINOR

1. **Draw and unavailable-result wording needs tightening.** “50,000 independent root-level draws
   per cell” should say 50,000 simulated experiments per cell, each with `n_eligible` roots, two
   replicates, and the full score construction. For normal-calibration zero-SE draws, state
   whether coverage and half-width summaries exclude them, count them as failures, or report a
   separate unavailable fraction.

2. **Approximation-validation uncertainty and cost should be explicit.** The 2,000-draw validation
   compares normal and bootstrap estimates with absolute tolerances but gives no Monte Carlo
   uncertainty rule for those differences. The package should also report runtime/memory/batching
   for 5.4 million normal draws and about 80 million full-bootstrap resamples; §12 currently leaves
   simulation cost as an unidentified allowance.

## 4. What remains correct

- The conditional equal-root estimand, agreement-zero score, replicate averaging, comparator,
  N0/default continuation, contradiction/inconclusive rules, and one-primary-family boundary are
  unchanged and correct.
- The five-feature freeze remains implementable from released metadata, with pre-outcome
  completeness and no history-feature leakage.
- The R3 switch-uncertainty hierarchy is now coherent and uses the correct late-half denominator.
- The visit-weighted sensitivity, ESS formulas, feature-complete claim, and bootstrap zero-variance
  handling now address the R2 minors.
- The A/A contract, audit/seal/STOP conditions, source map, released-fork facts, resource arithmetic,
  and no-collection/authorization boundary remain correct.

## 5. Required changes before acceptance

1. Make the normal calibration rejection one-sided to match the primary rule and size/power gate,
   and use the same event in bootstrap validation.
2. Replace Wilson bounds on half-widths with a defined continuous-parameter confidence procedure.
3. Broaden exact-bootstrap validation to cover grid extremes or use exact bootstrap calibration
   throughout the 108-cell grid.
4. Clarify simulated-experiment draw units, unavailable-normal-draw handling, validation Monte
   Carlo uncertainty, and simulation runtime/memory reporting.

The minor findings are non-blocking individually. MAJOR-1 through MAJOR-3 block acceptance because
they directly determine whether the required precision/power authorization is valid.

FINAL VERDICT: NOT ACCEPTED
