# Sweep 2 preregistration amendment draft — staged A4 freeze

**Signed by the author on 10 Dec 2026** ("签 A4 修正案", in the coordinator session) and published under PLAN §10 R1-A4-SUPPLEMENTARY-FREEZE. The text is the accepted draft `docs/r1/proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261210.md` (sha256 `13dce2d28c47ad2e06b95511631dd682a74ae4fba24362dac166dc956a09ff6b`, writer `28adcf51`; review `review-20261210-a4-drafts-claude` @ `77b028db`) with only this header line changed. The [companion authorization draft](C3_A4_PREDICT_ONLY_AUTHORIZATION_DRAFT_20261210.md) specifies how to produce A4 and needs its own signature. Test-label and evaluation releases require their own author rows.

## §1. Scope and order

This amendment specifies the A4 exception to PRE-SECONDARY A and §§4, 6–8 of the [frozen Sweep 2 preregistration](../authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md). It also specifies the A4 exception to the frozen-arm condition in A§12 item 23 of the [post-freeze reads amendment](../authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md). Base document digests are recorded below.

1. The [confirmed §4 step 4 record](../arms_frozen/C3_ARMS_FROZEN_20261208.md) freezes A3 and the full A5 family. D.3b used that record under R1-ARMS-FROZEN-CONFIRM and R1-D3B-UNCONDITIONAL and is complete. A4 is a separate offline, descriptive secondary arm for the preregistered per-node comparison. The primary gate, its verdict and multiplicity, and the A3/A5 fold analyses keep their signed specifications.
2. Before any test label or evaluation value is released in either tier, A4 may be frozen in one independently accepted supplementary record under its own signed authorization. A4 uses the Track X pick, zero-shot and isotonic-calibrated. The authorization fixes the feature and calibration populations, the full-arm coverage, the PRE-SELECT score, and the executable and artifact pins. The coordinator publishes the supplementary record after the host check and review accept it. Its contents are immutable after publication.

   A4's model, prompt, baseline server settings, calibration approach, PRE-SELECT form and fallback follow R1-BX-D9, `r1/c3/prior_model.py` and the [readiness report](../reports/arms_readiness_20261123/T0_ARMS_READINESS_20261123.md), which predate the D.3a/D.3b, Step5, decision-value and A5 diagnostic outputs. Those outputs and all test or evaluation values are excluded from every A4 choice, including the calibration target and the preflight-derived cap. The inputs manifest lists every input file the run opens, and the launch guard refuses any other input path.

3. If both records are published at the first test or evaluation release, the test-release row for each applicable tier binds the path and SHA-256 of both. If the supplementary record is absent at the first release, the release records `A4 omitted` and the reason. The same disposition carries through both tiers. The preregistered per-node A4 comparison is disclosed as omitted, and A4 may never enter the test read or acquire a supplementary freeze afterwards. A4's staging or omission is disclosed in the manuscript either way.

   **Release definition.** “Test or evaluation release” means the first published R1-S2-LABELS-TEST-RELEASE or R1-T1-LABELS-TEST-RELEASE row (`release.ROWS`). D.3a/D.3b closed-loop releases fall outside this definition. [PLAN §10, 10 December 2026 (a), R1-A4-DECISIONS](https://github.com/dowlingwong/Agent_paper_B/blob/f09d73f19b1470de4467d15b4cf90609a0993201/docs/r1/PLAN.md#10-december-2026-a--hpo-ref-stage-approval-and-a4-staged-freeze-decisions-author)

## §2. Supplementary record and release checks

Use one Markdown record with a fenced JSON object using the proposed schema `r1_c3_a4_supplementary_freeze/v1`. The checker must require these fields and verify their types and provenance.

| Field | Required contents |
| --- | --- |
| `primary_record` | Repository-relative path and SHA-256 of the confirmed A3/A5 record |
| `amendment`, `authorization` | Repository-relative paths and SHA-256 values for the signed publications |
| `inputs_manifest`, `completion_receipt` | Artifact-relative path and SHA-256 for each, binding the authorized inputs, covered ID set, calibration population, and run and checks |
| `arm` | `name: A4`, `role: secondary`, the authorized 40-hex `code_commit`, `calibration_mode: "isotonic"`, `{path, sha256}` pins for `checkpoint`, `calibration` and `predictions`, `n_predictions: 6658`, and `preselect` |
| `arm.preselect` | `{path, sha256}` pin to a committed file with `choice: A4`, `dev_values: {A4: <finite uncalibrated PRE-SELECT A score>}`, per-node values and excluded nodes |

Artefact-relative paths resolve under the declared `--artefact-root`, as in the primary record. `checkpoint` pins the GGUF runtime manifest, including the model file, template, exact server binary, flags and request settings. `calibration` pins both fitted isotonic maps, with the development support and fit inputs bound in the receipt. `predictions` pins one `r1_c3_arm_predictions/v1` file on the protected host. Release metadata contains hashes and aggregate counts.

The host check rehashes the manifest, calibration, predictions and receipt, verifies the GGUF/runtime pins, and checks exact proposal-ID set equality against the signed Sweep 2 plus admitted G.5 feature tables. It confirms one valid 12-bin vector per ID, with inert rows fixed by the signed rule layer. Verify the signed authorization, published launch commit, finite PRE-SELECT score, provenance of the dev-only calibration, and absence of a published test or evaluation release. The independent review verifies the report and binds the exact supplementary record bytes before publication. Missing or changed required pins or an inconsistent record are a STOP.

After publication, the preregistration §6 STOP “arms-frozen record missing or changed after it is committed” applies equally to the supplementary record.

Before either test release proceeds, the coordinator must have an independently accepted release path for both inclusion and omission and a separately signed code-pin supersession amendment (draft: `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md`) that supersedes the G.5 tail-law code pins (`release.G5_TAILS_CODE_PINS`) for the changed `release.py` and any other pinned file touched, with the resolver accepting it. The supplementary checker lives in a new module and leaves `arms_freeze.py` unchanged. For the inclusion route, verify both published record paths and digests before touching protected partitions, and bind the A4 prediction pin into the descriptive secondary reader. Reject missing, stale, swapped or unpublished bindings and any mismatch between tiers. For the omission route, the release row must fix the omission before access, and the secondary reader must refuse A4. Add synthetic release checks for both routes, including an attempt to attach A4 after the first test release. The post-freeze code units required by R1-POSTFREEZE-READS-CHOICES still precede test release.

## §3. Bindings and author decision

| Published input | SHA-256 |
| --- | --- |
| `docs/r1/authorizations/C3_SWEEP2_ANALYSIS_PREREG_20261121.md` | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md` | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |

Proposed PLAN §10 row for signature after independent acceptance. Fill the published amendment path and SHA-256 at signing.

> `R1-A4-SUPPLEMENTARY-FREEZE` — Under R1-A4-STAGED-FREEZE, use the signed A4 preregistration amendment `<path>` (sha256 `<hash>`). The confirmed A3/A5 record governs D.3b. A4 enters only the descriptive per-node secondary read, with a separate independently accepted supplementary record published before either tier releases any test label or evaluation value. Each applicable test-release row binds both record paths and SHA-256s. If A4 is absent at the first such release, record and disclose the omission and keep A4 out thereafter. A4 prediction and test release require separate authorization.
