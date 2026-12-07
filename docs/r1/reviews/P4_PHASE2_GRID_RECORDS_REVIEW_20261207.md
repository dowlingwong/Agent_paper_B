# Independent tier-E review: P.4 phase 2 / A5 grid records (`trackp-p4-p2-a5-20261206-a`)

**Candidate set.** I resolved these tips and merged them cleanly, with no conflicts, into branch
`review-20261207-p4-grid-records`, which is based on the final-grid tip:

| # | Branch | Tip | Base |
|---|---|---|---|
| 1 | `compute-20261206-12-p4-phase2-launch` | `fa7ef29c3d6149fbf864de4821bfe48d2c46e3c2` | `bb65b23d` |
| 2 | `compute-20261206-12-p4-phase2-stop` | `e0ccd42ede6428b640c242999e68ba83ef8d3846` (contains 1) | `bb65b23d` |
| 3 | `compute-20261207-01-p4-grid-fix` | `34eef030706f17917383c800f427ddb4f5c91be8` (on `main` via `b487eccc`, review `c361c8e8`) | `c163f9c2` |
| 4 | `compute-20261207-04-p4-relaunch` | `7abcf5d510072830df3ab3a8e29bbbc731e86cc7` | `19c40f6b` |
| 5 | `compute-20261207-04-p4-grid-hold` | `6922fb56954c89c81818f2da60176852c6682a4b` (contains 4) | `19c40f6b` |
| 6 | `compute-20261207-04-p4-grid-final` | `79e9c48d5abb6d983aef0f46a47003c8f008a411` | `b9a8c612` |
| 7 | `compute-20261207-04-p4-learning-fix` | `2ead6f4daa3126e920f66436c8072cf140310ead` | `b9a8c612` |

**Authority read on `main` (`b9a8c612`).** The signed note
`docs/r1/authorizations/trackp_p4_phase2_20261206.md` hashes to `a86a33983bfb…ba38409`, as bound.
I also read the PLAN §10 rows `R1-P4-PHASE2-A5-LAUNCH` and `R1-P4-PHASE2-RETRY-A`, plus
`LAUNCH_HANDOFF.md` and `GRID_AND_PREFLIGHT.md`. The launcher
`r1/scripts/htcondor/trackp_p4/p4_phase2_launch.py` (blob `ee778331…`) and the spec (blob
`06dd480d…`, sha256 `184cf414…`) are byte-identical at `4b79adc3`, at the review tip and on `main`.
`git verify-commit 4b79adc3` against `docs/r1/keys/allowed_signers` returns a good signature for
`r1-p4-phase1-20261128` with key `SHA256:4Pw8bY6T…`, on parent `5951ab04`. Selection and
calibration code came from `arms_freeze.choose` and `fit_calibration` at caller `a951e25c`. I
also read the grid driver-fix review `P4_PHASE2_GRID_DRIVER_FIX_REVIEW_20261207.md`.

**Method.** I worked only from committed bytes in a fresh scratch clone, with no host access.
I recomputed every record manifest and checked that its files are tracked. I compared the
`grid.json` cells with the launcher's `roster` output, then cross-checked `grid.json`,
`grid-summary.json`, `status.txt`, `state.txt` and `calibrations.txt` against each other. I
redid the timing, GPU-overlap and cost arithmetic and read the launcher's
`fit`/`select`/`calibrate` paths. I opened no sealed payload or credential and read no label
value. The committed captures hold only hashes, names, counts and times. They contain no
dev-score value.

## Verdict summary

The grid ran as signed. All 396 cells are the declared roster and each has exactly one sealed
attempt. The `attempt-02` set equals the seven ratified cells. Every cell binds the signed
launcher and spec, there were no stops, and the cost is well under the 255 threshold. Select
and calibrate ran per the launcher rules, and only after `R1-P4-PHASE2-RETRY-A` was published.
The learning-stage STOPs consumed no attempt, and the fix is host-side only. I found no
integrity defect.

The findings are record-completeness gaps:

- **Dev scores not exported.** The committed record does not contain the dev scores, so
  `primary_kev = kev-4b/pooled` cannot be checked value-by-value. The final record says it
  carries aggregate dev scores, which is not true (MINOR-1).
- **Learning-fix manifest fails.** It lists three ignored files that were never force-added
  (MINOR-2).
- **Hold release not recorded.** No record captures when the hold was lifted (MINOR-3).

## Check 1: signed launcher, spec and caller; released train/dev only

- **Launcher and spec on every cell.** In `grid.json`, `by_launch_commit = {4b79adc3…: 396}` and
  `by_spec_sha256 = {184cf414…: 396}`. Each row comes from that cell's launcher-written
  `complete.json`. `grid-summary.json`, taken by an independent script about two minutes
  earlier, gives the same counts.
- **Caller.** The launcher refuses to run unless the caller checkout is at the constant
  `CALLER = a951e25c` and is clean. It also requires `-IB`, the signed checkout and the exact
  preflight. It writes `complete.json` only after those checks pass. The fit command lines
  captured in `hold-state.txt` and `host.txt` are all
  `python -IB …/launch-4b79adc3/…/p4_phase2_launch.py fit --caller …/paper --preflight …/final-preflight.json`.
- **Data.** The committed full-population build receipts bind `paper_commit a951e25c` and the
  launch binding. Their counts show `labelled_test_proposals 0` and `test_rows_withheld 0`. The
  test-table rows that appear are unlabelled table context, as in the reviewed preflight. Fold
  builds are re-verified by `data_binding()` at every `fit`, `select` and `calibrate`, but
  their receipts are not exported (see "Still needed").
- **No test or evaluation access.** No record shows a test or evaluation call. The launcher
  has no such operation; its operations are `roster`, `authorize`, `build`, `fit`, `select`
  and `calibrate`.
- **`published_main`.** Values are 2 cells at `bb65b23d`, 181 at `19c40f6b` and 213 at
  `b9a8c612`. Each value matches the cell's start time: the first `b9a8c612` start is
  `13:12:01Z`, after the merge at `13:09:31Z`. The launcher does not compare this field across
  cells (see NIT-1).

**Result: PASS.**

## Check 2: roster, attempts and retries

- **Roster match.** `grid.json` holds 396 unique cells. Their names, built as
  `f"{arm}-lr{rate:g}-s{seed}"`, equal the 396 cells of the launcher's `roster` output in
  `captures/roster.json`, with no missing, extra or duplicate cell.
- **Composition.** The full fold has 72 cells: four arms × 18 each. Each of the other nine folds
  has 36: two Kev arms × two variants × nine rate/seed pairs. No learning-curve (`-n<rows>`)
  cell is mixed in.
- **Attempts.** There are 389 `attempt-01` cells and 7 `attempt-02` cells. The `attempt-02` set
  equals exactly the seven cells named in the STOP record and in RETRY-A:
  `full/pooled/kev-4b` lr1e-05 s1/s2, lr3e-05 s0/s1/s2 and lr0.0001 s0/s1. `status.txt` reports
  no `attempt-03`.
- **One sealed attempt per cell.** The launcher's `completed_attempt()` requires exactly one
  `attempt-*/complete.json` in each cell, and `select` passed for all 10 folds. That is
  machine-checked evidence of one sealed attempt per cell. The seven stopped `attempt-01`
  trees carry no `complete.json`.
- **Stops and co-tenancy.** All 396 cells are sealed with `stop: null` and zero foreign
  processes at start and end.
- **Status counts.** `fit-done.txt` has 395 lines: 396 minus the first cell, which ran through
  the smoke driver. `fit-failures.txt` is still the eight pre-relaunch lines (md5 `9703ed9f…`).
- **Cards.** No two cells overlap in time on the same GPU UUID. Per-card counts (51, 48, 48, 48,
  48, 51, 51, 51) equal the relaunch lane sizes plus the two pre-relaunch cells on GPU 0.

**Result: PASS.**

## Check 3: select and calibrate

- **Code.** At signed launcher `4b79adc3`:
  - `select` re-verifies each cell's seal, prediction hash, checkpoint and tree. It requires
    `selection_sha256` and `calibration_sha256` to be `None`, so it uses uncalibrated
    predictions only.
  - It requires one common PRE-DUP primary dev roster and one excluded-node set across the
    whole fold.
  - It picks each arm/variant's rate by the highest mean seed score of
    `suite_report(...)["aggregate"]["rps_skill"]`, using the seed-0 fit as the candidate.
  - It then applies `arms_freeze.choose` (ties within 1e-9 go to `sweep2_only`, then to the
    smaller base) to get `primary_kev` and `best_by_arm`.
  - `calibrate` runs only after a `selection.json` exists. It re-checks that the candidate is
    the uncalibrated one. It fits one temperature on dev rows that are `audit` and non-inert
    (`targets[:,0] < 1-1e-9`) and writes `attempt-*/calibrated/`.

  This is the package rule.
- **Outputs.**
  - Ten `selection.json` files exist. Their sha256 values are identical in three captures taken
    at different times: `state.txt` at 18:28Z, `grid-summary.json` at 18:34Z and `status.txt`
    at 18:36Z. The full-fold file is `4fa03146…`.
  - There are 22 calibration outputs: 4 for full plus 2 × 9. Their paths and sha256 values are
    identical in `calibrations.txt`, `grid-summary.json` and `state.txt`.
  - Each calibrated directory is the seed-0 cell at the arm/variant named in that fold's
    `best_by_arm`. I checked all 22.
  - In every fold, `best_by_arm[arm(primary_kev)] == primary_kev`.
  - The learning job lists use exactly the selected full-fold rates for all eight arm/variant
    pairs: kev-0.8b pooled 1e-5, kev-4b pooled 1e-4, kev-0.8b and kev-4b sweep2_only 3e-5,
    qwen3.5-0.8b pooled 1e-5 and sweep2_only 1e-4, qwen3.5-4b 1e-4 for both. These agree with
    the full-fold calibrated cells.
  - The primary Kev arm is calibrated on `full/pooled/kev-4b-lr0.0001-s0/attempt-02`, one of the
    seven retried cells. RETRY-A is therefore load-bearing for the primary arm.
- **Order.** The last grid fit sealed at `18:16:35Z`. The `run/select-*.json` and
  `calibrate-*.json` files have mtimes from `10:16` to `10:21` local, which is
  `18:16`–`18:21Z` (UTC−8, from `host.txt`). `grid.status` reads `DONE … 18:21:23Z`. Selection
  therefore ran after every cell had sealed, and calibration after selection.
- **`primary_kev = kev-4b/pooled` against the dev scores: not verifiable from committed bytes.**
  `summarise_grid.py` exports only candidate names, `primary_kev` and `best_by_arm`. The
  per-candidate `mean_seed_scores` and `score` fields, `primary_dev_sha256` and
  `excluded_nodes` are not committed anywhere, and neither are the calibrated
  `temperature_sha256` and `best_tree_sha256` fields. I could check that the choice is internally
  consistent and was made by the signed code. I could not check that kev-4b/pooled has the
  highest Kev score (MINOR-1).

**Result: PASS on process and hash consistency. The value-level check is deferred (MINOR-1).**

## Check 4: learning-stage STOPs and the path fix

- **Cause.** The launcher's `select --fold full` writes `full/selection.json`, and `fit --rows`
  reads `group.parent / "selection.json"`, which is the same file. The original
  `run-learning.sh` and `gen_learning.py` instead checked `full/<variant>/selection.json`, which
  is never written. The STOP diagnosis is correct.
- **STOP 1 (18:21:23Z).** `run/learning/` is empty, per `learning-dir-listing.txt`.
  `learning.log` shows only the start and `GLOBAL STOP` lines. The driver stops before
  `gen_learning.py` and before any `fit`. No `-n<rows>` cell exists in `state.txt` or the grid
  summaries.
- **STOP 2 (18:32:39Z).** This was the operator's relaunch through the top-level driver, which
  still had the old bytes (`9cfd0041…`). It stopped on the same check. The record reports it
  rather than hiding it. Both STOPs happened before any launcher call, so neither consumed an
  attempt. The relaunch's `relaunch-state.txt` shows `started cells 0` at 18:34:53Z, then fresh
  `attempt-01` fits.
- **The fix is host-side only.** Branch 7 adds files only under
  `docs/r1/reports/p4_learning_fix_20261207/`.
  - `diff` of `run-learning.fixed.sh` (`36d0893d…`) against the reviewed grid-fix driver
    (`9cfd0041…`) shows one hunk: the selection precheck plus a fail-closed
    `check_learning_selection.py`. The `CUDA_VISIBLE_DEVICES` export, attempt `01` and the
    launcher invocation are unchanged.
  - `gen_learning.fixed.py` (`f232ee75…`) differs from the launch-record `gen_learning.py` only
    in where it reads the selection file.
  - The launcher and spec blobs are unchanged.
  - The new check script prints only fold, counts and `primary_kev`.
- **Fail-closed if the rate were wrong.** The signed launcher independently refuses a learning
  fit whose rate or data differ from the selection (`learning-curve run differs from the
  selected full-grid rate or data`). A wrong host rate could not produce a cell.
- **Job list.** 72 pending jobs = 8 arm/variant pairs × 3 points (250/500/1000) × 3 seeds, with
  no duplicates. The 2,000 point is correctly ineligible (train counts are 1,904 and 1,311).

**Result: PASS**, with MINOR-2 (manifest) and MINOR-4 (undisclosed latent defect).

## Check 5: costs

| Item | Step GPU-h | Held device-h | Source |
|---|---:|---:|---|
| 396 sealed grid cells | 82.693946 | 116.968017 | `grid-summary.json` (per-cell sum recomputed); held sum also equals `grid.json` |
| Seven stopped `attempt-01` leases | 0 | 0.000806 | relaunch `cell-state.json` (sum of receipts) |
| Grid-fix smoke (off-roster) | 0.131 | 0.209686 | grid-fix record / `cell-state.json` |
| Two learning STOPs | 0 | 0 | no fit started |
| Learning attempt 3 | running | running | next record |

- **Reconciliation.** Per-cell held hours equal `end − start` within 0.01 h for all 396 cells,
  and every cell has step ≤ held (ratio 0.49–0.80). The per-cell held and attempt values agree
  exactly between `grid.json` and `grid-summary.json`.
- **Against the proxy.** The full fold used 13.41 step / 19.39 held hours against a proxy of
  35.13 step. The folds used 69.28 step / 97.58 held hours against a proxy of 155.44 step.
- **Threshold.** The total to date is about 117.18 held device-h. With the learning proxy
  (12.68 step GPU-h) the stage stays well under the 255 reporting threshold.

**Result: PASS**, with MINOR-5 (no consolidated stage line) and NIT-2.

## Check 6: relaunch before ratification, and the hold

- **Honesty of the record.**
  - The relaunch record (PREP.md, "Basis for starting while the card label still said
    BLOCKED") states openly that the card was BLOCKED and gives the basis used, which was the
    `AUTHOR.md` line. It names this launch as "the one action to review".
  - The hold record accepts the coordinator's correction in plain words: the line was a
    proposed reply and the seven `attempt-02` cells were unratified. It installs a hold.
  - PLAN RETRY-A ratifies the seven retries and records that they were "launched before this
    ratification on a misread proposed reply".
  - The episode is recorded honestly. PREP.md itself still carries the wrong basis without a
    pointer to the correction (MINOR-3).
- **The hold was effective.**
  - The `SIGSTOP` hit the driver parent, pid 2772800, at 02:57:31Z (`T+`). Its workers kept
    running (`S+`), and `run-grid.sh` calls `select` and `calibrate` only in the parent after
    `wait`. When the hold was installed, two `attempt-02` cells had sealed and no
    `select-*`/`calibrate-*`/`selection.json` existed.
  - All seven `attempt-02` cells had sealed by 03:10:06Z.
  - RETRY-A was committed and merged at `13:09:31Z` (`a3772833` / `b9a8c612`).
  - The first `select-*.json` file appeared at about 18:16Z, after the last grid fit sealed at
    18:16:35Z.
  - The learning stage, the only other consumer, needs `selection.json` and started at 18:21Z.
  - The parent cannot pass `wait` until every worker has exited. So whenever the hold was
    released, nothing could have used the unratified cells before about 18:16Z, five hours
    after ratification.
  - The release itself (`kill -CONT`, time and operator) is not recorded in any committed file.
    `GRID_FINAL.md` dates the RETRY-A row "14:00Z" (MINOR-3).
- **Other cells launched while the card was BLOCKED.** The relaunch also started the 387
  never-attempted cells while the card was BLOCKED. They fall within `R1-P4-PHASE2-A5-LAUNCH`,
  run on the reviewed driver fix, and are first attempts. RETRY-A names only the seven retries
  (NIT-8).

**Result: PASS**, with MINOR-3.

## Check 7: manifests and committed files

| Record | Entries | `shasum -c` | Unlisted tracked files |
|---|---:|---|---|
| launch `p4_phase2_launch_20261207` | 22 | 22/22 OK | none |
| STOP `p4_phase2_stop_20261207` | 7 | 7/7 OK | none |
| relaunch `p4_phase2_relaunch_20261207` | 11 | 11/11 OK | none |
| hold `p4_phase2_grid_hold_20261207` | 4 | 4/4 OK | none |
| final `p4_phase2_grid_final_20261207` | 6 | 6/6 OK | none |
| learning fix `p4_learning_fix_20261207` | 38 | **35/38**: three listed files missing | the two inner `MANIFEST.sha256` files |

Notes on specific files:

- **Learning-fix missing files.** The three missing files are
  `captures/run.learning-stop-20261207/learning.log`,
  `captures/run.learning-stop-attempt2-20261207/learning.log` and `captures/smoke.out`.
  `.gitignore` excludes them (`*.log`, `*.out`) and they were not force-added. The inner STOP
  manifests use absolute host paths. Checked by basename, 4 of 5 entries match in each, and
  `learning.log` is absent (MINOR-2).
- **Relaunch.** The relaunch's `run-preserved.sha256` and `run-live.sha256` are byte-identical
  (`528441f5…`, 92 entries). The smoke script hashes to the cited `024726c4…`. The CUDA-order
  probe covers all 8 cards, each in both device orders, and every probe returns a single device
  whose UUID belongs to its own index.
- **Driver-fix review conditions.** M1–M4 are closed as recorded. M5 is closed by outcome only
  (NIT-3).

**Result: PASS for records 1–6. Record 7 needs the force-add.**

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

1. **The selection and calibration values that bind the arms are not committed, and
   `GRID_FINAL.md` says they are.**
   - `GRID_FINAL.md` ("Selection and calibration") states "the record carries aggregate dev
     scores, file hashes and metadata only". It carries no dev score.
   - Without `mean_seed_scores` and `score` per candidate (plus `primary_dev_sha256`,
     `excluded_nodes` and `base_rates_sha256`), nobody can confirm that `kev-4b/pooled` is the
     highest Kev score under the 1e-9 tie rule. The same applies to the fold
     `primary_kev`/`best_by_arm` and the per-arm rates.
   - The 22 calibrated `complete.json` files are committed by sha256 only. Their
     `best_tree_sha256`, `temperature_sha256` and `predictions_sha256` fields, which the handoff
     says go into each `trackp_p4_arm_pin/` entry, are not committed.
   - Fix: correct the sentence. Before the arms freeze, export the ten `selection.json` files
     (aggregate dev skills, rates, seeds and hashes only; no proposal-level values) and the 22
     calibrated `complete.json` files (plus their `temperature.json` hashes). Each export must
     match the sha256 already recorded here. Then have an independent recheck recompute
     `primary_kev`, `best_by_arm` and the selected rates from those bytes.
2. **The learning-fix manifest does not verify.**
   - Three listed files are ignored by `.gitignore` and were not force-added: the two
     `learning.log` STOP logs and `captures/smoke.out`, the only committed evidence of the
     `SMOKE PASS` claimed before relaunch.
   - The inner scene manifests use absolute `/data1/...` paths, so `shasum -c` cannot run in the
     repository.
   - Fix: `git add -f` the three files, check them against the listed hashes, and optionally
     add relative-path copies of the inner manifests.
3. **The hold release and the correction to the relaunch basis are not on record.**
   - No committed file records when `kill -CONT 2772800` was sent, who sent it, or the state at
     release.
   - `GRID_FINAL.md` puts the RETRY-A row at "14:00Z". The PLAN commit and merge are at
     `13:09:31Z`, and the first `b9a8c612` cell started at `13:12:01Z`.
   - The timing evidence in Check 6 shows the hold worked, but the release is the act that
     RETRY-A authorised and should be recorded.
   - PREP.md still says `AUTHOR.md` "records the author's reply", with no pointer to the hold
     record's correction.
   - Fix: add a short dated note (release time, the RETRY-A SHA it relied on, a `ps` capture if
     one exists, and a pointer from the relaunch record to the correction) to the learning
     readout record or a small erratum.
4. **A second latent defect in the original learning driver is not disclosed.**
   - `captures/state.txt` (18:28:46Z) shows `run/gen_learning.py` absent ("No such file"). The
     original `run-learning.sh` calls `"$RUN/gen_learning.py"` with `RUN=$ROOT/run`.
   - Had the selection precheck passed, the stage would have stopped again at `gen_learning`,
     still with 0 fits.
   - The record lists the newly installed copies but does not say the original file was
     missing from the path the driver invokes.
   - Fix: add one line to the learning record.
5. **No consolidated stage cost line.**
   - `GRID_FINAL.md` reports grid-only totals. The handoff asks for stopped-attempt costs to be
     reported separately within the stage tally.
   - The final learning readout should give one table covering: the grid (82.694 step / 116.968
     held hours), the seven stopped leases (0.000806 held), the grid-fix smoke (0.131 / 0.2097),
     the STOP diagnostics run on Ada GPUs 1–7 (not yet quantified; give an estimate or an upper
     bound), the two zero-fit learning STOPs and the learning cells.
   - Each row should carry occupancy, and the table should state the cumulative position
     against 255.

### NIT

1. `GRID_FINAL.md` says the three `published_main` commits "differ only under `docs/`/`canon/`".
   `bb65b23d..19c40f6b` also changes `r1/c3/train/kev_decision_value.py`,
   `r1/scripts/gemma_context_pilot.py`, `r1/scripts/qwen4_cifar_pilot.py`, two tests and the
   `papers/manuscript` pointer. This has no effect, because cells execute the pinned caller
   `a951e25c` and `published_main` only feeds the `authorize` guard. The sentence should still
   be corrected.
2. STOP.md costs the failed leases as 7 × 0.000104013 = 0.000728, extrapolated from one receipt.
   The receipts sum to 0.000806, as the relaunch record correctly states.
3. Driver-review MINOR-5 ("restrict `attempt-02`") is marked CLOSED. The live `run-grid.sh`
   (`c1899933…`) still holds the broad rule; it simply never fired again because no other cell
   failed. Do not reuse that driver for any further grid action without re-scoping the rule.
4. The 82.694 step GPU-h stated in `GRID_FINAL.md` can be derived only from the learning-fix
   record's `grid-summary.json`. `grid.json` has no per-cell step field. Cross-reference it.
5. The header of `run-learning.fixed.sh` calls `9cfd0041…` the "launch-record driver". It is
   the grid-fix driver; the launch-record driver was `36e9f696…`.
6. The learning-fix record commits each driver twice (`drivers/` and `captures/drivers/`, with
   identical hashes). This is harmless.
7. PREP.md says GPU 5's transient 377 MiB was "recorded in the lease receipt". The GPU-5 cells
   show `other_processes` `{0, 0}`, so the reading can only be in the device-memory fields.
   Reword it.
8. RETRY-A names the seven retries. The 387 first attempts started in the same BLOCKED-card
   relaunch rest on `R1-P4-PHASE2-A5-LAUNCH` and the merged driver fix. The coordinator record
   of the incident should say so explicitly.

## Still needed before these artifacts bind into the arms-frozen record

1. **Fix the minors above.** Export the hash-matched selection and calibration bytes with an
   independent recheck of `primary_kev`, `best_by_arm` and rates (MINOR-1). Force-add the three
   files (MINOR-2). Record the hold release (MINOR-3).
2. **Seal the private artifact tree on Ada.** Record one tree-level seal manifest and its hash
   covering all 396 cells, the seven preserved stopped trees, the 22 calibrated directories,
   the 10 selections and the 20 build receipts. The handoff requires this ("Seal the exact
   private artifact tree on the data host"). No record carries it yet; "396/396 sealed" means
   each cell has a `complete.json`.
3. **Export the remaining build receipts.** These are the 18 fold build receipts and manifest
   hashes, at minimum for each selected candidate's `data_sha256`. Only the two full-population
   receipts are committed.
4. **Finish the learning stage.** The 72 learning cells (`p4p2-learning-retry2-20261207`) must
   complete, with a learning readout record (cells, attempts, stops, costs) and its own
   independent review.
5. **Prepare and review the arm-pin entries.** Build one reviewed `trackp_p4_arm_pin/` entry per
   chosen fit, carrying `best_tree_sha256`, `temperature_sha256`, the selected
   `best_manifest.sha256` (for D.3b), arm and base metadata, host config and staged-weight
   digests, per `LAUNCH_HANDOFF.md`. Record the secondary bin-token reporting scope and the
   downstream `suite:autoresearch` STOP (R1-BX-D8-CONFIRM-V31) in the arms-freeze/stage
   decision.
6. **Respect what remains out of scope.** Test and evaluation release and the D.3b launch each
   still need their own authorization. Nothing here opens either.

FINAL VERDICT: ACCEPTED WITH MINORS @ 79e9c48d5abb6d983aef0f46a47003c8f008a411
