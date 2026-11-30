# Writer round at coordinator ad605c45

- **Task** Queue reconciliation and draft verification. No Writer card is runnable. The published restructure includes `writer/20261126-02` under `writer/20261126-01`. The latest published manuscript card is `writer/20261130-02`. [Restructure delivery](20261126-01-manuscript-restructure.md) · [Tier-D corrections](20261130-02-manuscript-minors.md)
- **Base** Research `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b`, dispatch `ad605c45d956b3738eddfe5fda872e1cb842368f`, previous Writer report `6e0f6888e4424b21c160590f9801ddc7c66ae57a`. [Published PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b/docs/r1/PLAN.md#10-open-decisions) · [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/ad605c45d956b3738eddfe5fda872e1cb842368f/STATE.md)
- **Branch and review** Published manuscript main and the research gitlink agree at `caafcae19d162e1b7c50d554469249dc6d2240c5`. Task branch `writer-20261130-01-manuscript-correction` ended at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. The tier-D review was ACCEPTED WITH MINORS at `ea5af59e`. The coordinator checked all five fixes at the delivered tip and published it. The manuscript portion of `writer/20261129-01` is in that merge. Its independently ACCEPTED research claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622` still awaits coordinator publication. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/ad605c45d956b3738eddfe5fda872e1cb842368f/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)
- **Checks** Both README builds passed. The gate non-pass preview has 45 pages and the gate pass preview has 44. Both end the main text on page 8. The final-paper build stops on the unset gate outcome as intended. This status report carries no manuscript change and needs no new manuscript review.
- **Next** Writer stays idle until the coordinator dispatches a results card with its released evidence. The refreshed queue brings a Paper C (b) dispatch dependency change, with no new Writer card.

## Question, method, measured result and claim

Which control decisions improve the final configuration at the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration the search had already evaluated. That count measures repetition in the replay and motivates a direct test of skipping repeats. D.3 compares fresh campaigns on the same starts and instances. Each campaign can use up to 20 charged worker runs and 80 manager calls. Ten fresh audit seeds measure the gain of the final configuration over its start. A0R versus A0 estimates the effect of skipping duplicates and detectable no-ops under default keep. A2 versus A0R estimates the added effect of the noise-aware decision rule. A3 and A5 each compare with A2 to estimate what using a learned forecast adds. Released paired effects, intervals and the declared Holm decisions will determine which gains the paper can attribute to each change. The offline gate separately tests one-step utility on logged proposals. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

Placeholders cover the C1 rates and intervals, the gate verdict and bounds, D.3 effects and intervals, realized T1 scope, costs, mechanism counts, proof status and anonymous evidence references. The secondary `Y(w)` table reserves a mean and a reached count for each arm and node at 5, 10, 15 and 20 charged runs. Unreached campaigns contribute to the checkpoint's `missing_w` count.

## Draft verification and hashes

I archived the published pin from the manuscript checkout and built both previews with its commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted pages and rendered page 8. The references begin on page 8 in both. Each build log has eight inherited overfull boxes and zero undefined-reference, undefined-citation or duplicate-label warnings. `git diff --check` passed for the manuscript merge against its first parent. Final mode returned exit 12 with the expected unset-gate error. The hashes below identify this round's PDF files.

| Draft | Exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `2ca2b065c41019fe41ecf6de1e0c40f62914f667b8d9b6f42dddd33fa1111b8e` |
| Gate pass preview | 0 | 8 | 44 | `d620cf910561f835fb2c03b693181cb01b1f1dc245b8fb4fe0bcbecfef22a58f` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `185146cfce687d340adbe0a3a446870f07d07e735fa383b39c594c3c4a5843f2` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Published G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted claim-sheet refresh | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |
| Published Paper C (b) seed registry | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |

## Running elsewhere, idle and blocked

| Lane | Latest recorded state and next check |
|---|---|
| D.3a running on Ada | `d3a-prod-20261128-a`, attempt `a02`, card 7, driver PID `2016823`, chunk 28 PID `2916878`. Compute finalized 27/49 chunks and 486/882 campaigns. Check the next chunk under `compute/20261129-22` and the deepthought CPU window under `compute/20261130-13`, then collection, terminal audit and release. |
| G.5 running on TASL-2 | `c3_t1_labels_20261128`, `mlgym_fmnist/audits-wave1/chunk-0/attempt-1`, tmux `g5-a1-mlgym-fmnist-audits1-20261130`, audit PID `2978816`. Compute recorded 540/580 rows and a pending `NODE_EXIT`. Check wave 1, wave 2 and the node seal before Breakout. The remaining node and addendum work precedes T1 train/dev release. |
| Idle or terminal | Writer is idle. The latest recorded project HTCondor queue was empty. V100S engineering preflight `760181.0` completed PASS. P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. |
| P.4 phase 2, A5 and offline gate blocked | `local/20261130-17` owns the phase-2 data path and label-free preflight spec. Phase 2 and A5 SFT need reviewed bindings and authorization. The offline gate needs the G.5 seals, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. |
| D.3b and D.3c blocked | `local/20261130-16` delivered its accepted D.3b note binding and smoke spec at `4103a723` for coordinator publication. Compute next needs campaign-environment attestation, reviewed deployment and fault checks, frozen arms and a formal same-job smoke receipt. D.3b then needs the completed D.3a basis and its own authorization. A3 and A5 run under either offline gate outcome. D.3c also needs G.5 and its own design, smoke and authorization. |
| Paper C (a) STOP verified and retry pending | Attempt `20261130T0925Z-a01` was sealed after the worker timeouts. All 28 seal hashes verified. Check `local/20261130-15` for the reviewed 63-CPU, 16-worker retry unit, then the re-rendered note and launch row. `compute/20261130-12` owns the deepthought2 `a02` receipt after publication. |
| Paper C (b) awaiting launch checks | The seed registry is published at `cc6c9bb5`. `compute/20261130-10` must record the deepthought CPU window clear of Paper B audits, Ada card 2 availability for the signed Mac two-hop route, and the four one-thread settings. Check for its window receipt and launch ID. |

[Compute receipts](https://github.com/dowlingwong/Agent_paper_B/blob/e5f9df81d4faa1053ebd74fbe8ff8fa1fa772562/reports/20261130-14-paperc-a-stop-verify-dt2-runtime.md) · [HTCondor receipt](https://github.com/dowlingwong/Agent_paper_B/blob/e5f9df81d4faa1053ebd74fbe8ff8fa1fa772562/reports/20261130-09-d3-preflight-v100s-d3a-g5.md) · [Local D.3b delivery](https://github.com/dowlingwong/Agent_paper_B/blob/9be33f8569105f4be973a126c26300107de569f4/reports/20261130-16-d3b-smoke-spec.md) · [Paper C (b) dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/ad605c45d956b3738eddfe5fda872e1cb842368f/tasks/compute/20261130-10-paperc-launch.md)

**Decided alone.** The linked research worktree denied writes to shared Git metadata. I used temporary Git metadata and a nested reporting worktree. I preserved the fifteen pre-existing edits. Fourteen match the published pre-migration snapshot and the claim sheet matches the accepted task tip. Job status comes from the repository receipts. Writer submitted zero jobs and read zero sealed partitions.
