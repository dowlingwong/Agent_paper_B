# Paper C · exact controls · stage record v1 (scoring of the frozen discrete grid)

Case 20261217-c-exact-controls-stage-v1. Design: your ruling 20261216-c-theory-exact-design-v1 (ACCEPT). Paper B keeps priority; this stage uses about one CPU minute and no card. No validation value exists.

## 1. What one decision covers

Under R1-BC-STAGE-SCOPE one ACCEPT and one PLAN row `R1-PAPERC-EXACT-CONTROLS` cover: one run of `score` on the complete discrete grid, reading the result, the report with every prespecified endpoint whatever its sign, and publication on research main. Not covered: continuous ToySGD boundaries, refits, continuation collection, Kev or RL training, GPU use.

| Item | Value |
|---|---|
| Grid | 24 bit configurations (3,312 nonterminal rows, 37,904 action rows), 32 ToySGD cells (2,480 sequences); all cells, once |
| Code | research main `119257ded` holds it; `r1/c3/paperc_exact_controls.py` 8f8c33b177e0c3829095d808b6dafd6d8254bcd5448370850cc1c1855105ed6b, `r1/c3/dacbench.py` 1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0 |
| Predictions | `docs/r1/reports/paperc_exact_controls_20261217/prediction.json` 07f0e14fddd4b2afb533fb49481b0ce05da2d8869b293a26f2c325c3032c3686; prediction-only commit 2247f43e6f55bf2a82e1d77a2659e7c4bb29a266, on research main since 17 Dec 08:43 CET, before any validation computation |
| Host | the author's Mac, one process, Python 3.14.5 (bound), exact rational arithmetic |
| Ceiling | 30 CPU-minutes, enforced by the kernel limit; expected below 1 minute (36 development configurations with 120,000 action rows took 2.1 s) |
| Attempts | one, no automatic retry. A refusal by a guard before the first validation cell is no attempt and is reported. A failure after it stops the stage and comes to you |

## 2. Order and guards

1. ACCEPT, then the PLAN row on main. 2. `score` refuses unless the PLAN row stands exactly once in the committed PLAN, the prediction commit is on the project remote and an ancestor of the scoring checkout, and prediction bytes, both code digests, Python version and score schema equal the frozen ones. 3. One output file, created exclusively. 4. Its sha256 is published before anyone reads more than the pass flags. 5. Report and one result verdict.

## 3. What is frozen

As in your design, sections 4 and 5, in `prediction.json`: at least one full-radius OneMax strict conflict and a strictly smaller restricted fraction; positive equal-weight rolling two-step gain over exact greedy; pooled full-radius first-gap share above oracle-first recovery; first-action sets and reversals of all 32 ToySGD cells with strictly fewer errors than always predicting none; LeadingOnes consistency and the identity of D with the summed gaps, where one violation blocks qualification; Q2 localization and Q1 timing with their conditions per task, otherwise withheld. Definitions, pools, weights, ties and triggers stand in the file. Development tuning chose static radius 2 (LeadingOnes), 1 (OneMax) and rates 4/5 and 1/2 (ToySGD).

**One choice that is stricter than your text.** The feature-blind benchmark for bit strings. Your text multiplies the flag probability over all slots with the expected gain. A blind rule that acts on active decisions only, with the same expected number of calls, reaches flagged mass divided by active mass times the gain, which is never less for a positive gain. The stricter one is the criterion; the other is reported next to it. ToySGD has no absorbed slot and is unchanged.

## 4. Exposure

Local searched all remote refs and reports since 15 Dec for the grid values: only design text. No branch, report or test computes a validation cell; tests run development cells only and a planted test makes the full-horizon solver raise during prediction. The one- and two-step ToySGD sets are predictions by formula, as in your section 4.

## 5. Checks

19 module tests pass on main (Coordinator run), among them independent enumeration of small strings, the development fixtures of your section 6, the planted LeadingOnes violation and tampered bindings. The Coordinator rebuilt the prediction document from the code on main: equal. Both parts were read in full by the Coordinator.

## 6. Reading limits

Exact values for these constructed instances. No sampling interval, no extrapolation to live search, no joint claim from partial passes. Paper B does not depend on it.
