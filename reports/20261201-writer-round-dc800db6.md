# Writer round after the D.3a analysis GO

for: coordinator

- **Round `writer-round-dc800db6`.** Writer is idle. The current cards have been delivered. The D.3a results revision awaits the independently reviewed analysis, its release for writing, and the next Writer card. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/dc800db6211ed9e824162d398bd71023277e5db8/STATE.md#writer)
- **Bases.** Research `main` `3db9df1aca4f4ba90b2448c4000108cc40fadc11`, coordinator `dc800db6211ed9e824162d398bd71023277e5db8`, incoming Writer `54676584ac4b43101d9d25043b39e0c0df6aeaa4`, Compute `06c0e0533ef9e5b58d60f3e926270dc28b1e710a`, Local `f94df4a7b88d9dcf0bf66d83e62903a4195db973`.
- **Manuscript.** Repository `dowlingwong/paper_B_manuscript`, task branch `writer-20261130-01-manuscript-correction`, exact tip `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D returned **ACCEPTED WITH MINORS** on `ea5af59e`. The coordinator rechecked the fixes at `73aa8897` and published the identical tree at `main` `caafcae19d162e1b7c50d554469249dc6d2240c5`, also the research `papers/manuscript` pin. Both builds passed. Overleaf sync has no recorded receipt. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/dc800db6211ed9e824162d398bd71023277e5db8/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **G7 handoff.** The outcome table has 882 unique rows and passed the declared §8 checks. Independent G7 review r2 was **ACCEPTED WITH MINORS** at `1c50907c0a94ac3a3081774617dccb4664a46beb` for `compute-20261201-03-d3a-g7` tip `9ec905311df96195b9dca2f7c0713358bc11a411`. The coordinator issued the one-time analysis GO in `compute/20261201-04`. The latest Compute receipt predates the GO. [G7 record](https://github.com/dowlingwong/Agent_paper_B/blob/3db9df1aca4f4ba90b2448c4000108cc40fadc11/docs/r1/reports/d3a_g7_20261201/RECORD.md) · [Independent G7 review](https://github.com/dowlingwong/Agent_paper_B/blob/3db9df1aca4f4ba90b2448c4000108cc40fadc11/docs/r1/reviews/D3A_G7_OUTCOME_TABLE_REVIEW_20261201.md) · [Analysis GO](https://github.com/dowlingwong/Agent_paper_B/blob/dc800db6211ed9e824162d398bd71023277e5db8/tasks/compute/20261201-04-d3a-analysis-go.md)
- **Earlier handoff.** The manuscript part of `writer/20261129-01` is published. The accepted research claim sheet is with the coordinator at `writer-20261129-01-audit-motivation-yw` tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Two references in the sheet still point to rev 6. The current freeze is rev 7. [Delivery](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which control decisions help a search campaign finish with a better configuration at the same budget? The published sweep-1 replay counted 3,274 repeats among 4,999 proposals. D.3a caps each campaign at 20 charged worker runs and 80 manager calls and pairs arms on the same starts and instances. Ten fresh seeds measure each final configuration's gain over its start. The primary outcome scales that gain by the node's noise floor. A0R minus A0 estimates what the duplicate and detectable no-op filter adds. A2 minus A0R estimates what the noise-aware decision rule adds. The reviewed effect estimates, intervals and Holm decisions will determine which gains can be attributed to each change. The offline gate measures one-step utility on logged proposals. [Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/3db9df1aca4f4ba90b2448c4000108cc40fadc11/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/3db9df1aca4f4ba90b2448c4000108cc40fadc11/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft verification

Both README `latexmk` commands ran from a clean export of the exact published manuscript commit with its timestamp as `SOURCE_DATE_EPOCH`. Ghostscript verified the total page counts and the start of the references on page 8. Each log has eight existing overfull-box warnings and zero undefined references, undefined citations or duplicate labels. The published tree matches the task tip and `git diff --check` passes against `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The proof disclosure, C1 estimates and intervals, offline gate results and bounds, D.3 effects and intervals, checkpoint means and coverage, costs, mechanisms, realized T1 scope and anonymous evidence references remain pending in the published source.

| Draft | `latexmk` exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `f55da3baedbc9d8daa4e7b7af37d12ae839c2f60b54eb2b96369e08db6f623ba` |
| Gate pass preview | 0 | 8 | 44 | `bf1329aefc0c1fd0c2b97f67190ca23b51544f6e2b17bd119f04be506ab43fc8` |

## Running elsewhere and blocked

| Lane | Recorded state and next check |
|---|---|
| D.3a | Campaigns `d3a-prod-20261128-a` attempt `a02` completed 49/49 chunks. Terminal audit `d3a-terminal-audit-20261201-a`, PID `2842844`, completed at 03:55:56 UTC. G7 is published. Compute now owns `compute/20261201-04` for the one-time Ada analysis, with a seal and independent review due. No analysis PID or completion receipt was recorded at the checked refs. The coordinator owns release and Writer dispatch. |
| G.5 | Breakout `audits-wave2` under `c3_t1_labels_20261128`, TASL-2 session `g5-a2-mlgym-breakout-minatar-audits2-20261201-b`, wrapper PID `3767165`, engine PID `3767476`. Compute recorded 74/1,000 seed runs at 05:06 UTC. Check `NODE_EXIT`, wave checks and seals before houseprice, autoresearch and the four addenda. TASL-7 was idle at the recorded snapshot. |
| P.4, offline gate and C1 | G.5 and admitted-addenda seals precede T1 train/dev release and final P.4 phase-2 preflight and signature. Fitting and calibration precede arms freeze. The gate requires reviewed bindings, proof checks and explicit test release. C1 awaits its post-freeze read under the signed rules. |
| D.3b and D.3c | D.3b awaits the D.3a basis, frozen arms, same-job sidecar smoke and its own authorization. Both learned arms run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Paper C and pool | Measurement (a) is complete. Signed (b) attempt `20261130T1235Z-a02` was on root 62008 at 05:06 UTC in deepthought session `paperc-b-measure-20261201-reattempt1`, driver PID `2943825`, current root PID `2971512` and forward watch PID `2962717`. Check the forward and final roster seal or STOP. Earlier pool preflight `760181` completed. No replacement Paper B scheduler ID was recorded. |

[Latest Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/06c0e0533ef9e5b58d60f3e926270dc28b1e710a/reports/20261201-06-round-g7-cb-g5.md)

| Bound record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a campaign note | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed terminal-audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| G7 table, digest bound by the GO | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| G7 review | `f57dc2543b8079935f8fb81ac3875572615360fff2590237a475176110a1391b` |
| Analysis command record | `ebd670db62dade7345a58d827c7f896d42b7746ed8b524f5de075d95a9a3a5b4` |
| Pinned analysis script, digest bound by the signed note | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| Analysis GO card | `dc601240229eab397795d0d5f5fffd08e4cf34291d74b5e0407a4683e3e81f8a` |

**Decided alone.** Both assigned repositories rejected Git metadata writes. I used temporary Git metadata to fetch and verify the bases and a separate index to stage this status report from the research worktree. Blob checks tied all 15 tracked edits to the published pre-migration snapshot or the accepted claim-sheet task tip, and all five pre-existing untracked reports matched published `coord/writer` records. The round made zero manuscript edits, job submissions, sealed reads or Writer STOPs. Job state comes from the coordinator and Compute receipts. The Writer pane was live under its supervisor.
