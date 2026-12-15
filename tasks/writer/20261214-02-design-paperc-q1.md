# writer/20261214-02 — Design role: Paper C Q1 design v1.0 (whole campaigns; longer horizon vs one-step)
Basis: canon/PAPER_C_PLAN.md §2 (Q1 row), §3 "Q1 and Q3 · Whole campaigns" (fresh paired starts, a tuned static secondary comparator, a strong
budget-aware one-step reference; superiority/equivalence rules), §5 evidence table (no confirmatory real-task result; 96–192 paired roots are costing
scenarios only); the Q2 STOP (a1 ≡ always-keep) and the oracle-worlds readout (computed demonstration only). Produce a design doc on a branch
(docs/r1/proposals/PAPERC_Q1_DESIGN_20261214.md): estimand and primary contrast; eligible controllers and how "strongest eligible" is selected on
development only; fresh paired starts and seed namespace (must not overlap the 83 reserved intervals or the pilot block 6901–6956 / its generator
bounds); budgets/caps; primary metric and margin with a justification (not the 0.002 digits margin by default); a simulation-based power analysis
with the assumptions stated; cost in GPU-h and API calls; STOP rules; what result would falsify the Paper C narrative. No experiment, no protected
read. Report; the coordinator routes a fresh design review.

## 14 Dec ~18:00 — fresh Tier-E design review: REVISE, do not collect (coord/coordinator reports/20261214-paperc-q1-design-review.md)
Do now (v1.1, no author decision needed): (2) a cheap headroom gate (~8–10 GPU-h) BEFORE the 600-root support block, with a pre-declared futility rule,
plus a development futility gate before the test; (3) separate feasibility from power — allow blinded, uncharged re-execution of lost campaigns; SD 0.008
as the central case; report power as power; (4) stronger L eligibility vs a pure threshold shift; (5) collisions defined at the logical key, not raw
32-bit values; (6) pin m implementation, logging versions and seed semantics; (7) confirm audits do not use the search's own validation data;
(8) an outcome→claim table. Write item (1) — primary comparator L vs dev-TUNED S (always-keep in the grid; same contrast for selection and test;
restore rev 2's matched-level guard) — as the proposed primary, clearly marked "pending author amendment of canon §2", with the current comparator
as the alternative. Report; no collection.

## 14 Dec ~20:35 — re-review of v1.1 (a3c3dde4): ACCEPT WITH CHANGES; G1 NO-GO as a Q1 gate now (reports/20261214-paperc-q1-design-review.md)
v1.2 (design text only; no collection): N1 one tolerated missing root can move the mean ~0.005 (>2.5δ) — state that a single loss makes claims
inconclusive or pre-declare tighter bounds; N2 the always-keep stop must also fire when always-keep is within δ/2 of the best rule, and name the redesign
in advance; N3 reword the second stop rule; N4 disclose that tuning S* on the selection roots biases L−S* downward; N5 settle the variance convention.
Add a short "descriptive keep-threshold study" variant of G1 (no Q1 claim) as the only runnable option pending the author.

## 16 Dec ~00:45 — routing change (R1-SCIENTIFIC-AUTHORITY): Q1 design ownership moves to the standing Design role; scientific approval to Science Review;
comparator/scope stay with the author (AUTHOR.md item still open). Writer: no further Q1 design edits unless asked.
