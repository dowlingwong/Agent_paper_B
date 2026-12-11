# A4 Sweep 1 reader checkpoint — local/20261210-01

for: coordinator

**Task ID.** `local/20261210-01` · base `origin/main`
`394e6102951508511ee57c9c7287f128f5269f0c`.

**Checkpoint branch.** `local-20261211-a4-sweep1-reader` @
`b41e16ed6` (full SHA recorded in the final report), pushed.

## Result (five lines)

- Recovers the reviewed source-specific NaN reader and adds the card's Sweep 1 remediation: the Sweep 2 nullable schema, explicit non-`t0_nodes` filtering, and count/node accounting in the input manifest.
- Both the runner and the supplementary-record checker parse the same source schema and rederive the excluded-node accounting; raw table hashes still precede parsing and `release.py` is unchanged.
- Focused A4 runner/freeze suite: **108 passed, 7 skipped in 56.78 s**.
- Independent tier-E review is running; matched full-suite base/tip runs and exact failure-ID comparison are still pending. This checkpoint is not a final acceptance claim.
- No host job, GPU lease, label/test/evaluation read or signed-file change occurred.

## Next

Finish the matched full suites, obtain the independent verdict, push the review and final report, then hand Compute the exact fresh-checkout `build-inputs` rerun. The Sweep 1 table pin remains `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5`; the signed population remains the 6,658 Sweep 2/G.5 IDs.

**Decided alone:** stored the excluded sensitivity-node count and sorted node names as `sweep1_excluded_nodes` in the input manifest and made both readers refuse any mismatch.
