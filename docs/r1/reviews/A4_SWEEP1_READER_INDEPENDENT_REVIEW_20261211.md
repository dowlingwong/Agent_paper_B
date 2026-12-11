# Independent tier-E review — A4 Sweep 1 NaN reader and sensitivity-node accounting

## Target and scope

- Candidate: `local-20261211-a4-sweep1-reader`
- Exact reviewed tip: `b41e16ed6e7b027d392910749e757119ba7432e5`
- Base: `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c`
- Task: `local/20261210-01`, final B1 / Compute 201 instructions.
- Reviewer: fresh subagent `a4-sweep1-reviewer`; it did not write or edit the candidate.
- Scope: cumulative five-file delta (`r1/c3/a4_run.py`, `r1/c3/a4_freeze.py`, both A4 test files, unsigned authorization draft).

No signed file, table, label, test/evaluation value, host or GPU was accessed. The review accepts code only; it authorizes no A4 run or release.

## Verdict

**FINAL VERDICT: ACCEPTED @ b41e16ed6e7b027d392910749e757119ba7432e5.** No blocking or major findings.

### Findings

- **Blocking:** none.
- **Major:** none.
- **Minor (non-blocking):** `sweep1_excluded_nodes` is compared by dictionary equality without an independent non-boolean integer check on `n_rows`; JSON `653.0` therefore compares equal to derived integer `653`. Runner and checker share the same derivation, so no accounting divergence was found. The runner emits an integer. Explicit type/nonnegative validation would close this canonical-strictness minor.

## Evidence checked

- `NAN_FEATURE_FIELDS["sweep1"]` equals the Sweep 2 nullable set. G.5 code-state flags and `recorded_gain_z` remain outside the allowlist.
- `_feature_table_jsonl` admits only scalar NaN in direct source-nullable numeric feature fields. It refuses Infinity, -Infinity, overflow (`1e999`), duplicate keys, nested non-finite values and non-finite values outside permitted fields.
- Runner build/load paths and the supplementary freeze checker verify raw table bytes before parsing and preserve the signed bytes.
- `_sweep1_primary_rows` is shared by runner and checker. Non-empty non-`t0_nodes` rows are explicitly excluded before repeat-key validation and population derivation; `{n_rows, nodes}` is recorded and rederived in both paths.
- Kept Sweep 1 rows retain duplicate-ID, node, repeat-key hash type/nonempty, forbidden-field, split and population checks.
- `r1/c3/release.py` is byte-identical to base, Git blob `abee34c2a178e6e3d58eb105582df2ec2f3c5814`.
- The authorization remains unsigned (`approved: false`). `git diff --check` is clean.

## Tests

- Reviewer independent focused run: **108 passed, 7 skipped in 60.18 s**.
- Root focused run: **108 passed, 7 skipped in 56.78 s**.
- The reviewer did not run the full suite concurrently. Root's matched base/tip full-suite and exact FAILED/ERROR ID comparison remain the merge gate; this document makes no independent full-suite claim.

## Required hashes

| Item | SHA-256 |
|---|---|
| `r1/c3/a4_run.py` | `dd1ee47235a86597dc2bf758c16aaa4adc91f1ed478d20d258a3b5f820ccbf8a` |
| `r1/c3/a4_freeze.py` | `259c390a122b43f371d9116fa2adf9336cc296b8fa22950851ea0dbf6a60fe05` |
| `r1/c3/release.py` | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| `r1/tests/test_c3_a4_run.py` | `8bc709b3200d8d64f9f351103af0dd2b5dc1a6a1e9da4d22f6e41068a80f55e9` |
| `r1/tests/test_c3_a4_freeze.py` | `339d57b48c485ca166c1aece2f3562ce3a70a8d1eb62c94adb96ec45b00700df` |
| Unsigned authorization draft | `70358405a7e2db471c5561343262f350a98ca514c96bcf71a718a3ba3d71cc75` |

## Structured binding

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "code_commit": "b41e16ed6e7b027d392910749e757119ba7432e5",
  "code_sha256": "dd1ee47235a86597dc2bf758c16aaa4adc91f1ed478d20d258a3b5f820ccbf8a"
}
```
