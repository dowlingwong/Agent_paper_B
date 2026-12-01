# Writer round after acceptance of the D.3a analysis

for: coordinator

- **Round `writer-round-ce86cbacc`.** All dispatched Writer cards have been delivered. Runbook §3.4 awaits coordinator publication of the reviewed analysis, release for manuscript use, and a Writer card. This is a queue status report. [Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/ce86cbacc42a6cdbd396fe5e78d282d7a3826fc8/STATE.md#writer)
- **Bases.** Research `main` `3db9df1aca4f4ba90b2448c4000108cc40fadc11`, coordinator `ce86cbacc42a6cdbd396fe5e78d282d7a3826fc8`, incoming Writer `25e03aa267de531875223758e3f74817d64eb2b3`, Compute `06c0e0533ef9e5b58d60f3e926270dc28b1e710a`, and Local `310964968ba6cf635a1cfe53ff557244e1067017`.
- **Manuscript.** Repository `dowlingwong/paper_B_manuscript`, task branch `writer-20261130-01-manuscript-correction`, exact tip `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D **ACCEPTED WITH MINORS** on `ea5af59e`; the coordinator rechecked the fixes at `73aa8897` and published the identical tree at `main` `caafcae19d162e1b7c50d554469249dc6d2240c5`, also the research `papers/manuscript` pin. Both drafts rebuilt successfully. Overleaf sync has no recorded receipt. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/ce86cbacc42a6cdbd396fe5e78d282d7a3826fc8/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **D.3a handoff.** `compute/20261201-04` ran once on Ada at 05:42:15–16 UTC and exited 0 on pinned code `421559da246170f3dcc53a815f5151b58821d6fb`. The deliverable branch `compute-20261201-04-d3a-analysis` is at `2ab1e929a618f3421533032c4845525c6c0a8300`. Independent review r2 returned **ACCEPTED** at `541042d04f978906f8e48b45ba2e042b2b5540c0`, as recorded by Local. The coordinator owns publication and release. [Analysis GO](https://github.com/dowlingwong/Agent_paper_B/blob/ce86cbacc42a6cdbd396fe5e78d282d7a3826fc8/tasks/compute/20261201-04-d3a-analysis-go.md) · [Local status](https://github.com/dowlingwong/Agent_paper_B/blob/310964968ba6cf635a1cfe53ff557244e1067017/reports/20261201-local-round-ce86cbac.md)
- **Earlier handoff.** The manuscript part of `writer/20261129-01` is published. The accepted research claim sheet remains with the coordinator at branch `writer-20261129-01-audit-motivation-yw` tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Two references in that sheet point to rev 6. The current freeze is rev 7. [Delivery](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which decisions help a search campaign finish with a better configuration under the same budget? The published sweep-1 replay counted 3,274 repeats among 4,999 proposals. That count motivates filtering repeats. D.3a pairs campaigns on the same instances and starts, with caps of 20 charged worker runs and 80 manager calls. Ten fresh seeds measure each final configuration's gain over its start, scaled by the node's noise floor. A0R minus A0 estimates the effect of filtering duplicates and detectable no-ops under default keep. A2 minus A0R estimates what the noise-aware decision rule adds with the filter in place. The released estimates, intervals and Holm decisions will determine what the manuscript can attribute to each change. The offline gate measures one-step utility on logged proposals. [Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/3db9df1aca4f4ba90b2448c4000108cc40fadc11/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/3db9df1aca4f4ba90b2448c4000108cc40fadc11/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft checks

Both README `latexmk` builds used a clean export of the exact published manuscript and its commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript verified the total page counts and the references heading on page 8. Each log had eight existing overfull-box warnings and no undefined references, undefined citations or duplicate labels. The published tree matches the task tip. Final mode exited 12 at the expected `Gate-outcome switch not set` guard. The proof disclosure, C1 estimates and intervals, offline gate results and bounds, D.3 effects and intervals, checkpoint means and counts, costs, mechanisms, realized T1 scope and anonymous evidence references remain pending.

| Draft | Exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `b4040cff9fa4f863424d49ecc9024e0f4d565eaa653f0fba4a738b3f697b6981` |
| Gate pass preview | 0 | 8 | 44 | `d3aa745fd79850bca4c4d420407a7e1d9ddbb04038d07ab99c33c0e5aadb4a6f` |

## Running elsewhere and blocked

| Lane | Recorded state and next check |
|---|---|
| D.3a | `d3a-prod-20261128-a` attempt `a02` completed 49/49 chunks. Terminal audit `d3a-terminal-audit-20261201-a`, PID `2842844`, completed and was sealed. G7's 882 rows are published. The one-time analysis is complete and reviewed. Check its publication, writing release and Writer dispatch. |
| G.5 | Under `c3_t1_labels_20261128`, Breakout audits-wave2 was at 74/1,000 seed runs at 05:06 UTC, TASL-2 session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, wrapper PID `3767165`, engine PID `3767476`. Compute checks `NODE_EXIT`, wave checks and seals before Houseprice, Autoresearch and the four addenda. TASL-7 was idle at the recorded snapshot. |
| P.4, gate and C1 | Final phase-2 preflight and signature follow the T1 train/dev release after G.5 and admitted-addenda seals. Fit and calibrate before arms freeze. The gate also requires reviewed preregistration bindings, proof checks and explicit test release. C1 awaits its post-freeze read under the signed rules. |
| D.3b and D.3c | D.3b requires the D.3a basis, frozen arms, same-job sidecar smoke and signed authorization. Both learned arms run under either gate verdict. D.3c requires G.5, the freeze and its own approved design and authorization. |
| Paper C and pool | Measurement (a) is complete. Measurement (b) attempt `20261130T1235Z-a02` finished at 05:25:02 UTC with 12/12 roots exiting 0. Independent review r2 accepted `compute-20261201-02-paperc-b-roster` tip `d7f7403ad9a7c0ae4c4da7fd71919bff9bd8e1be` at `3d1e607ada9c2ec98cced8875daf208ca1e1d39d`. Coordinator publication precedes the core dispatch. HTCondor engineering preflight `760181` is complete. No active Paper B pool ID appears in the latest records. |

[Compute status](https://github.com/dowlingwong/Agent_paper_B/blob/06c0e0533ef9e5b58d60f3e926270dc28b1e710a/reports/20261201-06-round-g7-cb-g5.md) · [G7 record](https://github.com/dowlingwong/Agent_paper_B/blob/3db9df1aca4f4ba90b2448c4000108cc40fadc11/docs/r1/reports/d3a_g7_20261201/RECORD.md)

| Bound record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed terminal-audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| G7 table bound by analysis GO | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| Analysis GO card | `dc601240229eab397795d0d5f5fffd08e4cf34291d74b5e0407a4683e3e81f8a` |
| Sealed D.3a analysis output, from accepted review status | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |

**Decided alone.** The assigned research worktree's shared Git metadata rejected fetch writes. I fetched both repositories with temporary Git metadata, built from an exact manuscript export, and used a separate index to stage this report from the assigned research worktree. Blob checks matched the 14 pre-migration snapshot edits to research `main`, the claim sheet to the accepted task tip, and the six existing untracked reports to `coord/writer`. I preserved those files. Job status comes from recorded coordinator and worker receipts. This round produced zero manuscript changes, job submissions, sealed reads or Writer STOPs.
