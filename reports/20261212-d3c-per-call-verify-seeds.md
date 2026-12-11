# local/20261210-05 — D.3c per-call verify-seed selection and C5 wiring

for: coordinator

**Task ID.** `local/20261210-05`, ordered follow-up after D3C-B1/B2: implement the author-selected `per_call` verify-seed policy from the D.3c pre-declaration §7 design note.

**Base.** Harness `0af0a49c4bee598231ab6f2193d3e25a93838a9b`; Paper B `origin/main` `88821f8647346cc7f120683336a62dd9d918a5cc`; coordinator queue `f5baa001d`; Local report parent `ed39b49290861d9a04e29e6f17ec989e0b663f8d`. Current published main after the coordinator's B1/B2 merge is `c0dc5297b07d5ab4546f1496d677de0a17fd1356`.

**Deliverable branches.**

- Harness `local-20261212-d3c-per-call-verify-seeds` @ `100dd560a3819853aebe2d366eca581e0bd3014a`, pushed to GitHub.
- Paper B `local-20261212-d3c-per-call-runner` @ `53f38821fbb979b679e72de750d8e7b655ad605b`, pushed.

## Result

- Adds an optional `verify_seed_provider(instance_seed, proposer_call_index)` to the v2-diff engine. The existing static `verify_seeds` path remains the default and keeps its original verify-record shape.
- Validates every returned pair with the existing strict two-seed contract and rejects malformed pairs or any seed reused from an earlier verify call. The accepted verify block keeps its exact schema; its pair is explicit and the enclosing ledger step is the proposer-call index. The provider is never called when verify is unfundable.
- C5 now passes the declared namespace provider for `per_call`; A0 stays verify-less and `fixed_pair` keeps its existing static-pair path.
- No host, lease, server, scheduler job, model call, label, test/evaluation value or signed file was touched. This is engineering acceptance only, not smoke or production authorization.

## Tests

- Focused harness D.3c regressions on the final tip: **112 passed**.
- Focused Paper B C5/C7/integration tests on the final tip: **62 passed, 1 skipped**. The integration test runs C5 -> real per-call harness -> C7 on the production roster and asserts one verify, four verify-worker charges, six total worker runs, 80 calls and 79 skips.
- Static-path byte identity: **PASS**, same absolute output path and deterministic `elapsed_seconds_info_only=1.0`; ledger SHA-256 `8574fc2a28a6b128ec37bfd54e62e5b8e22ad45bc1f4470d1f18fdaef5fa3a6e`.
- Matched full harness base `0af0a49c`: **51 failed, 1,018 passed, 30 skipped, 2 errors, 47 subtests passed**; 45 exact FAILED/ERROR IDs. Job `bash-d143c573ed134709` completed after the pre-existing `test_elapsed_time_beyond_the_t0` helper was terminated.
- Matched full harness tip `100dd560`: **51 failed, 1,032 passed, 30 skipped, 2 errors, 47 subtests passed**; the same 45 FAILED/ERROR IDs, **0 new and 0 missing**. Job `bash-248847d348634449` completed with the 120-second watchdog.
- Matched full Paper B base `88821f864`: **86 failed, 5,900 passed, 172 skipped, 3 warnings, 3 errors, 71 subtests passed**; 89 exact FAILED/ERROR IDs (reused from the B1/B2 matched lane at the same commit/environment).
- Paper B tip clean rerun `53f38821`: **86 failed, 5,900 passed, 173 skipped, 3 warnings, 3 errors, 71 subtests passed**; the same 89 FAILED/ERROR IDs, **0 new and 0 missing**. Job `bash-c70bb6da90aa48ac` completed. The first tip run was discarded as non-matched because the harness suite had generated an untracked report, tripping B1's clean-checkout guard; the generated report was moved to evidence and both harness checkouts verified clean. The extra skip is the real-harness integration test under the matched base harness; it passed separately against harness `100dd560`.
- `git diff --check` and `py_compile`: **PASS** on both candidates.

## Independent review

**FINAL VERDICT: ACCEPTED** for the exact harness and Paper B tips; no blocking, major or minor findings remain.

- Review branch: `review-20261212-d3c-per-call` @ `377c27b11b2d41d0ccef4b37d49a06100da79b96`, pushed.
- Review record: `docs/r1/reviews/D3C_PER_CALL_VERIFY_SEED_INDEPENDENT_REVIEW_20261212.md`, SHA-256 `4b155c9f4286331698d577ae1dfd71f2cb62cdf87ea99efe3c9b1a2aadf8d95a`.
- Fresh reviewer `d3c-per-call-reviewer` did not write or edit either candidate. It reran the focused suites, independently compared the static-path bytes, checked both matched full-suite ID sets and reviewed the provider-failure and C5 -> real harness -> C7 addenda.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Harness base | `0af0a49c4bee598231ab6f2193d3e25a93838a9b` |
| Harness candidate | `100dd560a3819853aebe2d366eca581e0bd3014a` |
| Harness tree | `43d9078b2fa514efc3c1a982073d196cffd855aa` |
| Harness patch | `a688cc015e4fdb614705eaf537d250069ff398ed38fb411b0684cdc18564284b` |
| `campaign_v2_diff.py` | `f9b637770d7d1d957c1ba1e8bb95439e72f7d1e216245233bbd5c4a4e6d650e9` |
| Per-call harness tests | `afd41ee146a0e52fda91613ae2d86b745939ed6b8675e95872553a679c847251` |
| Paper B base | `88821f8647346cc7f120683336a62dd9d918a5cc` |
| Paper B candidate | `53f38821fbb979b679e72de750d8e7b655ad605b` |
| Paper B tree | `2d79dc06cc6354312f5fa3036046752fcbd774cf` |
| Paper B patch | `820ca65be940a311c1fa062eab307a0e88dc55c1d75428bae41935df898963de` |
| `d3c_runner.py` | `6cdd7e868c15097f7d6701f5a5f1a4060931cc6297e8918f1299763b4cee8125` |
| C5 runner tests | `407dd704f8076ed9a282516765ff044f282a1d4bd79a57d2c1d0d2d8d2888322` |
| C5/harness/C7 integration test | `394c7434310e1a40694b837d208067dea956c744c8861b5070f98004a142834a` |
| Harness base full-suite log | `3572bee0cc3c58ee2aae6e63e2f7c7534c687ea97f18c565ef859c5b65b6a84f` |
| Harness tip full-suite log | `aa2f3f79e4119c984f1e66de7915abb684ecfb7ff82dbae5f6fceb67f10537da` |
| Harness FAILED/ERROR IDs (both) | `ee5504e19bf5157de163105152f286cefcdccd785e336f4c2d5ca23c2f9b9ead` |
| Harness matched-suite summary | `0d2481a4e515e45cafa65ecfc1396c73fb8b557f0a2ce673f2a27583553d33ab` |
| Static-path byte-identity record | `b345bdd5b0727641800684d3a8b4dc1c40de0a7e8f81f2e269302b179b521908` |
| Paper B base full-suite log | `0ae216ba8b1866115cf3d5297b67b9ed04f778f2400b9ecf14573bc38cf03f69` |
| Paper B tip full-suite log | `2bd78f589b4b8bc820aaea34f08e43234d218aba5e0db03a6d821a913b77a6fd` |
| Paper B FAILED/ERROR IDs (both) | `50dbf230d9b022481dfee79e1615790ce2390c2052fbe3b882cbdf7c645a11b2` |
| Paper B matched-suite summary | `d5bacc2996915f34a2f99dfc27778b81c2ce7cbcd22abfbce9004ac8beca852b` |
| Independent review tip | `377c27b11b2d41d0ccef4b37d49a06100da79b96` |
| Independent review record | `4b155c9f4286331698d577ae1dfd71f2cb62cdf87ea99efe3c9b1a2aadf8d95a` |

## Jobs and recorded IDs

- Local Harness jobs: harness base `bash-d143c573ed134709`, harness tip `bash-248847d348634449`, Paper B first tip `bash-bb1eb58356c64d09` (discarded as non-matched), Paper B clean tip `bash-c70bb6da90aa48ac`; all completed. No Local background job remains active.
- Compute 232 records A4 predict-only attempt 1 healthy at 1,300/6,655 calls, 0 fallbacks, tmux `a4-predict-20261211b`, prediction PID `485017`. **Do not duplicate it.**
- No D.3c smoke job, lease or server exists.

## What happens next

1. Coordinator reviews and publishes the harness provider and C5 wiring in dependency order after the matched-suite and independent-review gates pass.
2. Local creates a dated D.3c pre-declaration successor with `baseline_policy: counted_in_w`, `verify_seed_policy: per_call`, `fixed_verify_call_index: null`, the new harness pin and the published Paper B code pin.
3. D3C-B3 remains before the smoke signature: re-bind `paper_code_candidate` / `paper_code_tree` to merged main, recheck the 27 file pins, and state that C6 runs ten audits when start equals final with Y forced to zero.
4. The D.3c smoke remains blocked on final authorization pins/review/signature and Compute's host/artifact checks. No smoke job ID exists.

**Decided alone:** enforced seed freshness across calls (stronger than pair-only reuse), kept the static path unchanged, wired C5 end-to-end, used isolated task/report worktrees and left the dirty assigned worktree untouched.
