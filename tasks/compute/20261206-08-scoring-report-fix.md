# compute/20261206-08 — fix the Exp1/Exp2 scoring REPORT.md (text-only; no rerun)

Independent review `review-20261206-qwen4-scoring` @ e86edffa: NOT ACCEPTED @ 2fe01d53 — numbers sound, narrative wrong. On the same branch
`compute-20261206-03-04-scoring`, edit REPORT.md (+ its MANIFEST line) only:
- **B1:** the summary reads the sign backwards. `metrics.rps` is a loss; "A − B" > 0 means A is worse. Correct reading: on the 124-row intersection the
  train-mean distribution has the lowest RPS (0.0231 pooled); Qwen4 0.0280 and Kev-4B 0.0285 are tied; Kev-0.8B 0.0410 is worst; Qwen4 − train_mean
  +0.00485 [0.00319, 0.00642]. On the 181-row roster train mean 0.0213 < Kev-4B 0.0241 < Kev-0.8B 0.0367. No learned forecaster beats train mean.
- **M1:** table and discuss the run/keep decision diagnostic from `decision_diagnostics` (e.g. Qwen4 vs train mean flips 9/124 run and 20/114 keep
  decisions; Kev-4B vs train mean 14/124 and 18/110), as the runbook requires.
- m1 coverage range is 7/16 (breast_w) to 31/38; m2 interpret the start overlap (all 21 dev starts appear only in Kev selection data; the Kev key filter
  removed no extra rows; any bias favours Kev); m3 add a by-task table and note 3 starts per task; m4 label the 181-row check as not pre-registered;
  nits n1–n5 (incl. the −24.8 s is an ordering artefact, not a saving).
Report the new tip; the coordinator routes a delta recheck.
