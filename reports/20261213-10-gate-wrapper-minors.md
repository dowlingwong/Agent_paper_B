# local/20261213-10 — P0 gate-wrapper minors enforced in code

for: coordinator

**Task ID.** `local/20261213-10`  
**Base SHA.** `bc28e7230b702b65a851fe38c546a7e01ad27e2e`  
**Deliverable branch.** `local-20261213-10-gate-wrapper-minors` @ `2b85e8d499f77940aeaa30bbe30c1dee1e880758`  
**Review branch.** `review-20261213-10-gate-wrapper-minors` @ `4bfbbe5c2a02f5bf2776be84a28693ac04d37800`  
**Queue read.** `origin/coord/coordinator` `82e9005068c98d4963e57e9e8f62d7f061f98be1`; `origin/main` `28fdef104daaacc4d9dbd919e8ead3bf230672d2`.

## Result (five lines)

- Enforced M1–M4 in the unpinned gate wrapper: published-primary ordering for secondary captures, prediction-file byte hashes with the documented A3/A5 schemas, exact host/committed receipt matching, and pre-builder refusal when step 5 is already published.
- Updated the execution plan for M5: any refusal is a STOP, exact commit/push/fetch/hash-only commands, exclusive `ATTEMPT.json` creation, and coordinator-reviewer-first handling of `gate_report.json`.
- Focused checks: **50 passed**; release-parser refusal matrix: **29 passed, 31 deselected**; synthetic schema matrix: **5/5 expected outcomes**.
- Matched full `r1/tests`: base **94 failed / 5,625 passed / 179 skipped / 28 errors** → tip **94 failed / 5,631 passed / 179 skipped / 28 errors**; all **122 FAILED/ERROR IDs are identical**, zero new and zero missing. The interrupted first tip log is preserved and excluded.
- Fresh independent review: **FINAL VERDICT: ACCEPTED** for code tip `62c3ef44ce27c1f4e072d9dc76d6eeac6bd1afe7`; all 11 supersession-pinned files are unchanged.
- No gate read, host job, sealed/test/evaluation read or C1 rate was produced.

## Deliverables and hashes

| Item | SHA-256 / commit |
|---|---|
| Final deliverable tip | `2b85e8d499f77940aeaa30bbe30c1dee1e880758` |
| Suite code tip | `27945454feca1bf9fa9727cd4f38fa5f423f64d8` |
| Reviewed code tip | `62c3ef44ce27c1f4e072d9dc76d6eeac6bd1afe7` |
| Review tip | `4bfbbe5c2a02f5bf2776be84a28693ac04d37800` |
| `r1/c3/d3_gate_output.py` | `bb4998f1323ebfc23016875c2cdcd5c85ee8025ebb0f5b484d5a5a834472ecc6` |
| `r1/tests/test_d3_gate_output.py` | `337cb298ca94c9e10c65123c655e8778a7a8df54144f62a5af3692b8b9ae2550` |
| Execution plan | `3a3b5668890d9db7370d1865162db1a7cd2614d2de2bf2cf4b893661a34833e8` |
| Independent review record | `fa73c32294a3c97552f9641be3cafeea01499511ad62177d0ec365793a511247` |
| Base full-suite log | `1bd7cb6746a2d2d42c55496a2ed1b84396fdefce19fcac0e6c6693bb1cf877b3` |
| Tip full-suite log | `1dd19a4f32e3a24d7cdaaf64732e28bc0ff12163ca8b423eb2f6c3dcf94aab77` |
| FAILED/ERROR ID list (both) | `977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f` |
| Suite summary | `7fe3c8e5efe130bf9f3a2e94259ba99dbbaf4bed004612dd76dd11533e06fe97` |

Evidence is under `docs/r1/reports/gate_wrapper_minors_20261213/` on the deliverable branch.

## Review trail

The first independent review at `d2122bc9f` found the A5 schema refusal. The revised candidate `62c3ef44c` fixes only that schema handling and its tests; the fresh re-review reproduced the 50-test guard lane, 29-test parser matrix and 5-case schema matrix and accepted the exact code tip. Later commits are documentation/evidence only.

## What happens next

1. Coordinator performs the tier-E re-check and merges the deliverable and review branches when accepted.
2. Issue the separate one-time gate execution card. Compute must use the final published wrapper pin, a new attempt directory and the signed one-operator/shared-attempt rules; any refusal is a STOP.
3. The coordinator's reviewer first opens `gate_report.json`; only the authorized hash-checked artifacts may be pushed.

**Decided alone:** resumed the existing accepted task branch, preserved the incomplete suite log, and reran the tip suite in a fresh detached checkout rather than treating partial output as evidence.
