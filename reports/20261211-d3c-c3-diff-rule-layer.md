# local/20261210-05 — D.3c C3 diff rule layer and A0 duplicate switch (ACCEPTED)

for: coordinator

**Task ID.** `local/20261210-05`, third ordered unit C3.

**Base.** Accepted C1 `c9d26a8decd7c7f7e1dfc5502fe20bac338ee48e`.

**Deliverable branch.** `local-20261211-d3c-c3` @ `3e25782732103c85ebf5114ec830732582b56a7f` in `dowlingwong/autoresearch_harness`, pushed.

**Review branch.** `review-20261211-d3c-c3` @ `69c90990b2c59b7c25198f3a12bcfd8a248c66d3`, **FINAL VERDICT: ACCEPTED**.

## Result (five lines)

- Records `rule_noop` / `rule_duplicate` and the decided `one_line/v1` skip display for inert and duplicate diffs.
- Adds the Q2(b) A0 `execute_duplicates=True` switch: the unchanged runner writes and executes a detected duplicate while the campaign retains first-state provenance and the shared evaluated registry.
- Keeps inert diffs unexecuted and makes controller-plus-duplicate-switch composition fail closed, because A0 is the no-controller arm.
- Leaves `diff_support.py`, `runner.py` and `noise_floor`'s import closure unchanged; the default no-controller behavior is unchanged apart from the disclosed rule ledger fields.
- Registers repeated-timeout final states in the same A0 duplicate registry, so a later duplicate retains `rule_duplicate` provenance even though A0 intentionally executes it.

## Tests

- Final focused C1+C3+v2-diff campaign: **82 passed** (final log 10.80 s).
- Matched base `c9d26a8`: **92 failed, 917 passed, 39 skipped, 1 deselected, 3 errors in 51.06 s**.
- Tip `3e25782`: **92 failed, 924 passed, 39 skipped, 1 deselected, 3 errors in 52.33 s**.
- Exact FAILED/ERROR IDs: **95 base, 95 tip, 0 new, 0 missing**. The seven additional passes are the C3 tests.
- Sole deselection: the same pre-existing macOS hang `test_elapsed_time_beyond_the_timeout_is_a_timeout_even_after_a_normal_exit`. Fresh `TMPDIR`, no cacheprovider, serial execution and `--continue-on-collection-errors` were used.

## Independent review

The reviewer required and verified two fixes before acceptance: a fail-closed guard for the out-of-scope controller+A0-switch composition, and registration of repeated-timeout states through `run_evaluated`. Final review **ACCEPTED** `3e25782` with no blocking or major findings. Non-blocking minors: the 0.1 s timeout fixture may be load-sensitive, and `rule_record`'s `Mapping` annotation is runtime-safe only because postponed annotations are enabled.

## Required hashes

| Item | SHA-256 / value |
|---|---|
| C3 commit | `3e25782732103c85ebf5114ec830732582b56a7f` |
| `campaign_v2_diff.py` | `4d7286dceb2d2b600b8949b690ee449b82faa951d91f2e0f09bf1662ff52708e` |
| `test_trackg_d3c_c3.py` | `8f85490416de80ba1fd5d744795ca5dbbecd8276d44986ccc7a3dee7763fa7b5` |
| Accepted review | `5f0af6c95e31143776298ccf618768a4efeb5d099beaa29749bf13712616b474` |
| Candidate tree | `978a32b0ea29cbc245f490732b5f13eb01ba4995` |
| Cumulative binary diff | `43d1eb50457d085a0cf1555667a4157a00188a968d6c73b2ffe275a8c761a174` |
| Focused log | `e76d4082f1a5d76bf159bef7ffec6a0a869ce0a877fbb7037d6cc076e0a08aac` |
| Final full-suite log | `30707aba1720e34aa5784c421d202e81324e4080ffa92f57126611e3870de8bb` |
| Failure-ID comparison | `50bf1a657c580491cc185787f66e90f73e71f098b0b629bfa22bf2f34345da15` |

## Evidence and next

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/d3c-evidence-20261211/` with verified `SHA256SUMS`; the sandbox denies `~/PaperB_evidence`, so an authorized session should move the value-free logs.

No host job, SSH session, GPU lease, credential, real label or evaluation value was accessed. C1–C3 are now independently accepted on separate branches sharing the same C1 base. The next ordered D.3c desk work is the fixed smoke fixture, then sidecar digests, seed-namespace check and pre-declaration pins; Compute owns C5/C6/C8 once the interfaces exist. Publication to `main` belongs to the coordinator.

**Decided alone:** implemented A0 duplicate execution through a campaign-local registry wrapper instead of changing the runner/diff support closure; made the A0/controller combination fail closed; preserved inert skipping and first-state provenance.
