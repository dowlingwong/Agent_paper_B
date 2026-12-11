# Independent tier-E re-review — A4 build-inputs NaN reader fix (R2)

## Target and scope

- Candidate branch: `local-20261211-a4-nan-reader`
- Exact final reviewed tip: `0d89bf898059453559a3341282c77e7d3ae8703f`
- Base: `origin/main` `969c9ba03ba8820788db12d077dc2f9ddbaac7c0`
- Prior candidate reviewed in R1: `9db8011f4653d1331333043214c09af37e458705`
- Prior NOT ACCEPTED review preserved at `review-20261211-a4-nan-reader` / `f1f50fab7294f378cff8a8dd462756dd1cdcbeca`
- R2 review-only worktree/branch: `.scratch/a4-nan-review-r2-20261211`, `review-20261211-a4-nan-reader-r2`, created at the exact final tip
- Scope: the complete `9db8011f..0d89bf898` remediation delta and the cumulative base-to-final tree. The cumulative diff changes only `r1/c3/a4_run.py`, `r1/tests/test_c3_a4_run.py`, and the unsigned authorization draft `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md`.
- Authority read: coordinator card `origin/coord/coordinator:tasks/local/20261210-01-a4-gate-release-path.md` and Compute STOP `origin/coord/compute:reports/20261210-197-a4-preflight-build-stop.md`.

No pytest or other test suite was run by this reviewer. All test results below are explicitly attributed to root.

## Test evidence supplied by root

- R1 candidate focused suite at `9db8011f4653d1331333043214c09af37e458705`: **70 passed in 33.43 s**.
- Final candidate focused suite at `0d89bf898059453559a3341282c77e7d3ae8703f`: **76 passed in 34.89 s**.
- Matched base full suite at `969c9ba03ba8820788db12d077dc2f9ddbaac7c0`: **150 failed, 3948 passed, 203 skipped, 186 errors in 564.57 s**.
- Final matched tip full suite at `0d89bf898059453559a3341282c77e7d3ae8703f`: **150 failed, 3968 passed, 203 skipped, 186 errors in 682.64 s**.
- Root compared the exact FAILED/ERROR ID sets: **336 IDs each, 0 new, 0 missing**. The tip adds 20 passes relative to base with identical failure/error sets.

## R1 B1 disposition — CLOSED

R1 B1 found that `_feature_table_jsonl` used all of generic `NUM_FEATURES` as its NaN allowlist, incorrectly admitting NaN in signed non-nullable fields, including all four G.5 code-state flags. The final candidate closes that finding:

1. `NAN_FEATURE_FIELDS` is source-specific (`r1/c3/a4_run.py:140-153`). A static AST comparison confirmed:
   - `sweep2` is exactly the seven T0 fields the featurizer can emit as NaN: `old_num`, `new_num`, `log_ratio`, `direction`, `last_key_delta_z`, `last_key_kept`, and `recorded_gain_z` (`r1/c3/features.py:407-432`).
   - `g5` is exactly the numeric subset of signed `NO_T1_SOURCE` (`sweep2/t1_tasl/g5_features.py:65-69`): `rows_log`, `n_features`, `n_classes`, `minority`, `old_num`, `new_num`, `log_ratio`, `direction`, `structural`, `active_key`, `key_edit_count`, `last_key_delta_z`, `last_key_kept`, `same_edit_count`, and `reverse_of_last_key_edit`.
2. The G.5 allowlist excludes `cfg_equals_incumbent`, `active_equals_incumbent`, `active_seen_before`, and `full_seen_before`, preserving D2 A/D9 B finiteness. It also excludes `recorded_gain_z`, which the T1 prompt schema requires to be finite.
3. `_feature_table_jsonl` now requires a keyword-only `source`, rejects unknown sources, and selects only that source's nullable set (`r1/c3/a4_run.py:233-244`, `:273-286`).
4. Both `build_inputs` branches and `load_signed_manifest` pass `source=source` (`r1/c3/a4_run.py:1178-1191`, `:1362-1370`). A repository-wide call-site search found no missing-source caller.
5. The acceptance fixture now uses signed-nullable `g5.rows_log`, not the forbidden `g5.cfg_equals_incumbent`. Six refusal fixtures cover T0 `rows_log`, G.5 `recorded_gain_z`, and all four G.5 code-state flags (`r1/tests/test_c3_a4_run.py:450-499`).

**Minor, non-blocking test-evidence clarification:** `_build` calls `build_inputs` before `load_signed_manifest` (`r1/tests/test_c3_a4_run.py:240-253`). Therefore the accepted-NaN fixtures traverse both paths, while the six refusal fixtures stop in `build_inputs` and do not independently reach the load path. Static call-site inspection confirms the load path uses the same source-specific reader and digest checks, so this is a coverage clarification, not a code defect.

No remaining blocking or major findings in the final candidate.

## Other bypass checks

Static inspection of the final reader and both call sites found the following protections intact:

- `Infinity` and `-Infinity` tokens are rejected by `parse_constant`; overflow such as `1e999` becomes a non-finite float and is rejected recursively by `_nonfinite_paths` (`r1/c3/a4_run.py:221-230`, `:254-286`).
- Nested dictionaries/lists outside an allowed top-level numeric feature are recursively checked. A nested NaN under a nullable-looking feature key is not treated as a permitted scalar missing value.
- Duplicate object keys are rejected at every nesting level by `object_pairs_hook`.
- Categorical feature keys and unknown feature keys are absent from both allowlists, so NaN there is refused. NaN in `features` itself, in IDs/hashes/labels, or in other top-level fields is refused.
- A numeric field may carry only scalar NaN. Infinity and overflow remain refused even when the field name is nullable.

## Preserved safeguards and unchanged scope

- **Raw-byte hashes:** `build_inputs` still hashes the original `raw` bytes before accepting rows and writes those same bytes (`r1/c3/a4_run.py:1189-1192`, `:1303-1305`). `load_signed_manifest` still checks both the manifest entry digest and the signed primary-record digest before parsing (`r1/c3/a4_run.py:1366-1370`).
- **Sweep 1:** both build and load paths still use `_strict_jsonl` for Sweep 1 repeat keys (`r1/c3/a4_run.py:1200-1208`, `:1384-1387`).
- **Receipts, manifests, outputs, and HTTP metadata:** no non-feature-table call site changed. Receipts, the input manifest, STOP/prediction/replay artifacts, runtime/lease JSON, and HTTP metadata continue through `_strict_json` or `_strict_jsonl`.
- **Release pin:** `r1/c3/release.py` is byte-identical to the base and hashes to the required `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`.
- **Signed material:** the signed A4 amendment remains `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`; no signed file, table, or pin changed. The authorization remains unsigned (`approved: false`), and its feature-table/label-table pins are unchanged. Its new paragraph accurately states the source-specific nullable boundary and G.5 D2 A/D9 B finiteness.
- **Diff hygiene:** `git diff --check` is clean. The cumulative diff is 161 insertions and 3 deletions across exactly the three declared files.

## Required hashes

| Item | SHA-256 / value |
|---|---|
| Final candidate code commit | `0d89bf898059453559a3341282c77e7d3ae8703f` |
| `r1/c3/a4_run.py` at final candidate | `04bfee890e242a1f0ca5a65e2bb94470762e022d4c4f12c6e24b68d6047d38b1` |
| `r1/c3/release.py` at final candidate and base | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Final candidate test file | `8e3f247e846eb8563ff96da7c597a25a98b44b8377fcc348c2f3eec2c6c6a82c` |
| Unsigned authorization draft at final candidate | `b9d8e64307675d05c28aec5e5a885c3318dd6d896d9f46f8a6bc172cf94b3058` |
| Prior R1 candidate / code SHA-256 | `9db8011f4653d1331333043214c09af37e458705` / `cd8abcec0a43f285124eb7d87daac72c43dba64dd1e238aff64d0de9c5643add` |
| Prior NOT ACCEPTED review commit | `f1f50fab7294f378cff8a8dd462756dd1cdcbeca` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Confirmed primary arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Sweep 2 table pin | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` |
| G.5 table pin | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` |
| Sweep 1 repeat-keys pin | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| 6,658-ID roster digest | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Coordinator card read | `6ff1d7e656b822c80dc46fd331bfc623356fe5c198be841abf8340e71b9ea91f` |
| Compute STOP read | `95a5ef5a2395e45d3702a02ebdc89dfc573c281ca5a14686623853ef37c9350e` |

## Structured binding

```json
{
  "schema": "r1_c3_independent_review_binding/v1",
  "verdict": "ACCEPTED",
  "code_commit": "0d89bf898059453559a3341282c77e7d3ae8703f",
  "code_sha256": "04bfee890e242a1f0ca5a65e2bb94470762e022d4c4f12c6e24b68d6047d38b1"
}
```

FINAL VERDICT: ACCEPTED @ 0d89bf898059453559a3341282c77e7d3ae8703f — R1 B1 is closed; no blocking or major findings remain; root's matched full-suite comparison has zero new and zero missing FAILED/ERROR IDs. This accepts the reader-fix code only and does not authorize the A4 run or any test/evaluation release.
