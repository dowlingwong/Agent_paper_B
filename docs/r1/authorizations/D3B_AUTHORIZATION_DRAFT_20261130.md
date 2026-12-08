# D.3b closed-loop authorization draft

Task `local/20261130-03`. Desk base `2872041548bc27bfe69e40d4bc27eb10692fe5ff`.
Tier E. The coordinator fills the pending bindings and brings the exact note to
the author under R1-STAGE-APPROVAL. The sidecar update is task `local/20261130-16` at published base
`0b5b4b04dcc729d4cb444636948629a632a85e04`. This draft covers A3 and A5 under
R1-D3B-UNCONDITIONAL. Their campaigns require the arms-frozen record and their
own signed launch conditions. A gate verdict is unnecessary for A3/A5.

```text
approved: false
signed_by: <pending author signature>
label: EVIDENCE
phase: d3b_closed_loop
run_id: <pending: proposed d3b-prod-20261208-a, reserve at signature>
predeclaration: docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
predeclaration_sha256: 259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af
analysis_sha256: e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb
analysis_tests_sha256: 704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229
constants_file_sha256: 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93
harness_commit: 9bb416805175149eb87b71f28d77530572aa4bce
paper_commit: <pending: reviewed D.3b launch code>
review_path: <pending: published review accepting the exact launch code>
review_sha256: <pending: review SHA-256>
arms_frozen: <pending: published record path>
arms_frozen_record_sha256: <pending: published record and validation receipt>
a3_model_calibration_sha256s: <pending: final freeze entry; reviewed booster and temperature in draft deployment>
a5_adapter_head_calibration_sha256s: <pending: final freeze entry; reviewed adapter, head and temperature in draft deployment>
a6_entered: false
d3a_run_id: d3a-prod-20261128-a
d3a_sealed_table_analysis_sha256s: 85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0 e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3
deployment_manifest_sha256: <pending: final D.3b manifest and chunk roster; see launch preparation>
sidecar_decision: R1-D3B-SIDECAR
sidecar_route: ada_direct_p4_venv_same_job
sidecar_runtime_and_smoke_sha256s: <pending: accepted same-job Ada smoke and runtime receipt>
a3_environment_reproduction_sha256: 7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc
campaign_environment_receipt: docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json
campaign_environment_receipt_sha256: 7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533
same_job_smoke_receipt: <pending: published nine-case PASS receipt>
same_job_smoke_receipt_sha256: <pending: accepted receipt SHA-256>
```

The [launch preparation](../proposals/d3b_launch_prep_20261208/PROTOCOL.md)
binds the paired campaign roster and draft deployment artifacts. Complete the
forecast, same-job smoke and author bindings before a production launch.

## Campaigns and paired outcome

Frozen [revision 7](D3_PREDECLARATION_DRAFT_20261129_R7.md), published at
`0879bae4`, governs §§2–10. Use `digits_mlp`, `openml_breast_w`,
`openml_climate`, `openml_credit_approval`, `openml_ionosphere`,
`openml_sonar` and `tabular_mlp`, 18 instances per node at 6201–6218.
The 126 instances have the same starts, train/split seeds, D26 proposer stream,
audit seeds and repetition 0 as D.3a. Use the instance id as the harness campaign
id and separate output roots per stage and arm. A3 and A5 give 252 campaigns
in 14 node/arm chunks.
Seal complete chunk records in fresh attempt directories.

Run `append_only_summary` with 20 charged worker runs and 80 calls per campaign,
including verify runs in the common worker counter. Use the same rule layer,
screen, threshold and KG verify policy as A2. A3 uses the frozen LightGBM
forecaster, A5 the frozen sidecar artifact and calibrator. The verify split is
`vary`, with two runs and the §4.1 seed rule
20,000 + 10 × budget_index + pair_index (indexes 1–80, pairs 0–1).
The 8 December D.3b directive fixes `a6_entered: false`. A3/A5 proceed under
R1-D3B-UNCONDITIONAL.

Use the D.3a A0 and A2 reference rows from the sealed, reviewed D.3a result.
Each final-versus-start audit uses ten paired fresh seeds
6700 + 10 × (instance seed − 6201) + k, k = 1–10, on deepthought CPUs
under §7.2's pinned environment, harness equivalence and 16-worker/10-free-core
conditions. Normalize by the pinned σ_node. Report the five two-sided Holm
contrasts at α = 0.05 (A3−A2, A5−A2, A3−A0, A5−A0, A5−A3) and the declared descriptive outcomes. Bind the frozen
pre-declaration and exact signed note to the `r1_d3_outcome/v2` input and
reproduce the original D.3a family exactly during the D.3b analysis.
Announce any provenance or reproduction STOP, preserving the original result.

## Deployment and preconditions

- **D.3a basis and freeze.** Verify the completed, accepted D.3a audit,
  outcome table and original analysis, matching starts, seeds, node/arm
  roster, GPU model and frozen revision. Check the committed arms-frozen
  record and rehash the deployed files. Its seven T0 A1/A2 constants must
  match rev 7 §14.
- **Ada route.** Use `ucrtasl` as `zli538`, a leased NVIDIA RTX 6000 Ada
  Generation card per instance, the rev 7 §2 interpreter and package shim,
  the bound Gemma GGUF and llama-server binary, `-c 32768 -ngl 999 -np 1`,
  `--jinja`, q8_0 K/V, thinking off and per-call `cache_prompt=false`.
  Use D.3a's leased 16-CPU `taskset` binding (64–79 in the draft manifest)
  with no thread-count overrides. Match D.3a's GPU model across all arms of
  each instance. Record host,
  card UUID, driver, free memory, lease, co-tenants and end conditions.
  Compute verifies the current D.3b priority, storage and lease
  before binding a card. Changes to frozen pins require the author.
- **Learned path and G9.** R1-D3B-SIDECAR settles rev 7 §13 item 16 and
  records the reading of §§3.1, 6 and 10. The frozen rev 7 document stays
  byte-identical. Use the Ada direct route for this sidecar binding. The
  v2.2 image and HTCondor co-residence are outside this binding. Start the
  A5 sidecar in the P.4 venv used to train and calibrate A5. The proposer and
  sidecar run in the same job under one device lease, on separate loopback
  endpoints. Start the P.4 interpreter with the paper checkout as its
  explicit `PYTHONPATH`. Bind `CUDA_VISIBLE_DEVICES` to the lease UUID for the proposer,
  sidecar and campaign process tree. STOP on a mismatched job process
  environment or a job GPU PID appearing on another card. Verify job ownership, device UUID and sidecar `/health` status
  and expected digest before forecasting. Bind the sidecar artifact digest,
  calibration and runtime and the reviewed
  [same-job smoke](../proposals/D3B_SAME_JOB_SMOKE_SPEC_20261130.md).
  Run the controller and
  `check-learned` under the pinned rev 7 §2 campaign interpreter and
  audit shim. The author approved the following D.3a pin differences
  under R1-D3B-ENV and rev 7 §6 and §13 item 13:
  proposer port 8095 → 18087, P.4 sidecar port 18088, and the binary-only
  D.3b overlay after the audit shim. A3 uses 3.11.12 here and was fit using
  3.13.15. The published environment receipt binds the approved lock,
  the frozen A3 booster and calibration digests, the 1e-12 train/dev
  agreement check, determinism within D.3b, and the six offline
  tokenizer checks. The four installed-overlay A3 receipts match
  byte-for-byte, including two with the campaign's default thread settings.
  Compute's A3 environment comparison scored train/dev only, using the complete
  label-free feature tables already used in the signed A3 fit. No labels
  were read. The overlay is
  visible to the campaign and its worker children. The audit shim
  stays first in their import path.
- **Paper code since D.3a `421559da`.** Campaign and analysis
  differences include the D.3b controller adapter, learned artifact
  loader, stage-b chunk entry, job GPU and CPU checks, sidecar client,
  charged-token summary and G7 assembly, audit-only launcher updates,
  and compatible dataset table loading. The A0 and A2 controller and
  campaign paths continue to use their existing factories and budget
  settings. The coordinator binds the final reviewed launch diff and
  SHA here before signature.
- **Forecast failure and retry accounting.** Under R1-D3B-SIDECAR a
  reply-level failure (non-200, invalid JSON, absent or non-numeric bins or
  an invalid probability vector) answers with the fallback prior and logs
  `prior_unavailable`. Count those events against the §10 1% STOP across
  admitted A5 E1 and fresh E2 forecasts. Reusing E1 at E2 adds zero
  forecasts. A refused or lost connection, socket error or lost sidecar
  process raises `SidecarLost`. Under §3.1 seal the whole chunk and
  re-attempt it in fresh paths on the same GPU model. Exclude the lost
  attempt from outcome, worker/manager and forecast accounting. Report the
  number of `SidecarLost` re-attempts separately. A health or forecast
  digest mismatch is a protocol STOP under §10. The sidecar adds zero
  manager LLM calls.
- **Launch and analysis checks.** Bind the exact code, manifest, chunks and
  deployment, re-run `python -m r1.c3.d3_verify_namespaces`, verify the
  analysis and test SHA-256s and run the frozen synthetic analysis tests
  on the launch pin. Under the leased GPU UUID require valid per-call prompt
  and completion counts from the proposer smoke. A zero completion-token count stops the campaign. At campaign summary and G7
  assembly, STOP if the sealed manager-call telemetry fails reconciliation.
  Preserve separate A5 sidecar response-time and held-device receipts. Verify matching start hashes and check output schema,
  stage, roster, audit seeds and `a6_entered`. Keep new jobs and run id
  pending until the author signs the stage and the coordinator publishes
  its canonical note, hash and bindings.
- **Capacity.** Rev 7 §11 planning bases for the proposer workload are
  about 7.9 GPU-h from realized sweep 2 or 40.2 GPU-h from the layout
  estimate, plus sidecar compute. Update the planning
  estimate from the reviewed Ada smoke and report sidecar charge separately.
  Audit at most 2,520 primary seed executions, plus declared
  secondary measurements. Any reporting threshold is a reporting condition.

## STOP and sealing

Apply rev 7 §§3.1, 7.2 and 10. Required preconditions and pin mismatches,
non-admitted worker runtime errors, stage worker failures above 18.53%,
thinking above 1%, parse failures above 20%, A5 fallback above 1%,
budget, seed, pairing or GPU-class violations, and failed audit seeds are STOPs.
D.3 code may deploy frozen learned artifacts. Any read of a test label, an
evaluation value, or any T1 label (even released) by D.3 code is a STOP, as is
using a D.3 output to train, tune or select an arm.
Charge the two pre-admitted proposal errors as `invalid_config`.
Seal the scene and report coverage with no contrast for a stopped stage.
Infrastructure loss is sealed and retried as a whole chunk in fresh paths on
the same GPU model, with the signed retry accounting. The 600 s per-run
worker budget and the shared-card rule remain as in rev 7.
