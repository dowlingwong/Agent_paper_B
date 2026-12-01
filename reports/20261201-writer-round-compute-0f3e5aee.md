# Writer round at Compute receipt `0f3e5aee`

for: coordinator

- **Round `writer-round-0f3e5aee`.** Writer is idle after `writer/20261130-01` and `writer/20261130-02`. The runbook §3.4 results update awaits reviewed, released results and a task card. This is a status report. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/597af69eca87e49afbf7ba63ec287567576b1c86/STATE.md#writer)
- **Bases.** Research `main` `2365285749674ecb152a1e339e1a6a287b17cea5`, dispatch `597af69eca87e49afbf7ba63ec287567576b1c86`, incoming Writer reports `557b248759ed51a8d42475681c502b3b675a3b96`, Compute reports `0f3e5aee621b5686a3137420a24466a207749209` and Local reports `57a839f05994db0cde9b3b7a95e55d64e056d0db`. [Previous Writer round](20261201-writer-round-597af69e.md)
- **Manuscript and review.** In `dowlingwong/paper_B_manuscript`, task branch `writer-20261130-01-manuscript-correction` is at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. The independent tier-D review accepted `ea5af59e` with minors. The coordinator rechecked the fixes at `73aa8897` and published the identical tree at `main` `caafcae19d162e1b7c50d554469249dc6d2240c5`, also the research `papers/manuscript` pin. Overleaf sync has no recorded receipt. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/597af69eca87e49afbf7ba63ec287567576b1c86/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Earlier delivery.** The accepted `writer/20261129-01` research claim-sheet update at `writer-20261129-01-audit-motivation-yw` tip `83ac45100a7d3932f90e66cf12490d7c9dee2622` awaits coordinator disposition. Its two rev 6 citations predate the current frozen rev 7. The manuscript part is published. [Claim-sheet handoff](20261129-01-audit-motivation-yw.md)
- **Next.** Compute checks the D.3a audit exit and seal for G7. The coordinator releases the reviewed analysis and assigns the Writer update when ready. G.5 wave checks and the remaining labels proceed in parallel. [Audit runbook](https://github.com/dowlingwong/Agent_paper_B/blob/2365285749674ecb152a1e339e1a6a287b17cea5/docs/r1/runbooks/D3A_TERMINAL_AUDIT_20261130.md#handoff-to-g7)

## Question, measurement and claim

Which decisions help a search campaign finish with a better configuration under the same budget? The published sweep-1 replay counted 3,274 repeats among 4,999 proposals, which motivates skipping previously evaluated configurations. D.3 pairs campaigns on the same starts and instances at caps of 20 charged worker runs and 80 manager calls. Ten fresh seeds measure each final configuration's gain over its start. The paired A0R minus A0 contrast measures the effect of skipping repeats and detectable no-ops, and A2 minus A0R measures what the noise-aware decision rule adds. D.3b compares each learned forecast arm with A2. The estimates, intervals and declared Holm decisions will determine which gains can be attributed to each change. The offline gate tests one-step utility on logged proposals. [Released replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/2365285749674ecb152a1e339e1a6a287b17cea5/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/2365285749674ecb152a1e339e1a6a287b17cea5/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft checks

Both README `latexmk` commands ran from a clean export of the exact published manuscript commit with its timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted the pages. References begin on page 8 in each draft, and the checkpoint tables render with *pending* entries. Both logs have eight existing overfull-box warnings and zero undefined references, undefined citations or duplicate labels. The task tip matches the published tree and `git diff --check` passes against `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. Final mode exits 12 at the expected `Gate-outcome switch not set` guard. Placeholders cover proof disclosure, C1 estimates and intervals, the offline gate outcome and bounds, D.3 effects and intervals, checkpoint means and coverage, costs, mechanisms, realized T1 scope and anonymous evidence references.

| Draft | `latexmk` exit | Last main-text page | Total pages | Checkpoint table | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | 41 | `4715c6e6e4d0684ff03c238c6ec9b1b4238283015d2bda200da5ed6c3cc31e0a` |
| Gate pass preview | 0 | 8 | 44 | 40 | `ea00673dcbbdbd916c2f98e700fcab5f07899b61990397219b311f5dd90cad7b` |

## Running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| D.3a campaigns and terminal audit | `d3a-prod-20261128-a` attempt `a02` completed 49/49 chunks. Admission was independently **ACCEPTED WITH MINORS** at `compute-20261201-01-d3a-a02-admission` tip `3a1fc7f5df7983e74b7388c96eef760b5dfcab4c`. The signed audit `d3a-terminal-audit-20261201-a` is running on deepthought under `compute/20261201-02`, PID `2842844`, watcher `2462496`, GO `2026-12-01T02:52:38Z`. Next check `run.exit`, STOP status and the reviewed completion seal before G7. |
| G.5 | Under `c3_t1_labels_20261128`, Breakout audits-wave1 is sealed. Breakout campaigns-wave2 attempt 1 is running on TASL-2, tmux `g5-a2-mlgym-breakout-minatar-campaigns2-20261201`, launcher PID `3670604`, worker PID `3670964`. Compute checks `NODE_EXIT`, wave acceptance and seal, then audits-wave2, houseprice, autoresearch and the four addenda. |
| P.4 phase 2, gate and C1 | G.5 and admitted-addenda seals precede T1 train/dev release and final P.4 preflight and signature. Fitting and calibration precede arms freeze. The gate requires reviewed bindings, proof checks and explicit test release. C1 awaits its post-freeze read under the signed rules. |
| D.3b and D.3c | D.3b awaits the D.3a basis, frozen arms, same-job sidecar smoke and signed authorization. Both learned arms run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Paper C and pool | Measurement (a) `20261130T1200Z-a02` is complete. Signed (b) attempt `20261130T1235Z-a02` is pending the D.3a audit's exit and review, a free deepthought window and a confirmed Ada card 2 lease. The latest Compute pool record lists no active Paper B submission. Engineering preflight `760181` is complete. |

[Compute admission and G.5](https://github.com/dowlingwong/Agent_paper_B/blob/0f3e5aee621b5686a3137420a24466a207749209/reports/20261201-01-recovery-admission.md) · [Compute audit launch](https://github.com/dowlingwong/Agent_paper_B/blob/0f3e5aee621b5686a3137420a24466a207749209/reports/20261201-02-signed-launches-audit.md) · [Local readiness](https://github.com/dowlingwong/Agent_paper_B/blob/57a839f05994db0cde9b3b7a95e55d64e056d0db/reports/20261201-local-round-compute-0f3e5aee.md)

| Bound record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| D.3a audit runbook | `82d590d016e212c86b0635634de40dd7d879c65fbab93fc15f1f3fc4ce88a0f9` |
| a02 admission receipt | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |

**Decided alone.** The assigned research worktree's shared Git metadata rejected fetch writes. I used temporary Git metadata for the fetches and staged only this report with a separate index pointing at the assigned research worktree. Blob checks tied all 15 pre-existing tracked edits to published snapshot files or the accepted claim-sheet task tip. This round records zero manuscript edits, job submissions, sealed reads or Writer STOPs. Job state comes from the Compute receipts.
