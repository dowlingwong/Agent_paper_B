# Paper C · exact controls · stage record v2 (scoring of the frozen discrete grid)

Case 20261217-c-exact-controls-stage-v2. Supersedes v1 (REVISE, case 20261217-c-exact-controls-stage-v1), which kept the grid, the predictions and the active-only Q2 criterion and named four execution points. Design: 20261216-c-theory-exact-design-v1 (ACCEPT). Paper B keeps priority; this uses about one CPU minute and no card. No validation value exists.

## 1. What one decision covers

Under R1-BC-STAGE-SCOPE one ACCEPT and one PLAN row `R1-PAPERC-EXACT-CONTROLS` cover: one run of `score` on the complete discrete grid, reading the result, the report with every prespecified endpoint whatever its sign, and publication on research main. Not covered: continuous ToySGD boundaries, refits, continuation collection, Kev or RL training, GPU use.

| Item | Value |
|---|---|
| Grid | 24 bit configurations (3,312 nonterminal rows, 37,904 action rows), 32 ToySGD cells (2,480 sequences); all, once |
| Code | research main `bf44ae92017497cbc9ebd517d666fed32def2ad7`; `r1/c3/paperc_exact_controls.py` dde3a0a8c7a6852c4f2c8a0c4721209caf34fd29fd5326aa4eb8c10498f05e3e; `r1/c3/dacbench.py` 1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0, unchanged |
| Predictions | `docs/r1/reports/paperc_exact_controls_20261217/prediction.json` 50a57de12ead339bb181ecd84e569b9eab988064eb01d6d88124048f56ad8bec; prediction-only commit 9a0a70f491cbbe53d244cfa012a5b2eb0b65dc5a, on research main since 17 Dec about 10:10 CET, before any validation computation |
| Difference to the reviewed file 07f0e14f… | two fields: the code digest and the wording of the OneMax benchmark. No predicted value, set, threshold or condition changed |
| Host | the author's Mac, one process, Python 3.14.5 (bound), exact rational arithmetic |
| Ceiling | 30 CPU-minutes, set from outside with `ulimit -t 1800` in the starting shell; `score` refuses without a finite limit of at most 1,800 s. Expected below 1 minute |
| Attempts | one; the receipt file `<out>.attempt.json` is created exclusively before the first validation cell and names prediction, commit, PLAN row and limit |
| Second start | R1-BC-CPU-ADMISSION-RETRY: one, total over all versions, only after a proven environment refusal before the receipt, with zero exposure. It shares the 30 minutes. Any failure after the receipt, the kernel limit included, spends the attempt and comes to you |

## 2. Your four points

1. **Requests, kernel pin, attempts, exposure.** Settled in `RECONCILIATION.md` (an input). The retained request of 15 Dec never had a review or launch; no attempt is used; 30 CPU-minutes remain. ACCEPT, PLAN row, external limit, receipt and the retry rule are bound here.
2. **Disagreement and counts.** A disagreement between kernel and prefix recursion stops scoring (`toy_prefix_recursion_mismatch`) and blocks qualification. Complete counts of configurations, rows, action rows, cells and sequences are enforced, duplicates refused. Planted: one disagreeing kernel call, a missing count, a dropped row, a short sequence count.
3. **Output.** Written in a loop until complete, file and folder synced, read back and compared; the reported digest is that of the bytes on disk. A failure leaves a receipt with code and reason; neither output nor receipt is ever overwritten. Planted: writes of one byte at a time, an occupied output, an existing receipt, a failure after the attempt.
4. **Ties and rolling calls.** Every tied action has its gap, derived from the value tables and the pinned kernel; ToySGD first-action sets likewise. Rolling planner calls are reported from `lookahead_actions`.

Both Q2 benchmarks are reported; active-only is the criterion. It is not called stricter any more: for a negative gain it is not.

## 3. Order and guards

1. ACCEPT, then the PLAN row on main. 2. `score` refuses unless the row stands exactly once in the committed PLAN, the prediction commit is on the project remote and an ancestor of the scoring checkout, and prediction bytes, code digests, Python version and score schema equal the frozen ones. 3. Receipt, one run, one output. 4. Its sha256 is published before anyone reads more than the pass flags. 5. Report and one result verdict.

## 4. Checks

24 module tests pass on main (Coordinator run). The Coordinator read the whole difference and rebuilt the prediction file from the code on main: equal bytes. Tests use development cells and planted cases only; none computes a validation cell.

## 5. Reading limits

Exact values for these constructed instances. No sampling interval, no extrapolation to live search, no joint claim from partial passes. Every adverse finite loss, null and failure is reported. Paper B does not depend on it.
