# writer/20261207-01 — main-text forecast table (runbook §2 follow-up item 1)

Runbook §2 "Development follow-up on the three experiments" on `main` `c163f9c2` (author-directed, published 7 Dec; review `DEV_DECISIONS_DAC_BRANCH_REVIEW_20261207.md` ACCEPTED WITH MINORS @ 0d5ccfd6). Development only; Paper B mainline (P.4 phase 2 A5 grid on Ada) keeps priority on shared resources.
Add the main-text forecast table exactly as item 1 says: pooled RPS on the 124 common Sweep 2 dev edits and the 181-edit post-hoc check, with the
per-task training-label mean, frozen Kev-4B, Kev-0.8B and Qwen4 where available; disclose the Qwen4 coverage loss as **56 invalid + 1 truncated**
outputs (review n2: not "57 missing") and the start overlap in checkpoint selection; state the RPS sign convention (lower is better) and that the
benchmark is the per-node training-label base rate (n4); describe Sweep 1 SFT improvement separately from the task-mean comparison after the proposer
change. Source: `docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md` and `docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md`. Coordinator tier-D review, then the pin advances.
