# Independent tier-E review — A4 staged freeze and offline-gate release path

## Target and method

- **Candidate branch:** `local-20261210-01-a4-gate-release-path-v2`
- **Exact reviewed tip:** `1060dc253d9f38c23f99b51dc2a5ffe580fa4c0b`
- **Base:** `origin/main` @ `f09d73f19b1470de4467d15b4cf90609a0993201`
- **Review branch:** `review-20261210-01-a4-gate-release-path-final`
- **Scope:** the ten files in `git diff --name-status origin/main..HEAD`: the three A4/G.5 drafts, `a4_freeze.py`, `a4_run.py`, `release.py`, `release_prerequisites.py`, and their three test files.

I read the current coordinator task card, `canon/README.md`, the local-worker SOUL, RUNBOOK §2, PLAN rows `R1-A4-STAGED-FREEZE`, `R1-A4-DECISIONS`, `R1-ARMS-FROZEN-CONFIRM`, `R1-POSTFREEZE-READS-CHOICES`, `R1-STAGE-APPROVAL`, `R1-STEP-ORDER`, `R1-BX-D9`, `R1-CARD-SHARE`, and `R1-NO-TIMEOUT`, the frozen post-freeze amendment, the confirmed A3/A5 record, and Writer's accepted draft recheck at `77b028dbe` (accepted amendment draft digest `13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b`). The candidate amendment still has that accepted digest; the authorization and code-pin supersession remain unsigned as expected.

Checks performed:

- `git diff --check origin/main..HEAD`: clean.
- Python AST parse of all seven changed Python files: clean.
- Static trace of the two-record/omission grammar, authority-row parsers, commit-order checks, hash/path containment, calibration/PRE-SELECT populations, runner authorization, replay/attempt-2 evidence, host checks, release-pin supersession, and no-label/no-evaluation boundaries.
- Focused synthetic suite, run once with Anaconda Python, LightGBM absent, a fresh `TMPDIR`, `PYTHONDONTWRITEBYTECODE=1`, and no cacheprovider:

  ```text
  TMPDIR=/tmp/a4-review-focused.YTg9vi
  python -m pytest -q -p no:cacheprovider -rfE \
    r1/tests/test_c3_a4_freeze.py r1/tests/test_c3_a4_run.py r1/tests/test_c3_release.py
  102 passed in 150.48s
  ```

The full `r1/tests` base/tip comparison has **not** been run in this review. No SSH, job submission, real label/test/evaluation value, sealed outcome, or credential was opened.

## Prior blockers now closed

The final tip fixes the issues found in the earlier passes:

- runner and checker runtime schemas now agree, and `test_end_to_end_artifacts_pass_assemble_and_check_record` exercises build → predict → replay → score → committed PRE-SELECT → supplementary record;
- `predict`, `replay`, and `score` require a signed authorization before model or label access;
- `arm.preselect` is a committed `{path, sha256}` pin and is publication/order checked;
- the scorer rederives potential, positive, and excluded populations from receipted soft labels and refuses tampering;
- inert IDs are rederived from the signed rule layer;
- the real G.5 receipt shape now exercises the tail-law loader, with the correct `labels` imports;
- final receipt pins are compared with the confirmed primary record;
- completion binds prediction/replay/call-journal/prior-STOP evidence and now accurately distinguishes train/dev label reads from forbidden test/evaluation reads;
- malformed/duplicate unit and chain authority rows are detected;
- the supersession regression uses distinct original and replacement release commits and passes;
- the HTTP client no longer imposes a wall-clock timeout;
- the signed reporting threshold is required to be exactly 8 held device-hours.

Those fixes are real and the focused suite is green. They do not close the following findings.

## BLOCKING findings

### B1. The required descriptive-secondary-reader binding/refusal is absent

The task card's Local item 6 requires “A4 binding/refusal in the secondary reader.” The accepted amendment §2 likewise requires the A4 prediction pin to be bound into the descriptive secondary reader and requires that reader to refuse A4 on the omission route.

No such reader or helper is in the diff. `release_prerequisites.check_prerequisites` reports the A4 disposition and PRE-SELECT pin, but nothing consumes the supplementary record's prediction pin, returns the protected predictions for an inclusion read, or refuses an omission/late attachment. `fold_analysis.py` is unchanged and no replacement secondary reader exists.

**Required change:** implement and test the reader binding/refusal, or publish a coordinator scope amendment explicitly assigning it to the pending unit-3 work and removing it from this task's acceptance criteria. The current task card is not complete as written.

### B2. The launch authorization is checked, but not bound to the manifest before access

`load_authorized_inputs` (`a4_run.py:1017-1026`) verifies the signed authorization's `inputs_manifest_sha256`, then loads the manifest. It does not compare the manifest's `code_commit`, `code_review_commit`, runtime model/server pins, A1 pin, source/receipt pins, or roster digest with the signed authorization before inference. Those comparisons occur only later in `a4_freeze._check_sources` (`a4_freeze.py:644-692`). A manifest whose explicit fields conflict with the signed note can therefore reach `predict` before the final record check refuses it.

`build_inputs` (`a4_run.py:727-825`) also reads feature tables and receipted train/dev labels without checking even the signed A4 amendment. The accepted workflow needs the manifest before the run authorization exists, but it still requires the amendment to be signed first; the executable does not enforce that precondition.

There is a related workflow hazard: `_verify_code_commits` (`a4_run.py:576-589`) requires `code_review_commit` to be an ancestor of the execution `code_commit`. The normal project workflow commits the independent review after the code tip. Unless `code_commit` is deliberately changed to a later merge commit, a note naming the reviewed code tip and its later review commit is rejected. The tests set both fields to the same synthetic commit and do not cover the distinct-review case.

**Required change:** after verifying the manifest hash, compare every signed authorization field that the manifest asserts before any table/label/model access; require the signed amendment for `build-inputs`; and define/test the intended code/review commit relationship. At minimum, verify that both commits are published ancestors of the execution checkout and that the execution tree matches `code_commit`, rather than requiring the review commit to precede the code it reviews.

### B3. Malformed server replies are incorrectly converted into fallbacks

`HttpTransport.complete` raises `ReplyFailure` for invalid JSON, missing choices/message/content/usage/`finish_reason`, and malformed reasoning metadata (`a4_run.py:417-439`). `predict` catches every `ReplyFailure` and turns it into a charged A1 fallback (`a4_run.py:1158-1164`). Replay can then accept the same malformed envelope when the prediction row was a fallback, because it compares the synthetic `finish_reason="malformed"` and uses the A1 vector (`a4_run.py:1318-1325`).

The authorization reserves fallback for a completed answer rejected by the frozen parser, truncation, or reasoning content, and says transport/server-integrity failures STOP immediately. A malformed HTTP envelope is a server-protocol/integrity failure, not a completed model answer.

**Required change:** classify envelope/usage/`finish_reason`/reasoning-schema failures as infrastructure or protocol STOPs. Keep fallback only for a well-formed completed answer that the signed parser, truncation, or reasoning rule rejects. Add a prediction-pass malformed-envelope test and prove replay cannot bless it.

### B4. Attempt-2 admission still accepts an invalid prior STOP

The final record checker validates the prior STOP's schema, `pass:false`, run id, attempt, infrastructure kind, and retry flag (`a4_freeze.py:995-1000`). Runtime admission does not: `_prior_infrastructure_stop` (`a4_run.py:1042-1050`) checks only `kind`, `retry_allowed`, and `attempt`.

A malformed or foreign STOP can therefore authorize a costly attempt 2; the package is refused only later when the supplementary record is checked.

**Required change:** apply the full STOP schema/run-id/pass/prior-attempt validation before attempt 2, and add negative tests for wrong schema, wrong run id, `pass:true`, and a non-preserved/missing STOP.

### B5. Runtime/card evidence is only partially bound and verified

The final tip adds the correct `max(34 GiB, preflight peak + 4 GiB)` calculation, full argv comparison, loopback/listener PID binding, and pre-seal isolation rechecks. The following signed-scope gaps remain:

- `preflight_peak_mib` is supplied by CLI/lease (`a4_run.py:469-485`) but is not bound in the signed authorization or input manifest. The authorization's required key set (`a4_freeze.py:1043-1047`) has no admission-floor/peak field, despite the accepted authorization saying to bind the floor in the signed note. A caller can supply an artificially low peak and reduce the floor.
- `preflight` constructs `effective = dict(runtime["request"])` and adds `thinking:false` (`a4_run.py:542-548`). This records the client's intended settings; it does not measure that the server honored `cache_prompt`, temperature, seed, or the completion cap. The test checks this self-declared dictionary, so it is circular.
- The runtime schema binds model, server, flags, and request, but no template path/hash/source. The accepted authorization requires an exact template pin. If the template is embedded in the GGUF, that must be stated and verified; otherwise add the pin.
- `_recheck_isolation` queries all compute processes but returns only the server PID row (`a4_run.py:486-495`). It does not record the other processes' count/memory at start and pre-seal, as `R1-CARD-SHARE` (4) requires.

**Required change:** bind the measured peak/admission floor in signed bytes; record and verify effective settings through a synthetic/train-dev preflight or an equivalent server query; bind the template source; and include start/pre-seal co-tenant count and memory in the host evidence.

### B6. The prerequisite checker reads a free-text chain report without enforcing values-free content

`release_prerequisites._chain_status` reads the entire chain-check report only to perform two substring watermark checks (`release_prerequisites.py:284-286`). The report is free-form Markdown. The checker does not enforce that it contains only campaign ids/counts and no label/evaluation values; a report containing such values would be opened, while a differently worded development report could pass the substring test.

The strict JSON receipt is values-free, but the additional free-text read weakens the stated no-outcome boundary.

**Required change:** do not read the free-text report in the release prerequisite checker; bind its hash only, or require a strict structured values-free report schema and validate that instead.

## MAJOR findings

### M1. Independent-review binding is verdict-only, and code-review provenance is not semantic

`_review_accepted` and `_accepted_review` check only that the last non-empty line says `FINAL VERDICT: ACCEPTED…` (`a4_freeze.py:1278-1284`; `release_prerequisites.py:124-131`). They do not verify that the review names the exact record digest, implementation commit, host-check digest, or unit code hash. The synthetic accepted-review fixture contains no such binding and passes.

The signed CONFIRM row does bind a review path/hash and implementation commit, which is useful procedural evidence, but the machine check cannot detect a stale review of different bytes. The code-review commit check has the related relationship problem described in B2.

**Required change:** bind reviews to the exact reviewed object (record SHA and/or code commit plus host-check/unit hash), or verify a review commit's changed files and accepted verdict against the signed object. Add a stale-review refusal test.

### M2. No train/dev-only dry-run record is delivered

The task card asks for a dry-run on development data. The diff contains synthetic fixtures and a synthetic end-to-end test, but no values-free train/dev dry-run report, hashes, counts, or Compute handoff result. The authorization allows a synthetic or train/dev-only preflight, but the task card's deliverable is not evidenced.

**Required change:** provide the development-data dry-run record with no protected values, or obtain an explicit coordinator scope amendment assigning that step to Compute and naming its acceptance criteria.

### M3. PRE-SELECT detail and transitive run evidence are under-validated

The committed PRE-SELECT file now has the correct top-level schema and finite `A4` score, but `per_node` and `left_out` are checked only as dictionaries (`a4_freeze.py:1123-1128`). Node keys, finite per-node values, and exclusion reasons are not validated.

Completion pins prediction/replay/call-journal/prior-STOP files, but the checker does not recursively verify the prediction/replay receipts' references to raw replies, preflight/pre-seal files, uncalibrated predictions, or replay call journals, nor does it parse the direct call journal to reconcile token/call counts. The core predictions are rederived correctly from raw answers and maps, but the stronger “artifacts verified” claim exceeds the checks performed.

**Required change:** validate the PRE-SELECT detail schema and recursively verify or explicitly scope the transitive evidence pins and call/token accounting.

## Non-blocking observations and clarifications

- **A§13 route:** `release_prerequisites` still hard-pins the old post-freeze amendment hash while its unit 3–5 fields are `<pending: unit N>`. The A§13-bound branch is therefore unreachable at this base; the live route is the A§12 item 22 CONFIRM fallback. This is acceptable if documented as CONFIRM-only for the current frozen amendment. A future A§13 fill needs an explicit successor-hash mechanism.
- **Chain-row order:** the four chain evidence files must predate the test-release row, but `CHAIN_ROW` itself is not passed to `_require_row_before`. If the intended rule is that the authority row must also predate release, add that check; otherwise state that only the evidence files are ordered.
- **Historical T0 reads:** when no supersession row exists, the legacy T0 train/dev path still uses the historical-builder shortcut (`release.py:437-450`). When a supersession row exists, it is validated. This is acceptable only under the supersession draft's historical-receipt exception; if S3 is intended to govern A4/C1 reads as well, add an explicit pre-supersession refusal for those callers.
- **Omission edges:** multiple published omission records are not reduced to exactly one, and omission-after-committed-but-unpublished-inclusion is not checked. The signed confirm row prevents the normal late-inclusion path, but these cases can be closed with the same enumeration discipline used for supplementary records.
- **Held-device-hour reporting:** the signed threshold is now correctly fixed at 8, but the runner does not itself accumulate/report held device-hours. Compute must own that reporting and record it in the run evidence.

## Required disposition

The focused suite passes, and the final tip repairs the earlier parser/schema/integration blockers. Final acceptance still requires the BLOCKING findings above to be fixed (or explicitly removed from scope by the coordinator), the MAJOR findings to be resolved, and the forthcoming full `r1/tests` base/tip comparison to show zero new failing IDs. The signed amendment, run authorization, code-pin supersession, supplementary record/confirm, and test-release rows must then match the reviewed bytes and order.

FINAL VERDICT: NOT ACCEPTED
