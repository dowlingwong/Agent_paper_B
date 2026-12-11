# A4 predict-only and dev calibration authorization draft

Companion to the [signed A4 preregistration amendment](C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md). The launch package, full suite comparison and independent tier-E acceptance precede the signature. D.3b is complete (runbook §2, 10 Dec 2026). A4 and the offline gate share P0 with C1. Schedule hosts under the 10 December work order.

The calibration targets, fallback and retry rules, reporting threshold and card policy follow [PLAN §10, 10 December 2026 (a), R1-A4-DECISIONS](https://github.com/dowlingwong/Agent_paper_B/blob/f09d73f19b1470de4467d15b4cf90609a0993201/docs/r1/PLAN.md#10-december-2026-a--hpo-ref-stage-approval-and-a4-staged-freeze-decisions-author).

## Population and access

- Forecast every proposal in the exact union of the signed Sweep 2 and admitted G.5 feature rows used by the confirmed full A3/A5 arms (6,658 IDs). Bind the confirmed record's `feature_tables` and `label_tables` metadata for Sweep 2 and G.5, the admitted node set, and the 6,658-ID set digest of the A5 predict-only roster. Derive and verify that digest from the roster specified by the [A5 input manifest](../proposals/trackp_p4_predict_only_20261208/INPUTS.json) and the host-verified feature tables, then bind it in the reviewed A4 manifest. Reject duplicate IDs within or across sources, a mismatch with the bound roster, any Sweep 1 proposal, or a request for fold predictions.
- Proposal features include test-proposal features and FEAT-ONE search history. The caller derives the prompt from the existing typed question in `r1/c3/prior_model.py` and the v3 FEAT-ONE fields, with the proposal's node and edit. The scorer opens only the bound feature inputs. Calibration and PRE-SELECT use the receipted train/dev **label blocks** of those same gate sources. Train supplies the PRE-SELECT per-node base rate. Only the PRE-DUP primary dev rows enter scoring and calibration. Test labels and all evaluation-seed values remain sealed throughout this stage.
- The launch guard verifies the signed note and matching PLAN row, the code commit and all source/receipt digests before feature or label-block access. It refuses to run once any test-label or evaluation release as defined in the signed amendment is published. Verify the release state again at sealing and at supplementary publication.
- A4's model, prompt, baseline server settings, calibration approach, PRE-SELECT form and fallback follow R1-BX-D9, `r1/c3/prior_model.py` and the [readiness report](../reports/arms_readiness_20261123/T0_ARMS_READINESS_20261123.md), which predate the D.3a/D.3b, Step5, decision-value and A5 diagnostic outputs. Those outputs and all test or evaluation values are excluded from every A4 choice, including the calibration target and completion cap. The inputs manifest lists every input file the run opens, and the launch guard refuses any other input path.

| Confirmed record field | SHA-256 |
| --- | --- |
| `feature_tables.sweep2.proposals_sha256` | `379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9` |
| `feature_tables.g5.proposals_sha256` | `e00dcaaa8590fad716cee165f1cd579dd9efb7f33219e253e705794f4f334e88` |
| `label_tables.sweep2.receipt_sha256` | `de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c` |
| `label_tables.sweep2.traindev_partition_sha256` | `7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82` |
| `label_tables.g5.receipt_sha256` | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| `label_tables.g5.traindev_partition_sha256` | `08db6e051f3f9ee624207052b01219cc56a1d2f95d7e179b45bb5d1c67ab99f2` |

## Fixed prediction and calibration proposal

1. Use Track X's `gemma4_31b` zero-shot with thinking off, the existing typed-answer questions, `parse_typed_answer` and the fixed `typed_to_bins` mapping. Pin the exact prompt serialization, server build, absolute GGUF model path, template, complete server argv, request settings and runtime in the input manifest. Use the rev 7 Ada llama-server with the arguments bound below, `cache_prompt: false`, temperature 0, seed 0 and a 256-token completion cap on each forecast. The manifest's `model` is the same absolute GGUF path bound by `-m`; the endpoint port must equal the signed `--port`. Request only the typed answer. Verify the effective settings. Set `CUDA_VISIBLE_DEVICES` to the leased GPU UUID before starting the server and require, after model load and again before sealing, that its PID holds a CUDA context on the leased card only (all-card check). Apply the same check after loading the fresh replay process. Record the PID, UUID, GPU class, driver and free memory.
2. Each rule-inert proposal gets the inert point mass and uses zero model calls. Each other ID gets one forecast in the prediction pass. Each fallback uses the corresponding frozen A1 node vector from the confirmed record, including answers rejected by the frozen typed parser. Carry the vector through PRE-SELECT and the final output. Record the fallback reason and charge the call. Exclude these rows from fitting the typed-answer maps since they have no usable raw answer. Soft labels never enter the prompts. Infrastructure or server integrity failures STOP the attempt, preserving the scene. A fallback never permits a missing ID or an unverified A1 constant.

   Every call records `finish_reason`. The author approves the explicit `max_tokens = 256` cap with the signature on this note. The attempt-i memory measurement used that cap. The metadata-only preflight did not establish a reply-length bound. A reply with `finish_reason` `length` or with reasoning content is a fallback with reason `truncated` or `reasoning`, charged and counted.

   **Fallback and retry.** If fallbacks of any reason exceed **1%** of the prediction pass's model calls (replay calls excluded), the attempt is a protocol STOP. Attempt 2 is allowed only after a recorded infrastructure STOP of attempt 1 with the scene preserved. There is no third attempt.
3. Score the uncalibrated vectors (`typed_to_bins` on raw answers, identity `IsotonicMap`) first on the PRE-DUP primary dev population using the existing PRE-SELECT A reference (each node's own train base rate) and node exclusions (ARMS-LEFTOUT A). Record the finite node-equal dev RPS skill in `choice: A4`, `dev_values: {A4: <score>}`. Record per-node scores and exclusions. Commit the PRE-SELECT file for the supplementary record. There is one candidate and no model, prompt or policy search.
4. After PRE-SELECT, fit two pooled isotonic maps on eligible non-inert primary dev proposals with valid raw answers. Use `IsotonicMap` with clipped extrapolation. Within-campaign duplicates are non-inert and receive prediction and replay calls; the signed train/dev reader forbids duplicate audit-label rows, so they remain outside the label-gated PRE-SELECT and isotonic populations, as for A3/A5.

   **Calibration target.** For each fitting row, `soft` is that row's 12-bin soft label from the receipted train/dev label block. Fit `p_no_effect` to `soft[0]` with unit weight. Fit `p_positive` to `(soft[7:12].sum() + 0.5 * soft[6]) / (1 - soft[0])` with weight `1 - soft[0]`. Rows with `1 - soft[0] < 1e-12` skip the division and take zero weight in the `p_positive` fit. This target conditions on some effect, as the question and `typed_to_bins` require, and keeps the half-central-bin convention.

   Bind the approved targets, fitting library versions, input ID sets, weights and formula in the reviewed manifest. Insufficient support for either map is a STOP. Apply the frozen maps and bin mapping, preserving the declared inert and A1 rows. Publish aggregate coverage and calibration provenance while keeping predictions and raw answers on the protected host.

## Runtime, sealing and acceptance

Plan for one eligible RTX 6000 Ada lease and about 3–6 held device-hours on the prior A4 analysis basis.
Attempt i ran `a4_run measure` on the leased server through model load and three fixed synthetic prompts, produced an
`r1_c3_a4_preflight_measurement/v1` receipt, then stopped the measurement server. Bind that receipt and its
`max(34 GiB, peak + 4 GiB)` floor as specified below. Under the signed note, run `admit` before the prediction server
loads and record the post-load preflight for that server. Admission follows the live queue under R1-STEP-ORDER.

- **Reporting threshold.** 8 held device-hours.
- **Card policy.** Prefer an empty RTX 6000 Ada. A shared RTX 6000 Ada is eligible under R1-CARD-SHARE and R1-D3B-SHARED-ADMISSION if, before the server loads, it has free memory of at least the larger of 34 GiB (the D.3b shared admission floor for the same model, server and flags) and the preflight-measured peak plus 4 GiB rounded up. Bind that floor and the values-free measurement path/SHA-256 in the signed note. The runner enforces the signed floor at admission only; post-load and pre-seal checks record isolation and co-tenants without reapplying the free-memory floor. Never touch another user's process. The replay runs on the same build and GPU class.
- **Runtime evidence.** `template_path` is the absolute host source that is hashed as `template_sha256`; when the template is embedded in the GGUF, both path and digest equal the model path and digest. The preflight hashes that source, compares the full server argv, verifies the request body and per-reply evidence, and records `/props` verbatim while checking `n_ctx` and `total_slots`. Start and pre-seal host evidence record the leased card's co-tenant count and aggregate used memory. Malformed HTTP envelopes, usage, finish reasons or reasoning metadata are protocol STOPs, never charged fallbacks.

Before sealing, run admission again before the replay server loads, restart the server in a fresh process, and re-query every non-inert PRE-DUP primary dev proposal. The replay admission receipt must be distinct from the prediction admission receipt. Raw replies must be identical, and the final dev vectors must agree within a maximum absolute bin-probability difference of 0.0001 (the A5 signed tolerance). Otherwise the attempt is a STOP. Use the same build and GPU class (RTX 6000 Ada, sm_89) for both passes. Record replay calls in the run accounting.

Before launch, publish the independently accepted executable, immutable input manifest, matching signed note and PLAN row. The launch package must prove refusal of unauthorized, stale or partial inputs, of sealed access, and of a later release. The tested implementation must preserve the one-candidate scoring order, isolate the server, account for every forecast, separate fallback from infrastructure failure, and validate both maps and exact full-coverage output. Record the full `r1/tests` comparison against the executable base, with zero new failing IDs. The independent review must carry one structured binding to the exact supplementary-record SHA-256, implementation commit, checker-code SHA-256 and host-check SHA-256; a verdict without that binding is refused. The host check's `verification_scope` explicitly limits its claim to core source/prediction rederivation, PRE-SELECT schema, signed host admission and measured-peak evidence, host-evidence chronology and pinned transitive file hashes; recursive journal semantics and call/token accounting are not claimed by this checker.

A successful attempt seals the GGUF runtime manifest, calibration, the 6,658-row prediction file, and the completion receipt in a new run namespace. Record exact code and input pins, ID and population digests, counts for predicted/inert/fallback rows, call and token counts, dev support, timing and file digests. The coordinator routes review of the proposed supplementary record and its independent host check. Test release remains a separate decision and uses the two-record or omission path in the amendment.

## Launch bindings

[Compute 218][compute218] records the passed attempt-i measurement, admission and metadata-only preflight.
[Compute 223][compute223] records the attempt-l rebuild at the published execution and review commits. Its
immutable bundle is `/data1/zli538/a4_build_inputs_20261211l/inputs-20261211l`. The 6,658 proposal IDs match
the A5 roster SHA-256 `9ebc6139ad95c4caec847c5feeabef1ecb800e8d93e639fb102ff4439391e010`.
The dropped-field counts are 4,999 Sweep 1 `metric` fields, 5,012 Sweep 2 `metric` fields and none for G.5.

Use the fresh run root `/data1/zli538/a4-predict-20261211a` with run ID `a4-predict-20261211a`.
Confirm the root is unused before staging the immutable bundle under it with existing relative paths and hashes.
Keep production writes in the run's write-once attempt directories.

The attempt-i measurement peak was 21,676 MiB. The shared-card admission floor is
`max(34 × 1024, 21676 + 4 × 1024) = 34816` MiB. The runner checks that the lease UUID matches the
bound measurement's GPU UUID. Run fresh admission checks before the production and replay servers load.
Use this full server argv. Its newline-delimited bytes, including the final newline, hash to the
preflight's `6963c4353a6e0bfa698833bb8cae2708c1eb98deb4ff3dc940037d618117b136`.

```text
/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server -m /data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf --host 127.0.0.1 --port 18080 -c 32768 -ngl 999 -np 1 --jinja --chat-template-kwargs '{"enable_thinking":false}' -ctk q8_0 -ctv q8_0 --no-webui
```

The [accepted host check][host-check] extracted the 18,683-byte `tokenizer.chat_template` from the exact
GGUF path below. The embedded template matches the registry's `chat_template.jinja` SHA-256
`ae53464bf3be25802b3a5b37def7fd89667067d7577049b3b2d74c4d8de4c6d4`. The preflight `/props`
reported 18,682 template bytes with SHA-256 `6a1015c47ccfcfa67c3b772385bccee357a4d37c3cda37bd202e9047f391ab82`.
Append one newline to those UTF-8 bytes to recover the exact 18,683-byte registry digest. The runner's
`template_path` and `template_sha256` bind the entire source file, so the machine-readable fields below
use the GGUF path and file digest verified in Compute 218 and 223.

After the signed note and its PLAN row are published, Compute runs the R2-M2 train/dev dry-run under this
authorization before the production prediction pass. Keep the dry-run within the bound feature and train/dev
scope and report the check with counts and hashes. A failed check blocks prediction.

Run the A4 modules from a clean execution checkout detached at `code_commit`. Verify that
`git rev-parse HEAD` equals that commit and `git status --porcelain` is empty. Use a separate authority
checkout as `--repo-root`. In that checkout, fetch `origin` and check out the freshly fetched
`origin/main` before each of `predict`, `replay` and `score`.

The `code_commit` below must name the published execution commit containing the A4 `build-inputs` feature-table reader fix: the signed tables' raw `NaN` tokens are accepted only in each source schema's declared nullable numeric feature fields. The Sweep 1 arms table uses the same nullable set as Sweep 2. The A4 arm population, Sweep 1 repeat keys and PRE-SELECT use all eight T0 nodes (`p3_split.T0_NODES` / `gate_input_builder.ALL_T0`), including the `openml_wdbc` sensitivity row, exactly as A3/A5; the seven-node `t0_nodes` set is retained only for evaluation. No Sweep 1 or Sweep 2 row is skipped by node. In-scope IDs, nodes and repeat-key hashes remain strict, as do all other JSON files. G.5 code-state flags remain finite under D2 A/D9 B. Raw-byte SHA-256 checks precede parsing and the signed feature-table and label-table pins above do not change. Before row validation, the reader projects every Sweep 1, Sweep 2 and G.5 row by dropping top-level fields in `FORBIDDEN_TABLE_FIELDS`, including the signed tables' `metric` provenance field. The raw table bytes and pins stay unchanged; the input manifest binds per-source dropped-field names and row counts as `dropped_forbidden_fields`, and both the loader and supplementary checker rederive that accounting. No dropped field enters features, prompts, PRE-SELECT or calibration. G.5's string `"-Infinity"` in `delta_hat` is not read by any A4 feature, prompt, PRE-SELECT or calibration path; it remains in the raw and projected row for provenance, with A3/A5 sentinel handling unchanged. The review-only `code_review_commit` remains a later descendant that changes only review documents.

`google_gemma-4-31B-it-Q4_K_M.gguf` SHA-256 is `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`. The rev 7 Ada server binary SHA-256 is `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`. Confirm both on the host. A1 constants SHA-256 is `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`, identical to the A1 pin in the confirmed record.

```text
approved: true
plan_row: R1-A4-PREDICT-ONLY
run_id: a4-predict-20261211a
code_commit: 265d16162c1e1738d5677dcf0b1894fb7d18cb64
code_review_commit: 0ea2bc48317156956ac015093f90efaac908065d
inputs_manifest_sha256: 5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6
a4_amendment_sha256: 139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9
primary_arms_record_sha256: 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
n_predictions: 6658
calibration_target: soft0_weighted_conditional_positive_v1
model_sha256: 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75
server_sha256: 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609
template_path: /data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf
template_sha256: 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75
admission_min_free_mib: 34816
preflight_measurement_path: /data1/zli538/a4_preflight_20261211i/measurement-20261211i.json
preflight_measurement_sha256: 99afd70282974768dca3b7080253b30a1ae4a00b72752246876eccb54f8e5f85
a1_constants_sha256: 6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c
fallback_limit_percent: 1
fallback_reasons: parse_failed,truncated,reasoning
max_attempts: 2
retry_policy: attempt 2 only after a preserved attempt-1 infrastructure STOP; no third attempt
reporting_threshold_held_device_hours: 8
signed_utc: 2026-12-11T20:45:08Z
signed_by: author
```

For `R1-A4-PREDICT-ONLY`, use the exact sentence required by `a4_freeze._auth_pattern()` with the published
signed note path and its SHA-256. The row binds this authorization's access limits and the pre-release cutoff
under R1-A4-SUPPLEMENTARY-FREEZE.

[compute218]: https://github.com/dowlingwong/Agent_paper_B/blob/7d5f2a21e32548b96d48e2c8bbca8cc77e28f683/reports/20261211-218-a4-preflight.md
[compute223]: https://github.com/dowlingwong/Agent_paper_B/blob/d84960d3e64a3818b89e3efe9f26c0632f5b25e0/reports/20261211-223-a4-root-inputs-rebuild.md
[host-check]: https://github.com/dowlingwong/Agent_paper_B/blob/7ceb4ce100541cb3c0eb0b75ac6e2c6e5bcf5f1b/docs/r1/reports/a4_host_check_20261210/RECORD.md
