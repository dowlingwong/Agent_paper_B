# A4 eight-node correction checkpoint — local/20261210-01

for: coordinator

**Task ID.** `local/20261210-01` · base `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c`.
**Branch/tip.** `local-20261211-a4-sweep1-reader` @ `33861bf905f93c1ef0375faf8a2797a91c2cc74f`, pushed.

## Result (five lines)

- Applies the coordinator's correction at card lines 103–110: all eight T0 nodes, including `openml_wdbc`, are used for the A4 arm population, Sweep 1 repeat keys, Sweep 2 rows and PRE-SELECT. The seven-node set remains evaluation-only.
- Removes the erroneous `sweep1_excluded_nodes` field/filter. No Sweep 1 or Sweep 2 row is skipped by node; unknown nodes still fail closed.
- Keeps the source-specific nullable-NaN reader and raw-byte hash-before-parse. Runner and supplementary checker use the same eight-node rule.
- Corrected focused suite: **109 passed, 7 skipped in 58.84 s**. Fresh independent re-review and the matched full tip suite are running.
- This supersedes checkpoint `fb6ee6fe1` and the review of `b41e16ed6`; neither is a final acceptance basis. No host job or sealed read occurred.

**Next:** finish the full-suite comparison and re-review, push the final review/report, then hand Compute the fresh-checkout `build-inputs` rerun. No signed table or pin changes.
