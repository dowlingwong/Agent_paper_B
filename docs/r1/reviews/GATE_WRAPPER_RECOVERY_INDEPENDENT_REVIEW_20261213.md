# Independent review — gate-wrapper recovery

**Task:** `local/20261213-01`  
**Candidate:** `80a31224eac803a97f918b3f929c6e0e6f115d97`  
**Base:** `cc27302671d83bd8e6fde7ea0e3687c641b026cf`  
**Review branch:** `review-20261213-01-gate-wrapper-recovery`  
**Coordinator review addressed:** `796e62cada10817ab574dfa7ce69118b31df5499`

I reviewed the candidate independently and did not modify its code. I read `canon/README.md`,
`canon/agents/local_worker/SOUL.md`, the execution plan, coordinator review 796e62ca, the complete
base..candidate diff, and the recovery evidence. I opened no real partition, label, evaluation,
prediction, gate-input or gate-statistic value.

## Checks performed

- **Supersession pins:** none of the 11 files pinned by
  `R1-G5-TAILS-CODE-PIN-SUPERSESSION` changed in the diff; all 11 working-file hashes match the signed
  supersession. The wrapper and test hashes in plan §7 match the candidate bytes.
- **Fix 1 — real release rows:** `_release_record` now accepts T0 P3 v1 with T1 P3 v2, compares the
  common non-split pins, requires the arms-frozen record to cite v2, checks v2's T0 assignment against
  v1, and binds G.5 to v2. A values-free production probe against published main `9e44891c` passed;
  the new test calls the real `_release_record` without stubbing it.
- **Fix 2 — single read:** the plan states the mandatory one-host/one-checkout, primary-first,
  no-direct-gate-call, no-move/no-delete, immediate-publication and no-step-5-peek rules. `capture`
  fetches origin before the published-path check; synthetic tests cover stale/second-checkout and
  second-invocation refusals.
- **Fix 3 — receipt/prediction binding:** the staging template verifies the host receipts before
  `builder_source`, then `stage_inputs` verifies all three test receipts against the fixed pins and
  committed record copies and binds both prediction hashes before the builder. The three receipt
  blobs at release-record commit `c8d4a6e87d78dd336815d55a995bd0314054becf` match the accepted pins;
  both prediction pins match the arms-frozen record. The receipt copies are not yet in candidate
  HEAD, which the plan correctly leaves as a coordinator publication precondition before staging.
- **Fix 4 — synthetic coverage:** the diff adds real-parser acceptance/refusal cases, wrong receipt
  and prediction negatives, a real-builder mixed T0/T1 case, partial-write preservation, interrupted
  second invocation, and second-checkout refusal after publication.
- **Evidence integrity:** `SHA256SUMS` verifies all 37 tracked evidence files besides the manifest,
  with no mismatches, missing coverage, duplicate entries or non-tracked entries. Independent log
  parsing reproduces base `cc273026` = 94 failed / 5,605 passed / 179 skipped / 28 errors and tip
  `dc1f709a` = 94 failed / 5,625 passed / 179 skipped / 28 errors. The 122 FAILED/ERROR IDs are
  identical (SHA-256 `977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f`), with zero
  new and zero missing IDs. Candidate `r1/` and `sweep2/` bytes are unchanged from that suite tip;
  later commits add only documentation/evidence.
- **Migration disposition:** the preserved migration logs contain exactly 27 tip-only FAILED IDs,
  matching the 27-row disposition file. All 28 corresponding detailed blocks (one duplicated test
  name) contain a Git exit-128/not-a-repository failure against the broken worktree; no disposition
  is unsupported.

## Focused tests run

Using the requested venv, a fresh `TMPDIR` per run,
`AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b`, one-thread BLAS/OpenMP,
`PYTHONDONTWRITEBYTECODE=1`, no `PYTHONPATH`, and `-p no:cacheprovider`:

- `r1/tests/test_d3_gate_output.py r1/tests/test_gate_c1_read_prep.py` — **44 passed in 7.14s**.
- `r1/tests/test_c3_release.py -k 'release_row_and_freeze_refusals or test_row_text_round_trips or test_test_release_row_matches_the_review_clause_literally'` — **29 passed, 31 deselected in 20.26s**.
- Values-free `_release_record()` probe — **PASS** on published main `9e44891c`.

## Findings

No blocking findings. Acceptance is for the gate-wrapper recovery only: it grants no execution
authority, and full C1 remains blocked pending the separately documented rebind/author decision.

FINAL VERDICT: ACCEPTED
