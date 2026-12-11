# local/20261210-05 — D.3c C2 worker-run and LLM-call caps (ACCEPTED)

for: coordinator

**Task ID.** `local/20261210-05`, second ordered unit C2.

**Base.** Accepted C1 `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e`.

**Deliverable branch.** `local-20261211-d3c-c2` @ `6228840445490527768513207b5a4af0ddd88866` in `dowlingwong/autoresearch_harness`, pushed.

**Review branch.** `review-20261211-d3c-c2` @ `821000c27493f1b96cd3305a9e6e386eb8ad40e1`, **FINAL VERDICT: ACCEPTED**.

## Result (five lines)

- Adds paired worker-run and LLM-call caps to the v2-diff engine, with D.3c constants W = 20 and 80 calls.
- Counts the baseline, every executed retry and all four verify runs; E1 skips and not-run diffs cost no worker run, while every manager call and reported controller/keep call is charged.
- Enforces `ended_on` = `worker_runs`, `llm_call_cap` or `no_fundable_candidate`, including verify requests with only 1–3 worker runs left and cap precedence.
- Writes a write-once `campaign_summary.json` and one distinct summary ledger line only in capped mode; the uncapped/no-controller path keeps its ledger shape.
- Refuses partial/malformed caps, a binding proposal cap below the LLM cap, over-cap reports and unfundable retries; no real campaign or host job was run.

## Tests

- Final focused C1+C2: **89 passed in 8.30 s**.
- Matched base `c9d26a8`: **92 failed, 917 passed, 39 skipped, 1 deselected, 3 errors in 51.06 s**.
- Tip `6228840`: **92 failed, 947 passed, 39 skipped, 1 deselected, 3 errors in 54.65 s**.
- Exact FAILED/ERROR IDs: **95 base, 95 tip, 0 new, 0 missing**. The 30 additional passes are the C2 tests.
- The sole deselection is the same pre-existing macOS hang used for C1: `test_elapsed_time_beyond_the_timeout_is_a_timeout_even_after_a_normal_exit`. Fresh `TMPDIR`, no cacheprovider, serial execution and `--continue-on-collection-errors` were used.

The first final-tip run reused a generated `paper/tables/artifact_completeness_report.txt` from an earlier scratch run and therefore had one missing baseline failure. Root deleted that untracked generated file and reran clean; the accepted comparison above is the clean run.

## Independent review

The reviewer found one major issue at intermediate tip `f6654a9`: an `id(entry)` ledger dedup set could silently drop transient entries after allocator reuse. Root removed the guard entirely and added a 10-proposal regression. The final review **ACCEPTED** `6228840` with no blocking or major findings; C1 R4 tests remain byte-identical and callback/early-charge integrity is intact.

## Required hashes

| Item | SHA-256 / value |
|---|---|
| C2 commit | `6228840445490527768513207b5a4af0ddd88866` |
| `campaign_v2_diff.py` | `ca344afddb111c063f79272812a8d0ad6d654f23367935ef8fdddfcedb22b371` |
| `controller_v2_diff.py` | `dd5bfbd2e1524530e2c9f3ffcfe2c7447eea2059bf3bc2983147489f3025c746` |
| `test_trackg_d3c_c2.py` | `d7f044144ae97c890f56e67160da232e045dba0ae23aafad95097e27b208fcd4` |
| Accepted review | `b6dc72c57f0ae1d155ad588b606939c0165433f16ae04742bbe3c2de1f428d44` |
| Clean full-suite log | `349bf84cfc35e07b7d83feeeda0756cb526003986fed2bcf6d1e0fa614c622af` |
| Failure-ID comparison | `9665f67236a6d9951bcb3163b8ef60e04b04549ebfcaad94f61f1dfdf61c5442` |

## Evidence and next

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-evidence-20261211/` with verified `SHA256SUMS`; the sandbox denies `~/PaperB_evidence`, so an authorized session should move the value-free logs.

No host job, SSH session, GPU lease, credential, real label or evaluation value was accessed. C3 is a separate branch from the same C1 base and does not depend on C2. The next ordered D.3c desk work is the fixed smoke fixture; Compute owns C5/C6/C8 once the interfaces exist. Publication to `main` belongs to the coordinator.

**Decided alone:** treated `budget` as a non-binding proposal/trial cap in capped mode, required both caps together, charged actual worker attempts and manager/controller calls, and kept a distinct capped summary ledger record.
