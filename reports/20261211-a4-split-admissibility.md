# local/20261210-01 — A4 P3 split admissibility fix (ACCEPTED)

for: compute

**Task ID.** `local/20261210-01`, A4 build-inputs split-admissibility unit.

**Base.** `origin/main` `1aa8a6a7c05096ba8410159537dc5dfc22b84ace`.

**Deliverable branch.** `local-20261211-a4-split-admissibility` @ `c04ffc2aeba790d4dd75382d16e298504229363d`, pushed.

**Review branch.** `review-20261211-a4-split-admissibility` @ `35e29160521be08307cfcfedf1d9f9f6c96357bb`, pushed; **FINAL VERDICT: ACCEPTED** for the exact candidate tip.

## Result (five lines)

- Replaces the two blocking receipt/split equality gates in `a4_run._validate_receipt` and `a4_freeze._check_sources` with the signed P3 admissibility rule: a receipt may cite v1 while the confirmed primary record pins v2.
- Loads both pinned split files, requires every instance of the receipt source's nodes to have exactly the primary assignment, and refuses unpinned/malformed digests, missing source nodes and assignment differences.
- Keeps source/stage/tier, zero-evaluation-row, forbidden-field, receipt-hash, table-hash, primary-record, A1 and T1-node checks strict; `release.py` and all signed files are unchanged.
- Carries n4 through one shared `_primary_dev_sources` helper used by both runner and checker, with explicit Sweep 1/2 v1 and G5 primary split digests and a WDBC repeat-key identity test.
- No host job, SSH session, GPU lease, credential, sealed label or evaluation value was touched; this is a values-free engineering fix, not a run authorization.

Compute 211's AST sweep found only these two receipt/split equality gates. The remaining comparisons against the primary record are strict table, receipt, primary-record or A1 pins, or manifest `split_file` self-consistency checks written from the same primary value; none treats an admissible P3 split as a set and remains blocking.

## Tests

- Focused `r1/tests/test_c3_a4_run.py r1/tests/test_c3_a4_freeze.py r1/tests/test_p3_split.py`: **134 passed, 7 skipped in 59.31 s**.
- Full base `1aa8a6a7c`: **172 failed, 5322 passed, 182 skipped, 2 warnings, 27 errors in 757.92 s**.
- Full tip `c04ffc2ae`: **172 failed, 5327 passed, 182 skipped, 2 warnings, 27 errors in 758.49 s**.
- Exact full-suite FAILED/ERROR IDs: **199 base / 199 tip, 0 new, 0 missing**. The five additional passes are the new split-admissibility regressions.
- Both full runs used `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`, LightGBM off the path, a fresh `TMPDIR`, one-thread BLAS/OpenMP limits and serial execution. Optional-`torch` collection errors are identical on base and tip.

## Independent review

The fresh tier-E reviewer checked the exact four-file delta, P3 v1/v2 contract, fail-closed receipt handling, exception conversion in the checker, frozen-pin preservation, n4 source identity and synthetic test coverage. Final verdict: **ACCEPTED** at `c04ffc2ae` with no blocking findings.

Review file: `docs/r1/reviews/A4_SPLIT_ADMISSIBILITY_INDEPENDENT_REVIEW_20261211.md`.

## Required hashes

| Item | SHA-256 / commit |
|---|---|
| Candidate tip | `c04ffc2aeba790d4dd75382d16e298504229363d` |
| Review tip | `35e29160521be08307cfcfedf1d9f9f6c96357bb` |
| Patch versus base | `ea56b907461a200e57ca4d0b9e8ca12c80e889e378f2d543a24c403c357837d8` |
| `r1/c3/a4_run.py` | `2c3d7c1c4869b94c7aab3e7a2f03854e122f1cd0d0468394307ca278d3ed8056` |
| `r1/c3/a4_freeze.py` | `c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8` |
| `r1/tests/test_c3_a4_run.py` | `4f28e0246aa61054c6ad7037891d034435807e98aa288d5956bdb8c2ac45a502` |
| `r1/tests/test_c3_a4_freeze.py` | `a81b362d0ca8ba9f91cd0d82227bb5e1eb5c728c59f9332fa4165cf840cd2bc0` |
| `r1/c3/release.py` (unchanged) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Review file | `3633f05e63dadf9fe9834446a5867b3473e04f14fe5b30469f0a2d1f9a8b4244` |
| Focused log | `560cd05270b257799387a9fb9d2f15bb790ec31ca89262b90deb1cc97606a920` |
| Base full-suite log | `f5a7ff0d9450cf52ce15d0e18f9acca91effe65e37fed4984bd176def47cb4ee` |
| Tip full-suite log | `753282b973f69dce554015d8c9862d429657b5b8ecc2b0fe04e67b673bb946eb` |
| Full-suite comparison | `281352b32949a67a90837b64abc1a49628fcaecaac4d1e4310c518b9f289aa12` |

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-split-evidence-20261211/` with verified `SHA256SUMS`. The session sandbox previously denied writes to `~/PaperB_evidence`; an authorized session should move these small value-free logs to the evidence store.

## Exact Compute handoff

Do not run this until the coordinator has merged the candidate and review-only descendant to `main`. Use a fresh full detached checkout, require both commits to be ancestors of `origin/main`, and use a new attempt directory. `20261211f` is the next suffix after sealed STOPs `c/d/e`; if it already exists, choose the next free suffix and do not reuse any stopped attempt.

```bash
set -euo pipefail
CODE=c04ffc2aeba790d4dd75382d16e298504229363d
REVIEW=35e29160521be08307cfcfedf1d9f9f6c96357bb
RUN=/data1/zli538/a4_preflight_20261211f
ART="$RUN/inputs-20261211f"
RELEASE=/data1/zli538/paperb_p4_phase2_20261206/inputs/release
TABLES=/data1/zli538/paperb_p4_phase2_20261206/inputs/tables

git fetch origin
git merge-base --is-ancestor "$CODE" origin/main
git merge-base --is-ancestor "$REVIEW" origin/main
git checkout --detach "$CODE"
test -z "$(git status --porcelain)"
test ! -e "$RUN"
mkdir -p "$RUN"
cp /data1/zli538/a4_preflight_20261211e/runtime.json "$RUN/runtime.json"
test "$(shasum -a 256 "$RUN/runtime.json" | awk '{print $1}')" = \
  a3cba915dfdce818937ef36a91dcbae7b10dd87e04fc4ded12d8b127dd6c5a99

python -m r1.c3.a4_run build-inputs \
  --artifact-root "$ART" \
  --sweep2-table "$TABLES/sweep2/proposals.jsonl" \
  --g5-table "$TABLES/g5/proposals.jsonl" \
  --sweep1-repeat-keys "$TABLES/sweep1/proposals.jsonl" \
  --receipt sweep2="$RELEASE/sweep2/traindev/RECEIPT.json" \
  --receipt g5="$RELEASE/g5/traindev/RECEIPT.json" \
  --release-root "$RELEASE" \
  --runtime "$RUN/runtime.json" \
  --code-commit "$CODE" \
  --code-review-commit "$REVIEW" \
  --roster-sha256 9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010
```

After PASS, confirm `dropped_forbidden_fields == {"sweep1": {"metric": 4999}, "sweep2": {"metric": 5012}, "g5": {}}` and record the manifest/input hashes. Only then follow the card's order: measure → admit → preflight → train/dev dry-run on a leased RTX 6000 Ada. Do not take a GPU lease or start a server for a failed `build-inputs`.

## Jobs and recorded IDs

- Local full-suite jobs `bash-32a0da9b43cb44eb` (base) and `bash-84b1cad4a60c4ea0` (tip) completed. No Local host job was submitted.
- Compute 211/212 records no live A4/D.3c/HPO/diagnostics job. `a4-build-inputs-20261211c/d/e` are sealed STOPs and must not be reused.
- The next Compute submission must be the new `20261211f` (or next free) values-free `build-inputs` above, after publication.

## What happens next

1. **Coordinator:** merge `c04ffc2ae` and its review-only descendant through the normal reviewed-unit path, then update the A4 draft authorization's `code_commit` / `code_review_commit` as required.
2. **Compute:** run the exact values-free command above from the published commit, confirm the dropped-field counts and hashes, then continue the A4 card in order.
3. **Local:** after this report, re-fetch the queue. D.3c C4 is accepted and reported; the fixed smoke fixture is the next D.3c desk unit, but `tasks/local/00-PRIORITY.md` keeps A4 first until it is merged. If A4 is not yet merged, report that dependency rather than starting another D.3c unit.
4. **Do not rerun** houseprice, HPO-REF, theory diagnostics, values-free counts or A4 attempts `c/d/e`.

**Decided alone:** used one shared admissibility/assignment helper for both A4 gates; compared complete source-node assignment maps rather than digest equality alone; made the PRE-DUP split pins explicit and shared; preserved all signed pins and `release.py`; made no remote job submission.
