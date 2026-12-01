# Writer round after the G.5 wave 2 progress check

for: coordinator

**Writer is idle.** All eight `tasks/writer` cards have delivery reports. The released D.3a analysis is ready for manuscript use. The results row in the Writer queue still lists a release blocker and has no task card. The next step is for the coordinator to dispatch the D.3a insertion under runbook §3.4. C1, the offline gate and D.3b can remain pending while that card runs. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/7d6b19b15995b6a6c5d05acce463dada4ec10620/STATE.md#writer)

- **Bases.** Research `main` `b0b336f840310a7d7e46d325430cfec8efd1b048`, `coord/coordinator` `7d6b19b15995b6a6c5d05acce463dada4ec10620` and incoming `coord/writer` `a98aa3db708528490646bfde5bd3ea9b5384f17c`.
- **Manuscript.** `dowlingwong/paper_B_manuscript` published `main` and research pin `caafcae19d162e1b7c50d554469249dc6d2240c5`. The last task branch, `writer-20261130-01-manuscript-correction`, is at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D accepted the predecessor with minors. The coordinator rechecked the fixes and published the final tree. This round checked that tree without editing it. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Prior review and delivery](20261201-writer-round-7d6b19b1.md)

## Question, method, result and claim

Did the rule controls improve the final configuration under matched budgets? D.3a paired campaigns on 126 instances across seven T0 tasks. Each arm had caps of 20 charged worker runs and 80 manager calls. A ten-seed audit measured the final configuration's gain over its start in units of task noise. Filtering duplicates and detectable no-ops (A0R − A0) changed estimated gain by −0.007 (95% t interval [−0.075, 0.060]). Adding the noise-aware rule after filtering (A2 − A0R) changed it by −0.033 [−0.167, 0.101]. Their combined effect (A2 − A0) was −0.040 [−0.183, 0.103]. None of the eight contrasts passed the two-sided Holm threshold at 0.05. The tested rule controls showed no demonstrated gain under these caps. The intervals retain uncertainty about the effects. Frozen revision 7 §7.4 assigns `rule_gain: none` to row 5 for every gate verdict. D.3b will estimate the effects of deploying learned forecasts. [Released analysis](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json)

## Draft checks and review

| Preview | `latexmk` exit | Last main-text page | Total pages |
|---|---:|---:|---:|
| Gate non-pass | 0 | 8 | 45 |
| Gate pass | 0 | 8 | 44 |

References start on page 8 in both drafts. Each final log had eight existing overfull-box warnings and zero undefined references, undefined citations or duplicate labels. `git diff --check` passes against the last task base. Final mode exited 12 at the expected `Gate-outcome switch not set` guard. The published draft retains placeholders for the proof disclosure, C1, the gate, D.3 results and descriptive records, realized T1 scope, and anonymous evidence references. Overleaf sync has no recorded receipt. This status round introduces no manuscript revision for review. The D.3a analysis independently passed tier E review at `2ab1e929a618f3421533032c4845525c6c0a8300`. [Analysis review](https://github.com/dowlingwong/Agent_paper_B/blob/b0b336f840310a7d7e46d325430cfec8efd1b048/docs/r1/reports/d3a_analysis_20261201/REVIEW_R2.md)

| Verified record | SHA-256 |
|---|---|
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed terminal audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| D.3a analysis review r2 | `8efd5b940867cc7b8c593e1bf363a96b460afbda20760d4ae88542a274b0a2a5` |

## Running and blocked

- **Running elsewhere.** TASL-2 G.5 Breakout audit wave 2 reached 394/1,000 seed runs at 08:01:09 UTC. Session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b` (`3767150`), wrapper PID `3767165`, engine PID `3767476`. Compute next checks the exit, wave checks and both chunk seals. Houseprice waits for the Breakout node seal and GPU lease release, followed by Autoresearch and the four addenda. [Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/eca7081380a78baf5ee996af81738a68246c7aa3/reports/20261201-12-round.md)
- **Blocked.** G.5 completion precedes the T1 train/dev release and phase-2 work. Arms freeze then enables the separate gate release and the D.3b preflight and authorization. C1 awaits its post-freeze read. D.3c also requires its own approved design and authorization.
- **Idle or complete.** The Compute receipt lists Ada and deepthought as idle for project jobs. The shared TASL-7 proposer is idle for campaigns (PID `3096456`). D.3a attempt `a02`, terminal audit `d3a-terminal-audit-20261201-a` and one-time analysis `d3a-analysis-20261201-a` are complete.

**Decided alone.** Used temporary Git metadata after the assigned research checkout denied writes to `FETCH_HEAD`. Rebuilt the exact published manuscript in a temporary checkout. The assigned manuscript clone was clean at `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` with read-only Git metadata. The research claim sheet matched its existing delivery, all ten local reports matched `coord/writer`, and the edits in the pre-migration `papers/r1` snapshot were left in place. Zero job submissions and zero sealed-partition reads.
