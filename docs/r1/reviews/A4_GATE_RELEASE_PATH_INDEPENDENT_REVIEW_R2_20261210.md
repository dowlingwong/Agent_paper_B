# Independent tier-E review R2 — A4 staged freeze and offline-gate release path

## Target and method

- **Candidate branch:** `local-20261210-01-a4-gate-release-path-v2`
- **Exact reviewed tip:** `439d17d7a7aaa357a6889ee90495d9649b35fe6c`
- **Base:** `origin/main` @ `f09d73f19b1470de4467d15b4cf90609a0993201`
- **Review branch:** `review-20261210-01-a4-gate-release-path-r2`
- **Prior review:** `docs/r1/reviews/A4_GATE_RELEASE_PATH_INDEPENDENT_REVIEW_20261210.md`, NOT ACCEPTED at `1060dc253d9f38c23f99b51dc2a5ffe580fa4c0b`.
- **Scope:** the complete 11-file `origin/main...439d17d7` diff (5,546 insertions, 25 deletions), plus the post-R1 `1060dc253..439d17d7` delta.

I read the coordinator task card, `canon/README.md`, the local-worker SOUL, the DAC runbook (§2 and stage-approval procedure), and PLAN rows `R1-A4-STAGED-FREEZE`, `R1-A4-DECISIONS`, `R1-ARMS-FROZEN-CONFIRM`, `R1-POSTFREEZE-READS-CHOICES`, `R1-STAGE-APPROVAL`, `R1-STEP-ORDER`, `R1-BX-D9`, `R1-CARD-SHARE`, `R1-NO-TIMEOUT`, and `R1-D3B-SHARED-ADMISSION`. I also inspected the confirmed primary-record metadata and the candidate's amendment, authorization, supersession and dry-run drafts.

Checks performed:

- `git diff --check origin/main 439d17d7`: clean.
- Python AST parse of all seven changed Python files: clean.
- Read-only static comparison of the runner, checker, test and authorization-draft schemas.
- Static trace of release grammar, authority parsing, publication/order checks, A4 inclusion/omission routes, secondary-reader admission, runner authorization, STOP/retry admission, host checks, replay evidence, review binding, and no-label/no-evaluation boundaries.

No pytest or other test suite was run. The serial full-suite job `bash-143eab21331c4cfc` was not started, duplicated or polled by me. No SSH, job submission, credential, sealed/test/evaluation data file, real label block or protected prediction file was opened. The candidate's dry-run record reports a synthetic 102-test run at `1060dc253`, not at this review's exact tip.

## Result

The R2 delta adds a secondary-prediction helper, template/admission fields and a synthetic dry-run record, but it also introduces a deterministic runner/checker schema incompatibility and an authorization draft that cannot satisfy the checker. Several R1 blockers are unchanged. The candidate is not ready for signature, launch or release.

## BLOCKING findings

### R2-B1. The runner and checker now require incompatible runtime schemas

`a4_run._validate_runtime` accepts exactly five runtime keys (`model`, `model_sha256`, `server_sha256`, `flags`, `request`) at `r1/c3/a4_run.py:334-359`. Both `build_inputs` and `load_signed_manifest` use that validator (`:741`, `:930`), so every runner-produced manifest has the five-key runtime.

The R2 checker requires seven keys, adding `template_sha256` and `admission_min_free_mib`, at `r1/c3/a4_freeze.py:590-605` and `:692-699`. Therefore:

- a runtime accepted by the runner is rejected by `_check_runtime`/`_check_sources`;
- a seven-key runtime accepted by the checker is rejected by `_validate_runtime` before prediction;
- the end-to-end test still constructs the old five-key runtime (`r1/tests/test_c3_a4_run.py:161-165`), so it does not exercise the final contract.

This is a deterministic integration failure, not a stylistic concern. The dry-run record explicitly predates this final delta (`docs/r1/reports/a4_dry_run_20261210/RECORD.md:7-8`).

**Required change:** define one shared runtime schema/validator, update the runner, checker, fixtures and documentation together, and rerun the end-to-end path at the final tip.

### R2-B2. The authorization draft cannot pass the exact authorization-key check

The draft launch block has 11 keys (`docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md:55-67`). `check_run_authorization` now requires exactly 21 (`r1/c3/a4_freeze.py:1068-1091`). The draft omits:

`calibration_target`, `model_sha256`, `server_sha256`, `template_sha256`, `admission_min_free_mib`, `a1_constants_sha256`, `fallback_limit_percent`, `max_attempts`, `retry_policy`, and `signed_utc`.

Signing the delivered draft as written therefore produces a note that the executable rejects before any authorized run.

**Required change:** update the draft to the exact accepted key set (with reviewed values/placeholders), or reconcile the checker with the intended signed-note contract. Add a draft-to-checker schema test.

### R2-B3. The new secondary reader is not bound to release authority (B1 remains open)

`secondary_predictions` trusts its caller-supplied `row` dictionary (`r1/c3/a4_freeze.py:1026-1041`). It calls `check_disposition(..., allow_test_release_row=True)` but never:

- re-reads the committed T0/T1 test-release row;
- compares the supplied path/digest/disposition with that row;
- calls `check_publication`; or
- calls `release_prerequisites.check_prerequisites`.

`check_disposition` itself only requires that the record be published and structurally valid (`:1280-1305`). Thus a caller can fabricate `{"a4_disposition": "supplementary", "a4_disposition_path": ..., "a4_disposition_sha256": ...}` for a published but unconfirmed record and obtain protected predictions before a test release, without the required host check, accepted review or signed release binding. The new test passes a row returned by `release_row` (`r1/tests/test_c3_a4_freeze.py:483-486`) and does not cover this bypass.

**Required change:** make the reader derive the row from committed authority for an explicit tier, require the full publication/prerequisite checks, and only then return the bound predictions. Add negative tests for a forged row, an unconfirmed record, a pre-release call, omission and late attachment.

### R2-B4. `build-inputs` still reads train/dev labels without the signed amendment (B2 remains open)

The R2 change correctly puts run-authorization checking before feature/receipt reads in `load_authorized_inputs` (`r1/c3/a4_run.py:1017-1026`), and the code/review ancestry relationship is improved (`:576-589`). However, `build_inputs` (`:727-840`) has no signed-amendment check at all. It reads feature tables and, through `_default_receipt_labels`/`AF.load_traindev`, receipted train/dev labels before any run authorization can exist.

The task and signed `R1-A4-DECISIONS` require the amendment to be signed first; the runner docstring states that order (`a4_run.py:10-11`) but the executable does not enforce it. The signed authorization's manifest hash is useful binding, but it does not replace the required pre-manifest amendment gate.

**Required change:** require a valid published signed A4 amendment at the start of `build_inputs`, before any table or label-block access, and test absent/unsigned/mismatched amendment refusals.

### R2-B5. Malformed server envelopes remain charged fallbacks (B3 remains open)

`HttpTransport.complete` still converts invalid JSON, missing fields/usage/`finish_reason`, and malformed reasoning metadata into `ReplyFailure` (`r1/c3/a4_run.py:417-439`). `predict` still catches every `ReplyFailure` and substitutes an A1 fallback (`:1158-1164`). Replay can accept the same synthetic malformed envelope for a fallback row because it compares the synthetic `finish_reason="malformed"` and uses the A1 vector (`:1302-1325`).

The authorization reserves fallback for a completed answer rejected by the frozen parser, truncation or reasoning rule; server-protocol/integrity failures must STOP. The final checker also accepts any non-empty fallback reason (`r1/c3/a4_freeze.py:892-897`), so it cannot distinguish an allowed fallback from `malformed_reply`.

**Required change:** classify envelope/usage/finish/reasoning-schema failures as STOPs, restrict checker-accepted fallback reasons to the signed set, and add a prediction-pass malformed-envelope test plus a replay refusal test.

### R2-B6. Attempt-2 runtime admission still accepts an invalid or foreign STOP (B4 remains open)

`_prior_infrastructure_stop` checks only `kind`, `retry_allowed` and `attempt` (`r1/c3/a4_run.py:1042-1050`). It does not require the STOP schema, `pass:false`, the authorized `run_id`, the prior-attempt flag, or a valid timestamp. A malformed/foreign STOP can therefore authorize a costly attempt 2; only the later supplementary-record checker applies the fuller schema (`r1/c3/a4_freeze.py:1001-1007`).

**Required change:** apply the full STOP contract before attempt-2 admission in `predict`, `replay` and `score`, with negative tests for wrong schema, wrong run id, `pass:true`, wrong attempt type/value and a missing/non-preserved STOP.

### R2-B7. Signed Ada admission evidence is added but not enforced; host evidence remains incomplete (B5 remains open)

R2 adds `template_sha256` and `admission_min_free_mib` to the authorization/checker, which is progress. It does not close the blocker:

- the signed admission floor in `loaded.manifest["runtime"]` is not passed to `preflight`; `predict`/`replay` use the CLI/default `min_free_mib` and caller/lease-supplied `preflight_peak_mib` (`r1/c3/a4_run.py:462-495`, `:1140-1143`, `:1274-1277`);
- a caller can therefore declare a low peak and omit a higher signed floor at admission, and the final checker does not compare preflight evidence with that signed floor;
- `effective` is still copied from the intended request, not measured from the server (`:542-548`);
- the template is only a hash string, with no source path or verification that the loaded template matches it;
- all-card process data is queried, but only the server PID row is retained; co-tenant count/memory at start and pre-seal is absent (`:486-495`).

**Required change:** enforce the signed floor at runtime, bind the measured peak/floor in signed bytes, verify effective settings and template provenance, and record start/pre-seal co-tenant count and memory. The schema fix in R2-B1 is a prerequisite.

### R2-B8. The prerequisite checker still opens a free-text chain report (B6 remains open)

`_chain_status` reads the entire Markdown report and checks only two substrings (`r1/c3/release_prerequisites.py:284-286`). It does not enforce a values-free schema. A report containing label/evaluation values would be opened, while differently worded valid development evidence could pass.

**Required change:** do not open the free-text report in the prerequisite checker; bind its hash only, or require and validate a strict structured values-free report schema.

## MAJOR findings

### R2-M1. Independent-review binding remains verdict-only (M1 remains open)

`_review_accepted` and `_accepted_review` still check only the final verdict line (`r1/c3/a4_freeze.py:1308-1314`; `r1/c3/release_prerequisites.py:124-131`). The confirm row binds a review path/hash, but neither checker verifies that the review names the exact record digest, implementation commit, host-check digest or unit code hash. A stale or unrelated accepted review can satisfy the machine check.

**Required change:** bind the review to the exact reviewed object, or verify the review commit's changed files and accepted verdict against the signed object; add a stale-review refusal test.

### R2-M2. No production train/dev dry-run is delivered (M2 remains open)

The new record is explicitly synthetic and says the production development dry-run is still required on the released train/dev inputs and leased Ada GPU (`docs/r1/reports/a4_dry_run_20261210/RECORD.md:3-5`, `:29-32`). It is useful engineering evidence, but it is not the task's development-data dry-run and it does not cover the final tip.

**Required change:** provide the values-free production train/dev dry-run record, or obtain an explicit coordinator scope amendment assigning it to Compute with acceptance criteria.

### R2-M3. PRE-SELECT detail and transitive run evidence remain under-validated (M3 remains open)

`per_node` and `left_out` are still checked only as dictionaries (`r1/c3/a4_freeze.py:1150-1159`); node keys, finite values and exclusion reasons are not validated. Completion pins prediction/replay/call-journal files, but the checker does not recursively verify their raw-reply, preflight/pre-seal, uncalibrated-prediction or replay-journal references, nor reconcile call/token counts (`:933-1023`). The replay maximum-difference check also does not reject booleans or negative values (`:989-997`).

**Required change:** validate the PRE-SELECT detail schema and either recursively verify the transitive evidence and accounting or explicitly narrow the `artifacts_verified` claim.

### R2-M4. The unit-5 chain authority row is not ordered before the test-release row

`_chain_status` requires the receipt, sums, report and input binding to predate the test row (`r1/c3/release_prerequisites.py:318-320`), but never calls `_require_row_before(CHAIN_ROW, ...)`. A chain-check author row committed after the test-release row can therefore retroactively satisfy the prerequisite. R1 noted this as a clarification; the candidate neither fixes it nor documents that only the evidence files, not the binding row, are ordered.

**Required change:** require `CHAIN_ROW` itself to predate the test-release row, or publish an explicit scope statement accepting evidence-only ordering.

## Explicit disposition of R1 findings

| R1 ID | R2 disposition | Evidence |
|---|---|---|
| B1 | **Partially addressed; NOT CLOSED** | Helper and happy-path test added, but it trusts a caller-supplied row and bypasses release/publication/prerequisite authority (R2-B3). |
| B2 | **Partially addressed; NOT CLOSED** | Authorization-before-feature-read and commit relationship improved; `build-inputs` still lacks the signed-amendment gate (R2-B4). |
| B3 | **NOT CLOSED** | Malformed completed replies remain fallbacks in prediction and can be blessed by replay (R2-B5). |
| B4 | **NOT CLOSED** | Runtime attempt-2 admission still checks only three STOP fields (R2-B6). |
| B5 | **Partially addressed; NOT CLOSED** | New schema fields are incompatible with the runner and not enforced at admission; effective settings, template provenance and co-tenant evidence remain incomplete (R2-B1, R2-B7). |
| B6 | **NOT CLOSED** | Free-text chain report is still opened (R2-B8). |
| M1 | **NOT CLOSED** | Review acceptance remains verdict-only (R2-M1). |
| M2 | **NOT CLOSED** | Only a synthetic dry-run is delivered; production development dry-run remains pending (R2-M2). |
| M3 | **NOT CLOSED** | PRE-SELECT detail and transitive evidence/accounting remain under-validated (R2-M3). |

## Non-blocking observations

- The A§13-bound unit route remains unreachable while the frozen post-freeze amendment contains `<pending: unit N>` fields; the live route is CONFIRM/omission. A future A§13 fill needs an explicit successor-hash mechanism.
- Multiple published omission records are not reduced to exactly one, and omission-after-committed-but-unpublished inclusion is not checked. Both routes still omit A4, so this is not independently release-authorizing, but it should be closed with the same enumeration discipline used for supplementary records.
- The runner does not accumulate/report cumulative held device-hours. Compute must own the signed 8-hour reporting threshold and record it in run evidence.

## Required disposition

Final acceptance requires all BLOCKING findings above to be fixed, the MAJOR findings to be resolved, and a matched full `r1/tests` base/tip comparison at the final implementation tip with zero new failing IDs. The signed amendment, run authorization, code-pin supersession, supplementary record/confirm (or omission), host check, independent review and test-release rows must then match the reviewed bytes and order.

The current static evidence is sufficient for refusal without waiting for the running full suite. A green suite would not close the schema, authorization, reader-binding, retry, host-admission or values-boundary findings.

FINAL VERDICT: NOT ACCEPTED
