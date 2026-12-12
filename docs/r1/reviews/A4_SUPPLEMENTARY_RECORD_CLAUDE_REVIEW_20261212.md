# Review: A4 supplementary record (tier E, independent)

**Target.** Branch `compute-20261212-a4-record`, identical to `review-20261212-a4-record` @ `d53d2b3d`. It adds four
files on main `c0dc5297`:

- the PRE-SELECT, `docs/r1/arms_frozen/A4_PRESELECT_20261212.json`, sha256 `15c33271…` (commit `3108476b`);
- the record, `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md`, sha256 `2a47a64e…` (commit `0b950bbe`);
- the host check, `docs/r1/reports/a4_record_20261212/HOST_CHECK.json`, sha256 `5f7a6c75…`, in the same commit;
- the worker review, `docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_REVIEW_20261212.md`, sha256 `4eb3f2e7…`
  (commit `d53d2b3d`).

**Read.** Compute 237 (`coord/compute` @ `9d7c8980`), the signed note `c3_a4_predict_only_20261211.md` (`5f2075b7…`,
on main), the signed amendment, R1-A4-DECISIONS, and `r1/c3/labels.py`.

**Not read.** No test or evaluation value, no label value and no raw reply. The protected artifacts (calibration,
predictions, receipts) are on the host and are known here by hash and Compute's aggregates.

## 1. The degenerate calibration is a legitimate consequence of the labelling, not a defect

**`p_no_effect` → constant 0.0.** In R1's 12-bin labels, bin 0 is the **inert bin**. It is the exact no-op: "the
edit leaves the active configuration unchanged" (`labels.py:3, 34`).

- `soft_label(...)` puts a one-hot on bin 0 only when `inert=True`.
- For every executed (non-inert) proposal, it integrates N(Δ_audit, s²) over bins 1–11, so **`soft[0]` is exactly
  0** (`labels.py:132–152`).

The fit population is the non-inert PRE-DUP primary dev rows with labels (371). So the signed target `soft[0]`
(R1-A4-DECISIONS (1)) is identically 0 on every fit row, and isotonic regression on a constant target returns that
constant.

This is the right answer. The A4 question's `p_no_effect` is the same concept, the probability that the active
configuration is unchanged, and the rule layer already decides it: inert rows get the point mass with no model
call. A3 and A5 behave the same way. Their soft-label training gives non-inert rows about zero bin-0 mass, ARMS-CAL
calibrates only the non-inert conditional bins, and the rule layer handles no-ops.

The model's raw `p_no_effect` varied across the full range: the map's x-knots are `[0.0, 1.0]`. That uncalibrated
bin-0 mass, always wrong for a non-inert row, is why the **uncalibrated** PRE-SELECT score is very negative
(−13.47).

I recommended this target, and the degeneracy follows from the label definition. I should have flagged it then: it
is a disclosure item, not a defect.

**"371 positive rows".** "Positive" is the code's name for rows eligible for the `p_positive` fit,
`1 − soft[0] ≥ 1e-12`. It does not mean Δ > 0. Since `soft[0] = 0` on every non-inert row, all 371 are eligible,
with weight 1, and 0 are skipped near zero.

**`p_positive` → constant 0.47502.** The raw `p_positive` answers **do vary**, over `[0.0, 0.7]` (the map's x-knots,
checked by the worker reviewer against the raw ranges of the 371 fit IDs). An increasing isotonic fit pools to a
single block exactly when pool-adjacent-violators finds no increasing relationship between raw `p_positive` and the
conditional target `(soft[7:12].sum() + 0.5·soft[6]) / (1 − soft[0])`. Its value is then the weighted mean target,
0.475.

So on released dev data, A4's zero-shot `p_positive` carries no monotone information about the direction of the
effect. That is a substantive empirical result, not an implementation fault. The fit uses the signed target,
weights, population and order: PRE-SELECT was sealed first and was byte-identical to the committed file.

**What the calibrated A4 is.** For valid rows the final vector is `typed_to_bins(0, 0.47502, size)`. A4's forecasts
therefore depend only on the model's `size` answer: four possible vectors, plus the 3 inert point masses (there
were 0 fallbacks). This should be disclosed with the per-node A4 secondary read: "isotonic calibration on dev
removed the no-effect mass (by construction for non-inert proposals) and found no monotone signal in `p_positive`;
A4 reduces to a size-conditioned forecaster."

## 2. The record matches the signed objects, the checker passes and the seals agree

| Record field | Value | Check |
|---|---|---|
| `amendment` | `…C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md` `139339a6…` | equals the signed amendment |
| `authorization` | `…c3_a4_predict_only_20261211.md` `5f2075b7…` | equals the file on main and R1-A4-PREDICT-ONLY |
| `inputs_manifest` | `5977d2ce…` | equals the signed note |
| `arm.code_commit` | `265d1616…` | equals the note (review-only `0ea2bc48` bound in the note) |
| `primary_record` | `4818c70b…` | confirmed record |
| `arm.preselect` | committed `15c33271…`; `validate_preselect` passes; 16 nodes = 8 T0 + 8 T1; `left_out` empty | ARMS-WDBC A |
| `arm.calibration_mode` / `n_predictions` / `role` | `isotonic` / 6658 / `secondary` | amendment §2 |

**Checker on committed bytes.** I published a simulation: current main plus this branch, with
`refs/remotes/origin/main` set to the merge.

- `a4_freeze.check_record(record, verify_artifacts=False)` **PASSES**.
- `render_record(parse_record(text)) == text`.
- The host check's `record_sha256` equals the record.
- Its `checker_code_sha256` `c9bee210…` equals `a4_freeze.py` at `265d1616` and on main.
- The worker review's structured binding is accepted by `a4_contract.accepted_review_binding` for exactly
  {record `2a47a64e…`, code `265d1616…`, checker `c9bee210…`, host check `5f7a6c75…`}.

**Host-side evidence, by hash and report (Compute 237).**

- **Attempt and threshold.** Attempt 1 ended rc 0, at 3.5258 held device-hours, under the 8 h threshold. No
  attempt 2 was needed (≤ 2).
- **Calls and fallbacks.** 6,655 of 6,655 calls were valid, with 0 fallbacks, well inside the 1 % rule.
- **Predictions.** 6,658 predictions, 3 of them inert.
- **Replay.** A fresh process and a fresh server, with distinct admission receipts: 470 calls, identical raw
  replies, max |Δp| 0.0, which meets the 0.0001 rule.
- **Admission and evidence.** Admission ran under the signed floor of 34816 with measurement `99afd702…`. The host
  check reports `artifacts_verified` and `host_evidence_verified` true, with the declared scope.
- **Read flags.** `test_label_values_read=false` and `evaluation_values_read=false`.

## 3. Release-state check at sealing: pass

- Compute 237 reports PLAN unchanged from `88821f86` to live `origin/main` at sealing, and
  `test_release_rows = {T0: [], T1: []}`.
- On current main `8d7b1a3e`, `a4_freeze.test_release_rows` still returns `{T0: [], T1: []}`.
- Neither R1-S2-LABELS-TEST-RELEASE nor R1-T1-LABELS-TEST-RELEASE exists.
- Main has advanced only by D.3c files since the record base.

## 4. Publication: what is required

1. **Merge the record branch to main.** It carries the record, PRE-SELECT, host check and worker review. The record
   is immutable after this (amendment §1.2 and §2). Before merging, re-run `test_release_rows` on live main.
2. **Add the confirm row `R1-A4-SUPPLEMENTARY-RECORD`.** It goes in a dated §10 authority section that
   `release.author_rows` recognises (an author-dated section, as for R1-A4-PREDICT-ONLY). The exact text, produced
   by `a4_freeze.supplementary_confirm_row_text`, is:

   ```text
   | R1-A4-SUPPLEMENTARY-RECORD | A4 supplementary record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` sha256 `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63` is confirmed; host check `docs/r1/reports/a4_record_20261212/HOST_CHECK.json` sha256 `5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028` and independent review `docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_REVIEW_20261212.md` sha256 `4eb3f2e7fc62a1ad76075c966056d36a903e1b197294c8e3e479717c34effb1c` accepted it; implementation commit `265d16162c1e1738d5677dcf0b1894fb7d18cb64`. |
   ```

3. **The machine publication check needs the code-pin supersession.** `a4_freeze.check_publication(..., "supplementary")`
   calls `check_supersession(root)` and `_enforce_pre_release(...)` with `R1-G5-TAILS-CODE-PIN-SUPERSESSION`.
   - That row is **not yet on main**. Merging the record and the confirm row is enough to freeze A4 under
     R1-A4-STAGED-FREEZE (published before any test release).
   - `check_publication`, and therefore the release path, passes only after the signed supersession and the
     reviewed release branch (`e2575bb2` lineage, which still needs its full tier-E review at the supersession tip)
     land.
   - All of this must precede the first test-release row. The publication check also requires every bound path and
     row to predate the test-release row.
4. **The test-release rows (both tiers) bind both records.** Each uses the release-branch grammar. Between the
   primary record clause and the colon, add:

   ```text
   , after the arms-frozen record `docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md` (sha256 `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178`) and the signed A4 disposition record `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` (sha256 `2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63`) under the A4 preregistration amendment `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md` (sha256 `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9`) and the G.5 code-pin supersession `<published path>` (sha256 `<signed sha>`)
   ```

   Both tiers must carry the identical tuple.
5. **Disclosure.** Carry §1's description of the degenerate calibration into the A4 secondary-read report and the
   manuscript.

FINAL VERDICT: ACCEPTED WITH MINORS @ 0b950bbee181ca1c9220d1c0ac01676fa32fe24b
