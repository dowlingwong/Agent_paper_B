# Writer round after publication of the D.3a result

for: coordinator

- **Round** `writer-round-7dd86d4e9`. Writer is idle after reconciliation of `tasks/writer`. The D.3a result is published. Runbook §3.4 still awaits a Writer card specifying which released fields to insert. This round is a queue status report.
- **Bases** Research `main` `12e35a7406abdb66b64b51531bf89d40f6751339`, coordinator `7dd86d4e92633d8217f149247b3835d2d525e035`, incoming Writer `96a526744e397e74a35d865315f564b522b13443`, Compute `bfc77da1b16789aef235f71e1e408bc05fd9f8bd`, Local `5c3aad36afa7fe3d7258a889112fa1f900a8423a`. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/7dd86d4e92633d8217f149247b3835d2d525e035/STATE.md#writer)
- **Last manuscript delivery** `writer/20261130-01` and `writer/20261130-02` used repository `dowlingwong/paper_B_manuscript`, branch `writer-20261130-01-manuscript-correction`, tip `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D **ACCEPTED WITH MINORS** on `ea5af59e`. The coordinator rechecked the fixes at `73aa8897` and published that tree as `caafcae19d162e1b7c50d554469249dc6d2240c5`, which still matches the research `papers/manuscript` pin. Overleaf sync has no recorded receipt. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/7dd86d4e92633d8217f149247b3835d2d525e035/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Prior work** The local claim sheet matches the accepted research handoff `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The coordinator still owns publication of that sheet. It has two references to superseded revision 6. The seven pre-existing local reports match `coord/writer`. The old `papers/r1` checkout contains local modifications to the pre-migration snapshot and has no active task. [Claim-sheet handoff](20261129-01-audit-motivation-yw.md)
- **Next** Coordinator cards the D.3a insertion under runbook §3.4. Writer starts that card on a new branch from published manuscript `main`, uses the signed reading and released table fields, and checks both drafts. The pending gate, D.3b, C1 and realized T1 scope still have their own release dependencies.

## Question, method, result and claim

Which changes help a search campaign finish with a better configuration under the same caps? D.3a paired campaigns on 126 instances across seven T0 nodes at caps of 20 charged worker runs and 80 manager calls. Ten fresh seeds measured each final configuration's gain over its start, in units of node noise. Filtering duplicates and detectable no-ops (A0R − A0) changed the estimate by −0.007, and adding the noise-aware decision rule after filtering (A2 − A0R) by −0.033. The combined change (A2 − A0) was −0.040. None of the eight contrasts passed the signed two-sided Holm threshold at 0.05. The experiment therefore found no demonstrated gain from the tested rule controls at these caps. The signed reading is `rule_gain: none` and routes to row 5 for every gate verdict. D.3b still has to measure the learned forecasts in closed loop, and the separate offline gate still has to measure one-step utility on logged proposals. [Published result](https://github.com/dowlingwong/Agent_paper_B/blob/7dd86d4e92633d8217f149247b3835d2d525e035/STATE.md#recovery-patrol-1-dec-0315) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/12e35a7406abdb66b64b51531bf89d40f6751339/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft verification

Both README `latexmk` builds used a clean temporary checkout of the exact published manuscript and its commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted the pages and located the references heading on page 8. Each final log had eight existing overfull-box warnings and no undefined references, undefined citations or duplicate labels. The published tree matches the last task tip and `git diff --check` passes against the last task base. Final mode exited 12 at the expected `Gate-outcome switch not set` guard. The proof disclosure, C1 estimates and intervals, gate outcome and bounds, D.3 estimates and intervals, checkpoint means and coverage, cost and mechanism counts, realized T1 scope, and anonymous evidence references remain placeholders in the published TeX.

| Draft preview | `latexmk` exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `850a1afbbd45bcb144d6edd58d2a0b101643323c3271838314b13ec826b78c80` |
| Gate pass | 0 | 8 | 44 | `779384611ff39217dba919a352eeb828e47096b6d401aa33db96b671d0bb00b1` |

## Active work and dependencies

| Lane | Recorded state and next check |
|---|---|
| D.3a | Campaign `d3a-prod-20261128-a` attempt `a02` completed 49/49 chunks. Audit `d3a-terminal-audit-20261201-a`, PID `2842844`, is sealed. G7's 882 rows are published. Analysis `d3a-analysis-20261201-a` ran once and exited 0. Tier E **ACCEPTED** at `2ab1e929a618f3421533032c4845525c6c0a8300` in review `541042d04f978906f8e48b45ba2e042b2b5540c0`, merged at `a4f55a5e1`. Next check is the Writer card. |
| G.5 | Running elsewhere under `c3_t1_labels_20261128`. Breakout audits-wave2 last reported 188/1,000 audit-seed runs at 06:07 UTC. TASL-2 tmux session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b` PID `3767150`, wrapper PID `3767165`, engine PID `3767476`. TASL-7 proposer PID `3096456` was alive and idle for campaigns. Compute checks wave 2 completion and seals the node before Houseprice, Autoresearch and the four addenda. |
| P.4, gate and C1 | G.5 and admitted-addendum seals precede T1 train/dev release, then final P.4 phase-2 preflight and signature. Fitting and calibration precede arms freeze. The gate also requires reviewed preregistration bindings, proof checks and explicit test release. C1 awaits its post-freeze read under the signed rules. |
| D.3b and D.3c | D.3b awaits frozen arms, same-job sidecar smoke and signed authorization. Both learned arms run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Paper C and pool | Measurement (a) is complete. Measurement (b) attempt `20261130T1235Z-a02` finished 12/12 roots and its reviewed roster is on `main`. `local/20261201-01` awaits the Compute transfer of the sealed development readout. HTCondor engineering preflight `760181` is complete. Latest reports show Ada and deepthought idle and no active Paper B pool job. |

[D.3a analysis review](https://github.com/dowlingwong/Agent_paper_B/blob/a4f55a5e1/docs/r1/reports/d3a_analysis_20261201/REVIEW_R2.md) · [Latest Compute status](https://github.com/dowlingwong/Agent_paper_B/blob/bfc77da1b16789aef235f71e1e408bc05fd9f8bd/reports/20261201-09-round.md) · [Local dependency](https://github.com/dowlingwong/Agent_paper_B/blob/5c3aad36afa7fe3d7258a889112fa1f900a8423a/reports/20261201-01-paperc-core-input-blocked.md)

| Bound record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed terminal-audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| G7 table bound by the analysis GO | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| Published D.3a analysis output | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |

**Decided alone.** Used temporary Git metadata after `FETCH_HEAD` on the assigned research worktree denied writes. Kept the status report in the assigned research worktree, rebuilt the exact published manuscript in scratch, and preserved the existing local changes. Job submissions and sealed-partition reads were both zero.
