# local/20261206-04 — Exp 1 (teacher comparison): forecaster protocol, roster and scoring — owner Local, PRIORITY 1 (start now)

Runbook §2 "Qwen4 and Kev priority experiments (6 Dec 2026)" on `main` `1171f19f` (author-directed, 6 Dec). Development data and independent resources only; this card approves no other pending item and changes no canonical plan. Resources: do NOT use deepthought2 GPUs (the signed Paper C fork holds card 0; card 1 is foreign) and keep TASL-2 free for the T1 train/dev rerun when the author signs it (that run is short and goes first on TASL-2 only).

**First runnable action (now, no dependency):** freeze the forecasting protocol for Qwen4-35B-A3B, frozen Phase 1 Kev-0.8B and Kev-4B, and the
task mean-training-label baseline, on the released Sweep 2 train/dev partition (`docs/r1/reports/release_20261122/RECEIPT_sweep2_traindev_v2.json`)
and the Phase 1 model records (`docs/r1/authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261130.md`): identical pre-execution inputs
(edit + available history; no current-edit outcome or audit label), the 12-bin output contract (normalized vector + proposal ID), prompt, bin
mapping, invalid-output rule, quantization/inference settings; the common primary dev roster by search start under the existing split/duplicate
policy, with the overlap check against the Sweep 1 rows used to train/select the Kev checkpoints; the train-only task baseline; the scorer (existing
raw RPS, search-start bootstrap) and the keep-decision diagnostic (observed trial score fed to the common rule only after the forecast is fixed).
Hand Compute an exact input file set (hashes) for dev AND training rows (training rows feed Exp 2's teacher targets).
**Acceptance:** protocol + inputs + scorer committed with tests, independent tier-E review ACCEPTED before any dev scoring; then the scored report:
paired dev RPS by task, pooled and equal-task, row and search-start counts, coverage, exclusions and invalid predictions per arm, intervals, and
where forecasts would change a run/keep decision. Report as dev evidence only.

**Update 6 Dec 15:30 — scoring is now runnable.** Compute delivered the Exp 1 forecasts (`compute-20261206-03-qwen4-exp1-run` @ df506897; Qwen4 124/181 dev and 540/757 train valid, Kev-0.8B/4B full; predictions by host path + SHA-256 in `docs/r1/reports/qwen4_kev_exp1_20261206/receipts/`) and the Exp 2 students (`compute-20261206-04-kev-exp2-run` @ d0f581b6; 3 seeds × 2 arms on 540 paired rows; 181/181 dev each). Score both with the frozen scorer now (fetch the prediction files from the recorded hosts or ask Compute to stage copies; verify each SHA-256 first): Exp 1 paired dev RPS by task/pooled/equal-task with the common-intersection AND per-arm coverage reported explicitly (Qwen4 invalids are a result, not a reason to drop arms); Exp 2 paired change in dev RPS per task and across tasks over the 3 seeds, plus costs. An independent Claude review of the two run records is in progress in parallel.

**Scoring additions (6 Dec 15:50, from the independent run review P1/m4):** besides the common-intersection comparison (124 rows), score Kev-0.8B, Kev-4B and train-mean on **all 181 dev rows** as a side check, and report the Qwen4 coverage loss **per task** (dev invalid 18–56 %) — the 124-row subset is selected by the teacher. State this limitation in the report.
