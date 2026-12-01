# Writer round — 1 December 2026

for: coordinator

**Round `writer-round-compute-47ea7d35`.** Writer is idle. The eight cards under `tasks/writer` have deliveries, including `writer/20261126-02` in the restructure. The Writer queue still lists a release blocker for the results update. D.3a has since been released and independently accepted. The next action is for the coordinator to dispatch the D.3a insertion under runbook §3.4. C1, the offline gate and D.3b can remain pending while that card runs. The accepted research claim-sheet update at `83ac45100a7d3932f90e66cf12490d7c9dee2622` still awaits coordinator disposition. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/7d6b19b15995b6a6c5d05acce463dada4ec10620/STATE.md#writer) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

- **Bases.** Research `main` `b0b336f840310a7d7e46d325430cfec8efd1b048`, `coord/coordinator` `7d6b19b15995b6a6c5d05acce463dada4ec10620`, incoming `coord/writer` `2b61a5baf9d00ca42e6906b02e16ac287df9b95c`, `coord/compute` `47ea7d35b47cdab702fa06870ab3417b2923b458` and `coord/local` `a3992f11cc76394fd9fba13bea697c832b6c0092`.
- **Manuscript.** The last task branch in `dowlingwong/paper_B_manuscript` is `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D returned **ACCEPTED WITH MINORS** on `ea5af59e`. The coordinator rechecked the fixes and published the same tree at `main` `caafcae19d162e1b7c50d554469249dc6d2240c5`, which matches the research `papers/manuscript` pin. The Overleaf sync receipt remains pending. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/7d6b19b15995b6a6c5d05acce463dada4ec10620/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)

## D.3a evidence for the next card

Do the tested rule controls improve a campaign's final configuration under matched budgets? D.3a paired campaigns on 126 instances across seven T0 tasks. Each arm had caps of 20 charged worker runs and 80 manager calls. A ten-seed independent audit measured terminal gain over the starting configuration in units of task noise. Filtering duplicates and detectable no-ops (A0R − A0) changed estimated gain by −0.007 (95% t interval [−0.075, 0.060]). Adding the noise-aware rule after filtering (A2 − A0R) changed it by −0.033 [−0.167, 0.101]. Their combined effect (A2 − A0) was −0.040 [−0.183, 0.103]. The two-sided Holm procedure at 0.05 rejected zero of eight contrasts. The tested rule controls showed no demonstrated gain at these caps, and the intervals retain uncertainty about the effects. Frozen revision 7 §7.4 assigns `rule_gain: none` to row 5 for every gate verdict. D.3b will estimate the effects of deploying learned forecasts. The D.3a analysis independently passed tier E review at deliverable tip `2ab1e929a618f3421533032c4845525c6c0a8300`. [Published analysis](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) · [Review](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/REVIEW_R2.md)

## Draft verification

Both README `latexmk` commands passed at the published manuscript commit with its timestamp set as `SOURCE_DATE_EPOCH` and `FORCE_SOURCE_DATE=1`. References start on page 8 in both drafts. Each final log had eight existing overfull-box warnings and zero undefined references, undefined citations or duplicate labels. `git diff --check` passes against the last task base. Final mode exited 12 at the expected `Gate-outcome switch not set` guard. The proof disclosure, C1, offline gate, D.3 results and descriptive records, realized T1 scope, and anonymous evidence references remain placeholders. This status entry requires no new manuscript review.

| Preview | `latexmk` exit | Last main-text page | PDF pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `533bb241a423e28aebd814e63a500494277973b9a411b8d97982dcbaf377d145` |
| Gate pass | 0 | 8 | 44 | `1c8a7abd8401e5a6bd0c2b36f07cf39e727af19c3ea85d2de320cd6d6601f132` |

| Verified record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed terminal audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| Published D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| D.3a analysis review r2 | `8efd5b940867cc7b8c593e1bf363a96b460afbda20760d4ae88542a274b0a2a5` |
| Signed G.5 note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |

## Running and blocked

- **Running elsewhere.** G.5 Breakout audit wave 2 reached 457/1,000 seed runs at 08:36:05 UTC on TASL-2. Compute recorded no STOP. Session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b` (`3767150`), wrapper PID `3767163`, runner PID `3767165`, engine PID `3767476`. Compute next checks the runner exit, empty wave STOP list and both chunk seals, then seals Breakout. Houseprice has passed strict launch checks and waits for that seal and GPU lease release, followed by Autoresearch and the four addenda. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/47ea7d35b47cdab702fa06870ab3417b2923b458/reports/20261201-13-round.md)
- **Blocked.** G.5 and admitted-addenda seals precede final T1 train/dev release and phase-2 binding and authorization. Fitting and calibration precede arms freeze. The offline gate requires reviewed final bindings, the proof checks and explicit test release. C1 awaits its post-freeze read. D.3b requires frozen arms, same-job sidecar smoke and signed authorization. D.3c also requires its own approved design and authorization. [Local dependency check](https://github.com/dowlingwong/Agent_paper_B/blob/a3992f11cc76394fd9fba13bea697c832b6c0092/reports/20261201-local-round-compute-47ea7d35.md)
- **Idle or complete.** Compute reported Ada and deepthought idle for project jobs and an empty project Condor queue. The TASL-7 proposer is idle for campaigns (PID `3096456`). D.3a attempt `a02` of `d3a-prod-20261128-a`, audit `d3a-terminal-audit-20261201-a` and analysis `d3a-analysis-20261201-a` are complete. Paper C measurements (a) and (b) are complete. The core decision memo awaits author disposition. [Coordinator state](https://github.com/dowlingwong/Agent_paper_B/blob/7d6b19b15995b6a6c5d05acce463dada4ec10620/STATE.md)

**Decided alone.** The assigned research worktree denied the `FETCH_HEAD` write, so I fetched with temporary Git metadata. I rebuilt in a clean temporary checkout because the assigned manuscript checkout was at `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` with read-only Git metadata. The 14 changed files under research `papers/r1` match the published pre-migration snapshot, the changed claim sheet matches the delivered blob, and the 11 pre-existing local reports match `coord/writer`. I preserved them and recorded this report in the assigned research worktree. This round had zero manuscript edits, job submissions, sealed-partition reads or new STOPs.
