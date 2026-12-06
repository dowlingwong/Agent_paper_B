# local/20261206-05 — Exp 2 (distillation): student training package — owner Local, PRIORITY 1b (start now, in parallel)

Runbook §2 "Qwen4 and Kev priority experiments (6 Dec 2026)" on `main` `1171f19f` (author-directed, 6 Dec). Development data and independent resources only; this card approves no other pending item and changes no canonical plan. Resources: do NOT use deepthought2 GPUs (the signed Paper C fork holds card 0; card 1 is foreign) and keep TASL-2 free for the T1 train/dev rerun when the author signs it (that run is short and goes first on TASL-2 only).

**First runnable action (now):** prepare both arms with identical initial Kev-0.8B weights, examples, optimization steps, seeds and checkpoint
selection: direct SFT on fresh-seed audit labels (audit RPS + cross-entropy) vs the same plus a teacher→student KL term on Qwen4 soft targets for the
same edits; fix the KL weight and seeds before any dev scoring; training rows only for teacher targets; score both students against the measured audit
distribution with Exp 1's scorer. Build the trainer/config/tests against a dummy teacher file so it runs the moment real targets land.
**Real dependency:** Qwen4 teacher predictions on training rows (compute/20261206-03) and their split checks. Do **not** cancel or change the plan
because of the teacher's dev score. **Acceptance:** package tier-E ACCEPTED; then the report: paired change in dev RPS per task and across tasks over
the same seeds, teacher-only inference cost and incremental training cost; marked as development evidence.

**Update 6 Dec 15:30:** Exp 2 students are trained (see local/20261206-04 update); score them with the Exp 1 scorer now.
