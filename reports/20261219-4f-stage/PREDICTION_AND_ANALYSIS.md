# §4F · frozen prediction and analysis commitment · 19 Dec 2026

This file is the prediction and analysis artefact for §4F. Its SHA-256 is bound in the PLAN row and in stage record revision 4 **before any scientific exposure**. Every quoted line is copied verbatim from the controlling Science ruling `20261219-b-4f-design-v2`, ACCEPT, request digest `b47c030fd53df56796a633d2fd273897af8170d3cddafcbc0285bb22471c7956`, filed at `reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md`.

## 1 · Directional prediction

> 2. Predict Kev-Decision exceeds Kev-Pred. Retain the locked utility-selected 1e−4 and RPS-selected 3e−5 refits, fitted LADDER and History-only. Match proposer settings, legality, 20-run and 80-call caps and ten common audit seeds per start. Preserve arm-specific information and verification rules.

**Prediction.** Kev-Decision (K: utility-selected refit, at 0.1 and lr 1e−4) has a higher equal-task mean audited terminal gain than Kev-Pred (P: mean-RPS-selected refit, lr 3e−5) on new starts of the seven familiar T0 tasks. The predicted sign of K − P is **positive**.

## 2 · Estimation and interpretation

> 3. Retain descriptive estimation at every feasible N under this N-only revision. The sole primary contrast is the equal-task mean paired Kev-Decision minus Kev-Pred audited terminal gain. Average oriented final-minus-start differences over seeds, divide once by frozen task σ_node and use a two-sided 95% stratified paired t interval with Satterthwaite degrees of freedom. Report its position relative to zero and separately to +0.20, the smallest useful gain. All reference contrasts remain descriptive. No equivalence claim.

The prediction is directional, but the **estimation is descriptive**. It is not designated confirmatory, so there is no superiority test and no equivalence claim. Design v2 says a confirmatory designation would need explicit prospective designation; none is made. The interpretation rules are fixed now:

| Two-sided 95% interval for K − P (σ-scaled) | Reading |
|---|---|
| Wholly above +0.20 | Consistent with the prediction, at least at the smallest useful gain. |
| Wholly above 0, but including +0.20 | Consistent with the prediction in sign; usefulness undetermined. |
| Includes 0 | Not resolved by this pilot. Neither support for the prediction nor evidence against it. |
| Wholly below 0 | Contradicts the prediction. |

- **Reference contrasts.** The five contrasts against L and X are descriptive.
- **Reported per task.** Task-level effects, uncertainty, failures, divergences and actual cost.
- **Agreements and switching.** Agreements and legitimate cap stops are included. If there are zero actionable disagreements, no switching interpretation is made.
- **Missing or invalid endpoints.** These block the complete-pair interpretation. There is no replacement and no outcome-dependent resizing.
- **Scope.** No inference to unseen edits or unseen tasks.

## 3 · Analysis code

The analysis code is `r1/c3/b4f_analysis.py`, SHA-256 `206a608184d1a07adc157248b6603e36e41f4c4da50070c61860009e21b0488f`. It is unchanged from 2e8b31cd5 through 3083cd6b9 to the launch binding d008d6b11.

Scoring is recomputed independently by the Coordinator, without importing that module, before any interpretation.

## 4 · Correction

Coordinator note revision 1 said "no directional prediction … as in design v2". **That was wrong.** It carried over the D.3c ruling, which has no separate directional prediction (R2 item 1), into §4F. Design v2 for §4F predicts K > P. Revision 2 of the note withdraws the sentence, and this file controls.
