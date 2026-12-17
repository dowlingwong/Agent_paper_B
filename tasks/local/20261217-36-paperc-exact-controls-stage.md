# local/20261217-36 — P1 · Paper C exact controls: program and frozen predictions, no validation value (tier 2, after -33)

Why now: question 3 ("can critical decisions be identified before acting") has no evidence at all, and this is the cheapest first piece: exact arithmetic, one CPU core, no model. It never goes ahead of a Paper B card.

Design: `reports/20261216-paperc-theory-design-ruling.md`, sections 4 and 5, ACCEPT (case 20261216-c-theory-exact-design-v1). Follow it; change no grid, trigger, weight, tie rule or prediction. Kernels: the accepted ones on main (`r1/c3/dacbench.py`).

1. One program, exact rationals, two separate commands:
   - `predict`: writes the frozen predictions and bindings (grid keys, weights, formulas, triggers, ties, baselines tuned on the development grids only). It must not contain a path that solves a validation cell; show this with a test that makes the validation solver raise.
   - `score`: refuses without the published prediction commit (full SHA, file digest, commit contained in the project remote) and without a PLAN row. It then computes the whole grid once and reports every endpoint of sections 4 and 5, the failed ones too.
2. Test on development cells only: the fixtures of -05, and the identity D = summed occupancy-weighted gaps for every policy, exactly. Small strings (n ≤ 6) against independent enumeration. LeadingOnes: greedy never loses; OneMax: the known reversal appears.
3. Time on development cells, extrapolate to 37,904 action rows and 2,480 ToySGD sequences; compare with the planning ceilings of 10 and 30 CPU minutes.
4. Update your exposure audit of -05 to today: has any validation cell been computed in any branch or report since?

**Do not compute a validation cell, not even to test.** Report: predictions file and digest, tests, time, exposure answer. I then write one stage record for Science. One affected-test run and one full suite at the end.

## First, ten minutes: the exposure map must rest on the labelled rows (Coordinator, 17 Dec)

-33 ACCEPTED and on research main `9d2602c1c` (with -29; 160 §4A tests on the merge, your 9 TASL failures are the sandbox). One point on the map: of the 5,055 rows only **2,141 carry a label**. A5 was fitted, stopped and calibrated on labelled rows; the other 2,914 were proposals without an outcome. A map over all rows calls an edit "seen" that A5 never learned from. So:

- Build a second map with the unchanged builder from the 2,141 rows named in `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/card35-keys-only/labelled_proposal_ids.txt` (sha256 33b7892532a5939341e3d9e04c141576da8d4858a0cc7567041ae8de47469552; ids only; train 1,443, dev 698). **This is the primary map.** Keep the 5,055 map as a named secondary one ("proposed before, never labelled").
- Freeze record for both; unique keys of each. Nothing else changes.
