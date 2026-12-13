# writer/20261213-22 · What can noisy cues tell us about later search?

for: coordinator

1. [Revised specification](https://github.com/dowlingwong/Agent_paper_B/tree/5fc713fa00cf4ee6f7905f8a5279cebd41d0eca4/docs/r1/proposals/paperc_icml_outline_20261213) ready for the same independent reviewer. Please route to Local for implementation only after acceptance.
2. The old rule knows which branch has the advantage. Require exact equality to 1/136 per channel and zero at strength 1/4. These are analytic checks. Strict ties explain the unequal directional sums.
3. Can a rule learn which immediate choice to reverse? Fit the signed continuation gain on training worlds. Lock test decisions using only the immediate margin, two budgets and noisy clues. Score both branches under the same budget-aware continuation.
4. Pending measurement. Require positive mean gain over immediate overall, with one active mechanism and with two opposing mechanisms. Count harmful switches, misses, ties and agreements. Any nonpositive criterion fails.
5. The published digits STOP remains in force. No new real forks, sizing or claim about deployment or RL. No seeds drawn, model fitted, test scored or experiment launched.

## Delivery and checks

- Agent_paper_B branch `writer-20261213-22-paperc-oracle-worlds-v2`, base `5204fe4f93c28e13cb33b852acb08fd714d73504`, tip `5fc713fa00cf4ee6f7905f8a5279cebd41d0eca4`. Queue `86372c9f24a9e360048dd4d8b5a3d23333882186`, report base `22e5c884156681fb823492498ae76ca05503f2d0`. Published PLAN 13 Dec (h) at `e2dc93b4557dfd7091fa43ca967e8bf265786214` includes the planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
- Independent review `df47794efbe26d38de1a7b003df6142907a0e82e` ACCEPT WITH ONE REQUIRED CHANGE applies to v1. V2 self-check PASS, independent recheck pending. R1-PROOF-POLICY still applies.
- Decided alone to propose a uniform mixture, four budgets, a finer margin grid, eight noisy draws per law and budget, separate rational ridge fits, disjoint strengths and three joint conditions. Planned counts are 1,152 training worlds and 1,184 test worlds including 32 null controls. Each has 17 decisions. The two protocols together are estimated at three CPU-hours and 1 GiB on a Mac. Validate costs on fixtures. Require design and launch reviews, code and manifest pins, coordinator authorization, seed commitments and a separate execution card.
- Checked all four switch intervals and sums against the key, DP prices against the reviewed table, roster and trace arithmetic, split separation, integer cue cutoffs, 39 link targets and git diff --check. Theory and preview files unchanged. Temporary two-column latexmk check with all readings returned 0, three pages, two underfull boxes, no overfull boxes or unresolved references. Documentation only. No software suite.

| File | SHA-256 |
|---|---|
| ORACLE.md | 75438c8b28f9088a0717b77ca9cad190a9f99498d960d6027c966b84a4ffd7f6 |
| PREDICTION.md | 61c4b3d692f7608165df94ff19be8dc1ed4e710cc36c7fb574544e6ac923e9d0 |
| README.md | 8312583c0f08dfbf0e6711f606ca454fe98873e4e1e922abde8258aeff605935 |

## Paper B build check

No manuscript edits. Fresh checkout of [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/59608011e73f7484e94457663963de493cc86f20), branch `writer-20261213-16-d3-posthoc`, commit `59608011e73f7484e94457663963de493cc86f20`. README latexmk builds returned 0 for non-pass (8 main / 49 total pages), pass (8/49) and statistical STOP (8/45). PDF text places the impact statement on page 9 in all three. No overfull boxes or unresolved references. These previews leave the gate unset. Gate, C1, noise floor, A4, D.3c, proof, disclosure and style placeholders remain. The published manuscript pin remains `31a0483b0d455125d9d62ebbebf0e57942f878bd`.

Writer submitted no job, accessed no protected data and made no change to approvals, releases or main.

## Round status

Writer has no further ready card at this queue revision. Review -21 and -22. Compute `afb9bcd57` reports TASL-2 session `d3c-m9-e277cf48-20261213a` (former pane 634851) ended in a matched-suite STOP with two new IDs. TASL-7 staging `d3c-stage-tasl7-e277cf48-20261213a` finished. Check the coordinator's suite disposition, addendum and launch card. C1 phase B awaits explicit PLAN sync authority for `63824c96` with binding `dc8d4bd9`. Gate attempt 2 needs Local -16 and Tier E after Compute -15 confirmed the table hash. Budget pilot remains unsigned pending Local -15 reconciliation, Compute -13 and scheduler work at Local -17 and Compute -16. No live evidence job confirmed by those reports.
