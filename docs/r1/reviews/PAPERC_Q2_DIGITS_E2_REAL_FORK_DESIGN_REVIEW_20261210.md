# Independent tier-E review: Paper C Q2 digits E2 real-fork design

| Item | Value |
|---|---|
| Task | `local/20261210-03` |
| Candidate branch | `origin/local-20261210-03-paperc-q2-design` |
| Reviewed tip | `43707be376173fa668ccd10901296ebefdf5ce61` |
| Candidate base / parent | `76533ec8866f54e401b30939d6b1781aa793debd` |
| Review branch | `review-20261210-03-paperc-q2-design` |
| Candidate file | `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_20261210.md` |
| Reviewer | fresh independent tier-E reviewer |
| Scope | design-only; no candidate edits, no collection, no host access, no push |

## Verdict summary

**NOT ACCEPTED.** There is one blocking estimand error and two major design gaps. The
candidate correctly fixes the immediate comparator, N0/default continuation, agreement-zero
orientation, root clustering, contradiction rule, and no-collection/authorization boundary.
However, its primary target and selection weights contradict each other, two required freeze
features are not recoverable from the released repository metadata, and the precision/power
authorization rule is not yet reproducible. The minor findings below are non-blocking
individually; the blocking and major findings prevent acceptance.

**Data-boundary disclosure.** I opened no test/evaluation label, prospective test namespace,
live host seal, credential, or uncommitted payload. I read the released development reports and
reviews named in the candidate. While checking feature implementability and released-fork
facts, I also inspected committed released-development capture metadata (`point.json`, one
`rep-*-pair.json`, one `audit_join.json`, and `paired_readout.json`) and recomputed development
aggregates. Those are released development validation records, not test/evaluation data. No
fresh collection or host access occurred.

## 1. Checks performed

- Read the coordinator task card at `926be7e6473fd76a2779c638fe0d561943cecf63`; the current
  `origin/coord/coordinator` copy is byte-identical. Its SHA-256 is
  `bb19dd1d12efb7f4e5e663aaa48cf1024a6e2a54f58864fd5ae6190ee7b377a2`, as stated.
- Read `canon/PAPER_C_PLAN.md` §3/§5, `canon/README.md`, the Design and Local Worker
  `SOUL.md` files, runbook §2/§6, and the governing Paper C rows in `docs/r1/PLAN.md`.
- Verified the review worktree is clean at the requested tip and that the candidate diff from
  its parent adds only the candidate design file. `git diff --check` passes. A merge-tree
  check against current `origin/main` (`346562a0ab2d632ec1134f906b848732b2ada9e6`) has no
  conflict; current `main` has advanced since the candidate's explicit pinned base.
- Recomputed every Appendix A SHA-256 and every stated “latest file commit” at base
  `76533ec88`. All 16 listed file hashes match. Two file-commit labels do not; see MINOR-2.
- Verified the task-card GitHub link target exists at its pinned commit. All 13 document links
  and fragments resolve. The runbook link label is imprecise; see MINOR-2.
- Verified `d5892031942b29b5b36e84011f6f3b2b29152466`, `90af5eba…`, and `03f9b247…` are
  ancestors of the pinned base. The harness commit `a3fedbbd…` is absent from this repository,
  consistent with the candidate's separate-repository qualification.
- Recomputed the released fork counts and descriptive quantities: 24 roots, 48 replicate
  pairs, 30 late-half pairs, strata 28/18/2/0, one natural keep, 10 terminal ties, 12 immediate
  ties, 15 reference candidate/incumbent ties, zero missing pairs, zero cursor divergence,
  and the reported means/variances. The candidate's released-fact table is accurate.
- Checked the cited center rows of `power.tsv`: 96 roots give median zero-effect half-width
  about 0.00065 and superiority power 0.848 at +0.001; 192 roots give about 0.00046 and 0.989.
  The candidate correctly says this is a different-endpoint proxy, not Q2 power certification.
- Recomputed every resource-table entry. The scaled calls, CPU executions, audit executions,
  CPU-core hours, held L40S-hours, contingency, and stress ceilings are arithmetically correct.
- Audited whether the seven proposed freeze features can be extracted from released repository
  metadata. This check found the major availability gap in MAJOR-1.
- No test suite was run: the candidate is a documentation-only design unit.

## 2. Findings by severity

### BLOCKING

#### BLOCKING-1 — The stated equal-root estimand and the `m_i` selection weights are mathematically inconsistent

Candidate §7 selects one late-half point uniformly within each root and sets
`p_i = 1/m_i`, `w_i = m_i` (lines 200–204). Candidate §8 then calls
`sum_i w_i s_i / sum_i w_i` an “equal-root mean” and says the inverse selection weights
prevent roots with more eligible points from dominating (lines 231–240).

Those statements cannot all be true. Conditional on a root having `m_i > 0`, one uniformly
selected point per root gives a root-level estimate of that root's eligible-state mean. An
**equal-root** mean must weight those root estimates equally (or by inverse root-sampling
probabilities if roots themselves are sampled). Multiplying by `m_i` instead estimates a
**pooled point/visit-weighted** mean and gives more influence to roots with more eligible
points. It is the appropriate Horvitz–Thompson weighting for a pooled eligible-state target,
not for an equal-root target.

The discrepancy also affects empty roots. The formula conditions on `m_i > 0`, so it is not a
mean over the entire fixed 192-root cohort unless a separate rule defines the target for
empty roots. The opening claim (“supported late-budget digits E2 population”), §3's
“state-visitation target,” §8's “equal-root mean,” and the proposed PLAN row must name the
same target.

**Required change:** choose one target before freeze:

1. **Equal-root target:** define the target as the mean over feature-complete fresh roots with
   `m_i > 0` (or separately define empty-root handling), use equal root weights after uniform
   within-root point selection, and retain `p_i`/`m_i` as design metadata; or
2. **Pooled eligible-state target:** retain `w_i = m_i`, but explicitly define a pooled
   point/visit-weighted target under the reference behavior and remove all “equal-root” and
   “prevents domination” language.

Then align §§1, 3, 7, 8, 10, and the proposed PLAN row. This is blocking because it changes the
primary estimand, the claim, the simulation target, and the interpretation of every interval.

### MAJOR

#### MAJOR-1 — Two required freeze features are not available in the released repository metadata

Candidate §4 requires `keep_fraction` and `incumbent_age`, and §6.2/§13.2 say Local will extract
all seven features from the 24 released development roots. The released selected-point
`point.json` metadata contains the forecast, remaining run/call counters, trial index,
candidate/incumbent measurements, and the selected point's reference action. It does not
contain the prefix keep count or last-keep position. The released reference captures contain
`eligibility.json` and `charges.jsonl`, not the reference action history. The accepted fork
review also records that 7,211 sealed files are not in Git.

Thus `keep_fraction` and `incumbent_age` cannot be derived from the released repository
metadata for roots 54072–54095 without an additional metadata release or a new run. That
conflicts with the task's released-development-only, no-collection boundary and makes the
proposed desk-only freeze unimplementable as written. The future live extractor can compute
these fields, but that does not solve the development freeze.

**Required change:** either (a) identify and hash a released, authorized source containing the
prefix action history for all 24 roots and prove it is desk-accessible, or (b) remove/replace the
two unavailable features with fields actually present in released metadata. Also define the
no-prior-keep value of `incumbent_age` and the exact trial denominator for `keep_fraction`.
For the fresh stage, require feature completeness to be decided before point selection and
before any fork outcome; missing pre-action features must be roster/coverage failures, not a
post-outcome analysis exclusion.

#### MAJOR-2 — The Q2 precision/power authorization rule does not prespecify its gating scenarios or uncertainty inputs

Candidate §10.2 gives useful sensitivity axes and targets, but it does not define:

- which cell is the “center scenario” (the cited support design uses tie mass 10/48,
  continuation multiplier 1, pairing 0.50, but the candidate should say so);
- whether size, coverage, and power must pass in every sensitivity cell, the center only, or a
  named worst-case cell;
- how uncertainty in the frozen development switch rate enters the power calculation;
- what root-eligibility/shortfall distribution is assumed, given that the released 24-root
  record had no shortfall and uniform eligibility;
- that the +0.001 conditional changed-decision benefit is oriented toward the predicted action;
- how unresolved studentizing variance is counted in the simulation (it should count as no
  rejection, consistent with §8).

Without these choices, two analysts can obtain different 96/192-root authorization decisions
from the same freeze receipt. The candidate is right to require a Q2-specific simulation, but
the simulation read needs a reproducible gate.

**Required change:** prespecify the center and all gating cells, the switch-rate uncertainty
method, eligibility/shortfall assumptions and stress cases, the oriented conditional effect,
and the unresolved-variance rule before the simulation is run. Report all cells; do not select
a favorable cell after reading.

### MINOR

1. **Stratum-specific claim wording conflicts with the one-family analysis rule.** §3.2 says a
   stratum-specific directional statement is allowed with at least 30 changed roots, while §8
   says stratum/direction intervals are descriptive and open no additional confirmatory tests,
   and §9 withholds localized claims below 30 changed roots. Make all stratum/direction results
   descriptive, or define a separate powered family and authorization. The 30-root floor alone
   is not a power calculation.

2. **Source-map metadata errors and one citation omission.** The SHA-256 values for
   `support.tsv` and `power.tsv` are correct, but their latest changing commit at the pinned base
   is `dc786942ecc95e67db24fcafc622c5f6c0922e7a`, not `3fe3b4a063fc445332c1ab6cfc9a3f8fed73277e`.
   The cited core decision memo is missing from Appendix A; at the pinned base its file commit is
   `ddecdbf220a93ff64c1d90697a3d588bb8bdfbf4` and SHA-256 is
   `377e069bba6f6e5f683ba9e1739a330c79444f4720011d85905d4454b16ef95e`.
   The “Runbook §2/§6” link points only to the §2 anchor; split the links or point to §6.

3. **The bootstrap-t procedure needs its exact formula and weighted standard error.** State
   the studentized statistic, the original and resampled weighted SEs, the quantile rule, the
   within-subgroup weight renormalization, and the treatment of unavailable intervals. The
   current prose names the method but leaves implementation choices open.

4. **The future A/A contract is too terse for a restore gate.** Carry forward the released
   parity definition explicitly: selected-point rule, same-action restore from the same
   snapshot/RNG positions, edit/action/keep/budget/next-incumbent sequence, bitwise key-metric
   parity, 12 distinct roots, shortfall behavior, and `FIDELITY_STOP` disposition. The candidate
   correctly leaves execution to a later signed stage, but the signed package must bind these
   details rather than rely on “stepwise matches.”

## 3. What the candidate gets right

- The claim is explicitly directional and separate from Q1, equivalence, early-half, natural
  support/OPE, and other continuations.
- The comparator is correctly frozen as keep iff `m_hat > 0`, with tie discard.
- The fixed continuation is correctly N0/default `default/v1`, with matched proposer/worker
  streams, common final selection, and two predeclared replicates.
- The decision-time feature definitions are pre-action in intent, exclude root ID/seed and
  future outcomes, and require forecast/conversion/comparison-scale hashes.
- The proposed one-split tree is deterministic, low-capacity, frozen before fresh outcomes, and
  has a sensible no-switch/one-direction/eight-changed-late-root development stop.
- Agreements are correctly scored zero and retained in the overall denominator; replicates are
  averaged within root before root-level resampling.
- `U < 0` contradicts, an interval spanning zero is inconclusive, no changed roots is not
  evidence of sufficiency, and protocol/integrity STOPs suspend pooled inference.
- The practical-margin language does not claim equivalence from an interval inside ±0.002.
- Audit reuse, ten finite scores, selection replay, branch joins, charge continuity, seal
  coverage, immutable analysis code, and no-resume behavior are all specified at the right level
  for a design handoff.
- The resource arithmetic is correct and explicitly separates measured-like, stress, audit-only,
  and uncosted items. No unsupported dollar estimate is invented.
- The no-collection boundary, Paper B priority, A4/gate and C1 milestone requirements,
  Coordinator resource check, exact-stage review, and separate author signature match the task
  card and runbook.

## 4. Unsupported inference from the released fork result

No material effect-sign inference is unsupported. The candidate correctly treats the released
means and variances as descriptive development feasibility, does not infer a Q2 effect from
noisy per-fork signs, does not equate reference action with forecast sign, and does not claim
natural support for the sparse early-keep cell. The late-half restriction is prospective for the
future fresh stage and is justified by support/coverage rather than by deleting unfavorable
outcomes.

The unsupported step is operational rather than scientific: the candidate assumes the released
selected-point metadata is sufficient to construct history features. It is not; see MAJOR-1.

## 5. Required changes before acceptance

1. Resolve BLOCKING-1 by choosing and consistently naming the primary target, then correct the
   weights, empty-root handling, claim, simulation target, and PLAN wording.
2. Resolve MAJOR-1 by providing a hashed released source for prefix action history or by changing
   the feature set; define exact counter semantics and pre-outcome feature-completeness rules.
3. Resolve MAJOR-2 by fixing the simulation center/gating cells and all uncertainty/shortfall
   inputs before any simulation read or sample-size authorization.
4. Resolve the stratum-claim conflict and specify the bootstrap-t implementation.
5. Correct the two file-commit labels, add the core memo to Appendix A, and fix the runbook link.

## 6. Conditions for any later signed fresh-collection stage

These are not authorized by this review. In addition to the candidate's existing milestone,
resource-check, review, and signature requirements, the later exact package must bind:

- the accepted freeze receipt and Q2 simulation, including the final target/weights and frozen
  split/actions;
- exact root, proposer, worker, replicate, A/A-selection, and validation-audit seed manifests,
  with collision checks against all development, D.3, and prospective test namespaces;
- exact runner/harness/model/runtime pins, hardware layout, host admission, Paper B-safe window,
  hard call/CPU/device-hour caps, retry and transport-attempt policy, and preflight;
- the full A/A parity contract and shortfall/STOP behavior;
- the output schema, join keys, seal manifest/coverage check, partial-seal and STOP procedure,
  infrastructure-loss handling, and prohibition on resuming an old attempt;
- the immutable scoring/analysis commit and the exact note, release, publication, and author
  reporting steps covered by `R1-STAGE-APPROVAL`.

The minor findings are non-blocking individually. Acceptance is blocked by BLOCKING-1 and the
two major findings above.

FINAL VERDICT: NOT ACCEPTED
