# local/20261217-23 — P0 FIRST · §4F selector: the consistency check refuses a fit for a difference of 1e-11 (tier 2, small)

Compute, first real run on the 27 fits, rc 2, no ranking made or seen:
`STOP: fit report heldout check per_task_rps_calibrated.openml_wdbc differs from heldout predictions: 0.0009957129339624514 != 0.000995712922855975`. Relative difference 1.1e-8, allowed 1e-8 (`_verify_heldout_metrics`).

Suspected cause, to be shown by you, not assumed: `_dist12` renormalises each vector whose sum is off 1 by up to 1e-6; the fit computed its report without that step or in another precision.

1. Find the code that wrote `fit_report.json` and `heldout_predictions.jsonl`. Show the cause on a synthetic vector: same size and direction.
2. Smallest fix in the **check** only. Preferred: recompute the report metric from the numbers as stored, the way the fit did it, with the tolerance unchanged. If precision is the cause, derive the tolerance from the stored digits and the scale of the score, and write the derivation down. Do not pick a number because it lets this case pass.
3. The ranking path stays byte for byte the same in its results: scores, support, ties, renormalisation. Show it with the nine fixtures of -22.
4. Planted: one probability changed by 1e-6 in one row is still refused.

You do not need the real rows. If you think you do, ask for one line from Compute (sum of each vector of that task, no scores). Tests of the selector files, then one matched suite. Report the cause in one sentence, the new commit and the unchanged command for Compute.
