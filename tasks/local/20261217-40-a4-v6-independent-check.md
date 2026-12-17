# local/20261217-40 — P0 · §4A v6: independent attack on the merged code before Science sees it (tier 2)

-37 ACCEPTED and published on research main (119257ded, tip a18bc8ec7). -38 ACCEPTED; the Coordinator added one fix on top (sends made before a refused resend stood in no event; an injected client was not metered). Code to check: branch `coord-20261217-a4-v6` at `b11ecf6a4105532c2489ec9d19890af25d0e4798`. It goes to main after the full suite.

The batch stops for good on one false alarm, and an incomplete pilot gives no N. A silent loss is as bad. Your -32 check found both kinds last time, so do it again on the new code, with a fresh eye on what you wrote in -38.

1. **Normal paths must not stop.** Whole campaigns through `a4_pilot_batch` with a scripted F and X, each with: end at W, end at the request cap (80 calls, with skips), controller stop, verify runs, rejected edit, key without effect, repeated revision after an inactive key, a proposal that does not parse, a duplicate, a run that fails in training, a worker crash. Pair check at the end of each pair. Every COMPLETE pair must pass. Expected spending equals events, ledger and guard.
2. **The real client.** At least one F and one X campaign with the real `LangGraphManager` and the real client against a loopback stand-in server, with one HTTP 500 and one lost reply. Use the versions of the released worker venv in a venv of your own in your workspace (list in compute -39 addendum 3). Posts at the server = charged = recorded.
3. **The audit.** `AUDIT_FIT` limits of 8 CPU-s: an audit of one start with the real worker finishes; a fit at the limit, a delayed monitor and a lost child stop it; an interruption followed by one repeat fits the bound; the counts of fits and CPU in the plan, the runner and the summary agree.
4. **The boundary of the pair check** with an INFRASTRUCTURE_STOP in the first arm, then a retry: the accepted attempt is used, the failed one kept, no false alarm.

Report first what is wrong, with file, line and a failing case. Fix only a clear defect, one commit on top, branch suffix `-r1`; then affected tests and one full suite. No campaign data, no real root, no launch. If nothing is wrong, five lines are enough.
