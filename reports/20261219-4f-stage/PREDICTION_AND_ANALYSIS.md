# §4F · frozen prediction and analysis commitment · 19 Dec 2026 (revision 2: complete interpretation table; audit-fit divergence bound; search-run rule pending the pinned executor)

This file is the prediction and analysis artefact for §4F. Its SHA-256 is bound in the PLAN row and in stage record revision 4 **before any scientific exposure**. Every quoted line is copied verbatim from the controlling Science ruling `20261219-b-4f-design-v2`, ACCEPT, request digest `b47c030fd53df56796a633d2fd273897af8170d3cddafcbc0285bb22471c7956`, filed at `reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md`.

## 1 · Directional prediction

> 2. Predict Kev-Decision exceeds Kev-Pred. Retain the locked utility-selected 1e−4 and RPS-selected 3e−5 refits, fitted LADDER and History-only. Match proposer settings, legality, 20-run and 80-call caps and ten common audit seeds per start. Preserve arm-specific information and verification rules.

**Prediction.** Kev-Decision (K: utility-selected refit, at 0.1 and lr 1e−4) has a higher equal-task mean audited terminal gain than Kev-Pred (P: mean-RPS-selected refit, lr 3e−5) on new starts of the seven familiar T0 tasks. The predicted sign of K − P is **positive**.

## 2 · Estimation and interpretation

> 3. Retain descriptive estimation at every feasible N under this N-only revision. The sole primary contrast is the equal-task mean paired Kev-Decision minus Kev-Pred audited terminal gain. Average oriented final-minus-start differences over seeds, divide once by frozen task σ_node and use a two-sided 95% stratified paired t interval with Satterthwaite degrees of freedom. Report its position relative to zero and separately to +0.20, the smallest useful gain. All reference contrasts remain descriptive. No equivalence claim.

The prediction is directional, but the **estimation is descriptive**. It is not designated confirmatory, so there is no superiority test and no equivalence claim.

**Two independent classifications.** The K − P interval is classified **separately** against 0 and against +0.20. Each classification uses the quantised interval endpoints [low, high] that `b4f_analysis._position` reports, with these strict inequalities:

| Threshold | Above | Below | Includes (boundary cases go here) |
|---|---|---|---|
| 0 | low > 0 | high < 0 | low ≤ 0 ≤ high, including low = 0 or high = 0 |
| +0.20 | low > 0.20 | high < 0.20 | low ≤ 0.20 ≤ high, including low = 0.20 or high = 0.20 |

**Combined reading.** Every possible pair of classifications has a fixed reading:

| vs 0 | vs +0.20 | Reading |
|---|---|---|
| above | above | Consistent with the predicted sign, and at or beyond the smallest useful gain. |
| above | includes | Consistent with the predicted sign; whether the gain reaches the useful threshold is undetermined. |
| above | below | Consistent with the predicted sign, but **below the useful threshold**: a positive gain smaller than +0.20. |
| includes | below | Sign not resolved; a useful gain of +0.20 or more is **excluded**. |
| includes | includes | Neither the sign nor usefulness is resolved. |
| below | below | **Contradicts** the predicted sign. |

The pairs "below 0 with above or includes +0.20" and "includes 0 with above +0.20" cannot occur, because 0 < 0.20.

**Divergent search runs: scoring consequences.** *Pending: to be bound verbatim from the deployed campaign executor before resubmission.*

- Compute's code check (-75 addendum 32) found that the rule drafted here earlier is **not implemented in the §4F launch modules**. The search loop runs inside the campaign executor, which the launch binding loads through `arm_executor` and has not yet pinned.
- The draft rule is **withdrawn**. The rule will be stated as the pinned executor actually implements it: divergent and failed runs, caps, incumbent adoption, retries, and the terminal endpoint when no valid incumbent exists. It will be quoted with file:line and its digest in stage record revision 6.
- Until then, no reading of search-run divergence is committed.

**Divergent audit fits: scoring consequences.**
- If any of the ten audit gains for an arm at a start is non-finite, or the arm is not COMPLETE, that arm's endpoint at that start is **invalid**.
- It is recorded with its cause, and there is no replacement seed and no refit.
- Any invalid or missing K or P endpoint makes the primary contrast `MISSING_ENDPOINT`. The planned complete-pair interpretation is then not made, and no primary θ or interval is interpreted.
- The coverage, the missingness by arm and task, and the causes are reported in full. Reference contrasts follow the same rule.

**Always reported.**
- **Reference contrasts.** The five contrasts against L and X are descriptive.
- **Reported per task.** Task-level effects, uncertainty, failures, divergences and actual cost.
- **Agreements and switching.** Agreements and legitimate cap stops are included. If there are zero actionable disagreements, no switching interpretation is made.
- **Resizing.** There is no outcome-dependent resizing.
- **Scope.** No inference to unseen edits or unseen tasks.

## 3 · Analysis code

The analysis code is `r1/c3/b4f_analysis.py`, SHA-256 `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`. It is unchanged from 2e8b31cd5 through 3083cd6b9 to the launch binding d008d6b11.

Scoring is recomputed independently by the Coordinator, without importing that module, before any interpretation.

## 4 · Correction

Coordinator note revision 1 said "no directional prediction … as in design v2". **That was wrong.** It carried over the D.3c ruling, which has no separate directional prediction (R2 item 1), into §4F. Design v2 for §4F predicts K > P. Revision 2 of the note withdraws the sentence, and this file controls.
