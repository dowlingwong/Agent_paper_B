# compute/20261206-04 — Exp 2 (distillation): train both Kev-0.8B arms — owner Compute, PRIORITY 1b (blocked)

Runbook §2 "Qwen4 and Kev priority experiments (6 Dec 2026)" on `main` `1171f19f` (author-directed, 6 Dec). Development data and independent resources only; this card approves no other pending item and changes no canonical plan. Resources: do NOT use deepthought2 GPUs (the signed Paper C fork holds card 0; card 1 is foreign) and keep TASL-2 free for the T1 train/dev rerun when the author signs it (that run is short and goes first on TASL-2 only).

**Blocked on:** (a) Qwen4 training-row predictions from compute/20261206-03 with split checks, and (b) local/20261206-05's accepted package.
Meanwhile reserve/confirm an independent training host and record the environment. **Then:** train both arms on the same seeds/steps, hand
checkpoints and logs to Local for scoring. **Acceptance:** run record with GPU-hours and wall time per arm, independent review; no dev-based
re-tuning.

**Update 6 Dec 14:45:** Exp 2 package published (`main` `03f9b247`: `docs/r1/proposals/QWEN4_KEV_EXP2_DISTILLATION_20261206.md`, `r1/c3/train/kev_distill_pilot.py`; ACCEPTED @ 83c52601). Only the teacher training-row predictions remain as a dependency.
