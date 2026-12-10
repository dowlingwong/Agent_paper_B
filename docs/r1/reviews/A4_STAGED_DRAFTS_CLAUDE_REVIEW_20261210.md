# Review: staged A4 amendment and authorization drafts (tier E, independent)

## Scope and method

**Target.** Branch `local-20261208-03-a4-staged-drafts` @ `3d5822c66a83a353b69fe7df4066f78af74cc386`, one commit on
`8afef317`. It adds two files:

- `docs/r1/proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261208.md` (the **amendment**);
- `docs/r1/authorizations/C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261208.md` (the **authorization**).

**Read against.** Main @ `346562a0`:

- PLAN §10: R1-A4-STAGED-FREEZE, R1-BX-D9, R1-ARMS-DECISIONS, R1-ARMS-FROZEN-CONFIRM, R1-CACHEPROMPT-FALSE and
  R1-EXAM-X7, plus the 8 Dec (a)/(b) A5 rows;
- the frozen preregistration (`aa1a961b…`) and the post-freeze amendment (`ef35a349…`), A§12 item 23;
- `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` (`4818c70b…`, verified);
- `r1/c3/release.py`, `r1/c3/prior_model.py:175–307` and `r1/c3/labels.py`;
- `r1/exam/registry.yaml`, the rev 7 D.3 predeclaration, and the 10 Dec runbook §2 (`acde2282`);
- the blocker analysis (`review-20261208-a4-freeze-blocker` @ `1d0c3be8`).

**Not read.** The Local card `tasks/local/20261210-01-a4-gate-release-path.md` is not on `coord/coordinator` as
fetched, so it was not read. I used only committed bytes, and read no test label, evaluation value, sealed payload
or credential.

**Pins verified.**

| Pin | Value | Where it is recorded |
|---|---|---|
| GGUF | `2959c1b0…` | D.3a and D.3 drafts |
| rev 7 `llama-server` | `1d01aca7…` | `d3a_20261129.md`, rev 7 Campaign environment |
| A1 constants | `6cb2199b…` | the confirmed record's `rule_arms.A1` |
| Primary record | `4818c70b…` | record bytes rehashed |
| rev 7 server flags | as quoted | rev 7 L99 |

No test-release row is on main yet: R1-S2-LABELS-TEST-RELEASE and R1-T1-LABELS-TEST-RELEASE are both absent. A4
therefore remains eligible for the supplementary path.

## Verdict in one paragraph

The two drafts implement the structure of R1-A4-STAGED-FREEZE correctly:

- A4 is frozen alone, in one supplementary record, before the first test or evaluation release;
- the test-release row binds both records;
- otherwise A4 is omitted, disclosed and never added later;
- R1-BX-D9's definition is followed: the Track X pick `gemma4_31b` with thinking off, zero-shot, isotonic on dev.

They are **not yet signable**, for five reasons:

1. The isotonic target for `p_positive` is left open. The bin-based target the draft proposes is wrong for the
   existing `typed_to_bins` (B1).
2. The truncated-reply, retry, fallback-limit and reporting-threshold rules are placeholders (B2).
3. There is no reproducibility check comparable to the A5 dev replay (B3).
4. The release path omits the G.5 tail-law code pin that any `release.py` change must supersede (B4).
5. Two statements are stale after D.3b closed, and the drafts lack an explicit information-isolation clause (B5).

All five are text fixes or author decisions. The design direction is sound.

## (1) Fidelity to R1-A4-STAGED-FREEZE and R1-BX-D9

| Requirement | Draft | Finding |
|---|---|---|
| A4 = Track X pick, zero-shot, isotonic (R1-BX-D9) | Authorization item 1: `gemma4_31b`, thinking off, `A4_QUESTION`, `parse_typed_answer`, `typed_to_bins`; item 4 `IsotonicMap` | Correct. The pick follows R1-EXAM-X7 and R1-MAIN-PROPOSER |
| Its own amendment and authorization, frozen alone in one supplementary record before any test or evaluation release | Amendment §1.2, §2; authorization access paragraph and launch guard | Correct |
| The test-release row binds both SHA-256 values; otherwise omission, never added later | Amendment §1.3 and the proposed R1-A4-SUPPLEMENTARY-FREEZE row | Correct, with the same disposition in both tiers. "First test or evaluation release" needs a definition (B5) |
| Population: every gate-source proposal, test included, features only, union of Sweep 2 and admitted G.5 (6,658), no folds, no Sweep 1 | Authorization "Population and access" | Correct. Bind the digests by name (fix T3) |
| FEAT-ONE prompt with v3 features and search history | Authorization access paragraph | Correct. `prior_model.FEATURES` is `features.FEATURES` (`c3_features/v3`) |
| PRE-SELECT A: node-equal dev RPS skill against the node's own **train** base rate, PRE-DUP primary dev, ARMS-LEFTOUT A | Authorization item 3, `choice: A4`, `dev_values: {A4: …}` | Correct. A one-candidate block satisfies the checker's arm semantics (`preselect.choice ∈ dev_values`, finite) |
| ARMS-CAL A order: PRE-SELECT scores the uncalibrated predictions, then the calibration fit on PRE-DUP primary dev | Authorization items 3–4 | Correct. Say "uncalibrated = identity `IsotonicMap`" (fix T4) |
| Isotonic targets: readiness report says `soft[0]` and "P(Δ>0) of the soft label" | Authorization item 4 leaves the `p_positive` target open | **B1** |
| Rule-inert rows get the inert point mass with no call; parse failure falls back to A1 from the confirmed record | Authorization item 2 | Correct, matching `ManagerQuestionPrior`'s A1 fallback. Truncation is not covered (**B2**) |
| `cache_prompt: false` on every call (R1-CACHEPROMPT-FALSE); thinking off | Authorization item 1 | Correct. This closes the two `chat_client` gaps the blocker analysis found (`prior_model.py:256–270`) |
| Record contents | Amendment §2 table: `primary_record`, `amendment`, `authorization`, `inputs_manifest`, `completion_receipt`, and `arm` with `role: secondary`, `code_commit`, `checkpoint`, `calibration`, `predictions`, `n_predictions`, `preselect` | Consistent with the checker's `ARM_FIELDS` and the main record's A3/A5 entries. Add `calibration_mode: "isotonic"` (as A3 carries `calibration_mode`) and the artefact-root convention (fix T6) |
| Prereg exceptions: PRE-SECONDARY A "each arm frozen in the arms-frozen record", §4 step 4, §6 STOP, §8 rows, post-freeze A§12 item 23 | Amendment §1 | Correct references. The §6 STOP "missing or changed after it is committed" must be stated to extend to the supplementary record (fix T7) |

### B1: the `p_positive` isotonic target (substantive; an author decision before signing)

The question asks for `p_positive` "given some effect". `typed_to_bins` treats the calibrated `p_positive` as
**conditional**:

- `pos = (1 − p_no_effect) · p_positive`;
- the central bin takes `t0·(1 − p_no_effect)` whatever `p_positive` is.

Fitting the map to the **unconditional** `labels.prob_positive(soft)` (upper bins plus half of bin 6) and then
feeding the result through `typed_to_bins` multiplies by `(1 − p_no_effect)` a second time. That systematically
shrinks the positive mass. So the readiness report's literal target cannot be used with the frozen mapping. The
draft rightly flags this, but it must be settled in the text.

Recommended target, consistent with both the question wording and the `labels.prob_positive` half-central
convention:

> `p_positive` target = `(soft[7:12].sum() + 0.5·soft[6]) / (1 − soft[0])`, with sample weight `1 − soft[0]`;
> rows with `1 − soft[0] < 1e-12` carry zero weight. `p_no_effect` target = `soft[0]`, unit weight.

The alternative is the pure sign share `soft[7:12].sum() / (soft[1:6].sum() + soft[7:12].sum())`, weighted by the
non-central effect mass. It matches `typed_to_bins` exactly on the non-central bins, but it ignores the central
bin. Either is defensible. The author must choose one before executable acceptance, and the choice must be bound
in the manifest. No test data may inform the choice.

### B2: truncation, retries, fallback limit and threshold are placeholders

- **Truncation.** A 64-token completion cap can truncate the JSON. The draft defines only the "completed answer
  rejected by the parser" case. Fix T2 requires `finish_reason` to be recorded, sets the cap from a preflight, and
  states what a truncated reply means.
- **Retries and fallback limit.** "The signed launch note must state eligible retry conditions and any
  fallback-count limit" leaves both open. Mirror A5:
  - attempt 2 only after a recorded infrastructure STOP, with the scene preserved;
  - no third attempt;
  - a fallback limit stated as a number (fix T2).
- **Reporting threshold.** It is left blank. A5 used an estimate of 4.2–9.9 h and a threshold of 12 held
  device-hours. For A4 (estimate 3–6 h), propose **8 held device-hours** for the author to confirm.

### B3: no reproducibility check comparable to the A5 dev replay

A5 needed bit-exact dev replay (kernel pins, signed tolerance 0.0001). A4 has no earlier reference, so the
equivalent safeguard is a **fresh-process replay**. PRE-SELECT and the calibration both depend on the dev answers,
so the replay should cover those dev rows. With `-np 1`, temperature 0, seed 0 and `cache_prompt: false`,
llama.cpp is expected to be deterministic on one build and one GPU class: R1-CACHEPROMPT-FALSE measured 1.000
identity. The A5 episode shows that this must be measured, not assumed (fix T5).

## (2) Consistency with the A5 predict-only path and the record format

- **GPU class and host.** One RTX 6000 Ada lease on `ucrtasl` matches A5 and D.3a/b and the rev 7 server binary.
  Under R1-HOST-FREE the class need not be fixed, but B3's replay must run on the same build and class, so bind it
  for this run. The server must be pinned with `CUDA_VISIBLE_DEVICES=<leased UUID>`, with an all-card PID/UUID check
  after the server loads and again before sealing. That is the A5 m3 rule and the lesson from the D.3b rehearsal.
  The draft says only "isolate the server on the leased GPU" (fix T5).
- **Shared cards.** R1-CARD-SHARE and R1-D3B-SHARED-ADMISSION allow a shared card. Q4_K_M 31B with 32k q8_0 K/V fits
  in about 34 GiB. The note should state the free-memory floor and whether sharing is allowed. B3's replay is the
  safeguard either way.
- **Kernel pins.** There is no Triton autotuning in llama.cpp. The analogue of the A5 pins is pinning the binary,
  GGUF, template and flags (present) plus B3's replay (missing).
- **Tolerance.** Use the A5 signed tolerance, 0.0001 max |Δp|, as the ceiling for the final dev vectors, with exact
  raw-reply identity expected.
- **Reporting.** A threshold is needed (B2).
- **Record format.** The supplementary schema `r1_c3_a4_supplementary_freeze/v1` mirrors `r1_c3_arms_frozen/v1`'s
  per-arm entry. To stay consistent with checker `0d15df33`:
  - the A4 `arm` object should pass the same per-arm validation the main checker applies to a secondary arm (role,
    40-hex `code_commit` that is an ancestor of `origin/main`, `{path, sha256}` pins rehashed under
    `--artefact-root`, finite `preselect`);
  - the supplementary checker should live in a **new module**. `arms_freeze.py` is code-pinned by the G.5 tail-law
    amendment (`release.G5_TAILS_CODE_PINS`) and by post-freeze A§13; editing it trips those pins.
  - Pin the PRE-SELECT block as a committed file, as A5 does
    (`proposals/trackp_p4_predict_only_20261208/preselect/A5.json` in the record's `p4_predict_only`), not only
    inside the receipt.

## (3) Staleness after 8 December

- **Authorization header and runtime paragraph.** "D.3b has priority for hosts, cards and review time" and "D.3b
  gets first use of its resources" are stale: D.3b is complete and released (runbook §2, 10 Dec). Replace them with
  the 10 Dec P0 ordering. A4/gate and C1 are parallel P0 tracks, and HPO-REF and D.3c smoke preparation share the
  hosts (fix T1).
- **Amendment §1.1.** "D.3b uses that record …" should be past tense: "D.3b used that record …; D.3b is complete"
  (fix T1).
- **Information isolation (missing).** Since 8 Dec the following have been released:
  - D.3a/D.3b closed-loop outcomes;
  - the D.3b final table;
  - the Step5 scores;
  - the Kev decision-value analysis;
  - the A5 kernel diagnostics.

  The A4 design was fixed before any of these: R1-BX-D9 (4 Nov), `prior_model.py` (25 Oct), the readiness report
  (23 Nov) and the server settings from the sweep-2 authorization. The drafts must state that no D.3/Step5 or
  diagnostic output enters A4's prompt, model, settings, calibration target, PRE-SELECT or fallback. The inputs
  manifest must list every input, and the launch guard must refuse any other path (fix T8).
- **"First test or evaluation release" must be defined.** `release.ROWS` names the gate partitions only:
  R1-S2-LABELS-TEST-RELEASE (T0) and R1-T1-LABELS-TEST-RELEASE (T1), which release the test label blocks and every
  evaluation block, seeds 7006–7010. The D.3a/D.3b releases are separate experiments on their own instances and are
  not such a release. That reading keeps A4 eligible, but the amendment should say it, and the author should confirm
  it (fix T7).
- **Still current.** The A5 reissue (run -b, code `eba246c2`) and the record confirmation (`4818c70b`) are already
  reflected correctly.

## (4) What is still missing before the author can sign, with owners

| # | Item | Owner |
|---|---|---|
| 1 | Revised amendment and authorization text with fixes T1–T8 | Local |
| 2 | Decisions: the `p_positive` target (B1); the reporting threshold (proposed 8 held device-h); fallback limit and retry rule; shared or empty card; confirmation that D.3 releases are not "test or evaluation releases" | Author (coordinator presents) |
| 3 | A4 batch runner: roster binding to the 6,658 IDs and the record's `feature_tables` and `label_tables` digests; `refuse_sealed`/`refuse_input_path` and the release-state guard; llama-server launcher on the leased UUID with the all-card PID check; client sending `cache_prompt: false`, thinking off, temperature 0, seed 0 and the cap, recording `finish_reason`; effective-settings verification against `/props`; inert, fallback and truncation handling; per-call journal | Local code |
| 4 | Dev PRE-SELECT scorer (PRE-SELECT A, ARMS-LEFTOUT A), isotonic fit with the bound target, prediction writer (`r1_c3_arm_predictions/v1`), completion receipt, runtime manifest (`checkpoint`), inputs-manifest builder, fresh-process dev replay check | Local code |
| 5 | A4 supplementary record assembler and checker in a **new** module; synthetic fixtures including refusal of stale, swapped or unpublished pins | Local code |
| 6 | `release.py` change: test-row grammar binding both records, **or** an explicit `A4 omitted` clause. The current exact `row_pattern` (L136/L165) admits neither, so this change is needed on **both** routes. Also the descriptive secondary reader's A4 binding or refusal, and synthetic tests for both routes plus a late-attach attempt | Local code |
| 7 | **Signed code-pin supersession.** `release.py`'s `_g5_tails_prereg` requires every file in `G5_TAILS_CODE_PINS` (including `release.py` and `arms_freeze.py`) to equal the signed G.5 tail-law amendment's pins, so any `release.py` edit STOPs every release until a signed amendment re-pins it and the resolver accepts the new pin source. Draft the pin-update amendment text and the resolver change | Local (text + code); author signs |
| 8 | Independent tier-E review of items 3–7, and a full `r1/tests` comparison against the base with zero new failing IDs | Reviewer; coordinator routes |
| 9 | Ada preflight on synthetic or train/dev-only prompts: timing, isolation, free memory, maximum reply length (sets the cap), determinism of the raw replies | Compute GPU (coordinator admission) |
| 10 | Host verification of the GGUF, server binary, template (`ae53464b…` for `gemma4_31b` in `registry.yaml`) and feature-table digests | Compute |
| 11 | Signatures and PLAN rows: R1-A4-SUPPLEMENTARY-FREEZE (amendment), then R1-A4-PREDICT-ONLY (note with run ID, code commit, manifest digest, threshold); also item 7's pin amendment | Author; coordinator publishes |
| 12 | Prediction run (about 3–6 device-h) and the dev replay | Compute GPU |
| 13 | Host check, independent review of the supplementary record, publication | Compute (host check), reviewer, coordinator (publishes) |
| 14 | Test-release rows in both tiers binding both records, or the omission | Author |

Items 1–2 gate the signature of the **amendment**. Items 3–11 gate the signature of the **authorization**. Items
5–7 gate any test release on either route.

## (5) Exact text fixes

**T1 (stale D.3b text).**

- Authorization header: replace "D.3b has priority for hosts, cards and review time." with "D.3b is complete
  (runbook §2, 10 Dec 2026). A4 and the offline gate share P0 with C1; schedule hosts under the 10 December work
  order."
- Runtime paragraph: replace "D.3b gets first use of its resources." with "Admission follows the live queue under
  R1-STEP-ORDER."
- Amendment §1.1: replace "D.3b uses that record under …" with "D.3b used that record under R1-ARMS-FROZEN-CONFIRM
  and R1-D3B-UNCONDITIONAL and is complete."

**T2 (authorization item 2: truncation, retries, fallback limit).** Append:

> "Every call records `finish_reason`. The completion cap is set from the train/dev preflight's maximum reply
> length with at least 2× headroom (proposed 256 tokens) and bound in the manifest. A reply with `finish_reason`
> `length` or with reasoning content is a fallback with reason `truncated` or `reasoning`, charged and counted. If
> fallbacks of any reason exceed **1 %** of model calls, the attempt is a protocol STOP. Attempt 2 is allowed only
> after a recorded infrastructure STOP of attempt 1 with the scene preserved. There is no third attempt."

Change the note's `reporting_threshold_held_device_hours` placeholder to the proposed value
`8 (author to confirm)`.

**T3 (authorization, Population).** Replace "Bind each input feature-table digest …" with:

> "Bind the confirmed record's `feature_tables` (Sweep 2 and `g5.proposals_sha256` `e00dcaaa…`) and `label_tables`
> (G.5 receipt `aa65bceb…`, traindev partition) digests and the 6,658-ID set digest of the A5 predict-only roster
> (`proposals/trackp_p4_predict_only_20261208/INPUTS.json`)."

**T4 (authorization item 3).** After "Score the uncalibrated vectors", insert "(`typed_to_bins` on raw answers,
identity `IsotonicMap`)".

**T5 (authorization item 1 and Runtime).**

- Replace "isolate the server on the leased GPU before access" with: "start the server with
  `CUDA_VISIBLE_DEVICES=<leased UUID>` and require, after model load and again before sealing, that its PID holds a
  CUDA context on the leased card only (all-card check). Record the PID, UUID, GPU class, driver and free memory."
- Add to Runtime: "Before sealing, restart the server in a fresh process and re-query every non-inert PRE-DUP
  primary dev proposal. Raw replies must be identical, and the final dev vectors must agree within max |Δp| 0.0001
  (the A5 signed tolerance). Otherwise the attempt is a STOP. Use the same build and GPU class (RTX 6000 Ada,
  sm_89) for both passes."

**T6 (amendment §2 table).**

- Add `calibration_mode: "isotonic"` to `arm`.
- State that artefact-relative paths resolve under the declared `--artefact-root`, as in the primary record.
- Add `preselect` as a committed `{path, sha256}` file carrying the per-node values and exclusions.

**T7 (amendment §1.3 and §2).**

- Add: "'Test or evaluation release' means the first published R1-S2-LABELS-TEST-RELEASE or
  R1-T1-LABELS-TEST-RELEASE row (`release.ROWS`). D.3a/D.3b closed-loop releases are not such a release."
- Add: "After publication, the preregistration §6 STOP 'arms-frozen record missing or changed after it is
  committed' applies equally to the supplementary record."
- Replace "any signed pin update it requires for the relevant guards" with: "a signed amendment that supersedes
  the G.5 tail-law code pins (`release.G5_TAILS_CODE_PINS`) for the changed `release.py` (and any other pinned file
  touched), with the resolver accepting it. The supplementary checker lives in a new module and leaves
  `arms_freeze.py` unchanged."

**T8 (both drafts, information isolation).** Add to the authorization's "Population and access" and to amendment
§1.2:

> "A4's model, prompt, server settings, calibration targets, PRE-SELECT form and fallback are fixed by R1-BX-D9,
> `r1/c3/prior_model.py` and the readiness report, all predating every D.3a/D.3b, Step5, decision-value and A5
> diagnostic output. No such output, and no test or evaluation value, informs any A4 choice. The inputs manifest
> lists every file the run opens, and the launch guard refuses any other path."

**B1 (authorization item 4).** Replace "Use … the readiness report's proposed targets `soft[0]` and
`labels.prob_positive(soft)` … must settle this exact target before executable acceptance and signing." with the
author's choice. The recommended version:

> "targets `soft[0]` (unit weight) for `p_no_effect`, and `(soft[7:12].sum() + 0.5·soft[6]) / (1 − soft[0])` with
> weight `1 − soft[0]` for `p_positive` (conditional on some effect, as the question and `typed_to_bins` require;
> zero weight when `1 − soft[0] < 1e-12`)."

FINAL VERDICT: NOT ACCEPTED @ 3d5822c66a83a353b69fe7df4066f78af74cc386
