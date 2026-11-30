# Writer round at coordinator 1d4bf74a

- **Tasks** No Writer card is runnable. The published restructure includes `writer/20261126-02` in `writer/20261126-01`. The latest published manuscript card is `writer/20261130-02`. [Restructure delivery](20261126-01-manuscript-restructure.md) · [Tier-D corrections](20261130-02-manuscript-minors.md)
- **Bases** Research main `4f33f5f819b49c542454199cd8474594cfd12fab`, dispatch `1d4bf74affc0be41e49d0ccc6602b8aae4f3a3ee`, prior Writer report `0ba5bde913123d40f2455fa72dc415310752ecdc`. [Published PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/4f33f5f819b49c542454199cd8474594cfd12fab/docs/r1/PLAN.md#10-open-decisions) · [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/1d4bf74affc0be41e49d0ccc6602b8aae4f3a3ee/STATE.md)
- **Branch and review** Manuscript main and the research gitlink agree at `caafcae19d162e1b7c50d554469249dc6d2240c5`. Task branch `writer-20261130-01-manuscript-correction` delivered `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec` after an ACCEPTED WITH MINORS tier-D review at `ea5af59e`. The coordinator checked the fixes and published the manuscript. The manuscript portion of `writer/20261129-01` is included. Its independently ACCEPTED claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622` remains with the coordinator for publication. This round carries only a status report. [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/1d4bf74affc0be41e49d0ccc6602b8aae4f3a3ee/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)
- **Checks** Both draft builds passed and the main text ends on page 8. The gate non-pass preview has 45 pages and the gate pass preview has 44. The final-paper build stopped on the unset gate outcome as intended.
- **Next** Writer is idle pending a results card and its released evidence. The refreshed dispatch authorizes Compute to retry Paper C (a) on deepthought2 and adds no Writer task.

## Question, method, measured result and claim

Which decisions help a search finish with a better configuration under the same caps? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration the search had already evaluated. The count measures repetition in the recorded search and motivates a direct test of filtering repeats. D.3 compares fresh campaigns with paired starts and instances under caps of 20 charged worker runs and 80 manager calls. Ten fresh seeds measure how much the final configuration improves over its start. A0R versus A0 estimates the effect of filtering duplicates and detectable no-ops under the default keep rule. A2 versus A0R estimates what the noise-aware decision rule adds. A3 and A5 each compare with A2 to estimate what a learned forecast adds. The paired effects, intervals and declared Holm decisions will determine which improvements the paper can attribute to these changes. The offline gate separately tests whether learned forecasts improve one-step decisions on logged proposals. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/4f33f5f819b49c542454199cd8474594cfd12fab/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/4f33f5f819b49c542454199cd8474594cfd12fab/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

Placeholders remain for the C1 rates and intervals, gate verdict and bounds, D.3 effects and intervals, realized T1 scope, costs, mechanism counts, proof status and anonymous evidence references. The secondary `Y(w)` tables retain pending means and reached counts at 5, 10, 15 and 20 charged runs. Unreached campaigns contribute to `missing_w`.

## Builds and hashes

Both README builds ran from an archive of the published manuscript with the commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted pages and rendered page 8. The references start on page 8 in both previews, and the checkpoint tables still render the pending cells. Both final logs have eight inherited overfull boxes and no undefined-reference, undefined-citation or duplicate-label warnings. `git diff --check` passed against the manuscript merge's first parent. Final mode returned exit 12 with the expected unset-gate error.

| Draft | Exit | Last main-text page | Total | Checkpoint page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | 41 | `01f2f53fb0fea481886a74ac7e5f619d259d0e0b4ff427f49aa240b5ddb9bcf8` |
| Gate pass preview | 0 | 8 | 44 | 40 | `9e2a057af17cd50fee81f4a68478ff270055ef479b078ad4154b6f72c9a24f81` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Published G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted claim-sheet refresh | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Signed Paper C (a) retry note | `ea4a64564c756507417e2a21cf1f080ad7ce045fd6b2857f71b1c25ec0119e73` |
| Published Paper C (b) seed registry | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |

## Running elsewhere, idle and blocked

| Lane | Latest recorded state and next check |
|---|---|
| D.3a running on Ada | `d3a-prod-20261128-a`, attempt `a02`, card 7, last recorded driver PID `2016823`. The newer Compute task branch records 28/49 finalized chunks and 504/882 campaigns, with chunk 29 `A0__openml_ionosphere__r0` running. The terminal audit starts after chunk 49 seals, subject to the signed deepthought CPU checks. Compute files the G.6 CPU projection and the coordinator checks the window record under `compute/20261130-13`. Writer awaits audited release. |
| G.5 running on TASL-2 | `c3_t1_labels_20261128`, `mlgym_fmnist/campaigns-wave2/attempt-1`, tmux `g5-a2-mlgym-fmnist-campaigns2-20261130`, runner PID `3069291`. Wave 1 exited 0 and its seal verified. Check the wave-2 campaign exit, audit and seal before Breakout, then the remaining nodes and addenda before T1 train/dev release. |
| Idle or terminal | Writer is idle. The latest recorded project HTCondor view was empty. V100S engineering preflight `760181.0` completed PASS. P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. |
| P.4 phase 2, A5 and the gate blocked | `local/20261130-17` delivered its accepted data path at `66ae2c16ef74abb8751bb782b2a73af38c8fe025`; the coordinator must publish it and dispatch Compute's label-free Ada preflight. Phase 2 and A5 SFT need T1 train/dev release, reviewed bindings and authorization. The offline gate also needs proof checks, arms freeze and explicit test release. |
| D.3b and D.3c blocked | `local/20261130-16` is merged. D.3b needs the campaign-environment attestation, reviewed deployment checks, frozen arms, formal same-job smoke, D.3a basis and its own authorization. A3 and A5 run under either offline gate outcome. D.3c also needs G.5 and its own approved design, smoke and authorization. |
| Paper C (a) retry dispatched | The STOP from `20261130T0925Z-a01` stands and all 28 seal hashes verified. The reviewed retry runner and signed note are now on research main. `compute/20261130-14` owns the check for a clear deepthought2 window and the fresh `…-a02` launch receipt. The fetched Compute records give no a02 launch ID. |
| Paper C (b) awaiting dispatch checks | The seed registry is published. `compute/20261130-10` still needs the deepthought and Ada card 2 window receipt, the four single-thread settings and the launch ID. Deepthought is reserved for D.3a after the chunk-49 seal. The Compute task branch records the proposed window and its review corrections. |

[Compute STOP/runtime receipt](https://github.com/dowlingwong/Agent_paper_B/blob/e5f9df81d4faa1053ebd74fbe8ff8fa1fa772562/reports/20261130-14-paperc-a-stop-verify-dt2-runtime.md) · [Compute audit-window and running-job record](https://github.com/dowlingwong/Agent_paper_B/blob/609e8d3af42b231f2084c32b05163270644e0668/docs/r1/reports/d3a_audit_window_20261130/RECORD.md) · [Local phase-2 delivery](https://github.com/dowlingwong/Agent_paper_B/blob/40ae0dbbf131f98e6993f1997321c40709d9dbe0/reports/20261130-17-p4-phase2-data-path.md) · [Paper C (a) task](https://github.com/dowlingwong/Agent_paper_B/blob/1d4bf74affc0be41e49d0ccc6602b8aae4f3a3ee/tasks/compute/20261130-14-paperc-a02.md)

**Decided alone.** The linked research worktree denied writes to shared Git metadata. I fetched with writable temporary Git metadata and used a nested reporting worktree. I preserved all fifteen local edits. Fourteen match the published pre-migration snapshot and the claim sheet matches the accepted task tip. Job status comes from repository receipts. Writer submitted zero jobs and opened zero sealed partitions.
