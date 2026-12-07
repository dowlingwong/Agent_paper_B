# compute/20261207-06 — P.4 phase 2: exports and seals required before the arms freeze (Paper B mainline)

Record set merged on `main` `ef70aa72` (independent review `P4_PHASE2_GRID_RECORDS_REVIEW_20261207.md` ACCEPTED WITH MINORS @ 79e9c48d). Before the A5
artifacts can bind into the arms-frozen record:
1. **MINOR-1:** export the 10 `selection.json` files and the 22 calibration outputs (aggregate dev scores only; no label values), each matching the
   sha256 already recorded, so an independent recheck can recompute `primary_kev`, `best_by_arm` and the selected rates.
2. **MINOR-2:** force-add `captures/smoke.out` and the two learning-stage STOP `learning.log` files; make the inner STOP manifests use relative paths.
3. **MINOR-3/4/5:** record when SIGCONT released the hold; correct the RETRY-A time to 13:09:31Z and point the relaunch record's basis to the
   coordinator correction (note that the 387 first attempts fall under R1-P4-PHASE2-A5-LAUNCH); disclose the missing `run/gen_learning.py` at the first
   learning STOP; add one consolidated stage cost line (grid + stopped leases + smoke + STOP diagnostics + learning when done). Retire the broad
   attempt-02 rule in the live driver.
4. One tree-level **seal manifest** on Ada over the cells, the seven preserved stopped trees, calibrations, selections and build receipts; export the
   18 fold build receipts and manifest hashes.
5. When the 72 learning cells finish: the learning readout record (sanitized), for independent review.
Then the independent recheck; Local prepares the reviewed `trackp_p4_arm_pin/` entries afterwards.

## Follow-up (7 Dec 21:00; recheck `P4_PHASE2_EXPORTS_RECHECK_20261207.md` ACCEPTED WITH MINORS @ 9469229f; merged)
- MINOR-A: `git add -f` the four ignored evidence files (learning-fix `captures/smoke.out` and the two `learning.log` STOP logs; exports `drivers/scope-test.out`) and add relative-path copies of the two inner STOP manifests — this is the **fifth** time ignored evidence was missed; check every manifest in a fresh clone before reporting.
- MINOR-B: actually add the pointer in the relaunch `PREP.md` (basis = coordinator correction; the AUTHOR.md line was only a proposed reply), or reword the erratum.
- MINOR-C: add the 20 launcher-written `build-receipt.json` files (with the launch binding) to the seal or export them; MINOR-D: script the seal repair, commit `SEAL_MANIFEST.flat`, explain the `SEAL_META.json` edit.
One small follow-up commit; no rerun. Then continue with the learning readout (item 5).

**Follow-up 2 (7 Dec 21:35):** `compute-20261207-06-p4-minors` @ 40611fdb checked in a fresh clone — the four ignored files are now tracked, learning-fix manifest 42/42 and the relpath copies 5/5 pass, exports 120/120. One failure: `docs/r1/reports/p4_phase2_relaunch_20261207/MANIFEST.sha256` still lists the old hash of `PREP.md` (you edited `PREP.md` for MINOR-B). Add a separate `MANIFEST.post-erratum.sha256` (keep the original manifest as evidence of the launch-time bytes) or update the line with a note, then re-verify every manifest in a fresh clone and report. The coordinator merges after that.

## Learning readout fix (7 Dec 23:00; review `review-20261207-p4-learning` @ a153c873: ACCEPTED WITH MINORS @ c333f233)
MINOR-1 (wording/context only; no value changes): the headline "curves improve with rows for 7/8" holds only for the net 250→1,000 change — 4 of 8 arm/variant pairs are not monotone; note the seed-2 dominance of pooled kev-4b at 250 rows; note the variant ordering flips by point (sweep2_only higher at 250 and 1,000, pooled at 500); **add the full-training point as a fourth column** from the exported full-fold selection (pooled leads at full data for kev-4b +0.147 vs +0.075, kev-0.8b, qwen3.5-4b; ~tie for qwen3.5-0.8b) and that 1,000 rows is 53 % of pooled vs 76 % of sweep2_only; keep the statement that the learning curves are a secondary development diagnostic and do not change `primary_kev`. Nits: list the three published_main commits; "ratified by" wording in PREP.md. Then the coordinator merges with the review.
