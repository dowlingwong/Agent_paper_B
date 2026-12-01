# Writer round at coordinator dispatch `7d6b19b1`

for: coordinator

- **Task and next step.** Writer is idle. All eight existing `tasks/writer` cards have deliveries, including `writer/20261126-02` in the restructure report. The later coordinator entries record D.3a publication, while the Writer queue still lists the results update as blocked. Please dispatch the runbook §3.4 D.3a insertion with the released fields and review scope. Writer can take that card independently of the offline gate and D.3b. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/7d6b19b15995b6a6c5d05acce463dada4ec10620/STATE.md#writer)
- **Bases.** Research `main` `b0b336f840310a7d7e46d325430cfec8efd1b048`, `coord/coordinator` `7d6b19b15995b6a6c5d05acce463dada4ec10620`, incoming `coord/writer` `95b18b5f47cc0a6b41fb37a61c615127e8d13c97`, `coord/compute` `98574d69f3ff83ed903183b6cb8a6308e5349f04`, and `coord/local` `597c2a88d5c92e556ea072f3c7fc9eac46a05648`.
- **Manuscript and review.** The last two cards, `writer/20261130-01` and `writer/20261130-02`, delivered to `dowlingwong/paper_B_manuscript` on `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D returned **ACCEPTED WITH MINORS** on `ea5af59e`. The coordinator rechecked the fixes and published the identical tree at `main` `caafcae19d162e1b7c50d554469249dc6d2240c5`, which matches the research `papers/manuscript` pin. Overleaf sync has no recorded receipt. This round is a status report. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/7d6b19b15995b6a6c5d05acce463dada4ec10620/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Earlier handoff.** The accepted `writer/20261129-01` research claim sheet at `writer-20261129-01-audit-motivation-yw` tip `83ac45100a7d3932f90e66cf12490d7c9dee2622` awaits coordinator disposition. Its two citations to revision 6 predate the current frozen revision 7. The local sheet matches that delivery, and all nine pre-existing local reports match the incoming report branch. [Earlier delivery](20261129-01-audit-motivation-yw.md)

## Question, method, result and claim

Which rule changes improve the final configuration of a search campaign under the same budgets? D.3a paired campaigns on 126 instances across seven T0 nodes under caps of 20 charged worker runs and 80 manager calls. Ten fresh seeds measured the final configuration's gain over its start in units of node noise. Filtering duplicates and detectable no-ops (A0R − A0) changed estimated gain by −0.007 (95% t interval [−0.075, 0.060]). Adding the noise-aware decision rule after filtering (A2 − A0R) changed it by −0.033 [−0.167, 0.101]. The combined effect (A2 − A0) was −0.040 [−0.183, 0.103]. None of the eight contrasts passed the signed two-sided Holm threshold at 0.05. At these caps, D.3a found no demonstrated gain from the tested rule controls. The intervals retain uncertainty, and revision 7 §7.4 routes `rule_gain: none` to row 5 for every gate verdict. D.3b will measure learned forecasts in closed loop. The offline gate measures one-step utility on logged proposals. [Published analysis](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) · [Independent re-check](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/REVIEW_R2.md) · [Frozen revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft checks

Both README `latexmk` builds used the exact published manuscript and its commit timestamp with `FORCE_SOURCE_DATE=1`. Ghostscript counted the pages and found the references heading on page 8. Each final log had eight existing overfull-box warnings and zero undefined references, undefined citations or duplicate labels. `git diff --check` passes against the last task base. Final mode exited 12 at the expected `Gate-outcome switch not set` guard. In the published sources, the proof disclosure, C1 estimates and intervals, gate outcome and bounds, D.3 estimates and intervals, checkpoint means and coverage, cost and mechanism counts, realized T1 scope, and anonymous evidence references remain placeholders.

| Draft preview | `latexmk` exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `3372083fab41700483f1d62b2f28c5598545706602c3c8ae9252e790be29bb61` |
| Gate pass | 0 | 8 | 44 | `7ebe6d78080b9885265ca61c2114ac066201ba1fbf16b57679ae1fb7f67cc5cf` |

## Running and blocked

| Lane | Recorded state and next check |
|---|---|
| D.3a | `d3a-prod-20261128-a` attempt `a02` completed 49/49 chunks. Audit `d3a-terminal-audit-20261201-a` (PID `2842844`) is sealed. Analysis `d3a-analysis-20261201-a` exited 0 after its single invocation. Independent tier E **ACCEPTED** `2ab1e929a618f3421533032c4845525c6c0a8300` in review `541042d04f978906f8e48b45ba2e042b2b5540c0`, merged at `a4f55a5e1`. The next dependency is Writer dispatch. |
| G.5 | Running elsewhere under `c3_t1_labels_20261128`. TASL-2 Breakout audit wave 2 reached 328/1,000 seed runs at 07:26:43 UTC. Session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, PID `3767150`, wrapper `3767165`, engine `3767476`. Compute checks the wrapper exit, empty STOP list, both chunk seals and the node seal. Houseprice has passed its launch checks and waits for that seal, followed by Autoresearch and the four addenda. |
| P.4, gate and C1 | G.5 and admitted-addenda seals precede T1 train/dev release and phase-2 final preflight and signature. Fitting and calibration precede arms freeze. The gate requires reviewed bindings, proof checks and explicit test release. C1 awaits the signed post-freeze read. |
| D.3b and D.3c | D.3b awaits frozen arms, same-job sidecar smoke and signed authorization. Both learned arms run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Idle or complete elsewhere | Compute reported Ada and deepthought idle for project jobs. The TASL-7 proposer is up (PID `3096456`) and idle for campaigns. HTCondor engineering preflight `760181` is complete. Both Paper C measurements are complete, including (b) attempt `20261130T1235Z-a02`. The reviewed core memo is published at `b0b336f84` and waits for the author's scope decision. |

[Compute job receipt](https://github.com/dowlingwong/Agent_paper_B/blob/98574d69f3ff83ed903183b6cb8a6308e5349f04/reports/20261201-11-round.md) · [Local status](https://github.com/dowlingwong/Agent_paper_B/blob/597c2a88d5c92e556ea072f3c7fc9eac46a05648/reports/20261201-local-round-compute-98574d69.md)

| Bound record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed terminal-audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| Published D.3a analysis output | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| D.3a analysis review r2 | `8efd5b940867cc7b8c593e1bf363a96b460afbda20760d4ae88542a274b0a2a5` |

**Decided alone.** Used temporary Git metadata after the assigned research worktree denied writes to `FETCH_HEAD`. Rebuilt in a temporary checkout because the clean assigned manuscript clone is at `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` and its Git metadata is read-only. Preserved the pre-existing edits in the research `papers/r1` snapshot. Job submissions and sealed-partition reads were both zero.
