# compute/20261207-02 — Kev decision-value CPU run on deepthought (runbook §2 follow-up item 2; Local hand-off)

Code merged on `main` `f8c632f6` (`r1/c3/train/kev_decision_value.py`, review KEV_DECISION_VALUE_REVIEW_20261207.md ACCEPTED @ 371254d7; Local's
hand-off on `coord/local` @ 0f872bad). Run `python -m r1.c3.train.kev_decision_value ROSTER RELEASE_ROOT KEV_DEV OUTPUT` on deepthought exactly as
runbook item 2 and the hand-off say (Exp 1 inputs per `docs/r1/reports/qwen4_kev_scoring_20261206/COMMANDS.md`, released Sweep 2 train/dev partition,
fresh output path), CPU only, aggregates only leave the host. Verify 23 run flips / 24 keep flips / 158 both-run edits. Deliver the sanitized report on
`compute-20261207-02-kev-decision-value`; the coordinator routes the independent review. Does not touch Ada.
