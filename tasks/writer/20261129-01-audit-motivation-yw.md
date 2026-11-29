# writer/20261129-01 — manuscript: audit motivation, Y(w) reporting, claim-to-table (from the published plan/runbook edits)

Source on `main` `d1e2f841`: `canon/PAPER_B_PLAN.md` §1 "Selection bias and budget accounting" and runbook §3 item 6 (published `fc4a504d`). In
`paper_B_manuscript`:
1. Motivate the independent terminal audit and the matched worker-run and LLM-call caps with the two primary studies (Hu and Tang, arXiv 2610.09239:
   selection-score inflation; Ding et al., arXiv 2610.22466: harness-search overfitting and extra test-time compute) — as motivation, not as evidence.
2. Prepare the D.3 results text and table shells: primary = fresh-seed terminal gain; secondary `Y(w)` at 5/10/15/20 charged runs as the mean over
   campaigns that reached each checkpoint plus the count, by arm and node; unreached checkpoints as `missing_w` (frozen D.3 rev 6 §7.5); interpret as
   progress under the declared caps. Placeholders only; no numbers until released.
3. Update the claim-to-table sheet (`docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md`) so each claim names its table and the audit/budget control.
Both builds must pass; report the manuscript commit and what changed. Priority: first for Writer.
