# Independent tier-E review — A4 build-inputs NaN reader fix

## Target and scope

- Candidate branch: `local-20261211-a4-nan-reader`
- Exact reviewed tip: `9db8011f4653d1331333043214c09af37e458705`
- Base: `origin/main` `969c9ba03ba8820788db12d077dc2f9ddbaac7c0`
- Review-only worktree/branch: `.scratch/a4-nan-review-20261211`, `review-20261211-a4-nan-reader`, created at the exact candidate tip
- Scope: the complete base-to-tip diff and surrounding reader/call-site code. The diff changes only `r1/c3/a4_run.py`, `r1/tests/test_c3_a4_run.py`, and the unsigned authorization draft `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md`.
- Authority read: coordinator card `origin/coord/coordinator:tasks/local/20261210-01-a4-gate-release-path.md` and Compute STOP `origin/coord/compute:reports/20261210-197-a4-preflight-build-stop.md`.

No pytest or other test suite was run by this reviewer. All test results below are explicitly attributed to root.

## Test evidence supplied by root

- Candidate focused suite at `9db8011f4653d1331333043214c09af37e458705`: **70 passed in 33.43 s**.
- Matched base full suite at `969c9ba03ba8820788db12d077dc2f9ddbaac7c0`: **150 failed, 3948 passed, 203 skipped, 186 errors in 564.57 s**.
- The matched tip full suite was still running serially when this review was written. No tip full-suite result is claimed here.

## Findings and disposition

### B1 — MAJOR / BLOCKING: the NaN allowlist is the entire generic numeric feature set, including fields whose signed schema forbids NaN

`_feature_table_jsonl` accepts a non-finite feature value whenever its key is in `r1.c3.features.NUM_FEATURES` and the value is NaN (`r1/c3/a4_run.py:257-266`). `NUM_FEATURES` is only the generic numeric/categorical split; it is not a source-specific missing-value allowlist. It includes, among others, `cfg_equals_incumbent`, `active_equals_incumbent`, `active_seen_before`, and `full_seen_before` (`r1/c3/features.py:93-100`). The T0 featurizer also always computes fields such as `rows_log`, the four code-state flags, counts, and budget fields; its NaN-producing assignments are the non-numeric/missing old-new values, absent per-key history, and absent first metric (`r1/c3/features.py:407-432`). The candidate nevertheless admits NaN in all of those generic numeric fields.

That is too broad for the signed G.5 schema:

- R1-T1-FEAT-DECISIONS D2 A defines those four fields as code-state counterparts, and D9 B requires the assembly to STOP on non-zero `raw_state_missing` or `flag_mismatch` counts.
- `sweep2/t1_tasl/g5_features.py:69` identifies `cfg_equals_incumbent` and `full_seen_before` as raw-state fields; `sweep2/t1_tasl/g5_assemble.py:35-36` and `:143-146` implement the D9 B STOP.
- `r1/c3/train/serialize_t1.py:133-145` explicitly refuses NaN in a code-state flag because an assembled G.5 table cannot carry it.

The new tests codify the violation rather than catching it. `test_build_inputs_preserves_signed_nan_feature_bytes` is parametrized with `("g5", "cfg_equals_incumbent")` (`r1/tests/test_c3_a4_run.py:450-461`). Its `_build` helper calls both `build_inputs` and `load_signed_manifest` (`r1/tests/test_c3_a4_run.py:240-253`), and the test asserts that the NaN survives both paths. Thus a G.5 row with NaN in a signed non-nullable code-state field is accepted by both reviewed entry points.

The raw-byte SHA-256 pins remain in place, so this finding does not show that the real signed table was changed. It does show a fail-open parser boundary: if schema-invalid bytes are ever pinned, both entry points accept them, and the added regression test requires that acceptance. This directly violates the requested rule to accept raw NaN only where the numeric feature schema permits missing values.

**Required correction:** use a source-specific allowlist derived from the signed featurizer missing-value rules, not all of `NUM_FEATURES`. At minimum, refuse NaN in the four G.5 code-state fields; the T0 allowlist should likewise exclude numeric fields that the T0 featurizer cannot emit as missing. Add refusal coverage through both `build_inputs` and `load_signed_manifest`, and align the unsigned authorization paragraph with the corrected boundary.

### Other bypass checks — no additional blocking finding in the changed reader

Static inspection of the changed reader and both call sites found the following protections intact:

- `Infinity` and `-Infinity` tokens are rejected by `parse_constant`; overflow such as `1e999` becomes a non-finite float and is rejected recursively by `_nonfinite_paths` (`r1/c3/a4_run.py:207-216`, `:238-270`).
- Nested dictionaries/lists outside an allowed top-level numeric feature are recursively checked. A nested NaN under a numeric-looking feature key is not treated as a permitted scalar missing value.
- Duplicate object keys are rejected at every nesting level by `object_pairs_hook`.
- Categorical feature keys and unknown feature keys are not in `NUM_FEATURES`, so NaN there is refused. NaN in `features` itself, in IDs/hashes/labels, or in other top-level fields is refused.
- The same `_feature_table_jsonl` reader is used by the byte-supplied and external-file branches of `build_inputs` (`r1/c3/a4_run.py:1162-1176`) and by `load_signed_manifest` (`r1/c3/a4_run.py:1346-1354`).

## Preserved safeguards and unchanged scope

- **Raw-byte hashes:** `build_inputs` still hashes the original `raw` bytes before accepting rows and writes those same bytes (`r1/c3/a4_run.py:1173-1176`, `:1287-1289`). `load_signed_manifest` still checks both the manifest entry digest and the signed primary-record digest before parsing (`r1/c3/a4_run.py:1350-1354`).
- **Sweep 1:** both build and load paths still use `_strict_jsonl` for Sweep 1 repeat keys (`r1/c3/a4_run.py:1184-1192`, `:1368-1379`).
- **Receipts, manifests, outputs, and HTTP metadata:** no non-feature-table call site was changed. Receipts, the input manifest, STOP/prediction/replay artifacts, runtime/lease JSON, and HTTP metadata continue through `_strict_json` or `_strict_jsonl`.
- **Release pin:** `r1/c3/release.py` is byte-identical to the base and hashes to the required `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993`.
- **Signed material:** the signed A4 amendment remains `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`; no signed file, table, or pin changed. The authorization remains unsigned (`approved: false`), and its feature-table/label-table pins are unchanged.
- **Diff hygiene:** `git diff --check` is clean. The complete diff is 130 insertions and 3 deletions across exactly the three declared files.

## Required hashes

| Item | SHA-256 / value |
|---|---|
| Candidate code commit | `9db8011f4653d1331333043214c09af37e458705` |
| `r1/c3/a4_run.py` at candidate | `cd8abcec0a43f285124eb7d87daac72c43dba64dd1e238aff64d0de9c5643add` |
| `r1/c3/release.py` at candidate and base | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Candidate test file | `ec2e278378a313de756bccf81e7265d00cd1378ff9b010de77a856ba942d7db6` |
| Unsigned authorization draft at candidate | `3bb0aef9f270a5f94a8b27229122cbde401573b22506674c489c81888e1c4c82` |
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
  "verdict": "NOT ACCEPTED",
  "code_commit": "9db8011f4653d1331333043214c09af37e458705",
  "code_sha256": "cd8abcec0a43f285124eb7d87daac72c43dba64dd1e238aff64d0de9c5643add"
}
```

FINAL VERDICT: NOT ACCEPTED @ 9db8011f4653d1331333043214c09af37e458705 — B1 is a blocking/major schema-allowlist defect. No accepted binding is pushed.
