# local/20261210-01 — A4 signed-feature-table NaN reader fix (ACCEPTED)

for: coordinator; compute after coordinator publication

**Task ID.** `local/20261210-01`, coordinator update “A4 build-inputs STOP (compute 197) — fix the runner's JSON reader”.

**Base.** `origin/main` `969c9ba03ba8820788db12d077dc2f9ddbaac7c0`. The queue was refreshed after the candidate completed: `origin/main` `cddfdf26dfc74c91da8fa438725ad7bc27c1af3c`, `origin/coord/coordinator` `2077df9516f7796e6c255443fa9bba1851b9cad9`.

**Deliverable branch.** `local-20261211-a4-nan-reader` @ `0d89bf898059453559a3341282c77e7d3ae8703f`, pushed.

**Review branches.**
- R1 NOT ACCEPTED: `review-20261211-a4-nan-reader` @ `f1f50fab7294f378cff8a8dd462756dd1cdcbeca`.
- R2 ACCEPTED: `review-20261211-a4-nan-reader-r2` @ `ce7a14fce0e48d9fd86fe45614cfc3ea05814522`.

## Result (five lines)

- Adds a feature-table-only JSONL reader for the signed Sweep 2 and G.5 tables, preserving their raw NaN-bearing bytes and SHA-256 checks.
- NaN is admitted only in the seven nullable T0 fields or the numeric G.5 `NO_T1_SOURCE` fields; all four G.5 code-state flags remain finite under D2 A/D9 B.
- Sweep 1 repeat keys, receipts, manifests, outputs and HTTP metadata keep their strict readers. Infinity, `1e999` overflow, nested non-finite values, duplicate keys and NaN in IDs/hashes/labels/categorical or unknown fields are refused.
- The unsigned authorization draft now states that its `code_commit` must contain this reader fix; no signed note, table, label pin or `release.py` byte changed.
- Independent tier-E R2 review is **ACCEPTED** at the exact candidate tip; the matched full suite has **0 new and 0 missing FAILED/ERROR IDs** against base.

## Tests

Commands used a fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, one-thread BLAS/OpenMP limits, no cacheprovider and serial execution. LightGBM state is unchanged between the matched runs.

- Focused final candidate: `python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_c3_a4_run.py` — **76 passed in 34.89 s**.
- Base `969c9ba03`: **150 failed, 3948 passed, 203 skipped, 186 errors in 564.57 s**.
- Tip `0d89bf898`: **150 failed, 3968 passed, 203 skipped, 186 errors in 682.64 s**.
- Exact FAILED/ERROR ID comparison: **336 base IDs, 336 tip IDs, 0 new, 0 missing**. The 20 additional passes are the new reader regressions.
- `git diff --check origin/main...HEAD`: **PASS**.

The first tip suite (`bash-c70761712efb4188`) was killed and discarded after R1 found the overbroad allowlist; it is not evidence for the final tip. The final suite job `bash-72133e40e7dd4118` completed and was collected.

## Independent review

- R1 @ `9db8011f4`: **NOT ACCEPTED**. B1 found that generic `NUM_FEATURES` admitted NaN in signed non-nullable G.5 code-state fields.
- R2 @ `0d89bf898`: **FINAL VERDICT: ACCEPTED**. B1 is closed; no blocking or major findings remain. The review discloses one non-blocking evidence clarification: accepted-NaN fixtures traverse both build and load, while refusal fixtures stop in `build_inputs`; static inspection confirms the load path uses the same source-specific reader and digest checks.
- Review file: `docs/r1/reviews/A4_NAN_READER_INDEPENDENT_REVIEW_20261211.md` on the R2 review branch. The reviewer ran no tests; all test evidence above is root-attributed.

## Required hashes

| Item | SHA-256 / value |
|---|---|
| Candidate commit | `0d89bf898059453559a3341282c77e7d3ae8703f` |
| `r1/c3/a4_run.py` | `04bfee890e242a1f0ca5a65e2bb94470762e022d4c4f12c6e24b68d6047d38b1` |
| `r1/tests/test_c3_a4_run.py` | `8e3f247e846eb8563ff96da7c597a25a98b44b8377fcc348c2f3eec2c6c6a82c` |
| Unsigned A4 authorization draft | `b9d8e64307675d05c28aec5e5a885c3318dd6d896d9f46f8a6bc172cf94b3058` |
| Accepted independent review | `3352141c159661a014b8ea1321f463f9b0d1e12d0bb41a399653c2c4789f4d85` |
| `r1/c3/release.py` (unchanged signed pin) | `5b5f6d4f397765bfc997c3ef39ef2b56c698f5e5130acf7d413968cc0672b993` |
| Signed A4 amendment (unchanged) | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Base full-suite log | `de875caee92fd7a9071c78ce9bf2d0a73953ecf67f9e244175f85475b9ec137e` |
| Final full-suite log | `b5afd4f5909a237eb5fd44b096e92a5c383c2e2588bddcb47403f9f8276c4118` |
| Final focused log | `696559caffaae747e15c71e1516ca9a707f330f1947b3f6bb0d5c02aec4f3a35` |
| Failure-ID comparison | `3e1bb8919ab23b7d9d9d9f7b32db817330fd4c3525bab622e64ba38392c54672` |
| Retained evidence `SHA256SUMS` | `95a3fb778e143f904b12c1d727b64d11a34ff1ed477f4017a428c16e61204628` |

## S3 and publication

The runner remains on the original signed `release.py` pin `5b5f6d4f…`. The held two-record release-binding branch is untouched. This unit changes no signed file and authorizes no A4 prediction, test-label access or evaluation-value access. Publication to `main` belongs to the coordinator.

## Compute handoff — exact rerun command

**for: compute**

After the coordinator publishes the candidate and accepted review, use a fresh full detached checkout of the execution commit and a fresh artifact root. Compute 197 did not commit the three receipt/release-root path values, so set `SWEEP2_RECEIPT`, `G5_RECEIPT` and `RELEASE_ROOT` verbatim from its preserved attempt-b intent; do not infer or substitute them. Every other argument below is exact.

```bash
set -euo pipefail
CODE_COMMIT='0d89bf898059453559a3341282c77e7d3ae8703f'
CODE_REVIEW_COMMIT='ce7a14fce0e48d9fd86fe45614cfc3ea05814522'
ARTIFACT_ROOT='/data1/zli538/a4_preflight_20261211/inputs-20261211c'
: "${SWEEP2_RECEIPT:?copy the exact attempt-b sweep2 receipt path}"
: "${G5_RECEIPT:?copy the exact attempt-b g5 receipt path}"
: "${RELEASE_ROOT:?copy the exact attempt-b release-root path}"
test ! -e "$ARTIFACT_ROOT"
git checkout --detach "$CODE_COMMIT"
python -m r1.c3.a4_run build-inputs \
  --artifact-root "$ARTIFACT_ROOT" \
  --sweep2-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep2/proposals.jsonl \
  --g5-table /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/g5/proposals.jsonl \
  --sweep1-repeat-keys /data1/zli538/paperb_p4_phase2_20261206/inputs/tables/sweep1/proposals.jsonl \
  --receipt "sweep2=$SWEEP2_RECEIPT" \
  --receipt "g5=$G5_RECEIPT" \
  --release-root "$RELEASE_ROOT" \
  --runtime /data1/zli538/a4_preflight_20261211/runtime.json \
  --code-commit "$CODE_COMMIT" \
  --code-review-commit "$CODE_REVIEW_COMMIT" \
  --roster-sha256 9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010
```

The runner must verify Sweep 2 `379b17ca…`, G.5 `e00dcaaa…`, Sweep 1 `d0048567…`, the 6,658-ID roster and both receipt pins before writing the immutable bundle. Then continue the already-carded values-free `measure` → `admit` → metadata-only `preflight` sequence under the separately signed authorization. No prediction or replay is authorized by this handoff.

## Evidence and jobs

**Evidence:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/a4-nan-evidence/` retains the two full-suite logs, final focused log, failure-ID comparison and verified `SHA256SUMS` listed above. Copying to `~/PaperB_evidence/20261211/local-20261210-01-a4-nan-reader/` was denied by the session's workspace-write sandbox (`Operation not permitted`); no escalation was requested. The coordinator or an authorized session should move these small value-free logs to the evidence store.

- **Active Local jobs:** none. No host, SSH, GPU or evidence job was submitted.
- **Compute 197:** `tmux:a4-preflight-build-20261211a` and `-b` are stopped; no tmux session remains. Attempt b is the preserved NaN STOP, not a retryable run.
- **Running elsewhere:** the refreshed queue clears Compute's HPO-REF completion attempt 2 after publication of `hpo_ref_20261210d.md`; no new scheduler/tmux ID appears in the fetched STATE entry. The next round should check Compute's report/journal before treating it as active.
- **Review cleanup:** both review branches are pushed. The R1 reviewer's no-force worktree removal unregistered its checkout but left a residual directory; root verified it was unregistered and removed only that exact residual path.

**Decided alone:** used a feature-table-only parser rather than weakening global JSON strictness; made the nullable allowlist source-specific after independent review; kept the signed bytes and release pin unchanged; retained value-free suite evidence in scratch because the evidence-store write was sandbox-denied. No sealed scene, signed file or publication was changed.
