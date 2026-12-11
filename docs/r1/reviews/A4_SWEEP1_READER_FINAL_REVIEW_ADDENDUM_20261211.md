# Addendum — final all-eight-T0 A4 reader review

## Final target

- Candidate: `local-20261211-a4-sweep1-reader`
- Final reviewed tip: `33861bf905f93c1ef0375faf8a2797a91c2cc74f`
- Base: `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c`
- Supersedes the `b41e16ed6` verdict in this branch after the coordinator's card correction (lines 103–110).

**FINAL VERDICT: ACCEPTED @ 33861bf905f93c1ef0375faf8a2797a91c2cc74f.** No blocking, major or minor findings remain. The matched full-suite comparison is recorded below and passes the zero-new-failure gate.

## Corrected rule checked

- `sweep1_excluded_nodes` and `_sweep1_primary_rows` are removed from production code and both manifest schemas.
- Sweep 1 validation uses all eight `p3_split.T0_NODES` in runner build/load and the supplementary freeze checker. WDBC is accepted; unknown nodes are refused.
- Sweep 2 validation uses all eight T0 nodes in runner and checker. The seven-node evaluation set no longer filters A4 arm inputs.
- Runner and checker PRE-SELECT validation require exactly all eight T0 nodes plus signed T1 nodes; missing scores must be in `left_out`.
- `primary_dev_population` receives unfiltered Sweep 1 and Sweep 2 rows.
- Source-specific nullable-NaN parsing and raw-byte hash-before-parse remain intact. Infinity, overflow, duplicate keys, nested non-finite values and non-finite identity fields remain refused.
- `r1/c3/release.py` remains byte-identical to base, Git blob `abee34c2a178e6e3d58eb105582df2ec2f3c5814`.
- The unsigned authorization states the all-eight rule and preserves all signed pins. No label/test/evaluation access was introduced.

## Tests

- Root final focused suite: **109 passed, 7 skipped in 58.84 s**.
- Reviewer independent targeted run: **6 passed in 25.31 s**, plus parser/node contract probes.
- Root matched full suites, fresh `TMPDIR`, no cacheprovider, serial execution, `--continue-on-collection-errors`, `AR_HARNESS_ROOT=/Users/wongdowling/Documents/autoresearch_harness`:
  - Base `394e61029`: **212 failed, 5224 passed, 182 skipped, 27 errors in 727.27 s**.
  - Tip `33861bf90`: **212 failed, 5252 passed, 182 skipped, 27 errors in 730.52 s**.
  - Exact FAILED/ERROR IDs: **239 base, 239 tip, 0 new, 0 missing**. The tip adds 28 passes.
- The reviewer did not run the full suite.

## Final hashes

| Item | SHA-256 |
|---|---|
| `r1/c3/a4_run.py` | `4aaa48798198fa57299e3b889ba4242b8cc0d06c35362afe6b21f94e070a5a41` |
| `r1/c3/a4_freeze.py` | `403c0419fab19f8115c7611c1c6deccc68d1a39c0a8b496cef25594d895a5c4f` |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| `r1/tests/test_c3_a4_run.py` | `4c71f7650c158ad29845e311dfc04cb1403aadef40212b2a6c71ebf8f31297c4` |
| `r1/tests/test_c3_a4_freeze.py` | `d11d9a48a280bcdcc2cbc7020007af32e81d3d00e99d0cffd6235a1662a0f119` |
| Unsigned authorization draft | `1c90f14f128c9b98c8e0cae57b722fc09c2bb547c319471b03579d882c7ce090` |

## Structured binding

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "code_commit": "33861bf905f93c1ef0375faf8a2797a91c2cc74f",
  "code_sha256": "4aaa48798198fa57299e3b889ba4242b8cc0d06c35362afe6b21f94e070a5a41"
}
```
