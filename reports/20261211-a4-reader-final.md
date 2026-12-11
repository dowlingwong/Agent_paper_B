# A4 Sweep 1 / Sweep 2 NaN reader and all-eight-T0 population fix — ACCEPTED

for: compute

**Task ID.** `local/20261210-01` · A4 build-inputs compatibility follow-up.
**Base.** `origin/main` `394e6102951508511ee57c9c7287f128f5269f0c`.
**Deliverable.** `local-20261211-a4-sweep1-reader` @ `33861bf905f93c1ef0375faf8a2797a91c2cc74f`.
**Final review.** `review-20261211-a4-sweep1-reader` @ `6a1281fc8613a80804407095bde11a080e4299de`; **FINAL VERDICT: ACCEPTED** at the exact deliverable tip, no blocking/major/minor findings. The branch descends from the code tip and differs from it only by review documents.
**Supersedes.** the `b41e16ed6` checkpoint/review, whose non-`t0_nodes` filter was withdrawn after the coordinator's all-eight-T0 correction.

## Result (five lines)

- The signed Sweep 1, Sweep 2 and G.5 feature tables retain strict raw-byte SHA-256 checks before parsing; only scalar NaN in each source's declared nullable numeric feature fields is admitted. IDs, nodes, hashes, labels, categorical/code-state fields and all other JSON stay strict.
- A4 now uses all eight T0 nodes (`p3_split.T0_NODES`), including `openml_wdbc`, for arm inputs, Sweep 1 repeat keys, PRE-DUP population derivation and PRE-SELECT. The seven-node evaluation set is not used to filter A4 inputs. No rows are skipped by node.
- Runner build/load and the supplementary freeze checker apply the same parser and eight-node PRE-SELECT coverage. Unknown nodes and incomplete PRE-SELECT detail fail closed.
- Focused suite: **109 passed, 7 skipped in 58.84 s**. Matched full suites: base **212 failed / 5224 passed / 182 skipped / 27 errors**; tip **212 failed / 5252 passed / 182 skipped / 27 errors**; exact FAILED/ERROR IDs **239 vs 239, 0 new, 0 missing**.
- No host job, GPU lease, credential, real label, test/evaluation value or signed-file change occurred. The authorization draft remains unsigned.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Final code commit | `33861bf905f93c1ef0375faf8a2797a91c2cc74f` |
| Final review-only commit | `6a1281fc8613a80804407095bde11a080e4299de` |
| `r1/c3/a4_run.py` | `4aaa48798198fa57299e3b889ba4242b8cc0d06c35362afe6b21f94e070a5a41` |
| `r1/c3/a4_freeze.py` | `403c0419fab19f8115c7611c1c6deccc68d1a39c0a8b496cef25594d895a5c4f` |
| `r1/c3/release.py` (unchanged) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| `r1/tests/test_c3_a4_run.py` | `4c71f7650c158ad29845e311dfc04cb1403aadef40212b2a6c71ebf8f31297c4` |
| `r1/tests/test_c3_a4_freeze.py` | `d11d9a48a280bcdcc2cbc7020007af32e81d3d00e99d0cffd6235a1662a0f119` |
| Unsigned authorization draft | `1c90f14f128c9b98c8e0cae57b722fc09c2bb547c319471b03579d882c7ce090` |
| Sweep 1 table pin | `d0048567a4bedb8618bc174b0103ba07e71194de853c883d16699dab9afcd1d5` |
| Sweep 2 table pin | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` |
| G.5 table pin | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` |
| 6,658-ID roster | `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010` |
| Signed A4 amendment (unchanged) | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |

## Exact Compute rerun after coordinator publication

Use a **fresh full detached checkout** of the published code commit and a fresh artifact root. `RELEASE_ROOT` must be the same released train/dev root used by stopped attempt b; report 197 did not capture its absolute path, so do not guess it. The receipt arguments below are the exact paths required by `release.traindev_labels` beneath that root.

```bash
A4_CODE=/data1/zli538/a4_preflight_20261211/code
RELEASE_ROOT=/data1/zli538/a4_preflight_20261211/released  # replace only if attempt b used another root
cd "$A4_CODE"
test "$(git rev-parse HEAD)" = 33861bf905f93c1ef0375faf8a2797a91c2cc74f
test -z "$(git status --porcelain)"
python -m r1.c3.a4_run build-inputs \
  --artifact-root /data1/zli538/a4_preflight_20261211/inputs-20261211c \
  --repo-root "$A4_CODE" \
  --sweep2-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep2/proposals.jsonl \
  --g5-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/g5/proposals.jsonl \
  --sweep1-repeat-keys /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep1/proposals.jsonl \
  --receipt "sweep2=$RELEASE_ROOT/sweep2/traindev/RECEIPT.json" \
  --receipt "g5=$RELEASE_ROOT/g5/traindev/RECEIPT.json" \
  --release-root "$RELEASE_ROOT" \
  --runtime /data1/zli538/a4_preflight_20261211/runtime.json \
  --code-commit 33861bf905f93c1ef0375faf8a2797a91c2cc74f \
  --code-review-commit 6a1281fc8613a80804407095bde11a080e4299de \
  --roster-sha256 9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010
```

The input manifest must report 6,658 predictions and no excluded-node field. Continue with the already carded values-free Ada `measure` → pre-load `admit` → metadata-only `preflight`; no prediction run is authorized by this handoff. If any digest, roster, receipt or release-state check refuses, preserve the scene and report the STOP; do not edit a table or reuse an artifact root.

## Tests and evidence

Commands used a fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, no cacheprovider, serial execution and `--continue-on-collection-errors`; `AR_HARNESS_ROOT=/Users/wongdowling/Documents/autoresearch_harness`. LightGBM was absent, as in the base environment.

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-sweep1-evidence-20261211/` with verified `SHA256SUMS`:

- `focused-final.log` `03325cd93dc8963e22456cd7abc66dfb9b8120544eed632fc3b027c9a224c7c0`
- `base-full-suite.log` `08f6ab8a6558446619e134af3b202f1af35e1ea82b796824d31ad8190499e28b`
- `tip-full-suite.log` `d7abb79feda1560802081aedb8d95cc2185ea03b34a5fe0409263b48c6b7ee3b`
- `failure-id-comparison.json` `f5cfb5f0fdd67e0f178b6481d8e27a9dc7cdbe5e368b74d38256ab4157427411`

These are small value-free logs. The session sandbox does not grant the evidence-store path; the coordinator or an authorized session should move them to `~/PaperB_evidence/20261211/local-20261210-01/` with the manifest.

## Jobs and next

No Local job is registered. Compute 197's `tmux:a4-preflight-build-20261211b` ended at the parser STOP with no label/artifact/GPU; no A4 tmux session remains. HPO-REF and diagnostics jobs are separate and complete. After coordinator publication, Compute owns the rerun above; the author still owns the separate A4 run authorization and any test/evaluation release.

**Decided alone:** retained the source-specific strict parser, used the coordinator-corrected all-eight-T0 population, and stopped the obsolete `b41e16ed6` tip suite when the correction arrived rather than reporting it as final.
