# A4 predict-only and dev calibration authorization draft

**Unsigned.** Companion to the [A4 preregistration amendment draft](../proposals/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_DRAFT_20261208.md). The launch package, full suite comparison and independent tier-E acceptance precede the signature. D.3b has priority for hosts, cards and review time.

## Population and access

- Forecast every proposal in the exact union of the signed Sweep 2 and admitted G.5 feature rows used by the confirmed full A3/A5 arms (6,658 IDs). Bind each input feature-table digest, the admitted node set, and the expected ID-set digest using the published manifests and host-verified files. Reject duplicate IDs within or across sources, a mismatch with the bound roster, any Sweep 1 proposal, or a request for fold predictions.
- Proposal features include test-proposal features and FEAT-ONE search history. The caller derives the prompt from the existing typed question in `r1/c3/prior_model.py` and the v3 FEAT-ONE fields, with the proposal's node and edit. The scorer opens only the bound feature inputs. Calibration and PRE-SELECT use the receipted train/dev **label blocks** of those same gate sources. Train supplies the PRE-SELECT per-node base rate. Only the PRE-DUP primary dev rows enter scoring and calibration. Test labels and all evaluation-seed values remain sealed throughout this stage.
- The launch guard verifies the signed note and matching PLAN row, the code commit and all source/receipt digests before feature or label-block access. It refuses to run once any test-label or evaluation release is published. Verify the release state again at sealing and at supplementary publication.

## Fixed prediction and calibration proposal

1. Use Track X's `gemma4_31b` zero-shot with thinking off, the existing typed-answer questions, `parse_typed_answer` and the fixed `typed_to_bins` mapping. Pin the exact prompt serialization, server build, model, template, request settings and runtime in the input manifest. Proposed executable settings are the rev 7 Ada llama-server and flags (`-c 32768 -ngl 999 -np 1`, `--jinja`, `--chat-template-kwargs '{"enable_thinking":false}'`, q8_0 K/V), with explicit `cache_prompt: false`, temperature 0, seed 0 and 64 completion tokens on each forecast. Request only the typed answer. The reviewed launcher must verify these effective settings and isolate the server on the leased GPU before access.
2. Each rule-inert proposal gets the inert point mass and uses zero model calls. Each other ID gets one forecast. A completed answer rejected by the frozen typed parser uses the corresponding frozen A1 node vector from the confirmed record. Carry it through PRE-SELECT and the final output, with the fallback reason and call charged. Exclude these rows from fitting the typed-answer maps since they have no usable raw answer. Soft labels never enter the prompts. Infrastructure or server integrity failures STOP the attempt, preserving the scene. The signed launch note must state eligible retry conditions and any fallback-count limit before the first run. A fallback never permits a missing ID or an unverified A1 constant.
3. Score the uncalibrated vectors first on the PRE-DUP primary dev population using the existing PRE-SELECT A reference and node exclusions (ARMS-LEFTOUT A). Record the finite node-equal dev RPS skill in `choice: A4`, `dev_values: {A4: <score>}`. Record per-node scores and exclusions. There is one candidate and no model, prompt or policy search.
4. After PRE-SELECT, fit two pooled isotonic maps on eligible non-inert primary dev proposals with valid raw answers. Use `IsotonicMap` with clipped extrapolation and the readiness report's proposed targets `soft[0]` and `labels.prob_positive(soft)` (upper bins plus half the middle bin). The second typed answer is conditional on some effect, whereas the readiness target is the bin-based positive probability. The reviewer and author must settle this exact target before executable acceptance and signing. Bind the fitting library versions, input ID sets, weights and formula in the reviewed manifest. Insufficient support for either map is a STOP. Apply the frozen maps and bin mapping, preserving the declared inert and A1 rows. Publish aggregate coverage and calibration provenance while keeping predictions and raw answers on the protected host.

## Runtime, sealing and acceptance

The proposed runtime is one eligible RTX 6000 Ada lease with about 3–6 held device-hours on the prior A4 analysis basis. Confirm timing and isolation in an authorized synthetic or train/dev-only preflight and set the reporting threshold in the signed note. The resource estimate gives no launch or retry authority. D.3b gets first use of its resources.

Before launch, publish the independently accepted executable, immutable input manifest, matching signed note and PLAN row. The launch package must prove refusal of unauthorized, stale or partial inputs, of sealed access, and of a later release. The tested implementation must preserve the one-candidate scoring order, isolate the server, account for every forecast, separate fallback from infrastructure failure, and validate both maps and exact full-coverage output. Record the full `r1/tests` comparison against the executable base, with zero new failing IDs.

A successful attempt seals the GGUF runtime manifest, calibration, the 6,658-row prediction file, and the completion receipt in a new run namespace. Record exact code and input pins, ID and population digests, counts for predicted/inert/fallback rows, call and token counts, dev support, timing and file digests. The coordinator routes review of the proposed supplementary record and its independent host check. Test release remains a separate decision and uses the two-record or omission path in the amendment.

## Draft launch bindings

`google_gemma-4-31B-it-Q4_K_M.gguf` SHA-256 is `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75`. The rev 7 Ada server binary SHA-256 is `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`. Confirm both on the host. A1 constants SHA-256 is `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`, identical to the A1 pin in the confirmed record.

```text
approved: false
plan_row: R1-A4-PREDICT-ONLY
run_id: <unused reviewed A4 runtime identifier>
code_commit: <published reviewed execution commit>
code_review_commit: <independently accepted review commit>
inputs_manifest_sha256: <reviewed manifest digest>
a4_amendment_sha256: <signed amendment digest>
primary_arms_record_sha256: 4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178
n_predictions: 6658
reporting_threshold_held_device_hours: <author-approved threshold>
signed_by: <author signature and date>
```

Proposed PLAN §10 row for the later launch signature, with the signed note path and SHA-256 filled at publication.

> `R1-A4-PREDICT-ONLY` — Use the signed A4 predict-only and dev-calibration authorization `<path>` (sha256 `<hash>`), under R1-A4-SUPPLEMENTARY-FREEZE. Access is confined to the bound proposal features and the receipted train/dev label blocks used for PRE-SELECT and isotonic calibration. Freeze A4 before the first test or evaluation release. This row authorizes no test-label or evaluation-value access.
