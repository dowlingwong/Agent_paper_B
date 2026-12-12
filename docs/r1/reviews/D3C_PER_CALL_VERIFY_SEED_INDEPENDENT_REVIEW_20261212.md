# D.3c per-call verify-seed unit — tier-E review record

Status: **FINAL VERDICT: ACCEPTED**

## Candidates reviewed

- Harness: `100dd560a3819853aebe2d366eca581e0bd3014a`, base `0af0a49c4bee598231ab6f2193d3e25a93838a9b`.
- Paper B: `53f38821fbb979b679e72de750d8e7b655ad605b`, base `88821f8647346cc7f120683336a62dd9d918a5cc`.
- Both candidate worktrees were clean. The original Paper B review worktree remained at `61714aac`; the exact `53f38821` tip was tested in a temporary detached worktree without mutating either candidate.

## Findings

- Blocking: none.
- Major: none remaining after addenda.
- Minor: none. The static-byte-identity JSON now names tip `100dd560` and records `dca9a39` as the runtime comparison head with the docstring/test-only provenance note.

## Focused reruns

- Harness provider/C1/C2/C3/integration: **112 passed in 20.09s**.
- Paper B C5/C7/real-harness integration: **62 passed, 1 skipped in 9.76s**.
- Real-harness integration alone: **1 passed in 2.71s** (not skipped).
- Logs: `harness-focused.log`, `paperb-focused.log`, `paperb-integration.log` in this directory.

## Static-path byte identity

- Base and tip static-pair ledgers at the same absolute output path compared equal with `cmp` (exit 0).
- Both SHA-256: `8574fc2a28a6b128ec37bfd54e62e5b8e22ad45bc1f4470d1f18fdaef5fa3a6e`.
- The comparison fixes `elapsed_seconds_info_only` to `1.0` in both lanes.

## Harness matched full suite

- Base `0af0a49c`: 51 failed, 1018 passed, 30 skipped, 2 errors, 47 subtests passed.
- Tip `100dd560`: 51 failed, 1032 passed, 30 skipped, 2 errors, 47 subtests passed.
- Failure/error ID files are byte-identical: 45 IDs each, SHA-256 `ee5504e19bf5157de163105152f286cefcdccd785e336f4c2d5ca23c2f9b9ead`.
- New IDs: `[]`; missing IDs: `[]`; zero new failures.
- Watchdog context: the same pre-existing `test_elapsed_time_beyond_the_t0` helper deadlocked in both lanes by waiting for a file before SIGSTOP of its pytest parent. The helper was terminated so pytest could record the same pre-existing failure and continue; no candidate or unrelated process was signalled.

## Paper B matched full suite

- Base `88821f86`: 86 failed, 5900 passed, 172 skipped, 3 warnings, 3 errors, 71 subtests passed.
- Tip `53f38821`: 86 failed, 5900 passed, 173 skipped, 3 warnings, 3 errors, 71 subtests passed.
- Clean failure/error ID files are byte-identical: 89 IDs each, SHA-256 `50dbf230d9b022481dfee79e1615790ce2390c2052fbe3b882cbdf7c645a11b2`.
- New IDs: `[]`; missing IDs: `[]`; zero new failures.
- The extra tip skip is the real-harness integration test under the matched base harness `0af0a49c`; it passed separately against harness `100dd560` (`1 passed`). A focused base-harness run confirmed the expected module-level skip because the base is not a descendant of the per-call harness commit.
- The first tip run was discarded after generated reports dirtied the harness checkout; the clean rerun is the matched lane.

## Final verdict

**ACCEPTED.** The exact D.3c per-call verify-seed unit at harness `100dd560a3819853aebe2d366eca581e0bd3014a` and Paper B `53f38821fbb979b679e72de750d8e7b655ad605b` satisfies the reviewed contract: strict fresh per-call pairs, proposer-call indexing including invalid proposals, fail-closed provider handling, unchanged static-path bytes, exact C7 verify schema/accounting, C5 provider wiring, A0/fixed-pair compatibility, and zero new failure IDs in both matched full suites.
