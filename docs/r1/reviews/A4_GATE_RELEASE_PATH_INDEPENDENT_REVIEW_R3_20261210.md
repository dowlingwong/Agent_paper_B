# Independent tier-E review R3 — A4 staged freeze and offline-gate release path

## Target and method

- **Candidate branch:** `local-20261210-01-a4-gate-release-path-v2-r2` (reported to me as `local-20261210-01`)
- **Exact reviewed tip:** `ab439328696d4e39866b0ff6b3100d741bfdbe2c`
- **Base:** `origin/main` @ `136976010589d2005829c740a9dbfc9149bbd21e`
- **Review branch:** `review-20261210-01-a4-gate-release-path-r3`
- **Prior review:** `docs/r1/reviews/A4_GATE_RELEASE_PATH_INDEPENDENT_REVIEW_R2_20261210.md`, NOT ACCEPTED at candidate `439d17d7a7aaa357a6889ee90495d9649b35fe6c`.

I reviewed the complete 11-file `origin/main...ab4393286` diff and the post-R2 delta. I read the task card, canon/README, local-worker SOUL, DAC runbook, relevant PLAN rows including the signed `R1-A4-SUPPLEMENTARY-FREEZE` row, the signed amendment, the updated authorization/supersession drafts, the synthetic dry-run record, and the focused-suite report commit.

Static checks performed at the exact tip:

- `git diff --check origin/main ab4393286`: clean.
- Python AST parse of all eight changed Python files: clean.
- Shared runtime contract: one eight-key core used by runner and checker.
- Authorization draft/checker key sets: **23/23**, exact match.
- Signed amendment SHA-256: `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`, matching the signed PLAN row.
- Static trace of the secondary reader, release ordering, amendment/authorization gates, malformed-envelope and retry handling, host evidence, review binding, chain-report handling, and PRE-SELECT/transitive-evidence scope.

No pytest or other test suite was run by me. No real data, label/prediction file, credential, SSH session or host job was accessed. Test results below are the matched evidence supplied with the review request, not a rerun.

## Supplied test evidence

- Final focused suite at `ab4393286`: **137 passed in 206.95 s**.
- Matched full suite, base `136976010`: **134 failed / 3807 passed / 196 skipped / 185 errors**.
- Matched full suite, tip `ab4393286`: **133 failed / 3888 passed / 196 skipped / 185 errors**.
- Failure IDs: **318 tip vs 319 base; 0 new; 1 missing baseline flake** (`test_author_rows_find_what_the_analysis_guard_finds_on_the_real_plan`).
- Tip log SHA-256: `e66a19e67e684cc40df397f4882568ff5259136aa50ae553dac4dd3440067972`.
- Comparison SHA-256: `b88a50cfc7390703600483ddf70bcde56bfa27166873f5a7385363366836ac63`.

This is consistent with zero new full-suite failures. It does not waive the blocking finding below or close the pending production development dry-run.

## BLOCKING findings

### R3-B1. The secondary reader still opens protected predictions before publication and prerequisite checks

The R2 authority-forgery hole is substantially fixed: `secondary_predictions` now takes an explicit tier, re-reads the committed test-release row, and treats a caller-supplied row only as a consistency assertion (`r1/c3/a4_freeze.py:1128-1143`).

However, the ordering is still wrong. After the metadata-only disposition check, it calls:

1. `check_disposition(..., verify_artifacts=True)` at `:1150-1151`;
2. only afterwards, `check_publication(...)` at `:1152`;
3. only afterwards, `release_prerequisites.check_prerequisites(...)` at `:1154`.

A full `check_disposition` enters `check_record(verify_artifacts=True)` and opens the protected prediction file at `r1/c3/a4_freeze.py:1310-1311` (as well as the manifest, runtime, calibration, receipt and source artifacts). Therefore a committed test row with a missing/failed host-review confirmation or failed release prerequisites causes protected predictions to be opened before the reader refuses. This contradicts the function's own docstring that publication and every prerequisite must pass “before the bound prediction file is opened” (`:1131-1134`) and the task's pre-access release-prerequisite requirement.

The new ordering test does not catch this because it monkeypatches `check_disposition` to a no-open stub (`r1/tests/test_c3_a4_freeze.py:597-616`), so its `opened == []` assertions never exercise the real artifact-opening path.

**Required change:** run `check_publication` and `check_prerequisites` before the `verify_artifacts=True` disposition check, then open the protected artifacts. Add a regression test using the real disposition/record path (or an artifact-open spy that is not bypassed by mocking `check_disposition`) proving zero prediction/artifact opens when publication or prerequisites fail.

## MAJOR findings

### R3-M1. Production train/dev dry-run remains pending (R2-M2 remains open)

The updated record is explicitly synthetic and states that no leased-Ada train/dev run has been performed (`docs/r1/reports/a4_dry_run_20261210/RECORD.md`). Its proposed Compute handoff is expressly not a coordinator scope amendment and does not close R2-M2.

This remains a major open deliverable. It must be completed on the bound released train/dev inputs or formally assigned/accepted through an explicit coordinator scope amendment. It must not be reported as closed on the strength of the 137-test synthetic suite.

## Disposition of R2 findings

| R2 ID | R3 disposition | Evidence |
|---|---|---|
| B1 | **Partially addressed; NOT CLOSED** | Committed-tier authority and forged-row refusal are fixed, but protected artifacts are opened before publication/prerequisites (R3-B1). |
| B2 | **CLOSED** | `build_inputs` calls `F.check_amendment` before table/label access; negative tests cover absent/unsigned/mismatched amendments. |
| B3 | **CLOSED** | Malformed HTTP envelopes raise `ProtocolStop`; prediction and replay do not convert them to fallbacks; checker and runner enforce the signed fallback allowlist. |
| B4 | **CLOSED** | Shared `validate_prior_stop` requires the full schema, run id, pass/attempt/prior flags and timestamp in `predict`, `replay` and `score`. |
| B5 | **CLOSED** | Shared runtime schema, signed floor enforcement, template source hash, server-reported effective settings, and start/pre-seal co-tenant count/memory are implemented and checked. |
| B6 | **CLOSED** | The free-text chain report is hashed/publication-checked as bytes but never decoded or content-inspected. |
| B7 | **CLOSED** | The runner and checker now use the same eight-key `a4_contract` runtime; the E2E authorization derives template path/hash from the same runtime object. |
| B8 | **CLOSED** | The authorization draft and checker both have the exact 23-key set. |
| M1 | **CLOSED** | Reviews require one structured binding to the exact record/code/checker/host object (or unit/omission object), plus a final accepted verdict. |
| M2 | **OPEN** | Only a synthetic dry-run is delivered; production train/dev dry-run remains pending (R3-M1). |
| M3 | **CLOSED WITH EXPLICIT SCOPE** | PRE-SELECT detail is schema-validated; host evidence and pinned transitive hashes are checked; `verification_scope` explicitly disclaims recursive journal semantics and call/token accounting. |
| M4 | **CLOSED** | `CHAIN_ROW` itself must predate the test-release row. |

## Non-blocking observations

- The final checker records `gpu_name`/`driver` but does not independently require the expected RTX 6000 Ada class/driver strings; the runner does enforce the Ada class at admission. Binding those strings in the checker would further harden host-evidence verification.
- Multiple published omission records are still not reduced to exactly one. Both routes omit A4, so this is not independently release-authorizing, but the supplementary-record enumeration discipline could be mirrored for omissions.
- The runner still does not accumulate/report cumulative held device-hours; Compute must own the signed 8-hour reporting threshold in the production run evidence.

## Required disposition

Fix R3-B1 and rerun the focused/full-suite comparison at the new exact tip. Keep R3-M1 explicitly open until the production train/dev dry-run is delivered or a coordinator scope amendment assigns it with acceptance criteria. The signed run authorization, code-pin supersession, supplementary record/confirm (or omission), host check, bound review and test-release rows must then match the final reviewed bytes and order.

The supplied matched full suite shows zero new failures, but the current exact tip has a blocking pre-access ordering defect and an open major deliverable.

FINAL VERDICT: NOT ACCEPTED
