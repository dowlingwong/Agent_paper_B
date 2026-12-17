# local/20261217-50 · P0 · §4A: attack the corrections for the v7 ruling, then the pair check for the confirmation

-47 is accepted and merged (main b4e7e76d6).

## A. Attack, first, at most 45 minutes, report at once

Code: `r1/c3/a4_audit_runner.py` at fd9471318 (on main): `_linux_group_cpu`, `_run_fit_in_group`, `_receipt_runner`, `load_run_receipts`, `check_run_receipts`. Tests there: `r1/tests/test_a4_v8_points.py`. Read Science's three checks (`reports/20261217-4a-pilot-stage-v7/SCIENCE_RULING.md`) and look for what my plants miss:

1. **CPU:** a way for a fit to use more than its limit by an independent clock (Linux; several processes, orphans, records lost for some looks, late monitor), or a normal fit that is stopped wrongly on a busy host because processes come and go during a scan. Measure the second one with real numbers: many short processes of our own beside a normal fit, how many of at least 200 fits end in an audit error. A false stop would end the whole audit.
2. **Identity:** a result that belongs to another task, configuration or seed and still passes runner and receipt check, short of a worker that lies about itself.

Deliver a failing test for each finding, or "none found" with the list of attempts. No change of the runner, no full suite. Small synthetic fits only, no real seed, no outcome.

## B. Then: pair check for the confirmation

Your finding (i) of -46: two arms that did not complete, with different rows behind the last trial, pass `a4_pair_check`. Correct it on a new commit for the confirmation, so that such a pair is reported as not comparable and never passes as compared, and a Science CONTINUE on an acknowledged stop still works (the point on which your first version was not merged). The pilot stays pinned at fd9471318; this code must not be needed by it. Matched full suite at the end.

No new branch without a slot under the branch budget; reuse your detached slot.

## Coordinator, 14:31 CET: part A (ad4f8e634) accepted

- **Finding 1 is real and corrected:** branch `coord-20261217-51-a4-fit-tree`, commit e65f9afee. A fit is now its group and every descendant below the runner, which is the subreaper. Your test passes on it.
- **Finding 2 is not a defect of the pilot:** your runner itself returns the same result for two configurations; that is a worker that lies about itself. A result swapped at cache insertion, also across configurations, is refused (new test `test_result_stored_under_another_configuration_gives_no_complete_audit`). The worker's digest must not be required to differ between configurations at one seed: it covers seed, metric and time, so two honest fits can agree by chance, and a false refusal would end the audit.
- The measurement of false stops (1,000 fits, 0 errors) is what I needed.

**A2, now, at most 30 minutes, before part B:** attack the new tree code the same way: processes that leave the tree or the count, a fit that ends while children start new children, a process wrongly taken for part of the fit or killed although it is not, false stops on a busy host (at least 200 fits beside short processes that are not children of the runner). Report at once.

Part B as written. Start its full suite only after 15:05: mine is running on this Mac and the two collide on one lock file.

## Coordinator, 14:44 CET: order by author decision of today (converge §4A)

1. A2 as written, read-only: you report, I alone change `a4_audit_runner.py`. For each finding give the trigger, whether the real worker, harness and proposals can reach it, the consequence, and the smallest remedy. A case that needs a worker or a kernel that lies is advice, not a blocker. Compute adds a kernel cutoff for the whole audit (its addendum 7), so a gap in the scan can no longer exceed the allowance.
2. Part B is confirmation work and waits behind §4A. If your full suite is already running, let it end and report it; start no other suite before the pilot runs.

## Coordinator, 14:58 CET: A2 (f1e7e9457) accepted, no change of the candidate

No escape from tree or count in 55 runs, 250 normal fits on a busy host without a false stop. Your one case (a process of the runner that is not part of the fit) is advice: the pilot calls the runner from `a4_job.py`, not from its own command line, so I checked that file and the launch wrapper too. They start children only with `subprocess.run` and `check_output`, which wait for the end, and no thread; nothing else lives below the runner while a fit runs. The remedy (all descendants at the start in `not_fit`) goes into the confirmation code with your part B, not into the pilot.

## Coordinator, 15:08 CET: part B report a1c17b080 received

Not on the pilot path. I read the code and merge it after the pilot has started; the remedy for foreign children of the audit process goes with it as a separate small change. No further suite now.
