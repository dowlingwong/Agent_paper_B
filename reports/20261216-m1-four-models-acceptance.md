# M1 · four models on 181 development rows: two usable, two not · 16 Dec 2026

Compute `f5dd92c71`. Recomputed from the delivered rows with the repository metric (`20261216-m1-four-models-check.py.txt`); the reported means reproduce. Exploratory, zero-shot, uncalibrated, 21 starts. Intervals: bootstrap over starts.

| Model | Status | Total RPS, with edit | Conditional part, with / without edit | Edit contribution, conditional part | Total minus task training mean (0.0213) |
|---|---|---:|---|---|---|
| D3-Ultra | usable | 0.0290 | 0.0269 / 0.0346 | +0.0077 [0.0051, 0.0105], 7 of 7 tasks | +0.0076 [0.0043, 0.0109] |
| D3-Mini | usable | 0.0344 | 0.0330 / 0.0256 | -0.0074 [-0.0104, -0.0039], 0 of 7 | +0.0130 [0.0092, 0.0166] |
| Nemotron 3.5 Lightning | **INVALID readout** | (0.0558) | | | |
| GLiDE-27B | **INVALID inference** | (0.0605) | | | |

**Usable.** Neither model beats the task training mean without calibration. D3-Ultra is the first model here whose forecast over the 11 bins is better with the edit than without, in all seven tasks. Caveat: without an edit it puts 95 % on "no effect", so its conditional forecast there rests on very little mass. The contrast needs a calibrated check before anyone uses it.

**Lightning, invalid.** The prompt lists the categories as 0 to 11, but the readout takes the probabilities of the letters A to L, which the prompt never shows. The fixed prefix is quoted inside the sentence and does not end the prompt. The most likely category is number 8 (the letter I) on all 181 rows. This is a fault of the accepted adapter and of the run; the Coordinator's acceptance of the adapter missed it. No property of the model was measured.

**GLiDE, invalid.** 146 of 181 vectors with the edit are exactly uniform, the other 35 put everything on one category, and the synthetic warm-up was uniform too. That pattern points to a fault in the patched two-card inference. The check of the first five rows only tested that the numbers sum to one.

No number of the two invalid runs enters a table as a model result. The rows stay as evidence.

## Addendum 11:11 CET · GLiDE-27B on CPU: usable

Compute `3a8160d4c`, unpatched BF16 on CPU, 181 of 181 rows, known-answer requests 3 of 3, no uniform or one-hot vector. Recomputed by the Coordinator from the delivered rows. The split two-card run above stays invalid (NaN inside the layers).

| Model | Total RPS, with / without edit | Conditional part, with / without | Edit contribution, conditional | Total minus task training mean |
|---|---|---|---|---|
| GLiDE-27B | 0.0256 / 0.0807 | 0.0251 / 0.0267 | +0.0017 [-0.0005, 0.0037], 6 of 7 tasks | +0.0042 [0.0016, 0.0067] |

GLiDE has the lowest total error of the three usable models, still worse than the task training mean. Its conditional gain from the edit is not resolved. D3-Ultra remains the only model with a resolved one. These are zero-shot, uncalibrated development numbers; no ranking or teacher choice follows from them.

## Addendum 12:11 CET · Lightning-30B: coverage result, line closed

With the repaired readout (compute `b1b4ec025`) the third known-answer request expected category 1 and the model preferred category 10 (0.43 against 0.25). The adapter refused as designed and no development row was scored. Lightning has no valid M1 row. It is reported as "no valid readout", not as a poor forecaster. M1 therefore has three usable large models: D3-Mini, D3-Ultra, GLiDE.

## Addendum 12:40 CET · calibrated table (Local b753323f2), accepted

181 edits, 21 starts, seven tasks weighted equally. One temperature fitted on the other folds. Intervals: bootstrap over starts within task. Every development edit has bin-0 target 0, so calibration removes the no-effect mass and total error equals the conditional part. Recomputed with separate code (`reports/20261216-m1-calibrated-check.py.txt`): same scores and contrasts, intervals equal to about 0.0001.

| Forecast, calibrated | RPS with edit | RPS without edit | With minus without | Minus task training mean |
|---|---:|---:|---|---|
| Task training mean | 0.0187 | | | |
| Released Kev-4B (not recalibrated) | 0.0201 | | | |
| GLiDE-27B | 0.0193 | 0.0208 | -0.0015 [-0.0028, -0.0002] | +0.0007 [-0.0013, 0.0025] |
| D3-Ultra | 0.0195 | 0.0216 | -0.0021 [-0.0033, -0.0008] | +0.0008 [-0.0012, 0.0026] |
| D3-Mini | 0.0258 | 0.0215 | +0.0043 [0.0030, 0.0056] | +0.0072 [0.0055, 0.0089] |

Reading, exploratory: after calibration D3-Ultra and GLiDE use the edit, a little, in 17 of 21 starts each. Neither beats the task training mean. Seeing the edit makes D3-Mini worse. The task-equal weights differ from the pooled means above, so the two tables are not compared cell by cell. Utility is still missing (local -16). One Science reading follows after that. No teacher choice.
