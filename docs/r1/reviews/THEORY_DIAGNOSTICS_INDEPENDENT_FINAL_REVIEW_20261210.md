# Tier-E final independent review: Paper B P1/P2 theory diagnostics

- **Final candidate:** `local-20261210-04-theory-diagnostics` @ `b570fc3ca0bb656558643cabe001ec93460943ab`
- **Base:** `origin/main` @ `136976010589d2005829c740a9dbfc9149bbd21e`
- **Prior re-review:** `070a1b2c8541ffc8df32dac8539c67c3644abb22` on `review-20261210-04-theory-diagnostics-r2`
- **Final review branch:** `review-20261210-04-theory-diagnostics-r3`
- **Verdict:** **ACCEPTED @ `b570fc3ca0bb656558643cabe001ec93460943ab` — NO RUN retained pending the F4 scope decision**

This is a fresh static review of the final candidate, including `767a3cdc8` and `b570fc3ca`. I did not run pytest or any
real preflight/run, open real labels/test/evaluation/sealed data, repeat the broad ledger read, use SSH, or read
credentials. I inspected the final code, tests, handoff document, and supplied aggregate test/preflight evidence.

## Closure of R1/R2 and prior findings

| Finding | Final assessment |
|---|---|
| **R1 Major — active commands under NO RUN** | **Closed.** Every nonempty line in the Compute handoff block is commented, including the table-reading preflight and real run. The document explicitly says pasting the unchanged block executes nothing and holds the preflight as well as the run pending the F4 decision (`PREFLIGHT.md` lines 108–143). `test_no_run_handoff_block_is_fully_commented` enforces the block shape. |
| **R2 Minor — order-dependent auxiliary P2 intervals** | **Closed.** `_bootstrap_p2_nodes` now evaluates every node and both modes in every replicate. A mode contributes its own estimable values independently; a node is omitted only from that replicate's node pool when either required mode is undefined; the pooled replicate is skipped only after all nodes/modes have been evaluated (`theory_diagnostics.py` lines 1744–1808). The later-node regression test covers an undefined first node followed by an estimable node. |
| **F1 — P2 equal-node primary** | **Closed.** Both modes share each instance draw, correlations are averaged within node, and supported nodes are averaged equally. Pooled undefinedness propagates if any required node/mode is undefined. |
| **F2 — chronology/table order** | **Closed.** Budget gaps force the fixed table-only fallback; corrupt identity/budget/order cases refuse before labels; fallback preserves verified pinned table order. |
| **F3 — all-undefined P2 rendering** | **Closed.** Unavailable pooled P2 output renders explicitly with included/excluded nodes. |
| **F4 — mixed-table byte-read disclosure** | **Disclosure closed; authorization pending.** Full mixed-table bytes are read for the required SHA pin, while only train/dev rows are parsed and retained. This is stated in code, methods, preflight output, and handoff. The coordinator has not yet decided that scope, so NO RUN remains mandatory. |
| **F5 — Compute handoff** | **Closed.** The exact per-source command template is present and safely disabled as a whole. |
| **F6 — output stem/atomic no-replace** | **Closed.** Safe-basename validation, complete temporary writes, atomic no-replace publication, rollback, and regression tests remain in place. |

No new code or documentation blocker was found in this final pass.

## Test and provenance evidence

The lead reports final focused tests **28 passed in 1.95s**; I did not rerun them. The final full-suite evidence is:

- base `136976010`: **134 failed, 3807 passed, 196 skipped, 185 errors**;
- tip `b570fc3ca`: **134 failed, 3835 passed, 196 skipped, 185 errors**;
- comparison: **319 failure/error IDs on each side, 0 new, 0 missing**.

I verified the final tip-log path
`.local-round/diag-suite-final-20261210/tip-full.log` has SHA-256
`60876690bac50d588c7e30c146d29dfa593044bdc4ecb3a84be50b8692a06429`, and the final comparison has SHA-256
`7d18c01a75fc637ab1714755f93d4dd55d6ced80473d4b69ca6ccb28fbe568a1`; both match the supplied values. The +28 passes
are consistent with the final focused suite, and the failure/error ID sets are unchanged.

The lead also reports the final sweep-1 label-free preflight: **144/144 train/dev roots**, **0 label reads**, JSON SHA-256
`a0c0da652c566827b42fbbf523c6fbc170e49c8ac002344bbbf8fe9dc054c3a9`, Markdown SHA-256
`c64b5a4f2f9bdde260af7a76e66201eef7af41b086b8d38f1e8969dc888e2a3d`. I did not rerun that preflight.

## Operational boundary

Acceptance is for the reviewed code and documentation only. It does **not** authorize a real diagnostic run. The entire
Compute block must remain commented until the coordinator issues the written F4 mixed-table scope decision and confirms
the A4 firewall/signed-omission condition. Before enabling it, the operator must ensure the exact table paths in that
block are covered by the decision or replaced by authorized receipt-bound projections; acceptance here does not
independently authorize the proposed sweep-1 table path.

## Final verdict

**ACCEPTED @ `b570fc3ca0bb656558643cabe001ec93460943ab`.** R1 and R2 are closed, the prior F1–F6 items are resolved at
the code/documentation level, and the final suite shows no new or missing failure/error IDs. **NO RUN remains in force
pending the coordinator's F4 scope decision.**
