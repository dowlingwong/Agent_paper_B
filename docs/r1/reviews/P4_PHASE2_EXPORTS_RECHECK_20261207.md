# Independent recheck: P.4 phase 2 / A5 exports, tree seal and errata

**Candidate.** Branch `compute-20261207-06-p4-exports`, tip
`9469229f80254f35f72ee64f4b841887f17ffc0a`. It is one commit on `main` `ef70aa72`, which already
contains the merged record set and the earlier review `a62f476d`. All 97 added files are under
`docs/r1/reports/p4_phase2_exports_20261207/`.

**Rechecked against.** MINOR-1 to MINOR-5 and the "Still needed" list of
`P4_PHASE2_GRID_RECORDS_REVIEW_20261207.md` (`ACCEPTED WITH MINORS @ 79e9c48d`), and the
coordinator's recheck items (1)–(5).

**Method.** I used committed bytes in a fresh scratch clone, with no host access and no
sealed payload opened. I wrote my own checker rather than running `recheck_exports.py`, then
compared my result with the record's `RECHECK.json` (`PASS`).

I also read the hold-release report `reports/20261207-65-p4-hold-released.md` on
`origin/coord/compute` (commit `235155b5`). No label value or proposal-level value is read or
reproduced here. The exported files contain only aggregate dev skills, rates, seeds, hashes,
temperatures and row counts.

## Verdict summary

The exports that bind the arms are complete, match the hashes already recorded, and are
consistent with each other. They also cross-check against the new tree seal.

Recomputing selection from the exported bytes under the package rule gives
**`primary_kev = kev-4b/pooled`** for the full fold. The margin over the next Kev candidate
(`kev-0.8b/pooled`) is 0.0513 in mean equal-node dev RPS skill, far outside the 1e-9 tie band.
All ten folds' `primary_kev` and `best_by_arm` and all 44 per-fold arm/variant selected rates match.
The learning job lists use exactly the eight full-fold candidate rates.

The tree seal is internally consistent with the grid record, the calibrations, the selections
and the build exports.

The consolidated cost line reconciles. The SIGCONT erratum is supported by the compute report,
and the scoped `attempt-02` rule is correct.

Three record-hygiene items are still open:

- **Previous MINOR-2 not done.** The learning-fix files were not force-added and its manifest
  still fails.
- **Same defect in this record.** This record's own manifest fails on an ignored
  `drivers/scope-test.out`.
- **Claimed edit not made.** The errata say the relaunch record's basis line "now points here",
  but the relaunch record was not changed.

None of these affects the bound values.

## (1) Selections and calibrations

- **Hash match.**
  - All 10 exported `selection.json` hashes equal the values in `GRID_FINAL.md`, in
    `grid-summary.json` and in the new `SEAL_MANIFEST.sha256`.
  - All 22 calibrated `complete.json` hashes equal `captures/calibrations.txt` and the seal.
  - All 22 `temperature.json` hashes equal both `complete.temperature_sha256` and the seal.
  - `EXPORTS.sha256` (74 entries) verifies 74/74, and its own hash is
    `9b71659a…`, matching `EXPORTS.sha256.sha256`.
- **Content is aggregate only.**
  - Selection keys: `launch`, `fold`, `primary_dev_sha256`, `excluded_nodes` (empty in every
    fold), `base_rates_sha256`, `primary_kev`, `best_by_arm`, and `candidates`.
  - Each candidate has `lr`, `seed`, `attempt`, `pool`, `base_params`, `score`, the three
    `mean_seed_scores`, and data, checkpoint, prediction and tree hashes.
  - `temperature.json` has `mode`, `family`, `temperature`, `fit_rows` (a count) and hashes.
  - Calibrated `complete.json` holds hashes and the launch binding only.
  - There are no proposal IDs, probabilities or targets.
- **Recomputation under the launcher and `arms_freeze.choose` rule.** For each arm/variant:
  - The rate is `argmax` of the mean seed score, with ties going to the lower rate. The
    recorded `lr` and `score` match in all 44 candidates, and every candidate is the seed-0 fit.
  - `primary_kev` is `choose()` over the Kev candidates: ties within 1e-9 go to `sweep2_only`,
    then to the smaller base. `best_by_arm` is `choose()` per arm, with the primary overriding.
  - My recomputation matches the recorded `primary_kev` and `best_by_arm` in all 10 folds.

  The Kev margins of the winner over the runner-up are aggregate skill differences:

  | Fold | `primary_kev` | Margin | Runner-up |
  |---|---|---:|---|
  | full | kev-4b/pooled | 0.0513 | kev-0.8b/pooled |
  | digits_mlp | kev-4b/sweep2_only | 0.0081 | |
  | breast_w | kev-0.8b/sweep2_only | 0.0170 | |
  | climate | kev-4b/pooled | 0.0298 | |
  | credit_approval | kev-4b/sweep2_only | 0.0172 | |
  | ionosphere | kev-4b/sweep2_only | 0.0381 | |
  | sonar | kev-0.8b/pooled | 0.00096 | kev-0.8b/sweep2_only |
  | tabular_mlp | kev-4b/pooled | 0.0546 | |
  | MLAgentBench | kev-4b/pooled | 0.0272 | |
  | MLGym | kev-4b/pooled | 0.0991 | |

  Sonar is the narrowest margin, but it is still about 10⁶ times the tie band, so no choice
  depends on the tie rule.
- **Bindings.**
  - Each candidate's `data_sha256` equals the `manifest_sha256` of its fold/variant build
    export.
  - Each candidate's `prediction_sha256` equals the sealed hash of that cell's
    `predictions.json`.
  - Each calibration's `selection_sha256` equals its fold's selection hash.
  - Each calibration's `best_tree_sha256` equals the candidate's tree hash. Its
    `source_predictions_sha256`, `checkpoint_sha256` and `data_sha256` equal the candidate's.
  - The calibrated `predictions.json` and `suites.json` hashes are in the seal.
  - Every temperature has `mode = temperature` and `fit_rows > 0`.
- **Learning rates.** All eight `arm/variant` rates in `full/selection.json` equal the rates in
  the learning job lists (`learning-jobs.0–7`).

**Result: PASS. `primary_kev = kev-4b/pooled` is confirmed.**

## (2) Learning-fix files and inner manifests

**Not done.** `captures/smoke.out` and the two
`captures/run.learning-stop-*/learning.log` are still absent from Git. `.gitignore` excludes
them (`*.out`, `*.log`). `p4_learning_fix_20261207/MANIFEST.sha256` still fails 3 of 38
entries. The inner scene manifests still use absolute `/data1/...` paths.

`EXPORTS.md` does not mention this item, and the candidate changes no file outside
`p4_phase2_exports_20261207/` (MINOR-A).

## (3) Errata and cost

| Item | State |
|---|---|
| SIGCONT time | **Recorded.** `EXPORTS.md` §4.1 gives `13:18:45Z`. This is supported by `coord/compute` report 20261207-65: identity check on `/proc/2772800/cmdline`, `T+` → `S+`, same PID and PPID, no duplicate driver, and 179 sealed cells with no `selection.json` at 13:20:45Z. It is after RETRY-A (`13:09:31Z`). |
| RETRY-A at 13:09:31Z | **Corrected** in §4.2. The "14:00" was the author's local ratification label; the PLAN commit and merge are at 13:09:31Z. |
| 387 first attempts under `R1-P4-PHASE2-A5-LAUNCH` | **Recorded** in §4.3. |
| Relaunch basis pointing to the coordinator correction | **Partly done.** §4.3 says "The relaunch record's basis line now points here", but `p4_phase2_relaunch_20261207/PREP.md` is unchanged in the candidate. No line states that the `AUTHOR.md` text PREP.md relied on was a proposed reply, which the hold record corrected (MINOR-B). |
| Missing `gen_learning.py` | **Disclosed** in §4.4. |
| Consolidated cost line | **Present** in §5 and reconciles (see the cost note below). |
| Broad `attempt-02` rule retired | **Done** (see the driver note below). |

**Cost.** Step: 82.693946 + 0.131 = 82.824946. Held: 116.968017 + 0.000806 + 0.209686 +
0.000100 + ≤0.60 = ≤117.778609. The 0.60 is an upper bound for an unreceipted diagnostic
lease, and it is disclosed as such. The total is far below 255. The 72 learning cells are not
yet included; the record says 35/72 had completed at 19:17Z.

**Driver.**
- `drivers/run-grid.sh.pre-scope` is byte-identical to the reviewed `run-grid.fixed.sh`
  (`c1899933…`).
- The diff to `run-grid.sh.scoped` (`1fcacbe7…`) is one hunk. It replaces the blanket
  `ATTEMPT=02` with a `case` that accepts exactly the seven RETRY-A tuples, in the `gen_jobs`
  rate spelling (`1e-05`, `3e-05`, `0.0001`), and calls `stop` for any other cell whose
  `attempt-01` is unsealed.
- That is the right scope. The scope-test output is not committed (MINOR-A). The "417 grid job
  tuples" count cannot be checked from committed bytes (NIT-2).

## (4) Tree seal and build exports

**Seal.**
- `seal/SEAL_MANIFEST.sha256` has 8,851 unique relative paths, and its sha256 is
  `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`. That value matches
  `SEAL_MANIFEST.sha256.sha256` and `SEAL_META.json`.
- `FILES.txt` lists the same 8,851 paths in absolute form.
- `grid_attempt_dirs.txt` has 403 unique directories: the 396 `grid.json` cells plus exactly
  the seven preserved `full/pooled/kev-4b` `attempt-01` trees. None of the seven contains a
  `complete.json` in the seal.
- Every one of the 396 cell `complete.json` hashes in the seal equals the `complete_sha256` in
  `grid.json`.
- Every seal path lies under a listed attempt directory, or is one of the 10 selections or the
  20 `run/build-*.json`. No learning (`-n<rows>`) path is included.

**Build exports.**
- The 20 `build/run/build-*.json` files hash to their seal entries.
- All 20 bind `paper_commit a951e25c` and report `labelled_test_proposals 0` and
  `test_rows_withheld 0`.
- Each fold's two variants share one `predup_primary_sha256`.
- These files are the launcher's `build` **stdout** captures, not the launcher-written
  `<fold>/<variant>/build-receipt.json`. For the two full variants I confirmed each equals the
  committed launcher receipt with the `launch` key removed. The 20 launcher receipts are not
  themselves in the seal, and neither are the build `data/` directories (MINOR-C).
- The selection's `data_sha256` → `manifest_sha256` link still binds each selected fit to its
  data manifest.

**Result: PASS**, with MINOR-C and MINOR-D.

## (5) Manifests

| Manifest | Result |
|---|---|
| `p4_phase2_exports_20261207/MANIFEST.sha256` (97 entries) | **96/97.** `drivers/scope-test.out` is listed but ignored by `*.out` and not committed. No unlisted tracked file. |
| `EXPORTS.sha256` (74) | 74/74 |
| `seal/SEAL_MANIFEST.sha256` | internally consistent (above); host-side verification by `sha256sum -c` is outside this review |
| `p4_learning_fix_20261207/MANIFEST.sha256` | still 35/38 (MINOR-A) |
| earlier record manifests | unchanged; still verify |

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

A. **Ignored files are still not force-added, and the request is repeated.** The previous
   MINOR-2 is untouched: `p4_learning_fix_20261207/captures/smoke.out` and the two
   `captures/run.learning-stop-*/learning.log` are still missing, and the inner manifests still
   use absolute paths. The same defect recurs in this record: `drivers/scope-test.out` is listed
   in `MANIFEST.sha256` but is ignored and absent. It is the only evidence for the claimed
   scope-test PASS.

   Fix: run `git add -f` on all four files, check them against their listed hashes, and add
   relative-path copies of the two inner manifests.

B. **The errata claim an edit that was not made.** §4.3 says the relaunch record's basis line
   "now points here", but `PREP.md` is unchanged. The erratum also does not say that the
   `AUTHOR.md` line PREP.md cites was a proposed reply.

   Fix: either add the pointer line to `PREP.md`, or reword §4.3 to say the correction lives in
   this record and in the hold record.

C. **The build "receipts" are stdout captures.** The exported `run/build-*.json` omit the
   `launch` binding. The launcher-written `build-receipt.json` files, which `data_binding()`
   verifies at every fit, select and calibrate, are neither exported nor sealed.

   Fix: add the 20 `<fold>/<variant>/build-receipt.json` files to the seal, or to a seal
   addendum, before the arm pins cite them. Exporting them is optional.

D. **The committed seal script does not reproduce the committed manifest.**
   `tree_seal_20261207.sh` (`8bdb68f4…`) still contains the separator bug: its
   `sed "s#  $R/##"` produces the flat format. The repair that produced the published manifest
   was not scripted. `SEAL_MANIFEST.flat` (`1b6a28b7…`) is not committed. `SEAL_META.json` was
   edited after the script ran: it has extra format keys, and its `manifest_sha256` refers to
   the repaired file.

   The repair is disclosed and the file hashes are unaffected. Fix: commit the repair command,
   or a fixed script that regenerates `e702c1a2…`, and commit the `.flat` file or drop its
   citation.

### NIT

1. `STAGED_UTC.txt` reads `19:13:57Z`; `EXPORTS.md` §6 says `19:13:52Z`.
2. The scope test reads "417 grid job tuples" from `run/jobs.*`. The relaunch job lists held
   394. The extra tuples presumably come from older lists, but this cannot be checked without
   `scope-test.out`. The test also exercises only the `case` block, not the surrounding
   unsealed-`attempt-01` condition. That is fine for its purpose.
3. "Retired" means scoped and fail-closed, not removed. The wording is acceptable.

## Status of the earlier review's items

| Earlier item | Status |
|---|---|
| MINOR-1 (dev scores, calibration fields) | **Closed.** Recomputation confirms `kev-4b/pooled`. |
| MINOR-2 (force-add, relative inner manifests) | **Open** (MINOR-A). |
| MINOR-3 (hold release, RETRY-A time, relaunch basis) | Hold release and time **closed**; relaunch pointer **open** (MINOR-B). |
| MINOR-4 (`gen_learning.py`) | **Closed.** |
| MINOR-5 (consolidated cost) | **Closed** for the grid stage; learning pending. |
| Still needed: tree seal | **Done**, with MINOR-C and MINOR-D. |
| Still needed: fold build receipts and manifest hashes | Manifest hashes **done**; launcher receipts per MINOR-C. |
| Still needed: learning stage | **Pending.** About 35/72 cells were done at 19:17Z; the readout, its own learning-cell seal and its review are still to come. |
| Still needed: arm-pin entries | **Pending** (Local, after this recheck). |

**Before the arms-frozen record binds:**
1. Close MINOR-A to MINOR-D. This is a small delta and needs no rerun.
2. Complete the learning readout, its seal and its review.
3. Prepare reviewed `trackp_p4_arm_pin/` entries from the exported values confirmed here:
   `best_tree_sha256`, `temperature_sha256`, `data_sha256` / build `manifest_sha256`, plus base,
   host-config and staged-weight digests.
4. Record the bin-token scope and the downstream autoresearch STOP.

Test/evaluation release and D.3b each still need their own authorization.

FINAL VERDICT: ACCEPTED WITH MINORS @ 9469229f80254f35f72ee64f4b841887f17ffc0a
