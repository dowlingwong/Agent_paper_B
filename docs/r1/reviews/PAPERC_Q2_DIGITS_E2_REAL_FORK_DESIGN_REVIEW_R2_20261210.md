# Independent tier-E R2 review: Paper C Q2 digits E2 real-fork design

| Item | Value |
|---|---|
| Task | `local/20261210-03` |
| Exact R2 candidate tip reviewed | `8d18e061148cbb039a7debe4e786bb205eb878bb` |
| Fix commit | `d8a89e03b2b081887cb14861cbd245e91aa0457e` |
| Candidate merge parent / current main | `f09d73f19b1470de4467d15b4cf90609a0993201` |
| Candidate file | `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_20261210.md` |
| Prior review preserved | `docs/r1/reviews/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_REVIEW_20261210.md` @ `08dae1178dceadbf017124470a77ab0dbdf75c7c` |
| Review worktree merge commit | `e9e444c96afb78ac2a1a43356383a91f95ddb3c3` |
| Scope | R2 delta recheck; docs only; no candidate edits, tests, collection, host access, or push |

## Verdict summary

**NOT ACCEPTED.** R2 resolves the first review's blocking estimand error, the feature-availability
major finding, and the cited minor wording/source-map issues. The equal-root target is now
coherent, the five-feature freeze is implementable from released selected-point metadata, and
the A/A and bootstrap-t contracts are substantially clearer.

Two new major defects remain in the required Q2 simulation specification. The late-half switch
uncertainty model uses the wrong denominator and mixes incompatible count/probability draws, and
the 12,000-draw by 9,999-resample by 54-cell bootstrap calibration is not specified or costed in a
way that is reproducible and feasible for a desk-only package. These affect the sample-size gate,
so they block acceptance. The remaining findings are minor and non-blocking individually.

**Data boundary.** R2 used the candidate design, released reports/reviews, repository metadata,
and arithmetic checks. I opened no test/evaluation label, prospective test namespace, live host
seal, credential, or uncommitted payload, and did not repeat raw development-outcome inspection.

## 1. Checks performed

- Merged `local-20261210-03-paperc-q2-design` into the review worktree with `--no-edit`. The merge
  completed without conflict. The candidate file in the worktree is byte-identical to exact tip
  `8d18e0611`.
- Confirmed the R2 fix changes only the candidate design file. Against current main `f09d73f19`,
  the candidate branch adds only that design file.
- Rechecked all 17 Appendix A source hashes and latest-file-commit labels at the stated base
  `76533ec88`: all match. The task-card SHA-256 remains
  `bb19dd1d12efb7f4e5e663aaa48cf1024a6e2a54f58864fd5ae6190ee7b377a2`.
- Rechecked all 14 document links/fragments: all resolve. `git diff --check` passes for the R2
  candidate delta.
- Checked the current-main merge: of the cited sources, only `docs/r1/PLAN.md` changed, and the
  change is the unrelated 10 December HPO-REF/A4 section. The governing Paper C rows and runbook
  are unchanged. The source map's historical base pin remains accurate.
- Verified the released record contains 15 late-half development roots (30/48 replicate pairs),
  which is the relevant denominator for a late-half switch-rate uncertainty model.
- Computed the E1 eligibility probability named by the candidate: the one-sided 95%
  Clopper–Pearson lower bound for 24/24 is approximately `0.88265384`.
- Quantified the simulation workload implied by 12,000 draws per cell and 9,999 bootstrap
  resamples across 54 cells: approximately 6.479 billion bootstrap resamples, or 1.244 trillion
  root values at `n = 192`, before also evaluating the 96-root option.

## 2. Prior findings disposition

| R1 finding | R2 disposition |
|---|---|
| BLOCKING-1: equal-root claim conflicted with `w_i = m_i` | **Resolved.** §§1, 3, 7, 8, and the proposed PLAN row now define a conditional equal-root mean over feature-complete roots with `m_i > 0`; `p_i` is metadata; empty roots are reported and not weighted. |
| MAJOR-1: history features unavailable in released metadata | **Resolved.** The rule now uses five available features; `keep_fraction`/`incumbent_age` are removed; fresh feature completeness is decided before point selection and outcomes. |
| MAJOR-2: precision/power gate under-specified | **Partially resolved, but new major defects remain.** Center, 27×2 cells, all-cell gates, oriented effects, and unresolved-variance handling are now stated. The switch-uncertainty hierarchy and simulation workload/gating are not correct or feasible as written; see MAJOR-1/2 below. |
| MINOR: stratum-specific claim conflict | **Resolved.** All stratum/direction results are descriptive and no second family is opened. |
| MINOR: bootstrap-t formula | **Substantially resolved.** The studentized statistic and interval formula are now explicit; a small zero-variance edge case remains under MINOR-2. |
| MINOR: A/A contract too terse | **Resolved.** §7 now specifies distinct roots, same-action restore, RNG positions, parity fields, 12/12, shortfall, and `FIDELITY_STOP`. |
| MINOR: source-map commits/core memo/runbook link | **Resolved.** The two TSV commits are corrected, the core memo is listed, and runbook §§2 and 6 have separate links. |

## 3. Findings by severity

### MAJOR

#### MAJOR-1 — The late-half switch-uncertainty model uses the wrong denominator and an incoherent Beta/Dirichlet hierarchy

Candidate §10.2 defines `k_changed` as the number of changed **late-half** development roots, then
draws the “changed-root count” from
`Beta(k_changed + 1, 24 - k_changed + 1)` (lines 334–335).

There are 15 late-half development roots, not 24. The other nine development roots are early-half
and outside the fresh target. Using `24 - k_changed` therefore treats early roots as late-half
agreements and can materially change the inferred switch rate and power. For example, with eight
changed late-half roots, the stated Beta has mean `8/24`, whereas the late-half Beta would have
mean `8/15`.

There are two additional specification errors in the same paragraph:

- A Beta draw is a probability/proportion, not an integer changed-root count. The simulation must
  then draw a binomial/multinomial count for the eligible fresh roots, or explicitly use the Beta
  draw as a probability in a predictive construction.
- If both directions occur, the candidate separately draws three category shares from a
  Dirichlet containing `k_agreement`, after already drawing changed-root uncertainty from a Beta.
  This mixes two different hierarchies. It also leaves `k_agreement` undefined and does not say
  how Dirichlet shares become finite root counts.

**Required change:** define `n_late` and late-half category counts explicitly, then choose one
coherent model:

1. draw category probabilities from
   `Dirichlet(k_discard_to_keep + 1, k_keep_to_discard + 1, k_agreement + 1)` and then multinomial
   root counts for `n_eligible`; or
2. draw `p_changed ~ Beta(k_changed + 1, n_late - k_changed + 1)`, draw changed-root count
   binomially, and conditional on changed roots draw direction probabilities from a two-category
   Dirichlet followed by a multinomial count.

State how the one-direction case is handled and ensure every count uses the late-half denominator.
This is major because it directly changes the power/sample-size authorization gate.

#### MAJOR-2 — The simulation workload and Monte Carlo gate are not reproducible or feasible as specified

Candidate §10.2 requires a “fixed 12,000-draw Monte Carlo study,” 54 measurement/eligibility cells,
and mirroring of §8's 9,999-resample bootstrap-t interval. It does not say whether 12,000 draws are
per cell or total across all cells.

- If 12,000 draws are **per cell**, the calibration requires about 6.479 billion bootstrap
  resamples, or 1.244 trillion root values at `n = 192`, before also evaluating `n = 96`. That is
  not a credible desk-only simulation plan without an approximation or staged calibration.
- If 12,000 draws are **total**, each of the 54 cells receives only about 222 draws, which is far
  too imprecise for gates at one-sided size 0.025 and power 0.80.

The candidate also requires observed size `<= 0.025`, power `>= 0.80`, and coverage in `[0.94, 0.96]`
in every cell, but gives no Monte Carlo error/tolerance rule. At 12,000 draws, a true size or power
near the boundary can pass or fail by simulation noise. Finally, E0 is worded as “all 192 roots
eligible” even though the same gate must also evaluate the 96-root option; it should say all `n`
roots for the sample size being evaluated.

**Required change:** specify draw allocation, a computationally feasible calibration method, and
Monte Carlo decision rules before the read. For example, use a validated analytic/normal or
reduced-bootstrap calibration for the 54-cell grid and reserve full 9,999-resample bootstrap
validation for a prespecified subset, with an error budget. Define `n` generically for E0/E1 and
state whether gate comparisons use point estimates, confidence bounds, or prespecified tolerances.
The final analysis may still use 9,999 bootstrap resamples; the simulation need not blindly repeat
that cost for every draw and cell.

### MINOR

1. **The descriptive “weighted” switch rate uses the wrong weight for a visit-weighted sensitivity.**
   §8 says “weighted” uses `p_i = 1/m_i` as a visit-weighted sensitivity (lines 266–268). A
   visit-weighted/pooled-point sensitivity should use `1/p_i = m_i`; weighting by `p_i` is
   inverse-visit-weighted. The equal-root primary is unaffected. Either use `m_i` or relabel the
   sensitivity accurately.

2. **A few estimand/interval details remain imprecise.** The opening claim says roots with at least
   one eligible late state but omits “feature-complete,” which §§3/8 include. “Root-level effective
   sample size” is reported without a formula; for the equal-root primary it is `n_eligible`, while
   any visit-weighted sensitivity needs its own definition. If at most 1% of bootstrap resamples
   have zero studentizing variance, the candidate does not say whether infinite/undefined `t*`
   values are omitted or handled otherwise. These do not change the primary target but should be
   fixed in the freeze/analysis receipt.

## 4. What remains correct

- The conditional equal-root estimand is now internally consistent: one uniformly selected point
  per eligible root, equal root weights, `p_i` retained only as design metadata, and empty roots
  reported as shortfall.
- The five-feature vector is available from released selected-point metadata and the pre-outcome
  completeness rule closes the prior leakage/exclusion ambiguity.
- The comparator, N0/default continuation, agreement-zero orientation, replicate averaging,
  contradiction/inconclusive rules, practical-margin language, and one-primary-family boundary
  remain correct.
- The A/A restore gate now carries the required parity and STOP content.
- The source map, task-card hash, links, released-fork facts, and resource arithmetic remain
  correct. The no-collection, Paper B priority, milestone, resource-check, exact-stage review, and
  author-signature requirements are unchanged and compliant with the task/runbook.

## 5. Required changes before acceptance

1. Correct the late-half switch-uncertainty denominator and replace the mixed Beta/Dirichlet count
   language with one explicit, coherent predictive hierarchy.
2. Make the 54-cell simulation computationally feasible and reproducible; specify draw allocation,
   Monte Carlo gate rules, and sample-size-generic eligibility scenarios.
3. Correct or relabel the descriptive `p_i`-weighted switch sensitivity.
4. Align the opening claim with the feature-complete target and define ESS/zero-variance edge
   handling in the freeze/analysis receipt.

The minor findings are non-blocking individually. MAJOR-1 and MAJOR-2 block acceptance because
they directly affect the required precision/power authorization.

FINAL VERDICT: NOT ACCEPTED
