# D.3b installed environment receipt binding: independent review (Claude, tier E)

**Reviewed.** Local `local-20261208-02-d3b-installed-receipt` @ `e881cab8af7200a777b5da34c028bee3aa0b5d35`. It is one
commit on main `ac0a936d`, titled "Bind the reviewed installed environment in the D.3b drafts".

It changes five documents:
- the D.3b authorization draft;
- `PROTOCOL.md`;
- `campaign_manifest.draft.json`;
- `deployment.draft.json`;
- the launch-prep `SHA256SUMS`.

**Method.** I read committed bytes only, in a scratch clone.

## Checks

- **The receipt is bound exactly.**
  - In the draft note: `campaign_environment_receipt: docs/r1/reports/d3b_env_receipt_launcher_20261208/campaign-environment-receipt.json`
    and `campaign_environment_receipt_sha256: 7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533`.
    The committed file hashes to exactly that value.
  - The manifest's `extension_receipt_sha256` and the deployment's `held_fields.campaign_environment_receipt_sha256`
    carry the same hash.
  - PROTOCOL links the receipt and the accepting review (`43b9415d`).
- **The values inside the bound receipt are the signed ones.**
  - The receipt carries overlay path `/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208`, overlay tree
    `daece9a84e2e…`, lock `d0c167878beb…` and train/dev receipt `7a97751e2c82…`.
  - The manifest's lock pin is `d0c16787…` and its `a3_train_dev_reproduction` pin is `7a97751e…`, both unchanged.
  - The draft note keeps `a3_environment_reproduction_sha256: 7a97751e…`.
  - The manifest now sets `freeze_after_sha256` to `4dea727f…`, equal to `freeze_before`.
  - The deployment's A3 pins stay booster `0f54e1ae…` and calibration `dcc60720…`.
  - The deployment re-pins the manifest at `e3a6db2b…`.
- **No code changed.** `git diff ac0a936d e881cab8 -- r1/` is empty.
- **`SHA256SUMS` verifies:** 5/5 OK for PROTOCOL, the manifest, the roster, the deployment and the freeze inputs.
- **The remaining placeholders are what is expected.**
  - The four named items are still open:
    - the arms-frozen path and hash (note `arms_frozen`, `arms_frozen_record_sha256`; deployment `arms_frozen_sha256`);
    - the final A3/A5 pins (`a3_model_calibration_sha256s`, `a5_adapter_head_calibration_sha256s`);
    - the smoke receipt (`same_job_smoke_receipt[_sha256]`, `sidecar_runtime_and_smoke_sha256s`, deployment
      `same_job_smoke_sha256`);
    - the run ID (note `run_id`; deployment and roster `production_run_id`).
  - The other open fields are all fixed only at signature by construction:
    - `approved: false` and `signed_by`;
    - `paper_commit`, `review_path` and `review_sha256`, which name the final reviewed launch code;
    - `deployment_manifest_sha256`, which can only be fixed once the deployment is final.
  - No environment field remains pending.
- **The wording is accurate.**
  - The draft note now says the author approved the D.3a pin differences under R1-D3B-ENV.
  - PROTOCOL marks its draft decision as superseded by the PLAN §10 row.
  - The four-run determinism summary matches the accepted receipt review.

## Findings

No BLOCKING, MAJOR or MINOR findings.

**NIT N1.** The open fields go beyond the four items named in the request. The extras are the signature, approval,
paper commit, review and deployment-hash fields. Each is a signature-time binding by design, so none is a gap.

FINAL VERDICT: ACCEPTED (receipt 7aa7918a bound exactly in note, manifest and deployment; overlay daece9a8, lock d0c16787 and train/dev receipt 7a97751e consistent; no r1/ change; SHA256SUMS 5/5) @ e881cab8af7200a777b5da34c028bee3aa0b5d35
