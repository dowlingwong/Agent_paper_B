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
