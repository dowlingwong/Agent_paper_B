# Paper B · development reading of L1 (fold selector) and M1 (models on common edits)

Case 20261217-b-l1-m1-development-reading-v1. Exploratory, development data only. No campaign, no test read, no policy chosen yet. Prepared by the Coordinator, 17 Dec 2026.

## 1. What ran

**L1, runbook §4F.** Three learning rates × three seeds × three folds = 27 fits of one Kev (4B base, same recipe). 72 starts, nine per task, eight tasks; folds hold out whole starts. Two selectors read the same predictions: Kev-Pred takes the lowest RPS, Kev-Decision the highest one-step utility at price 0.1 noise units per run. Frozen spec in the program. Result file `attempt-03.json`, sha256 3d50bb077558ee129c5e1eac019f2c809385dea92282a2881159a7dda6800921 (compute 62d73b3cf), code 48570821f. Attempts 01 and 02 stopped at a precision check before any ranking (float32 in the fit, float64 in the check); fixed without a change to ranking or tolerance.

**M1, runbook §4H.** Four zero-shot models on 181 development edits of 21 starts, with and without the edit, against the task training mean and released Kev. Files: `m1-four-models-acceptance`, `m1-utility CHECK`. Nemotron Lightning has no valid readout and is a coverage result.

## 2. L1 as the program reports it

Rows equal within start, starts within task, eight tasks equal. 2,141 labelled edits. My own code (`recompute.py.txt`) gives the same six scores.

| Setting | Utility (rank) | RPS (rank) |
|---|---|---|
| 1e-4 | 0.2634 (1) | 0.00924 (2) |
| 3e-5 | 0.2621 (2) | 0.00918 (1) |
| 1e-5 | 0.2484 (3) | 0.01175 (3) |

The selectors choose different settings, and the difference is not resolved in either measure: utility 1e-4 minus 3e-5 = +0.0013 [−0.0028, 0.0060], RPS −0.00006 [−0.0005, 0.0005]. Kev-Pred agrees with its overall choice in one of three folds. The two policies act differently in 1,353 of 6,423 decisions (2,141 × 3 seeds), at a mean value of +0.004 per changed decision. 1e-5 is worse in both.

## 3. Repeated edits (found by the Coordinator after the ranking was known)

Starts are disjoint between folds. Edits are not. All starts of a task share the baseline configuration, and the audited label depends on task, configuration and edit only. The 2,141 rows hold 1,101 distinct combinations; 306 of them occur in more than one start, always with the identical label. So **1,201 of 2,141 held-out rows (56 %) have the same edit, the same configuration and the same label in the training part of their fold.** A lookup table with the history-only forecast for the rest beats Kev in both measures: utility +0.028 [0.016, 0.038], RPS 0.0053 against 0.0092.

The registered gate excluded cross-instance repeats of edits seen in training or development (manuscript, gate appendix), so its result does not have this problem. The fold selector did not exclude them; neither runbook nor L1 audit asked for it. Two descriptive splits with my code, same scoring, all 72 starts still present:

| Rows | Kev 1e-4 utility | minus history-only | minus run all | minus Kev 3e-5 | RPS Kev 3e-5 / history / prior | RPS Kev 3e-5 minus history |
|---|---|---|---|---|---|---|
| all 2,141 | +0.2634 | +0.0277 [0.0141, 0.0420] | +0.0341 [0.0174, 0.0517] | +0.0013 [−0.0028, 0.0060] | 0.0092 / 0.0218 / 0.0249 | −0.0126 [−0.0135, −0.0118] |
| repeats excluded, 940 | −0.0590 [−0.0833, −0.0382] | +0.0127 [−0.0074, 0.0280] | +0.0160 [−0.0076, 0.0378] | −0.0007 [−0.0083, 0.0095] | 0.0115 / 0.0163 / 0.0178 | −0.0047 [−0.0062, −0.0032] |
| edit never seen for the task, 535 | −0.0556 [−0.0757, −0.0347] | +0.0224 [0.0101, 0.0352] | +0.0222 [0.0097, 0.0358] | −0.0022 [−0.0076, 0.0037] | 0.0102 / 0.0126 / 0.0142 | −0.0024 [−0.0044, −0.0000] |

"Run all" executes every edit and keeps a measured improvement. Skipping everything has utility 0. With repeats excluded, a perfect screen with the measured keep rule would give +0.024. The positive utility of the full set comes from large early edits in digits and tabular; on the six OpenML tasks together Kev 1e-4 has −0.059 on all rows.

Intervals: bootstrap over starts within task, conditional on fits, not adjusted for the number of comparisons. Both splits were made after the ranking was seen. The third one is a subset of the second.

## 4. M1 in three lines

After calibration GLiDE and D3-Ultra forecast slightly better with the edit than without (−0.0015 [−0.0028, −0.0002] and −0.0021 [−0.0033, −0.0008]); D3-Mini forecasts worse with it. None beats the task training mean. No model has positive utility at price 0.1; supervised Kev −0.066, D3-Ultra −0.038, GLiDE −0.057, skip all 0. These 181 edits were used in earlier selection. I have not counted repeats in this set.

## 5. What I ask

1. Which statements do L1 and M1 support, with which limits, and which must not be made? Proposed, for correction: *"On held-out starts Kev forecasts new edits better than a history-only model. At price 0.1 this did not give a resolved gain in one-step decisions once repeated edits were excluded, and choosing the model by forecast error or by decision value made no resolved difference."*
2. Is the Kev-Pred against Kev-Decision deployment (§4F P1) worth running? My proposal: no. The setting differs, the measurable value does not, and the runbook asks to document and skip a redundant contrast.
3. Which row set is primary in the paper for L1? My proposal: repeats excluded as primary, all rows beside it, both labelled as chosen after the ranking.
4. §4A: the pilot uses new starts of the same seven tasks, so F may meet edits with a label in its training data, and X cannot use that. Audit seeds are new, no outcome is leaked. My proposal: no change to the pilot; state in the confirmation that F − X is the value on known tasks, and fix before its launch a descriptive split of F − X decisions by repeated and new edits. Is that sufficient?
