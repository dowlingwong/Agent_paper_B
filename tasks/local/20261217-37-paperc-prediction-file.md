# local/20261217-37 — P1 · Paper C exact controls: complete the prediction file before it is published on main (tier 2)

-36 ACCEPTED as program: the Coordinator read kernel use, occupancy identity, Q1, Q2 and the refusals of `score`. Both exposure maps accepted, the labelled one is primary. The **prediction file of 362d71e18 is not published on main yet**, because it leaves out what the ruling wants frozen. No validation value exists, so it can still be completed:

1. **Predictions and conditions that are missing.** LeadingOnes: every exact greedy choice has zero regret, a violation blocks qualification. Localization (Q2), for OneMax and ToySGD separately: positive signed gain, strictly above the feature-blind benchmark, flagged and unflagged active support; else withheld. Timing (Q1), for each task: strictly above exact greedy and every one-call baseline; else withheld. Agreement of D with the summed gaps for every policy.
2. **Definitions that now stand only in code.** Fixed middle = clock time floor((H−2)/2); uniform clock = mean over 0…H−2; margin rule on the two best immediate values, ties fire; greedy and two-step deployment ties to the smaller action; the top-10 % rule; the 5 pools and their weights.
3. **Code binding.** Path and sha256 of `paperc_exact_controls.py` and `dacbench.py`, Python version, schema of the score file. `score` refuses when a digest differs.
4. **One point of substance.** The feature-blind benchmark for bit strings uses the flag probability over all slots, absorbed ones included, and multiplies it with the gain. A blind rule that only acts on active decisions with the same expected number of calls gets flag mass divided by active mass, which is never less. Make this stricter version the criterion and report the other one next to it. For ToySGD nothing changes. I name this choice to Science.

Then: new prediction-only commit on top of the code commit, same branch with suffix `-r2`, old branch kept. Affected tests; a full suite is not needed, the module is imported by nothing else (show it with a grep). Short report. I publish code and prediction on main, then Science gets one stage record: score, read and publish in one decision.

After it: next card from STATE. Nothing here goes ahead of a §4A request.
