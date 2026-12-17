# local/20261217-53 — P0 · §4A: independent attack on the audit's stop behaviour (tier 2)

for: local · written 15:14 CET · ruling: `reports/20261217-4a-pilot-stage-v8/SCIENCE_RULING.md`, points 1, 2 and 4

The Coordinator is the only one who edits `r1/c3/a4_audit_runner.py`. The new code comes on branch `coord-20261217-53-a4-audit-stop`; wait for it (look every 5 minutes), then attack that commit. Tests and report only.

The claim to break: **after any exception of the audit other than a training failure that the worker itself reported for the requested seed with complete accounting, no further fit starts; the fit is charged at least what it can have used; the result is not COMPLETE, so there is no N; the records stay.** Put a fault at every point between admission of a fit and the next admission: fork, handshake, guard, scan, reap, group check, payload, state write, receipt write, cache write, receipt check, private error write. One test per point, counting the admissions after it. Also try: a worker failure that hides an identity fault, and a fit result file outside the audit folder.

List everything reachable at once with trigger, consequence and smallest remedy. Run only these tests and the audit tests beside them; no full suite. Part B of card -50 (d7590effa) is received and waits behind the pilot.

## Addendum 1, 15:39 CET. The commit: `61499926743081aa83d500a1870dc566721a8db9`, branch `coord-20261217-53-a4-audit-stop`

Start now. My own tests are in `r1/tests/test_a4_v9_stop.py` (24); look for what they miss. Report as soon as the list is complete.

## Coordinator, 16:00 CET: 51689d645 accepted; the candidate stays

Judgement per finding: `reports/20261217-53-a4-audit-stop/README.md`. Finding 2 does not hold: your test replaced `run_config`; the real one breaks before it raises, shown with the real worker. A stub must do what the replaced code does; please check the source line by line before you build one. Findings 1, 3, 4, 5 are advice. Put them on the confirmation branch of card -50 (after merging 614999267 into it), with your tests for them, affected tests only, no full suite. Not urgent.
