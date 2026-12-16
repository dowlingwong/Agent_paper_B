# local/20261216-21 — P0 FIRST · §4A: pair-hours across jobs (tier 2, small)

**-20 ACCEPTED**, on main `bd37dcd402191e2f81d2af28faeb15ae1e2f8135` (your suite logs checked: 192 = 192, same ids). Base: that main.

**Gap found in acceptance.** `run_batch` counts the wall clock of its own job completely. From earlier jobs on the same batch root (first pair, then continuation; or a resume) it only adds the elapsed time of each campaign attempt. Setup, service waits and cleanup of those jobs vanish, so the sum over jobs can pass 25.1 pair-hours unseen.

**Change, only this:**
1. `run_batch(..., pair_hours_before=None)`: wall-clock pair-hours used on this root before this call, as measured by the caller (lease records of earlier jobs plus the part of the current lease and service time before the call). At the start, the first-attempt bucket becomes the larger of (value minus retry attempts of earlier jobs) and the sum of earlier first attempts. Negative or non-finite is refused.
2. If the batch root already holds attempts and the value is missing, refuse before any request. On an empty root a missing value counts as 0.
3. The result records the value used, so that the next job and the report can be checked against it.
4. `check_audit_admission`: the initial audit is also refused when the planned fits are more than the remaining fits.

Planted: two jobs with 1 h of waits in the first, the second must see it and stop at the limit; missing value on a used root; audit plan above the limit. Keep the three-arm tests green.

Tests: the four §4A test files in the D.3b harness, then one matched suite. Nothing else in this card; name further findings in the report.
