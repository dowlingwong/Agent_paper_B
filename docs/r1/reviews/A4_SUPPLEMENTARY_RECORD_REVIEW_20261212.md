# Independent review of the A4 supplementary freeze record (compute/20261210-01)

Reviewer: independent tier-E reviewer, not the record author. Round compute 237.
Review branch `review-20261212-a4-record`, created from `origin/compute-20261212-a4-record`
at `0b950bbee181ca1c9220d1c0ac01676fa32fe24b` (base `origin/main`
`c0dc5297b07d5ab4546f1496d677de0a17fd1356`). No record, host file, code or sealed
artifact was modified; the only write is this review file.

## Scope

Object under review: `docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md` (R1-A4-STAGED-FREEZE)
with its committed host check `docs/r1/reports/a4_record_20261212/HOST_CHECK.json`, sealed
PRE-SELECT `docs/r1/arms_frozen/A4_PRESELECT_20261212.json`, signed note
`docs/r1/authorizations/c3_a4_predict_only_20261211.md`, signed amendment
`docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_A4_STAGED_20261210.md`, checker
`r1/c3/a4_freeze.py`, implementation commit `265d16162c1e1738d5677dcf0b1894fb7d18cb64`,
review-only descendant `0ea2bc48317156956ac015093f90efaac908065d`, and the sealed Ada run
root `/data1/zli538/a4-predict-20261211a` (run ID `a4-predict-20261211a`, attempt 1,
read-only). Label blocks and raw proposal text were not read; only aggregate counts,
hashes, receipts and metadata were inspected.

## Commands run and exact (short) outputs

1. Hash verification in the review worktree (`sha256sum`, `git hash-object`, `git show origin/main:...`):

       record                      2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63  OK
       host check                  5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028  OK
       PRE-SELECT                  15c33271693c95c3607eacaac203b450d51db5842155f4224864241a550a12f2  OK
       signed note                 5f2075b7fc25b7cfede8bc4ba32b09df24fa278fbe4634f603118336cd34c0e6  OK
       signed amendment            139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9  OK
       checker (origin/main)       c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8  OK
       primary arms record         4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178  OK

2. Record pins vs signed note/amendment: `record.amendment.sha256` = note `a4_amendment_sha256`
   = `139339a6...`; `record.authorization.sha256` = `5f2075b7...`; `record.arm.code_commit`
   = note `code_commit` = `265d1616...`; `record.inputs_manifest.sha256` = note
   `inputs_manifest_sha256` = `5977d2ce...`; `record.primary_record.sha256` = note
   `primary_arms_record_sha256` = `4818c70b...`; `record.arm.n_predictions` = note
   `n_predictions` = `6658`; `record.arm.preselect.sha256` = committed PRE-SELECT
   `15c33271...`; `record.arm.name` = `A4`; `record.arm.role` = `secondary`;
   `record.arm.calibration_mode` = `isotonic`; schema `r1_c3_a4_supplementary_freeze/v1`.
   Artifact pins: checkpoint `7fbfdca1...`, calibration `de5f7b36...`, predictions
   `416fffd6...`, completion receipt `822497f3...`, inputs manifest `5977d2ce...`.

3. Signed-note conformance: calibration target `soft0_weighted_conditional_positive_v1`;
   fallback reasons `parse_failed,truncated,reasoning`; `fallback_limit_percent: 1`;
   `n_predictions: 6658`; replay tolerance `0.0001`; `admission_min_free_mib: 34816`;
   `reporting_threshold_held_device_hours: 8`; no test/evaluation read.

4. Fresh Ada clone and checker (NOT the existing `/data1/zli538/a4_record_20261212a`):

       host: ucrtasl (ada_server), Python /data1/zli538/paperb_p4_20261127/venv/bin/python
       clone: /data1/zli538/a4_review_20261212a/repo
              git clone --branch compute-20261212-a4-record https://github.com/dowlingwong/Agent_paper_B.git
       repo HEAD                     0b950bbee181ca1c9220d1c0ac01676fa32fe24b
       git rev-parse origin/main     c0dc5297b07d5ab4546f1496d677de0a17fd1356
       checker sha in clone          c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8
       python -m r1.c3.a4_freeze check --record docs/r1/arms_frozen/A4_SUPPLEMENTARY_20261212.md \
         --artefact-root /data1/zli538/a4-predict-20261211a --repo-root <clone> \
         --host-check-out /data1/zli538/a4_review_20261212a/HOST_CHECK_REGEN.json
       result: {"schema":"r1_c3_a4_supplementary_freeze/v1","n_predictions":6658,
                "artifacts_verified":true,"host_evidence_verified":true}  RC=0
       regenerated host-check sha256  5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028

   The regenerated object is byte-identical to the committed host check (same sha256), so
   `record_sha256`, `code_commit`, `checker_code_sha256`, `n_predictions` and
   `verification_scope` all agree.

5. Sealed run root checks (aggregate/receipt metadata only):

       DONE                        DONE rc=0
       predict.json                pass=true, n_calls=6655, n_fallback=0, n_model_calls=6655,
                                   n_predictions=6658, n_inert=3
       replay.json                 pass=true, n_calls=470, n_mismatches=0,
                                   max_abs_bin_probability_difference=0.0,
                                   raw_replies_identical=true, fresh_process=true, server_restarted=true,
                                   prediction_server_pid=483496 vs replay server_pid=1966523
       score.json                  pass=true, traindev_label_values_read=true,
                                   test_label_values_read=false, evaluation_values_read=false,
                                   test_release_present=false, evaluation_release_present=false
       completion_receipt.json     pass=true, same attestations, counts 6655 calls / 6658 predictions / 3 inert
       held interval               2026-12-11T21:03:29Z -> 2026-12-12T00:35:02Z = 3.5258 h (< 8 h)
       SHA256SUMS.run              26 lines, sha256sum -c: all OK
       journal line counts         calls/raw_answers/raw_replies = 6655 each; replay calls/raw replies = 470 each

   Pinned artifacts rehashed on the host: `inputs_manifest.json` `5977d2ce...`,
   `attempt-01/calibration.json` `de5f7b36...`, `attempt-01/predictions.json` `416fffd6...`,
   `attempt-01/completion_receipt.json` `822497f3...`, `attempt-01/runtime.json` `7fbfdca1...`;
   all match both the record and the `SHA256SUMS.run` lines.

6. Release state: `r1.c3.a4_freeze.test_release_rows()` on live `origin/main` returns
   `{"T0": [], "T1": []}`; an independent first-cell PLAN table-row parse finds 0
   `R1-S2-LABELS-TEST-RELEASE` and 0 `R1-T1-LABELS-TEST-RELEASE` rows (mentions inside other
   rows are not rows). `git ls-remote origin refs/heads/main` = `c0dc5297b...`, unchanged
   from the rendering base.

7. Code provenance: `git log 265d1616..HEAD -- r1/c3/a4_freeze.py r1/c3/a4_contract.py
   r1/c3/a4_run.py r1/c3/prior_model.py` is empty and `git diff 265d1616..HEAD` for those
   files is empty. The record branch diff `c0dc5297b..HEAD` adds exactly three documentation
   files (PRE-SELECT, record, host check) and changes no PLAN, authorization, or code file.
   `0ea2bc48` changes only `docs/r1/reviews/A4_AUTHORITY_ROOT_CLAUDE_BINDING_20261211.md`.

8. Focused tests in the fresh clone with the Ada venv:

       python -m pytest -q r1/tests/test_c3_a4_freeze.py
       25 passed, 7 skipped in 19.92s

## Findings

1. **No stale or mismatched pins.** Every hash in the record, the host check, the signed note,
   the amendment, the primary arms record, the inputs manifest, the PRE-SELECT, the checker and
   the sealed artifacts reproduces exactly (items 1, 2, 5 above). The three record-branch files
   are new; no existing file is altered.

2. **The record implements the signed note.** Calibration target, fallback reasons and 1 % STOP
   bound, 6658 predictions, 1e-4 replay tolerance, 34816 MiB admission floor, 8 held-device-hour
   reporting threshold and the no-test/no-evaluation rule all match (item 3).

3. **Independent checker run passes and is reproducible.** A fresh clone of the record branch at
   `c0dc5297b`-based `origin/main` reproduces the committed host check byte-for-byte
   (`5f7a6c75...`), with matching record hash, code commit, checker hash, prediction count and
   verification scope (item 4).

4. **Sealed run accounting is complete and internally consistent.** 6655 charged calls plus 3
   rule-inert rows give 6658 predictions, with zero fallbacks. The replay is a genuinely fresh
   server/process (distinct prediction and replay server and process PIDs, distinct admission
   receipts, `fresh_process=true`, `server_restarted=true`) and shows 470 calls, 0 mismatches,
   `max_abs_bin_probability_difference=0.0` and identical raw replies. `SHA256SUMS.run` verifies
   all 26 pinned files. The held interval is 3.5258 h, below the 8 h threshold (item 5).

5. **No test or evaluation value was read.** `score.json` and `completion_receipt.json` both
   attest `traindev_label_values_read: true`, `test_label_values_read: false`,
   `evaluation_values_read: false`, `test_release_present: false` and
   `evaluation_release_present: false`; the checker re-verifies these attestations and the
   feature tables carry no label/evaluation fields; and no test-release row exists on live
   `origin/main` (item 6). **Statement: no test or evaluation value was read.**

6. **No unreviewed code change.** The checker and runner code is identical between the
   implementation commit `265d1616` and the record tip; the review-only descendant `0ea2bc48`
   adds only a review document (item 7).

7. **PRE-SELECT is pre-calibration and stable.** The sealed `attempt-01/preselect.json` is
   byte-identical to the committed PRE-SELECT (`15c33271...`), was written before the isotonic
   fit, and its declared `dev_values.A4 = -13.470803295020957` equals the exact mean of the 16
   per-node values. The committed file is the run's sealed file; no post-hoc change is present.

8. **Calibration is the signed fit, not a post-hoc edit.** The fitted maps are consistent with
   the signed formula and the actual fit population: both maps fully pooled to constants
   (`p_no_effect` 0.0; `p_positive` 0.4750197725967699), and their x-knots `[0.0, 1.0]` and
   `[0.0, 0.7]` exactly equal the raw-answer ranges over the 371 signed fit IDs. This is a
   legitimate degenerate isotonic result on the dev population (371 fit rows, 99 excluded
   duplicates), not evidence of a changed target or map. The checker independently rederives
   every one of the 6658 final 12-bin vectors from the raw answers and these frozen maps.

9. **Observation (non-blocking).** Because both isotonic maps pooled to constants, the
   calibrated 12-bin vectors for non-inert rows are driven by the size bucket rather than by the
   model's typed answer. This is a property of the signed fit and population, not a record
   integrity defect; it is disclosed here for the coordinator's awareness.

10. **Record schema is complete.** The record has exactly the amendment's required top-level
    fields (`schema`, `primary_record`, `amendment`, `authorization`, `inputs_manifest`,
    `completion_receipt`, `arm`) and `arm` has exactly the required sub-fields, with no extra
    keys and no development/engineering artifact fields.

## Binding

```json
{
 "schema": "r1_c3_independent_review_binding/v1",
 "verdict": "ACCEPTED",
 "record_sha256": "2a47a64ecdf88be9f1d58ca0a06897c48e6475592d4c6d9130fd0ceaf8723c63",
 "code_commit": "265d16162c1e1738d5677dcf0b1894fb7d18cb64",
 "checker_code_sha256": "c9bee210fc101a47ab00a8af769a690d7d3a1255599b81271ccb8e7b087cadc8",
 "host_check_sha256": "5f7a6c7585e3392da7bbe4d03808e05301768c59e70b59b5fc888649c6996028"
}
```

FINAL VERDICT: ACCEPTED @ compute-20261212-a4-record
