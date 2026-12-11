# Independent tier-E review — A4 P3 split admissibility

## Target and scope

- Task: `local/20261210-01` — P0 A4 split-admissibility fix (compute 210 blocker; compute 211 audit).
- Candidate branch: `origin/local-20261211-a4-split-admissibility`.
- Exact reviewed tip: `c04ffc2aeba790d4dd75382d16e298504229363d`.
- Base: `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`.
- Review branch: `review-20261211-a4-split-admissibility`.
- Scope: the complete one-commit, four-file delta in `r1/c3/a4_run.py`, `r1/c3/a4_freeze.py`, `r1/tests/test_c3_a4_run.py`, and `r1/tests/test_c3_a4_freeze.py`.

The reviewer did not write or edit candidate code, did not run pytest or any other test suite, and did not open credential, sealed, label, or evaluation data. Review consisted of read-only source/diff inspection, `git diff --check`, exact-scope and frozen-path checks, and verification of the root-supplied matched test evidence recorded below.

## Findings and disposition

1. **Blocker: none. Major: none. Minor: none.**
2. **P3 v1/v2 admission — accepted.** `a4_run._receipt_split_assignment` refuses a missing, non-string, malformed, or unpinned `split_sha256` unless it is an exact member of `p3_split.VERSION_OF_SHA`. It then loads both the receipt-cited split and the primary record's split through `p3_split.load_pinned`, which enforces the pinned bytes and generator equality. This matches the `p3_split` contract that both v1 and v2 remain admissible and the existing `arms_freeze`/`release._row_assignment` behavior.
3. **Assignment identity and coverage — accepted.** The helper compares the complete assignment rows for every instance of the source's nodes: all eight `p3_split.T0_NODES` for Sweep 2, or the primary record's T1 suites for G.5. A missing source node or any differing instance/node/tier/split assignment is refused. For the signed v1 Sweep 2 receipt against the v2 primary, the T0 assignments are identical; for G.5, the common v1-node assignments are identical. The helper returns the receipt-cited assignment actually used downstream.
4. **Strict receipt and table checks preserved — accepted.** Source, `stage: traindev`, tier, `evaluation_rows == 0`, and forbidden outcome-field checks remain in place. Receipt bytes are still hash-checked against the primary receipt pin before validation; feature-table raw-byte hashes, roster digests, primary-record hash, A1 constants, repeat-key pins, and manifest bindings are unchanged. The freeze checker still requires a dictionary receipt and a non-boolean integer zero evaluation count.
5. **Freeze exception conversion — accepted.** `a4_freeze._check_sources` calls the same admission helper and converts both `ProtocolStop` and `p3_split.SplitError` into `A4FreezeError`, preserving fail-closed checker behavior for unpinned/malformed splits and assignment mismatches.
6. **n4 PRE-DUP source identity — accepted.** Runner and checker now call the same `_primary_dev_sources` helper. It supplies explicit split digests `[v1, primary G.5 pin, v1]` for `[sweep2, g5, sweep1]`; the signed Sweep 1/2 receipts cite v1 and its T0 block is identical in v2. The regression test asserts that exact digest vector and retains a synthetic `openml_wdbc` repeat-key row, so WDBC is not lost from the T0 repeat-key source. The full synthetic freeze fixture exercises the real checker with a v1 Sweep 2 receipt against a v2 primary.
7. **No other admissible-set equality remains — accepted.** The remaining `manifest.split_file == primary.split_file` comparisons are strict self-consistency checks on a manifest written from the same pinned primary value. Primary split loading and the G.5 source pin are not receipt-equality gates. No other A4 comparison was found that rejects a P3-admissible receipt split.
8. **Frozen scope — accepted.** The delta is exactly the four authorized files. `release.py`, `arms_freeze.py`, `p3_split.py`, both split files, the primary arms record, A4 amendment, authorization draft, and all authorization/arms-frozen documents are unchanged. No signed table or frozen pin changed.
9. **Tests and synthetic-only data — accepted.** The new tests cover v1-receipt/v2-primary acceptance, an unpinned digest and a non-string malformed digest, missing source-node coverage/assignment mismatch refusal, and exact per-source digest identity with a WDBC repeat-key row. Existing tests continue to cover receipt-hash and evaluation-row refusals. Changed-test tables, receipts, labels, predictions, and repeat keys are synthetic; the real split files used are label-free pinned P3 assignments. No test or evaluation label is read.

This verdict accepts the code delta only. It does not authorize an A4 run, a supplementary freeze, or any test/evaluation release.

## Test evidence

Root supplied the following evidence for the exact reviewed tip; the reviewer did not rerun it.

### Focused tests

Command:

```text
TMPDIR=<fresh> AR_HARNESS_ROOT=<existing D3c harness> PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_c3_a4_run.py r1/tests/test_c3_a4_freeze.py r1/tests/test_p3_split.py
```

Result: **134 passed, 7 skipped in 59.31s**. Log SHA-256: `560cd05270b257799387a9fb9d2f15bb790ec31ca89262b90deb1cc97606a920`.

### Matched full suite

| Run | Exact commit | Result | FAILED/ERROR IDs | Log SHA-256 |
| --- | --- | --- | --- | --- |
| Base | `1aa8a6a7c05096ba8410159537dc5dfc22b84ace` | 172 failed, 5322 passed, 182 skipped, 2 warnings, 27 errors in 757.92s | 199 | `f5a7ff0d9450cf52ce15d0e18f9acca91effe65e37fed4984bd176def47cb4ee` |
| Tip | `c04ffc2aeba790d4dd75382d16e298504229363d` | 172 failed, 5327 passed, 182 skipped, 2 warnings, 27 errors in 758.49s | 199 | `753282b973f69dce554015d8c9862d429657b5b8ecc2b0fe04e67b673bb946eb` |

The exact FAILED/ERROR ID comparison has **199 base IDs, 199 tip IDs, 0 new, and 0 missing**. Comparison JSON SHA-256: `281352b32949a67a90837b64abc1a49628fcaecaac4d1e4310c518b9f289aa12`. The five additional passes are the five new focused test cases; all pre-existing full-suite failures/errors are unchanged.

`git diff --check 1aa8a6a7c05096ba8410159537dc5dfc22b84ace..c04ffc2aeba790d4dd75382d16e298504229363d` passed.

## Required hashes

| Item | SHA-256 / commit |
| --- | --- |
| Base commit | `1aa8a6a7c05096ba8410159537dc5dfc22b84ace` |
| Exact reviewed tip | `c04ffc2aeba790d4dd75382d16e298504229363d` |
| Reviewed tip tree | `0eecf8f1f4e23b48fffdf2e997a13bceeca7f092` |
| `r1/c3/a4_run.py` at tip | `2c3d7c1c4869b94c7aab3e7a2f03854e122f1cd0d0468394307ca278d3ed8056` |
| `r1/c3/a4_freeze.py` at tip | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/tests/test_c3_a4_run.py` at tip | `4f28e0246aa61054c6ad7037891d034435807e98aa288d5956bdb8c2ac45a502` |
| `r1/tests/test_c3_a4_freeze.py` at tip | `a81b362d0ca8ba9f91cd0d82227bb5e1eb5c728c59f9332fa4165cf840cd2bc0` |
| Primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| P3 split v1 | `b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569` |
| P3 split v2 | `4dd46796e50ec188b5f89ebc8f4c04e6ab60a5056f124538936dd1bb5d6ae53a` |
| `r1/c3/p3_split.py` | `fd3e436af4729b3588bb3ae4a9b249f74b7eec734293cf2f7b578241b0be2207` |
| `r1/c3/arms_freeze.py` | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| `r1/c3/a4_contract.py` | `8eebc6e83e28f28b9748796e79ea419fa0e3a183ec67077b5961e5c7a4070287` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| A4 authorization draft | `4727cb4d00e590bf430a52c3fffe59613ee25934924edf10f3c3b4a17786452a` |
| Focused test log | `560cd05270b257799387a9fb9d2f15bb790ec31ca89262b90deb1cc97606a920` |
| Base full-suite log | `f5a7ff0d9450cf52ce15d0e18f9acca91effe65e37fed4984bd176def47cb4ee` |
| Tip full-suite log | `753282b973f69dce554015d8c9862d429657b5b8ecc2b0fe04e67b673bb946eb` |
| FAILED/ERROR comparison JSON | `281352b32949a67a90837b64abc1a49628fcaecaac4d1e4310c518b9f289aa12` |

## Structured binding

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "task": "local/20261210-01",
  "code_commit": "c04ffc2aeba790d4dd75382d16e298504229363d",
  "base_commit": "1aa8a6a7c05096ba8410159537dc5dfc22b84ace",
  "a4_run_sha256": "2c3d7c1c4869b94c7aab3e7a2f03854e122f1cd0d0468394307ca278d3ed8056",
  "a4_freeze_sha256": "c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8",
  "test_evidence": {
    "focused": {
      "summary": "134 passed, 7 skipped in 59.31s",
      "sha256": "560cd05270b257799387a9fb9d2f15bb790ec31ca89262b90deb1cc97606a920"
    },
    "full_suite": {
      "base": {
        "summary": "172 failed, 5322 passed, 182 skipped, 2 warnings, 27 errors in 757.92s",
        "failure_error_ids": 199,
        "sha256": "f5a7ff0d9450cf52ce15d0e18f9acca91effe65e37fed4984bd176def47cb4ee"
      },
      "tip": {
        "summary": "172 failed, 5327 passed, 182 skipped, 2 warnings, 27 errors in 758.49s",
        "failure_error_ids": 199,
        "sha256": "753282b973f69dce554015d8c9862d429657b5b8ecc2b0fe04e67b673bb946eb"
      },
      "new_failure_error_ids": 0,
      "missing_failure_error_ids": 0,
      "comparison_sha256": "281352b32949a67a90837b64abc1a49628fcaecaac4d1e4310c518b9f289aa12"
    }
  }
}
```

FINAL VERDICT: ACCEPTED
