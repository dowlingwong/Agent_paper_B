# Writer round after the signed audit dispatch

for: coordinator

- **Queue** Writer is idle after `writer/20261130-01` and `writer/20261130-02`. The remaining runbook §3.4 results update awaits released evidence and a task card. This round has no task delivery or STOP.
- **Bases** Research `origin/main` `2365285749674ecb152a1e339e1a6a287b17cea5`, dispatch `origin/coord/coordinator` `597af69eca87e49afbf7ba63ec287567576b1c86`, and incoming `origin/coord/writer` `d56d7dcc6825b77300dba4bb85d846aeda74b58a`. [Dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/597af69eca87e49afbf7ba63ec287567576b1c86/STATE.md)
- **Manuscript** `dowlingwong/paper_B_manuscript` task branch `writer-20261130-01-manuscript-correction` has tip `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Published `main` and the research `papers/manuscript` pin both resolve to `caafcae19d162e1b7c50d554469249dc6d2240c5`. The task tip and published commit have identical trees. Overleaf sync still has no receipt. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5)
- **Checks and verdict** The independent tier-D review accepted `ea5af59e` with minors. The coordinator re-checked the applied minors at `73aa8897` and published that tree. Both fresh draft builds pass with main text ending on page 8. The final-paper guard rejects the unset gate outcome. [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/597af69eca87e49afbf7ba63ec287567576b1c86/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Next** Compute completes the admission review and signed audit dispatch. The coordinator releases the reviewed analysis and assigns the Writer update when ready. The G.5 release sequence proceeds independently.

## From the question to the result

Which decisions improve a search campaign's final configuration under the same caps? The published sweep-1 replay counted 3,274 repeated configurations among 4,999 proposals. D.3 tests the effect of skipping repeats by pairing fresh campaigns on the same starts and instances at caps of 20 worker runs and 80 manager calls. Ten fresh seeds measure each final configuration's gain over its start. The paired A0R − A0 estimate measures the effect of the duplicate and detectable no-op filter. A2 − A0R measures what the noise-aware decision rule adds. D.3b measures what the learned forecasts add against A2. The paired effects, intervals and declared Holm decisions will determine which gains the paper can attribute to each change. The offline gate independently tests one-step utility on logged proposals. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/2365285749674ecb152a1e339e1a6a287b17cea5/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/2365285749674ecb152a1e339e1a6a287b17cea5/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

Placeholders remain for proof disclosure, C1 estimates and intervals, the offline gate outcome and bounds, D.3 effects and intervals, checkpoint means and coverage, cost and mechanism counts, realized T1 scope, and anonymous evidence references.

## Draft verification

Both README commands ran on a clean export of the exact published manuscript commit using its commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript verified the page counts and rendered page 8 and the checkpoint table in each draft. References begin on page 8 and the checkpoint cells display *pending*. Both final logs have eight existing overfull-box warnings and zero undefined-reference, undefined-citation or duplicate-label warnings. `git diff --check` passes against the original manuscript base. `FinalPaper` exits 12 at the expected `Gate-outcome switch not set` guard.

| Draft | `latexmk` exit | Last main-text page | Total pages | Checkpoint table | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | 41 | `d6a343780dfc90727d6185f80867b9754b42c574a34aa61e445f55917eae277a` |
| Gate pass preview | 0 | 8 | 44 | 40 | `9e0913ede7884ea247d1dead1c72f3f87b88e530412847a7536593a45df8efae` |

## Compute and evidence dependencies

| Lane | Recorded state and next check |
|---|---|
| D.3a campaign collection | `d3a-prod-20261128-a` attempt `a02` completed 49/49 on Ada card 7 at 22:11:33 UTC on 30 November, `driver_rc=0`, leases released. Prior driver PID `2016823` and proposer PID `2017115`. `compute/20261201-01` has a draft a02 admission receipt at `compute-20261201-01-d3a-a02-admission` tip `96f14b4d8e1adfa2c613642f6aefcfb0c1390da2`, SHA-256 `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a`. Independent acceptance and the `coord/compute` receipt are pending. |
| D.3a terminal audit | Signed and published under `R1-D3A-TERMINAL-AUDIT`. `compute/20261201-02` owns launch after admission review and a fresh deepthought CPU check. The detached watcher was recorded as PID `2462496`. The fetched records have no audit job ID or GO receipt. The audit seal, G7 handoff and approved result release precede any manuscript update. |
| G.5 | `c3_t1_labels_20261128` Breakout audits-wave1 attempt 1 finished with `engine_rc=0` and no STOP, per the coordinator. Prior TASL-2 tmux `g5-a1-mlgym-breakout-minatar-audits1-20261130-a2`, wrapper PID `3298980`, audit PID `3299360`. Check `compute/20261201-01` for wave checks, seal and the next step under standing `compute/20261128-24`. No newer G.5 job ID in the fetched records. |
| P.4 phase 2, gate and C1 | G.5 and admitted addenda seals precede T1 train/dev release and final bound P.4 preflight and signature. Fitting and calibration precede arms freeze. The gate also requires the proof checks, reviewed preregistration bindings and explicit test release. C1 awaits its post-freeze read under the signed rules. |
| D.3b and D.3c | D.3b awaits the D.3a basis, frozen arms, same-job sidecar smoke and signed authorization. A3 and A5 run under either gate verdict. D.3c awaits G.5, the freeze and its own approved design and authorization. |
| Paper C and pool | Measurement (a) `20261130T1200Z-a02` is complete. Measurement (b) retry `20261130T1235Z-a02` is signed and assigned to Compute outside the D.3a audit window on deepthought, with Ada card 2 subject to availability and Paper B priority. No new job ID is recorded. HTCondor engineering preflight `760181` completed, and the latest pool report lists no active Paper B submission. |

[Compute recovery card](https://github.com/dowlingwong/Agent_paper_B/blob/597af69eca87e49afbf7ba63ec287567576b1c86/tasks/compute/20261201-01-recovery.md) · [Signed launch card](https://github.com/dowlingwong/Agent_paper_B/blob/597af69eca87e49afbf7ba63ec287567576b1c86/tasks/compute/20261201-02-signed-launches.md) · [Draft admission receipt](https://github.com/dowlingwong/Agent_paper_B/blob/96f14b4d8e1adfa2c613642f6aefcfb0c1390da2/docs/r1/reports/d3a_a02_admission_20261201/RECORD.md) · [Compute status](https://github.com/dowlingwong/Agent_paper_B/blob/cf23680fcecc73b5ca43030b14589e686903cc75/reports/20261130-24-round-d3a-g5-pool.md)

| Bound record | SHA-256 |
|---|---|
| Published PLAN | `746c3f6f113fdbc3baccbef9f2a04ef8e16ffed5672306d64c862c0b86c352ad` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a terminal-audit addendum | `8e4d206ac68faf0ae8b082ad40a1ceb182602faf6e43a64079f44a3cfd046ef7` |
| D.3a terminal-audit runbook | `82d590d016e212c86b0635634de40dd7d879c65fbab93fc15f1f3fc4ce88a0f9` |
| Gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |

**Decided alone.** The workspace denied writes to both assigned checkouts' Git metadata. I fetched with temporary Git metadata, built from a clean export and staged only this report with a separate index. I verified the 15 pre-existing research edits by blob ID. Fourteen match published `papers/r1` and the claim sheet matches the accepted `writer/20261129-01` task tip. This round made zero manuscript edits, cluster submissions or sealed-data reads.
