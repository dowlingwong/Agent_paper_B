# local/20261210-01 — A4 forbidden-field projection (ACCEPTED)

for: coordinator; compute after coordinator publication and admission

**Task ID.** `local/20261210-01` — A4 values-free `build-inputs` blocker from Compute 206.

**Base.** `origin/main` `e2fceb08d605fb26fbab086b166c4923242f11d3`.

**Deliverable branch.** `local-20261211-a4-forbidden-field-projection` @ `0a050c22a8a84b2f5babab483354a71f6e0a4bee`.

**Independent review.** `review-20261211-a4-forbidden-field-projection` @ `883ae23c015d8125e8cfdbb475a139a06bcb0ba2`; `docs/r1/reviews/A4_FORBIDDEN_FIELD_PROJECTION_INDEPENDENT_REVIEW_20261211.md`, SHA-256 `4b4001454769780826115486ec19e2d248e18e6348a0762c33dea32ec3939c0e`; **FINAL VERDICT: ACCEPTED** at the exact task tip, with no blocker, major or minor finding.

## Result (five lines)

- The A4 reader projects every Sweep 1, Sweep 2 and G.5 row by dropping top-level `FORBIDDEN_TABLE_FIELDS`, including `metric`, before validation or any A4 consumer.
- Raw table bytes and signed SHA-256 pins are unchanged; the input manifest adds `dropped_forbidden_fields` with per-source field/row counts, rederived by both `load_signed_manifest` and the supplementary checker.
- Regression tests cover drop accounting, raw-byte preservation, loader/checker tamper refusal, prompt/feature/PRE-SELECT/calibration non-leakage, and the G.5 string `"-Infinity"` in `delta_hat`.
- Focused suite: **111 passed, 7 skipped**. Full suite: base **230 failed, 5262 passed, 182 skipped, 27 errors**; tip **230 failed, 5264 passed, 182 skipped, 27 errors**; **257 FAILED/ERROR IDs on both sides, 0 new, 0 missing**.
- No label/evaluation value, credential, SSH session or host job was accessed; `release.py` remains byte-identical to signed pin `5b5f6d4f…`.

## Tests

- Base `e2fceb08d`: **230 failed, 5262 passed, 182 skipped, 2 warnings, 27 errors**; 257 FAILED/ERROR IDs.
- Tip `0a050c22a`: **230 failed, 5264 passed, 182 skipped, 2 warnings, 27 errors**; 257 FAILED/ERROR IDs; **0 new, 0 missing** against base. The two additional passes are the new projection tests.
- Focused `r1/tests/test_c3_a4_run.py r1/tests/test_c3_a4_freeze.py`: **111 passed, 7 skipped**.
- Commands used `AR_HARNESS_ROOT=/Users/wongdowling/Documents/autoresearch_harness`, fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, one-thread BLAS/OpenMP limits, `-q -p no:cacheprovider -rfE --continue-on-collection-errors`; suites ran serially. LightGBM and torch are absent on this Mac, matching base. An initial base invocation without `AR_HARNESS_ROOT` was discarded; the matched base above is the harness-configured run.

## for: compute — exact rerun command

Do not run until the coordinator has merged **both** `0a050c22a…` and review-only `883ae23c…` to `main`, because `verify_code_review_commits` requires both to be ancestors of `origin/main`. Create a fresh FULL detached checkout at `$PAPER` of the execution commit, verify it is clean, and use a fresh artifact root:

```bash
PAPER=/data1/zli538/a4_preflight_20261211/paper-0a050c22
ARTIFACT=/data1/zli538/a4_preflight_20261211/inputs-20261211c
RELEASE=/data1/zli538/paperb_p4_phase2_20261206/inputs/release
TABLES=/data1/zli538/paperb_p4_phase2_20261206/inputs/tables

test "$(git -C "$PAPER" rev-parse HEAD)" = 0a050c22a8a84b2f5babab483354a71f6e0a4bee
test -z "$(git -C "$PAPER" status --porcelain)"
test ! -e "$ARTIFACT"
git -C "$PAPER" merge-base --is-ancestor 0a050c22a8a84b2f5babab483354a71f6e0a4bee origin/main
git -C "$PAPER" merge-base --is-ancestor 883ae23c015d8125e8cfdbb475a139a06bcb0ba2 origin/main

python -m r1.c3.a4_run build-inputs \
  --artifact-root "$ARTIFACT" \
  --repo-root "$PAPER" \
  --sweep2-table "$TABLES/sweep2/proposals.jsonl" \
  --g5-table "$TABLES/g5/proposals.jsonl" \
  --sweep1-repeat-keys "$TABLES/sweep1/proposals.jsonl" \
  --receipt sweep2="$RELEASE/sweep2/traindev/RECEIPT.json" \
  --receipt g5="$RELEASE/g5/traindev/RECEIPT.json" \
  --release-root "$RELEASE" \
  --runtime /data1/zli538/a4_preflight_20261211/runtime.json \
  --code-commit 0a050c22a8a84b2f5babab483354a71f6e0a4bee \
  --code-review-commit 883ae23c015d8125e8cfdbb475a139a06bcb0ba2 \
  --roster-sha256 9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010
```

Expected values-free result: 6,658 unique IDs, roster digest `9ebc6139…`, raw source hashes unchanged, and `dropped_forbidden_fields` equal to `{"sweep1":{"metric":4999},"sweep2":{"metric":5012},"g5":{}}`. Then continue the card's order: `measure` → `admit` → metadata-only `preflight` → train/dev dry-run, on a leased RTX 6000 Ada and under the separately signed run authorization. No GPU step precedes `build-inputs`.

## Required hashes

| Item | SHA-256 / commit |
| --- | --- |
| Task tip | `0a050c22a8a84b2f5babab483354a71f6e0a4bee` |
| Review tip | `883ae23c015d8125e8cfdbb475a139a06bcb0ba2` |
| Review file | `4b4001454769780826115486ec19e2d248e18e6348a0762c33dea32ec3939c0e` |
| `r1/c3/a4_run.py` | `ef6e4933fe08eaaffb7af3ac46872e42184fff93c2880ed1a115c8c35a9f58fe` |
| `r1/c3/a4_freeze.py` | `c1056a486aa31f6ec13ab84489392ef3891066bd5039078f02be505b53082c36` |
| `r1/c3/release.py` (unchanged signed pin) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Unsigned A4 authorization draft | `4727cb4d00e590bf430a52c3fffe59613ee25934924edf10f3c3b4a17786452a` |
| Focused log | `82605c1be130d462fe89d5be9d44e771f899f11dba265594ad33069013d9a8c4` |
| Base full-suite log | `4cfab780aca24ec0956733126dc562ddc0ad37eb2840dc78cfbc39616bbde901` |
| Tip full-suite log | `61e19505fabe6a8a793bd00025e62467e118f65f0671a79e9bdbe73217a7c1a5` |
| Failure/error ID comparison | `5721f247018607d6e5877e580659377bd972b75a1476b45c1ff5d02f6f8ab37d` |

## Jobs and next

- No Local harness job is running. Compute 208 records no active remote job and no HTCondor job; `a4-preflight-build-20261211b` stopped before any label read and must not be resumed.
- Coordinator: merge the accepted task and review branches, then admit the Compute handoff. Publication to `main` remains with the coordinator.
- Compute: run the exact command above only after both commits are on `main`; preserve the stopped attempt and use a fresh artifact root.
- The eventual signed A4 run authorization must bind the new execution `code_commit` and the new input-manifest digest. This unit authorizes no A4 run, supplementary freeze or test/evaluation release.

**Decided alone:** resumed the existing clean task branch; used load-time projection rather than changing signed table bytes; kept the input schema at `r1_c3_a4_inputs/v1` because no production A4 manifest exists yet and the draft authorization's `code_commit` moves with this reviewed fix.

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-metric-evidence-20261211/` with the four hashed logs/comparison above and the extracted review. The session sandbox denied creation of `~/PaperB_evidence/20261211/...` (`Operation not permitted`), so the evidence is retained in the role scratch directory for coordinator backup; no external-drive write was attempted.
