# D.3b campaign-environment receipt (launcher schema): independent review (Claude, tier E)

**Reviewed.** Compute `compute-20261208-d3b-env-receipt` @ `43b9415d0fd7d19f70c52dabcd2532604e73d0c7`. The branch
sits on signed main `483a6f42`, which carries PLAN §10 "8 December 2026 (a)", R1-D3B-ENV.

It contains two records:
- `docs/r1/reports/d3b_env_receipt_launcher_20261208/`: the successor receipt `campaign-environment-receipt.json`,
  plus its RECORD, the internal REVIEW (NOT ACCEPTED), REVIEW-RESPONSE, scripts and captures;
- the parent install record `docs/r1/reports/d3b_campaign_environment_20261208/`.

**Method.** I worked from a `git archive` export of the tip (committed bytes only). I opened no sealed payload, label
or credential. Tools: `/Users/wongdowling/anaconda3/bin/python3.11` and the harness at `9bb41680`.

## 1. The receipt passes the reviewed `verify_receipts` and equals the signed values

**I ran the launcher's own check on the committed bytes.**
- I imported `r1/c3/d3/d3b_launch.py` from the tip. Its sha256 is `0b864cf0…`, the same blob as main `483a6f42`, as
  reviewed at `5c5ef7e8`.
- I called `verify_receipts(env, smoke, fields, manifest, deployment)` the way `read_authority` does:
  - `env` = the committed `campaign-environment-receipt.json`;
  - `manifest.raw` = the committed `campaign_manifest.draft.json` (lock pin `d0c16787…`, A3 train/dev receipt pin
    `7a97751e…`, `sidecar_runtime`);
  - `deployment` = the committed `deployment.draft.json` (A3 booster `0f54e1ae…`, calibration `dcc60720…`);
  - a synthetic smoke object, used only to reach the environment clause.
- Result: **PASS.** Changing `lock_sha256`, `a3_reproduction_receipt_sha256`, `a3_deterministic`, `a3_max_abs_diff`
  or `schema` each gives a STOP.
- Compute's own harness record (`verify-launcher-receipt.out`) agrees: launcher sha `0b864cf0…` matches main,
  environment clause PASS, and all eight negative controls STOP.

**The top-level fields equal the signed R1-D3B-ENV values exactly:**

| Field | Value |
|---|---|
| lock | `d0c167878bebf28b…` |
| overlay tree | `daece9a84e2eda0d…` |
| A3 booster | `0f54e1ae3bba649a…` |
| A3 calibration | `dcc60720dcbdb237…` |
| train/dev receipt | `7a97751e2c82c61e…` |
| `a3_train_dev_only` | true |
| `a3_deterministic` | true |
| `a3_max_abs_diff` | 1.1102230246251565e-16 (≤ 1e-12) |

**Inherited values are copied, not re-derived.** `overlay`, `a3`, `modules` and `tokenizers` are byte-equal (as JSON)
to the reviewed nested receipt `0c3a63e1…`. `overlay_path` (`/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208`)
and `pythonpath` (shim, then overlay) match the install evidence.

**Two overlay fields are not read by `verify_receipts`.** `overlay_path` and `overlay_tree_sha256` are checked at
campaign start by `verify_campaign_environment`, which compares the tree hash and the exact `PYTHONPATH`. Compute's
harness recomputed the installed tree with the launcher's `environment_tree_sha256` and got `daece9a8…`.

## 2. The determinism evidence is real

**The runs.** Four committed runs of the reviewed m6 script (main `a3_reproduce_traindev.py`, `8811c08f…`) were made
with the campaign interpreter and the installed overlay after the shim:
- two runs with thread variables pinned to 1;
- two runs with default threads, which is the launcher's configuration, since it forbids thread variables.

**The outputs are byte-identical.** All four outputs hash to `9321457ef646…`, all stderr files are empty, and the
driver log shows rc 0 twice with equal digests.

**The scope matches m6.**
- Each run is identical to the reviewed m6 receipt `7a97751e…` in every key except `sys_path`, which differs only
  because the overlay path differs.
- 3,355 targets, 1,839 exact rows, max 1.11e-16, 0 rows above 1e-12.
- The restriction is train/dev under split v2 `4dd46796…`, with booster `0f54e1ae…` and calibration `dcc60720…`.
- The script loads the gate-source tables in full and scores train/dev only, through label-refusing loaders. This
  matches the ruled wording ("scored train/dev only; the feature tables were loaded in full, as in the A3 fit; no
  labels read"), which the receipt carries in `a3_deterministic_scope`.

## 3. The install evidence and the verifier receipt are bound by digest

- `derived_from.install_evidence_sha256` is `8a668ad0…`, which equals the sha256 of both
  `d3b_campaign_environment_20261208/captures/install-evidence.json` and its copy under `captures/inputs/`.
- `derived_from.install_env_receipt_sha256` is `0c3a63e1…`, which equals `captures/env-receipt.json`.
- `install_binding_sha256` is `bb3fb31e…`, which equals `binding.json`.
- `a3_m6_receipt_sha256` is `7a97751e…`.
- The embedded `install_evidence` summary repeats lock `d0c16787…`, freeze `4dea727f…`, shim `b69a44d0…`, the overlay
  path and `7a97751e…`. Each matches the file.
- **Install command.** It used the signed form: `uv pip install --target <overlay> --no-deps --require-hashes
  --only-binary :all: -r <lock d0c16787…>`. `install.err` (`e2c735aa…`, bound in the install evidence) shows exactly
  the eight pinned distributions.

## 4. The manifests verify and nothing was reinstalled

- `d3b_env_receipt_launcher_20261208/SHA256SUMS.txt`: 32/32 OK, covering every file.
- `d3b_campaign_environment_20261208/SHA256SUMS.txt`: 29/29 OK, covering every file.
- The receipt branch's driver log contains only the A3 runs; no install step appears.
- The campaign-venv freeze is `4dea727f…` in every capture (before, after, verify, and the launcher record's
  `freeze-after.txt`). The shim tree is `b69a44d0…` before, after and at verify.
- The internal review's blocking finding (install evidence not bound) is fixed in `43b9415d`. The receipt and the
  verifier output were both regenerated in that commit.

## Findings

No BLOCKING, MAJOR or MINOR findings.

### NIT

- **N1. The verifier output does not name the receipt it checked.** `verify-launcher-receipt.out` does not record the
  sha256 of the receipt it checked, and its host path is `env-receipt-launcher.json`. My local run on the committed
  `7aa7918a…` closes this. Future harness outputs should record the receipt hash.
- **N2. Two shim fields use a different hash basis.** In the install evidence, `shim_tree_before_sha256` and
  `shim_tree_after_sha256` (`32a4f1bc…`) are hashes of the capture files, while `audit_shim_tree_sha256` is the tree
  hash `b69a44d0…`. This is disclosed in the parent RECORD and REVIEW, but the field names invite confusion.
- **N3. The runs used older paper code.** The determinism runs used the m6 checkout `64e45a3e`, not the eventual
  launch commit. The A3 path is the same: `arms.py` is byte-identical, and `load_a3` is unchanged through `5c5ef7e8`
  and main. The real campaigns use the launch commit, and `verify_campaign_environment` re-hashes the overlay there.

## What this does not establish

- No same-job smoke has run.
- The A5 STOP and its re-signing are not affected.
- The receipt binds into the D.3b note only when Local and the coordinator bind its path and sha256 `7aa7918a…`.

FINAL VERDICT: ACCEPTED (receipt passes the reviewed verify_receipts on committed bytes; all signed R1-D3B-ENV values match; determinism evidence genuine; install evidence and verifier receipt bound; manifests 32/32 and 29/29) @ 43b9415d0fd7d19f70c52dabcd2532604e73d0c7
