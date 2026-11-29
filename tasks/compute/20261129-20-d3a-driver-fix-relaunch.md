# compute/20261129-20 — D.3a: fix the production driver's card binding (reviewed unit), then relaunch as a new attempt

Your STOP (`compute-20261129-18-d3a-launch-stop`, merged `fe181bac`): `production_driver.sh` starts the server with `taskset` but without
`CUDA_VISIBLE_DEVICES`, so the endpoint guard refused at `compute_app_pid` (rc 90). The driver is part of the Ada engineering record
(`docs/r1/reports/d3a_production_ada_20261129/`), not of the 53-entry route seal the signed note binds, so this is an engineering fix (no re-sign):
1. **Reviewed unit:** the driver derives the card index from the canonical lease (and cross-checks the manifest UUID) and exports
   `CUDA_VISIBLE_DEVICES` before starting the server; prove the endpoint guard **against a live server** on an empty Ada card under an engineering ID
   (the success path, plus a refusal when the server lands on another card); record the new driver sha256; fresh tier-E review.
2. **Relaunch** as a **new attempt (`a02`)**; attempt `a01` stays sealed as a pre-campaign STOP. The relaunch record cites the reviewed driver sha256. Same
   signed note, paper commit `421559da`, run ID `d3a-prod-20261128-a` (unconsumed so far). Then report launch time, chunk IDs, cards, progress.
Priority: first. The E-INT shape measurements (`compute/20261129-19`) come after the relaunch, on a different empty card.
