# local/20261217-33 — three-arm confirmation: two-arm gaps and three defects of the analysis (tier 2)

Priority P0, after -32. Base: `3c7628f38f496c9a232c00dc7ded72be15a2a25e` (branch `coord-20261217-36-a4-v5-code`, merge candidate for `main`; it holds -27 and the fixes for your -32 findings). No run, no outcome data, synthetic input only.

**A. Two-arm assumptions you listed in the -27 report.** Make them follow the roster, pilot behaviour byte-identical:
1. `a4_pair_check.check_pair` and `a4_pilot_batch.run_start_pair_check`: for F, X, L every pair of arms is checked up to its first divergence; one failure stops the start.
2. `validate_pins`, first start: number of ids = number of arms.
3. Audit fit limit: planned fits of the roster, no fixed 2,240. The repeat CPU bound follows (2 CPU-s × planned fits).

**B. Defects in `r1/c3/a4_confirmation_analysis.py`** (older than -27, found by the Coordinator; the primary estimate, interval and p-value are not touched):
1. Line 624: `"standard_error": variance / n` is the squared standard error. Correct: `sqrt(variance / n)`.
2. Lines 929–932: the overall bounds are `min`/`max` over the seven task means. θ is the equal-weight mean, so the bounds are the **means** over tasks of the worst and best task values.
3. Lines 910–911: factor `2.0 * span`. Both arms of a start share the start configuration and the audit seeds, so `y_raw(F) − y_raw(X) = final(F) − final(X)`, which lies in ±span. Check this against the audit record; if it holds, the factor is 1. If an arm is missing but the other is observed, the bound may use the observed arm only if you keep it simple; ±span is sufficient.
4. `raw_task_units.overall` averages different units. Drop the overall inference in raw units, keep the per-task raw values.

Check every number of B against a hand calculation in the test (small roster, known values), not against the program's own formula.

**Acceptance:** affected tests; one matched full suite, 0 new failing ids; D8; pilot outputs byte-identical (digest before and after). One short report.

**C. Follow-up of -32 and -29 (short).** (1) Your two findings are fixed in 0da7aee31 (a8ee48dd5 for a wait of 5 s); look at the diff once and say in the report if a legitimate pair is still stopped or a request still escapes the guard. The own-session descendant is not adopted: no such process is started by the pinned harness or the workers. (2) The exposure map: compute -35 sends keys-only rows; build and freeze the map when they arrive. Branch a1376c0a7 (-29) is accepted as code and gets merged with this card; put it under your branch.

**Base is now on research main** (`3c7628f38`), same commit.
