# Review response — D.3b campaign-environment receipt successor

**Responding to.** `REVIEW.md` (FINAL VERDICT: NOT ACCEPTED) on
`compute-20261208-d3b-env-receipt` @ `f3ad01ab5f848b35ec4ad9b532e53422d113d48f`.
**Response tip.** the commit that adds this file; the successor receipt was rebuilt, so the
receipt sha256 changes from `5b2e9b8c…` to `7aa7918a…`.

## B1 — install evidence digest missing (blocking) — FIXED

- `captures/inputs/install-evidence.json` is now included; its sha256 is
  `8a668ad016246923cde59d5a409ea3c96d725dda464b71c3ec6e5e12bc45abf6`.
- `build_receipt.py` verifies that digest and writes both
  `derived_from.install_evidence_sha256 = 8a668ad0…` and an `install_evidence` object with
  `overlay_path`, `requirements_lock_sha256` `d0c16787…`,
  `campaign_venv_freeze_sha256` `4dea727f…`, `audit_shim_tree_sha256` `b69a44d0…` and
  `a3_reproduction_receipt_sha256` `7a97751e…`.
- `RECORD.md` now has an install-evidence row in the binding table and the evidence table.
- The receipt was rebuilt from the reviewed inputs and run summaries:
  sha256 `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533`.

## m1 — "no test proposal is read" wording — FIXED

`RECORD.md` now uses the ruled wording everywhere: **"scored train/dev only; the feature
tables were loaded in full, as in the A3 fit; no labels read."** The "does not establish"
section says it does not **score** any test proposal and that the feature tables are loaded
in full. The receipt's `a3_deterministic_scope` uses the same wording.

## m2 — harness overstatement — FIXED

- The harness no longer claims to cover "each of the nine" fields. It records
  `verify_receipts_fields_read` (eight fields: `schema`, `lock_sha256`,
  `a3_reproduction_receipt_sha256`, `a3_booster_sha256`, `a3_calibration_sha256`,
  `a3_train_dev_only`, `a3_deterministic`, `a3_max_abs_diff`) and
  `fields_not_read_by_verify_receipts` (`overlay_path`, `overlay_tree_sha256`).
- Negative controls are now **eight**, one for each field `verify_receipts` reads. All
  eight **STOP**.
- `overlay_path` and `overlay_tree_sha256` are checked separately: the harness recomputes
  the installed tree with the launcher's `environment_tree_sha256` function
  (`daece9a8…`), compares it to the receipt and to `pins.txt`, and compares the path to the
  install evidence. All three **PASS**; `verify_campaign_environment` checks them again at
  campaign start.
- The synthetic-smoke disclosure is unchanged and explicit.

## m3 — "nine top-level fields" miscount — FIXED

`RECORD.md` and `build_receipt.py` now say **nine new top-level fields** and list exactly
`lock_sha256`, `overlay_path`, `overlay_tree_sha256`, `a3_booster_sha256`,
`a3_calibration_sha256`, `a3_train_dev_only`, `a3_deterministic`, `a3_max_abs_diff`,
`a3_reproduction_receipt_sha256`. `schema` is described as already top-level. The check
JSON separates `new_top_level_fields` (nine) from `top_level_fields_present` (ten).

## m4 — launcher path/hash not recorded — FIXED

`verify_launcher_receipt.py` records `launcher_file`, `launcher_sha256`,
`launcher_sha256_expected` and `launcher_sha256_matches_main` in
`captures/verify-launcher-receipt.out`. The imported module hashes to
`0b864cf0332aad4a88b2b4e683c42e58874bc45c21fdca2c421681208ac04bd4`, the main
`r1/c3/d3/d3b_launch.py`; the harness **fails** if it differs.

## m5 — "every numeric and provenance field" — FIXED

`RECORD.md` now says **every numeric/result field** and explicitly states that `sys_path`
is excluded because the installed overlay path differs from the rehearsal overlay path,
and that it is recorded separately. `build_receipt.py` already excluded `sys_path`
explicitly; the record now discloses it.

## Additional supporting evidence (not a review item)

The two pinned-thread runs are supplemented by two **default-thread** runs of the same
script and overlay. All four are byte-identical (`9321457e…`), so the determinism is not an
artifact of `OMP_NUM_THREADS=1`. The receipt records
`a3_deterministic_default_threads {runs_identical: true, equal_to_pinned_runs: true}` and
the four captures are committed.

## Re-verification

- `build_receipt.py` rebuilds the receipt byte-identically on Ada; new receipt sha256
  `7aa7918a…`.
- `verify_launcher_receipt.py` exits 0: environment clause PASS, eight/eight negative
  controls STOP, launcher hash matches main, overlay path/tree checks PASS.
- `SHA256SUMS.txt` will be regenerated for the new tip and verified from a fresh
  `git archive` export.
