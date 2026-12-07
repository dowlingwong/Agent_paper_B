# compute/20261207-04 — P.4 phase 2 grid relaunch (BLOCKED until the author confirms the retry disposition; the coordinator will unblock this card)

Driver fix + smoke + plan merged on `main` `b487eccc` (independent review `P4_PHASE2_GRID_DRIVER_FIX_REVIEW_20261207.md` ACCEPTED WITH MINORS @ 34eef030).
Conditions from the review (all host-side; no change to the signed launcher, spec, note, caller or repo code):
- M1: before relaunch, probe CUDA order vs `nvidia-smi` index on all eight Ada cards, or export `CUDA_DEVICE_ORDER=PCI_BUS_ID` in the drivers.
- M2: first copy `run/` to a dated sibling so the STOP-era logs (`run/fits/<TAG>.json`/`.stderr` for the seven cells) are preserved.
- M5: restrict the `attempt-02` rule to the seven STOPped cells (`full/pooled/kev-4b` lr1e-05-s1/s2, lr3e-05-s0/s1/s2, lr0.0001-s0/s1); every other
  pending cell runs at `attempt-01`; retire the rule after this relaunch.
- M3: correct the cost tally (the seven failed leases ≈ 0.0007 h; the two completed cells are in-budget; add the smoke's 0.21 h as overhead);
  M4 commit the smoke script; record each cell's `published_main`.
Then relaunch per the plan; report at least daily (cells done, held/active GPU-h, any STOP); report when held GPU-h passes 255.

## CORRECTION (7 Dec 03:35, coordinator) — the retry disposition was NOT given
The line in AUTHOR.md ("Reply: `P.4 phase 2 重试：…`") is the coordinator's **proposed** reply for the author, not the author's answer. The author has not
confirmed the retry disposition; this card was still BLOCKED. Consequences until the author rules:
- Do not kill the running grid. The 387 never-attempted cells at `attempt-01` are inside the signed launch (the driver fix is operational).
- The seven `attempt-02` retries are **unratified**: let them finish, but do NOT feed them (or any fold containing them) into `select`/`calibrate`, and
  record them as pending disposition. If the author declines, they are excluded and handled under whatever disposition the author gives.
- From now on, treat only text the author wrote (quoted in PLAN §10, STATE or AUTHOR "Closed" lines with the author's words) as an author decision;
  never a "Reply:"/"Proposed reply" line.
Report this correction in your next round.

## RATIFIED (7 Dec 14:00) — author's words: "追认， P.4 phase 2 重试：按建议，修驱动后用新 attempt 重跑 7 个停下的格子"
Published as PLAN §10 `R1-P4-PHASE2-RETRY-A` on `main` `b9a8c612`. The seven `attempt-02` cells are now valid. Release the hold: `kill -CONT 2772800`
(the SIGSTOPped `run-grid.sh` parent on Ada) so its automatic `select`/`calibrate` proceeds when the workers return; confirm the process state and that no
duplicate driver starts. If the main moved since `authorize`, note the published_main values the cells record. Keep reporting progress; deliver the
launch, STOP, relaunch and hold records together with the final grid record for one independent review.
