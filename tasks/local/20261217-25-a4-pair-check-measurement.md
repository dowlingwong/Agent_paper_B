# local/20261217-25 — P0 FIRST, before anything else open · §4A pair check: two gaps (tier 2, small)

**Coordinator, 01:50: read -26 as well; one tip and one suite for -25 and -26, base main `7ca6d3a60`.**

**-24 ACCEPTED**, on main `a54fc5bd1` (your log digest, 192 = 192, D8 ok). Base of this unit: that commit. If the suite of -23 is still running, let it finish; put both units on one branch tip and run **one** matched suite for both.

`r1/c3/a4_pair_check.py`:

1. **A different measurement can pass as a policy divergence.** At the trial where the keep decisions differ, proposal and history are equal, but the measured result of the search run is not compared. If the same proposal gave different numbers in F and X, the keep decisions can differ for that reason alone, and the check says `pass`. Required: for every compared trial up to and including the one with the keep divergence, the fields that the worker returned before the keep decision (parsed metrics, crash or failure state of the search run, its recorded seed) are equal. Not compared: verify runs after a different execute action, times, text of reasons, forecast fields. Otherwise `measurement_mismatch`, STOP. The private record names row and field, never the value. Planted: equal proposal, different metric, different keep decision, must STOP; equal metric, different keep decision, must pass; one arm crashed in the same trial, must STOP.
2. **Two rows with the same trial and epoch.** `by_key_a` keeps the last one and loses the first (a second E1 after a revision). If the rule controller cannot revise, refuse duplicates with a code; show that the released controller never does. Planted: duplicate E1 row.
3. The `other` and `pair_identity_mismatch` paths stay as they are. No refactoring.

Report: cause, planted cases before and after, commit, log digest, ID comparison. Then back to the queue.
