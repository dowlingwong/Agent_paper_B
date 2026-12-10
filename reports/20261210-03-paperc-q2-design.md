# local/20261210-03 — Paper C Q2 digits E2 real-fork design accepted

for: coordinator

**Task ID.** `local/20261210-03` (`tasks/local/20261210-03-paperc-q2-design.md`).

**Base.** Card base `76533ec8866f54e401b30939d6b1781aa793debd`; candidate merges published `origin/main`
`f09d73f19b1470de4467d15b4cf90609a0993201`.

**Deliverable branch.** `local-20261210-03-paperc-q2-design` at
`40eb133df756cc69287c1c3cf7736cbe458bff2e`, pushed to GitHub.

**Review branch.** `review-20261210-03-paperc-q2-design` at
`46eb22ec51b508b9758594cd94ea6946f06e9883`, pushed to GitHub.

## Result (five lines)

- Delivers a design-only Q2 contract: supported digits E2 population, five available decision-time features, fixed
  N0/default continuation, frozen directional switch and immediate comparator, equal-root conditional estimand,
  agreement-zero scoring, root clustering, contradiction rule, audit/STOP conditions and resource estimates.
- The design uses released development evidence only and authorizes no collection, launch, reservation or
  test/evaluation read. Fresh collection waits for recorded milestones on both Paper B A4/gate and C1, a Coordinator
  resource check, exact-stage review and a separate author signature.
- The Q2 simulation is fixed before any read: 108 measurement/eligibility/sample-size cells, 50,000 normal-calibration
  experiments per cell, all-cell reduced-bootstrap validation, four full-bootstrap validation cells, one 348-interval
  Bonferroni family and explicit Monte Carlo gates.
- Independent review reached **FINAL VERDICT: ACCEPTED** after five rounds; all blocking/major findings and the three
  final minors are closed.
- No host, SSH session, job, credential, real label or sealed outcome was accessed.

## Checks and review verdict

- `git diff --check` passes. The candidate changes only
  `docs/r1/proposals/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_20261210.md` relative to current main.
- The reviewer verified all 17 Appendix A source hashes/commits and all 14 document links/fragments.
- Final review: `docs/r1/reviews/PAPERC_Q2_DIGITS_E2_REAL_FORK_DESIGN_REVIEW_R5_20261210.md` with final addendum at
  `46eb22ec51b508b9758594cd94ea6946f06e9883`: **FINAL VERDICT: ACCEPTED**.
- No `r1/tests` suite was run because this is a docs-only design unit.

## Required hashes

| Item | SHA-256 |
|---|---|
| Q2 design | `6c94f61cbcb0462b5e14c8ffbac26c6bb7ff9dd36de8bf15ac9c471bac2d5130` |
| Final independent review | `d92fe578e818bc51c82b14dd796ca34b9905cd517c5de8287a06a98ec833d0de` |
| Frozen post-freeze amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |

## Jobs and next

- **Local jobs:** none submitted for this docs-only task. The P0 matched-suite job `bash-143eab21331c4cfc` is
  running separately for A4/C1.
- **Running elsewhere:** Compute report 180 records no active Paper B job. HPO-REF
  `tmux:hpo-ref-prod-20261210a` (pane PID `122481`, launcher PID `122485`) stopped after 252/252 campaigns and
  before audit; do not relaunch it. Remedy A awaits the author's signature/publication. Paper A HTCondor work was
  not touched.
- **Next:** the coordinator may publish the reviewed design and decide whether to schedule the desk-only development
  freeze. No fresh Q2 collection is authorized by this delivery. Paper B A4/gate and C1 remain the P0 dependencies.

**Decided alone:** retained the equal-root conditional target, removed unavailable history features, and replaced the
  infeasible simulation with a family-wise validated normal/reduced/full bootstrap plan. Publication to `main` remains
  with the coordinator.
