# Independent review (tier E): A§13 units 1 and 2 bound in the post-freeze reads amendment (8 December 2026)

**AI-assisted (Claude, independent reviewer subagent, 8 Dec 2026).** The reviewer did not write the change under review.
Only committed bytes were read, in a fresh clone. No sealed payload, label or credential was opened.

**Reviewed:** branch `local-20261208-03-postfreeze-a13` @ `9855bc9b0b0f4518fcf117fef4ecdf57c0f27155`, diff against
`main` @ `f78577cb24de23d0cf6cf42e6c99c6d502e62390`.
**Authority:** PLAN §10 R1-POSTFREEZE-READS-CHOICES: "The author signs the amendment's rules first; its A§13 code
sha256 fields are filled as the units are reviewed, and it is frozen when the arms-frozen record pins it". The amendment
also has A§8 (units 1–5) and A§12 item 22.

## Findings by check

| # | Check | Result |
|---|---|---|
| 1 | The diff is limited to the A§13 sha256 fields | **PASS.** `git diff f78577cb 9855bc9b` touches one file, `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md`, with 2 insertions and 2 deletions at lines 871–872. `constants_fitter_sha256: <pending: unit 1>` becomes `ec0c8aa5…51f7ef`, and `arms_freeze_sha256: <pending: unit 2>` becomes `2676cff8…c18ecd`. No rule text, header, `status`, `frozen`, `signed_by`, `signed_utc` or `frozen_utc` line changed. The amendment's sha256 on main is `4a0052452d6cb09944f155eee280a4c0623a4a9b1e3a02f0f8182ab79898d05e`, as expected. At 9855bc9b it is `db62eb18b9aac503fcc8025283c4b8678136f990395190bd4144da6ff58a56df`. |
| 2a | The unit 1 hash equals the file bytes on main | **PASS.** `git show origin/main:r1/c3/arms_constants.py \| sha256` = `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef`. This is the file A§8 unit 1 names (`FITTER_PATH`). The value matches Local's pre-assembly (`4a4f7159`). |
| 2b | The unit 2 hash equals the file bytes on main | **PASS.** `git show origin/main:r1/c3/arms_freeze.py \| sha256` = `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd`. This is the file A§8 unit 2 names. It is the same at 9855bc9b, and the value matches the pre-assembly. |
| 2c | A review accepted exactly these bytes | **PASS, with a traceability minor (m1).** These bytes first appear at `866fb301`. They are unchanged at `27aa4470`, `282b8574`, `1395ae6a` and main. The acceptance chain has five links. (i) `POSTFREEZE_UNITS12_REVIEW_20261123.md` accepted units 1 and 2 in their post-freeze role, but at earlier bytes (`fc44e71e…` and `8de6e5ef…`, commit `0bc5ff0e`). (ii) The later changes to both files came from the G.5 tail-law work (`a986a352`, `94b1decd`), accepted in `G5_TAILS_CONSUMERS_REVIEW_20261127.md` @ `94b1decd`, and from S9 split v2 (`095fa11a`, not accepted, then `e578da02` and `866fb301`). (iii) `G5_S9_SPLIT_V2_REVIEW_20261127.md` writes **ACCEPTED** "for the exact implementation … at `27aa4470`", where both files hash to `ec0c8aa5` and `2676cff8`, and it recomputed the eight code pins, including these two. (iv) The signed and frozen G.5 tails amendment `C3_SWEEP2_G5_TAILS_AMENDMENT_20261127.md` pins `arms_freeze_sha256` and `arms_constants_sha256` to the same two values. (v) `ARMS_T1_FITS_REVIEW_20261206.md` (ACCEPTED WITH MINORS @ `1395ae6a`) recomputed both pins at the fitter's code commit `282b8574`. It explicitly asks for `constants_fitter_sha256` to be entered as `ec0c8aa5…`. `reports/a3_env_check_20261130/REVIEW.md` (ACCEPTED WITH MINORS) confirms `arms_freeze.py` `2676cff8` at `8af98215`. The post-freeze tests for the record checker pass at 9855bc9b: `pytest r1/tests/test_c3_arms_freeze.py -k "amendment or postfreeze"` gives 9 passed. |
| 3 | Units 3–5 stay unbound, with the CONFIRM route | **PASS.** `descriptive_rows_sha256`, `dispersion_estimate_sha256` and `c1_rates_sha256` still read `<pending: unit N>`. `r1/c3/descriptive_rows.py`, `dispersion_estimate.py` and `c1_rates.py` do not exist on main, so nothing could be bound. A§12 item 22's fallback for units 3–5 applies: a CONFIRM-type author row before the test release row, or omission. `_check_amendment_files` does not read those three keys, so leaving them pending does not block the record. |
| 4 | The freeze code's committed-amendment check | **PASS for the filled fields.** On committed bytes, I ran `arms_freeze._check_amendment_files` with the record's fitter sha256 `ec0c8aa5…`. At main (`f78577cb`) it refuses `['arms_freeze_sha256', 'constants_fitter_sha256', 'frozen']`. At 9855bc9b it refuses `['frozen']` only, so both unit bindings now satisfy the checker. In a temporary git repository holding the 9855bc9b files, with only `frozen: true` and a `frozen_utc` ≥ `signed_utc` changed, the check passes (1 file re-hashed). The remaining refusal is expected (see m2). |
| 5 | Consistency with the G.5 tails amendment | **PASS.** The signed G.5 tails amendment (`frozen: true`, `frozen_utc: 2026-12-04T03:27:12Z`) already freezes `r1/c3/arms_freeze.py` at `2676cff8…` and `r1/c3/arms_constants.py` at `ec0c8aa5…`. Its resolver checks those pins at the current checkout. Post-freeze A§13 now binds the same two values, so the two amendments agree and neither adds a new constraint. Neither pins the other, so there is no cycle. `arms_freeze.py` carries no sha256 of the post-freeze amendment: the record carries it, and `verify_committed` re-hashes it. Any later change to `arms_freeze.py` (for example, staged-freeze option B in the A4 blocker analysis) would break both pins at once. It would need a new reviewed binding in both amendments, and the post-freeze one could not change once frozen. |

## Minor findings

- **m1 (traceability).** The commit message cites no review. The only review written for the post-freeze role of
  units 1 and 2 (`POSTFREEZE_UNITS12_REVIEW_20261123.md`) accepted earlier bytes. The bound bytes were accepted
  through the G.5 tails and S9 reviews (`94b1decd`, `27aa4470`) and confirmed by `ARMS_T1_FITS_REVIEW_20261206.md`.
  I checked that chain (2c), and the post-freeze checker tests pass. However, those reviews were scoped to G.5 and S9,
  not to A§8's unit-1 and unit-2 test lists. The arms-frozen record's README or the publication row should cite the
  chain in 2c, so that a reader can see which review accepted `ec0c8aa5` and `2676cff8`. No code change is needed.
- **m2 (next step, outside this diff).** This commit alone does not make the amendment usable by the record writer.
  `arms_freeze postfreeze-fields` and `check_record(verify_committed=True)` still refuse because `frozen` is not `true`.
  The checker requires `frozen: true` and a `frozen_utc` in the committed file before the record is made. The
  amendment's own text says it is frozen "when the arms-frozen record pins it". In practice, one more publication
  must set `frozen: true` and `frozen_utc`, keeping `signed_utc: 2026-11-23T23:36:56Z`. That publication changes the
  amendment's sha256 again. The `current_sha256` `4a005245…` in `d3b_launch_prep_20261208/freeze_inputs.draft.json`
  is stale already: it is `db62eb18…` at 9855bc9b. The record must take the sha256 of the frozen file. Local's
  pre-assembly README (`4a4f7159`, II-P7) already describes this sequence.
- **n1 (nit).** The `status:` line still reads "code sha256 fields pending". This remains true for units 3–5, and
  leaving it unchanged keeps the diff minimal. It is acceptable as is.

FINAL VERDICT: ACCEPTED WITH MINORS @ 9855bc9b0b0f4518fcf117fef4ecdf57c0f27155
