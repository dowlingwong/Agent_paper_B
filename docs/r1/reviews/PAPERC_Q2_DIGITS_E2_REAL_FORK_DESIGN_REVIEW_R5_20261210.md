# Independent tier-E R5 review: Paper C Q2 digits E2 real-fork design

| Item | Value |
|---|---|
| Task | `local/20261210-03` |
| Exact R5 candidate tip reviewed | `8ac1ca6d6d509f3e5fe9aca6d7660ef2db06be48` |
| Candidate file | `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_20261210.md` |
| Prior reviews preserved | R1 `08dae1178`; R2 `f0cbd1da7`; R3 `684629215`; R4 `483b967b9` |
| Review worktree merge commit | `1731748e37070e35e4b62935b23266ddcd439a0d` |
| Scope | R5 delta recheck; docs only; no candidate edits, tests, collection, host access, or push |

## Verdict summary

**ACCEPTED WITH MINORS.** R5 resolves both R4 major findings and the R4 runtime/cost minor. The
all-cell approximation check now uses paired experiment-level decisions and simultaneous
confidence intervals instead of raw noisy point differences, and the full-bootstrap cells compare
the exact procedure directly with normal as well as with reduced bootstrap. Runtime, CPU, RSS,
resample, batch, version, and measured-cost acceptance reporting are now required.

No blocking or major findings remain. Three minor specification issues should be corrected in the
freeze/simulation receipt: the Bonferroni family size should match the number of metric intervals,
full-validation pairing should be explicit, and the paired-binary interval implementation should be
spelled out. These minors are non-blocking for design acceptance.

**Data boundary.** R5 used the candidate design, released reports/reviews, repository metadata,
and arithmetic checks. I opened no test/evaluation label, prospective test namespace, live host
seal, credential, or uncommitted payload, and did not repeat raw development-outcome inspection.

## 1. Checks performed

- Merged `local-20261210-03-paperc-q2-design` into the review worktree with `--no-edit`; no conflict.
  The candidate file is byte-identical to exact tip `8ac1ca6d6`.
- Confirmed the R5 fix changes only the candidate design file and that, against current main, the
  candidate branch still adds only that file.
- Rechecked all 17 Appendix A source hashes and latest-file-commit labels at base `76533ec88`: all
  match. The task-card SHA-256 remains
  `bb19dd1d12efb7f4e5e663aaa48cf1024a6e2a54f58864fd5ae6190ee7b377a2`.
- Rechecked all 14 document links/fragments: all resolve. `git diff --check` passes.
- Verified the R5 workload arithmetic: 108 × 1,000 × 999 = 107,892,000 reduced-bootstrap resamples;
  4 × 2,000 × 9,999 = 79,992,000 full-bootstrap resamples; total 187,884,000, consistent with the
  document's “roughly 188 million.”
- Checked the Bonferroni arithmetic. The stated critical value for 108 intervals is about 4.4338.
  For 108 cells × 3 metrics = 324 intervals it is about 4.6650; if the 24 full-validation intervals
  are included in the same family, it is about 4.6797 for 348 intervals.

## 2. R4 findings disposition

| R4 finding | R5 disposition |
|---|---|
| MAJOR-1: noisy 500-experiment raw any-failure validation | **Resolved.** R5 uses 1,000 paired experiments per cell and simultaneous confidence intervals for mean paired differences. |
| MAJOR-2: full validation compared exact only with reduced | **Resolved.** R5 now compares exact directly with normal and also with reduced bootstrap. |
| MINOR: simulation runtime/memory/cost unidentified | **Resolved.** R5 requires wall/CPU time, peak RSS, resample count, batch size, versions, and Coordinator acceptance of measured desk cost. |

## 3. Findings by severity

### BLOCKING

None.

### MAJOR

None.

### MINOR

1. **The Bonferroni denominator should match the stated family.** The all-cell validation has 108
   cells but three intervals per cell (size, coverage, power), hence 324 intervals. Using
   `z_(1 - 0.001/(2*108))` gives about 99.7% joint coverage across those 324 intervals, not 99.9%.
   Use 324 for an all-cell/all-metric family, or explicitly define three 108-interval metric
   families and state the joint error. If the four full cells' normal-versus-full and
   full-versus-reduced comparisons are included in the same family, the count is 348 and the
   critical value is prespecified accordingly. This is a small numerical correction, not a design
   blocker.

2. **Full-validation pairing should be explicit.** The all-cell bullet correctly requires paired
   experiment-level normal/reduced decisions. The full-bootstrap bullet says to use the “same”
   interval but does not explicitly say that normal, reduced, and exact decisions are computed on
   the same 2,000 experiments in each full cell. State that pairing by experiment ID, including
   whether the reduced comparator is reused from the all-cell run or regenerated. Without paired
   decisions, the stated paired-difference interval would not apply.

3. **Spell out the paired-binary interval implementation.** For each experiment, size, coverage,
   and power are binary decisions/indicators, not separate rate estimates. State that the paired
   difference is `I_normal - I_bootstrap`, report discordant-pair counts, and define the normal
   interval as `mean(d) ± z * sd(d)/sqrt(1000)` (or 2,000 for full validation). If discordance is
   sparse, prespecify an exact or Student-t fallback. Also state that coverage is evaluated at zero
   effect. These are implementation clarifications for the simulation receipt.

## 4. What is now correct

- The conditional equal-root estimand, agreement-zero score, comparator, N0/default continuation,
  contradiction/inconclusive rules, and one-primary-family boundary remain correct.
- The five-feature freeze and pre-outcome completeness rule remain implementable and leakage-safe.
- The late-half Dirichlet-multinomial/Beta-binomial switch hierarchy remains coherent with
  `n_late = 15`.
- Directional normal rejection is one-sided while interval coverage is two-sided, and the
  half-width gates use empirical distribution quantiles rather than Wilson bounds.
- The normal approximation is now checked in every cell against reduced bootstrap and in four
  prespecified cells directly against exact 9,999-resample bootstrap.
- The A/A contract, audit/seal/STOP conditions, source map, released facts, resource arithmetic,
  and no-collection/authorization boundary remain correct.

## 5. Required minor cleanup before the freeze/simulation package is accepted

1. Correct or explicitly define the Bonferroni family and critical value.
2. State full-validation experiment pairing and reduced-comparator provenance.
3. Define the paired-binary difference/interval calculation, discordance reporting, sparse-count
   fallback, and zero-effect coverage convention.

These minors are non-blocking for accepting the design for desk-only freeze. They must be resolved
in the exact freeze/simulation package before any sample-size authorization; no collection is
authorized by this review.

FINAL VERDICT: ACCEPTED WITH MINORS

## Final minor-only recheck — `40eb133df756cc69287c1c3cf7736cbe458bff2e`

The final candidate was merged into the review worktree at
`f6e3642ecb54b762a87069cc83333d9ddcf709dc`; the candidate file is byte-identical to the exact
tip above. All three R5 minors are closed:

- The Bonferroni family now contains 348 intervals: 324 all-cell metric intervals plus 24
  prespecified full-validation comparisons, with the matching critical value.
- Full validation explicitly uses the same 2,000 experiment seeds and root rosters for normal,
  reduced, and full estimators in each cell.
- Paired binary differences, discordance reporting, sparse/zero-variance bootstrap fallback,
  zero-effect coverage, and the one-sided size indicator are now defined.

No new blocking, major, or minor issue was found. The fallback percentile interval is governed by
the same 348-interval family-wise rule. All 17 source hashes/commits and 14 links still verify,
`git diff --check` passes, and no tests, collection, host access, push, or test/evaluation read was
performed. This addendum supersedes the R5 minor verdict for the final tip.

FINAL VERDICT: ACCEPTED
