# Independent review — D.3b campaign-environment receipt successor

**Reviewer.** Fresh Claude reviewer session `reviewer-d3b-env-receipt` (did not write the deliverable).
**Reviewed tip.** `compute-20261208-d3b-env-receipt` @
`f3ad01ab5f848b35ec4ad9b532e53422d113d48f` (before the review-response commit).
**Date.** 8 Dec 2026.

## FINAL VERDICT: NOT ACCEPTED

### B1 — The successor receipt does not bind the required install-evidence file (`8a668ad0…`).

- `campaign-environment-receipt.json:30-35` (`derived_from`) contains
  `install_env_receipt_sha256` (`0c3a63e1…`), `install_binding_sha256` (`bb3fb31e…`),
  `a3_m6_receipt_sha256` (`7a97751e…`) and the parent tip `6e0c14ece`, but no digest of
  `install-evidence.json`.
- `scripts/build_receipt.py:116-121` builds exactly those four entries and omits the
  install evidence.
- `RECORD.md:106-108` lists the "reviewed install receipt" and "install binding", but
  never the install evidence.
- Recomputing the parent file gives
  `8a668ad016246923cde59d5a409ea3c96d725dda464b71c3ec6e5e12bc45abf6`. A grep of the
  whole successor record for `8a668ad0` or `install-evidence` returns nothing.
- The card section explicitly says the receipt must bind "the existing install evidence
  (`8a668ad0…`)". The parent commit tip is only an indirect reference; the required file
  digest is absent. This is a completeness failure, not a launcher-schema failure.

### m1 — The record still says no test proposal was read, contradicting the run and its own scope field.

- `RECORD.md:71` and `RECORD.md:131` claim "no … test proposal … is read."
- `captures/a3-traindev-run-1.json` records `all_gate_source_rows: 6658` and split counts
  `train 2249 / dev 1106 / test 3303`; `a3_reproduce_traindev.py:36-37` loads all
  gate-source tables in full and `:45` reads the full committed `predictions.json`; only
  scoring is restricted to train/dev (`:42`).
- The receipt's own `a3_deterministic_scope` correctly says "feature tables loaded in full
  as in the A3 fit; no labels read." Reword lines 71 and 131 to the signed-plan/m6 wording
  ("scored train/dev only; feature tables loaded in full; no labels read").

### m2 — The validation harness overstates what it exercises.

- `scripts/verify_launcher_receipt.py:9-10` says the negative controls cover "each of the
  nine required top-level fields," but `controls` at `:73-79` covers only five.
- More importantly, `verify_receipts` does not read `overlay_path` or
  `overlay_tree_sha256`: mutating both gave `NO STOP`; those fields are read only by
  `verify_campaign_environment`, which the harness does not call. The harness also
  synthesizes its `manifest`/`deployment` expected values from `binding.json` (`:28-43`),
  not from the signed note. The synthetic-smoke disclosure itself is honest and adequate;
  the claim of exhaustive environment-clause coverage is not.

### m3 — "Nine top-level fields" is miscounted.

- `RECORD.md:26-30` says it adds "the nine top-level fields" but lists ten names including
  `schema`. `schema` was already top-level in the original
  `captures/inputs/env-receipt.json:98`; the nine new fields are `lock_sha256` through
  `a3_reproduction_receipt_sha256`. `build_receipt.py:4` and `:143-149` repeat the
  ten-name list.

### m4 — The harness output does not record the imported launcher path/hash.

- `captures/verify-launcher-receipt.out` has no `d3b_launch.__file__` or module sha256;
  `pins.txt:15` records `code_launcher_and_script=483a6f42`, but nothing ties the harness
  invocation to the `0b864cf0…` module hash claimed at `RECORD.md:31-32`/`:111`. The
  reviewer independently confirmed the hash, but the capture should record it.

### m5 — "Every numeric and provenance field" is not exact.

- `RECORD.md:21` says both runs reproduce the m6 receipt on every numeric and provenance
  field, but the run `sys_path` differs from the m6 receipt (installed overlay vs
  `env-lock-20261208b/overlay`); `build_receipt.py:43-45` explicitly excludes `sys_path`
  from the comparison. Disclose the exclusion or say "all numeric/result fields."

## What the reviewer independently recomputed

- Fresh `git archive origin/compute-20261208-d3b-env-receipt` export:
  `sha256sum -c SHA256SUMS.txt` → **25/25 OK**.
- Inputs byte-identical to the reviewed sources: `binding.json` `bb3fb31e…`,
  `env-receipt.json` `0c3a63e1…`, m6 `a3_reproduction_traindev.json` `7a97751e…`.
- Successor receipt sha256 `5b2e9b8c…`; all required values exact.
- Rebuilt the receipt from the committed inputs/run JSON:
  byte-identical `5b2e9b8c…`.
- A3 run 1 and run 2 byte-identical, both `9321457e…`; `n_targets 3355`,
  `exact_rows 1839`, `max_abs_diff 1.1102230246251565e-16`, `n_over_1e_12 0`,
  `record_sha256 2db8e907…`; restriction `included [train, dev]`, `excluded [test]`.
- Imported `r1.c3.d3.d3b_launch` from the exact main-equivalent r1 tree; module sha256
  `0b864cf0…`; `verify_receipts` → environment clause PASS; all five recorded controls
  STOP. Extra controls for wrong/missing `overlay_path` and `overlay_tree_sha256` do
  **not** stop in `verify_receipts`.
- `freeze-after.txt` `4dea727f…` (50 lines), shim pin `b69a44d0…`, driver log
  `12:14:09Z → 12:14:12Z` (3 s), both run stderr empty.
- Diff against parent `6e0c14ece`: 26 new files only; no reviewed install byte or signed
  file changed.
- Install evidence `8a668ad0…` is present in the parent record but absent from the
  successor receipt and record.

The core receipt shape/values and the A3 determinism evidence are sound; B1 is the
blocker. To accept, add `derived_from.install_evidence_sha256 = 8a668ad0…` (and preferably
carry the install run/freeze/shim provenance explicitly), rebuild the receipt, update the
receipt hash and all record/manifest hashes, then apply m1–m5. Because the receipt hash
changes, the record cannot be merged as-is.
