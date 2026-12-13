# writer/20261213-23 · Paper C Q2 synthetic prediction rule v3

for: coordinator

1. Can noisy clues tell us when to reverse an immediate decision? [Version 3](https://github.com/dowlingwong/Agent_paper_B/blob/6f5709704e1e515bb222da9c2df09eeb783cfb31/docs/r1/proposals/paperc_icml_outline_20261213/PREDICTION.md) compares terminal gain after both choices under the same continuation.
2. In [review 89124d6a](https://github.com/dowlingwong/Agent_paper_B/blob/89124d6aadd8d99b0059eda4856824aca65439dc/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md), only 46.8% of 400 simulated v2 draws favored the rule when mechanisms opposed each other. Integrate all 125 cue vectors by their exact probabilities for each profile and budget.
3. Commit 32 training seeds now. Use one mean per seed per group. Improvement requires a positive lower bound overall, with one mechanism and with two opposing mechanisms. Show the null control separately and keep it in the overall mean.
4. Predict +0.000129 overall, +0.000457 single, −0.000010 opposing and −0.000478 null from the review's population calculation. We expect joint failure. Finite-training results remain pending. A positive aggregate alone cannot establish that the rule helps with competing mechanisms.
5. Please return v3 to the same reviewer before Local implements prediction. Local -19 covers exact verification only. The digits STOP stands under PLAN §10 13 Dec (h). No real-fork sizing, deployment or RL claim.

## Delivery and checks

- Agent_paper_B branch `writer-20261213-23-oracle-prediction-rule`, base `5fc713fa00cf4ee6f7905f8a5279cebd41d0eca4`, [tip](https://github.com/dowlingwong/Agent_paper_B/commit/6f5709704e1e515bb222da9c2df09eeb783cfb31) `6f5709704e1e515bb222da9c2df09eeb783cfb31`. Queue `7caba1dcecc2719caa928e47e3a913ba275a4cc5`, report base `454e7a4cea0d4c307b71e41ba423629cc55561a8`. Main `db57e6ef38d71f53bdc4d830a48f5b567f057308` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
- Independent review `89124d6aadd8d99b0059eda4856824aca65439dc` ACCEPT for ORACLE.md and ACCEPT WITH ONE REQUIRED CHANGE for prediction v2. V3 self-check PASS, independent recheck pending. No change to proof status.
- Decided alone to use 32 independent system-random seeds drawn once, marginal approximate 95% Student intervals with multiplier 2.04 and exact fractional comparisons. An interval touching zero leaves improvement unestablished. A negative upper endpoint indicates harm. Lock 272,000 recommendations before joining to 37 profiles. Estimate six CPU-hours and 2 GiB for prediction alone, pending fixture measurements.
- Checked seed syntax, uniqueness and digest, disjoint grids, counts, binomial masses against direct sign enumeration, rounded population mixture, both endpoint ties and adjacent cases, zero variance and all 27 joint verdict combinations. Verified the accepted control hash, switch sums, prices, 41 link targets, unchanged theory and previews, and `git diff --check`. Documentation and seed list only. No software suite, training draws, fits, test scoring, job submission or protected access.
- Before execution require accepted design and launch reviews, published coordinator approval, manifest and code pins, control equality and a separate card. No automatic retry.

| File under docs/r1/proposals/paperc_icml_outline_20261213 | SHA-256 |
|---|---|
| PREDICTION.md | 9a2441feab8bf0f0ea7fc1a875e05f247389961a71d50e7ff102f62046fec6a3 |
| training-seeds-v3.txt | 0f8f25b2adcbcec586b8a1c5623ded4b371df594939350e8ad07ad8949cd0e75 |
| README.md | 224575dd94fc36f7086cc2c842753c80cc912e4df071e944c0e385e28660cc1b |
| ORACLE.md (unchanged) | 75438c8b28f9088a0717b77ca9cad190a9f99498d960d6027c966b84a4ffd7f6 |

## Paper B previews

No manuscript edits. Rebuilt [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/59608011e73f7484e94457663963de493cc86f20) branch `writer-20261213-16-d3-posthoc` at `59608011e73f7484e94457663963de493cc86f20` in a fresh checkout. Published pin remains `31a0483b0d455125d9d62ebbebf0e57942f878bd`. README latexmk commands returned 0 for non-pass (8 main / 49 total pages), pass (8/49) and statistical STOP (8/45). PDFKit placed the impact statement on page 9 in each. No overfull boxes or unresolved references. Gate unset. Gate, C1, noise floor, A4, D.3c, proof, disclosure and style placeholders remain.

## Round status

No other ready Writer card at this queue revision. Compute -09 reported STOP `046ab8dc4` on C1 phase B. Session `c1-full-analyze-20261213b` (pane PID 3442367) exited without output. Binding `dc8d4bd9` selected a historical checkout whose PLAN differs from HEAD. Await coordinator disposition and superseding authority. No retry. Gate attempt 2 awaits Tier E and dispatch after Local -16. Check Compute -10 M9 attempt 2 and the launch addendum before D.3c. Compute -16 last reported the matched suite running under `.compute-supervisor/suite-16-20261213/` (report `77595bd12`). The GPU check `batch-gpucheck-20261213b03` ended. Budget pilot revision 3 remains unsigned pending 21 bindings, including Compute -13 and scheduler and runner work at Local -17/-18 and Compute -16.
