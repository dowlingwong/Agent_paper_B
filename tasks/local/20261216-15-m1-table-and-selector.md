# local/20261216-15 — P0 · one paired M1 table and the selector run on the new fold fits (tier 1 analysis, tier 2 code)

**-13 and -14 ACCEPTED** (a534a04e6, 43bdda293); both are in the merge batch of today. Programs only; Compute runs them on deepthought2, where the rows are. No model choice, no teacher choice.

**A. Selector on the 27 Kev fold fits (§4F, Kev-Pred against Kev-Decision).** Compute's fits (3 folds, learning rates 1e-5, 3e-5, 1e-4, seeds 0 to 2) write `heldout_predictions.jsonl`; example and report: `coord/compute` 3a8160d4c, `reports/20261216-12-kev-fit-f0/`. Build the loader from these files and the fold rows to `selector_ranking.rank_candidates`, with calibrated vectors, the training prior and the history-only forecast as baselines, each fitted on the training roots of the same fold. Refuse a missing fit, a digest that differs from `fit_report.json`, a held-out root that occurs in another role of its fold, and duplicated rows. The frozen specification of `selector_ranking.py` does not change. Report the selected setting per selector, agreement, coverage, and say plainly when both choose the same setting.

**B. M1 table (runbook §4H M1, step 4).** One row set: the 181 development edits, 21 starts.
   - Baselines: task training mean, rule-adjusted prior, LightGBM, base Kev-4B, supervised Kev-4B. Say which vectors exist for exactly these rows, with path and digest; list a missing one as missing.
   - Models: D3-Mini, D3-Ultra, GLiDE (CPU run only), Lightning when its repaired run exists. The invalid runs of `reports/20261216-m1-four-models-acceptance.md` are refused by digest.
   - Unadapted and source-calibrated rows separately. Calibration: one temperature on the 11 effect bins and one shift for bin 0, fitted on the other folds of `folds.json` (whole starts). With and without edit get the same treatment, each with its own fit.
   - Columns: RPS total, no-effect part and conditional part, Brier score, calibration by probability band, execution and keep decisions under the frozen A5 rules, changed decisions against supervised Kev, signed priced utility only where the increment is audited, coverage, latency. Pair by start, then tasks equally; bootstrap over starts within task.
   - The contrast "with minus without edit" for each text model, before and after calibration.

Tests synthetic, with planted cases: a model that ignores the edit, a lucky single seed, a start that leaks into its own calibration. Affected tests only; one matched full suite at the end.

**Note, 12:11 CET.** Lightning has no valid run and gets none (known-answer refusal, compute b1b4ec025). List it as "no valid readout"; do not wait for it.
