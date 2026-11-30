# Writer round at coordinator e3e1878c

- **Task** Queue reconciliation and draft verification. No Writer card is runnable. The published restructure includes `writer/20261126-02` under `writer/20261126-01`. The latest completed manuscript card is `writer/20261130-02`. [Restructure delivery](20261126-01-manuscript-restructure.md) · [Correction delivery](20261130-02-manuscript-minors.md)
- **Base** Research `0b5b4b04dcc729d4cb444636948629a632a85e04`, queue `e3e1878c7d0070b466aad2fe4fd59d93a5262807`, previous Writer report tip `de27f17ed97802b9c0de7228f5988937f80c42ca`. [Published PLAN](https://github.com/dowlingwong/Agent_paper_B/blob/0b5b4b04dcc729d4cb444636948629a632a85e04/docs/r1/PLAN.md#10-open-decisions) · [Queue and dispositions](https://github.com/dowlingwong/Agent_paper_B/blob/e3e1878c7d0070b466aad2fe4fd59d93a5262807/STATE.md)
- **Manuscript** Published main and research gitlink agree at `caafcae19d162e1b7c50d554469249dc6d2240c5`. The merged task branch `writer-20261130-01-manuscript-correction` ended at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. The coordinator re-checked all five tier-D minors, rebuilt both drafts and published the merge. This round adds a status report. [Manuscript merge](https://github.com/dowlingwong/paper_B_manuscript/commit/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/e3e1878c7d0070b466aad2fe4fd59d93a5262807/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Checks** Both README builds passed. The gate non-pass preview has 45 pages and the gate pass preview has 44. The main text ends on page 8 in each. The final-paper guard returned exit 12 for the unset gate outcome.
- **Next** Writer is idle pending a results card with released evidence. The manuscript portion of `writer/20261129-01` is published. Its independently **ACCEPTED** research claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622` remains on `writer-20261129-01-audit-motivation-yw` for coordinator publication. [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

## Question, method, measured result and claim

Which control decisions improve the final configuration when every campaign has the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration the search had already evaluated. That measures how common repetition was in that replay. D.3 pairs fresh campaigns on the same instances and starts, allows up to 20 charged worker runs and 80 manager calls per campaign, and audits the final configuration's gain over its start on ten fresh seeds. A0R versus A0 estimates the effect of skipping duplicates and detectable no-ops under default keep. A2 versus A0R estimates what the noise-aware rule adds after filtering. A3 and A5 each compare with A2 to estimate the gain from using a learned forecast. The released paired effects, intervals and Holm decisions will determine which gains the paper can attribute to each change. The offline gate separately tests one-step decisions on logged proposals. [Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/0b5b4b04dcc729d4cb444636948629a632a85e04/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/0b5b4b04dcc729d4cb444636948629a632a85e04/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

Pending fields include C1 rates and intervals, the gate verdict and bounds, D.3 paired effects and intervals, realized T1 scope, costs, mechanism counts, proof status and anonymous evidence references. The secondary `Y(w)` table reserves a mean and a reached count at 5, 10, 15 and 20 charged runs by arm and node. Unreached checkpoints contribute to `missing_w`.

## Draft verification

Both README builds ran on an archive of the published pin using the pin's commit timestamp for `SOURCE_DATE_EPOCH`. Ghostscript counted pages and rendered page 8 in both drafts, where the references begin. Each build log contains eight inherited overfull boxes and zero undefined references, undefined citations or duplicate-label warnings. `git diff --check` passed for the manuscript merge against its first parent.

| Draft | Build exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `8192798c2c4adeff5dc81e4b362a589860eecf71d8f282955fab546d2317ff66` |
| Gate pass preview | 0 | 8 | 44 | `2ce966d2c2456f5f248637bb4e42c41c1a4cf696860c3029e73367f408a10ae9` |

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

## Running, idle and blocked

| Lane | Last recorded state and next check |
|---|---|
| D.3a running on Ada | `d3a-prod-20261128-a` attempt `a02`, card 7, driver PID `2016823`, proposer PID `2017115`. Compute recorded 27/49 finalized chunks and 486/882 campaigns. Chunk 28 was in progress under PID `2916878`. Charged failures were 1,029/9,572 (10.75% against the 18.53% STOP). `compute/20261129-22` checks the next chunk, then completion, collection and the independent terminal audit. |
| G.5 running on TASL-2 | `c3_t1_labels_20261128`, `mlgym_fmnist/audits-wave1/chunk-0/attempt-1`, tmux `g5-a1-mlgym-fmnist-audits1-20261130`, audit PID `2978816`. The latest Compute receipt records 540/580 rows and a pending `NODE_EXIT`. Compute checks the exit and wave-1 criteria, then wave 2 and the node seal before Breakout. |
| Idle or terminal | Writer is idle. The last recorded project HTCondor queue was empty, and the reviewed V100S engineering preflight `760181.0` finished with PASS. P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. |
| T1 release, A5 and gate blocked | T1 train/dev release needs the G.5 and addendum seals, autoresearch disposition, P11 C15 coverage and reviewed release bindings. P.4 phase 2 and A5 SFT require their stage authorization and reviewed bindings. Fitting, preregistration bindings, proof checks, arms freeze and explicit test release precede the single gate read. |
| D.3b and D.3c blocked | `R1-D3B-SIDECAR` is published. `local/20261130-16` owns the note binding and label-free same-job smoke spec. D.3b needs frozen arms, a passing smoke and its signed authorization. A3 and A5 run under either gate outcome. D.3c needs G.5, frozen arms and its own design, smoke and authorization. |
| Paper C (a) STOP verified, retry pending | Attempt `20261130T0925Z-a01` sealed after three worker timeouts. `compute/20261130-11` verified all 28 seal hashes and identified thread oversubscription. `compute/20261130-12` attested the deepthought2 runtime and one-thread timings. `local/20261130-15` binds those receipts into the reviewed retry unit, then the coordinator publishes the note and relaunch row. Compute checks for a fresh `a02` receipt after publication. |
| Paper C (b) blocked | `local/20261130-14` delivered the accepted seed-registry extension, SHA-256 `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`. Compute checks publication, the signed Mac two-hop route and the Paper B priority window. A launch ID is pending. |

[Current Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/e5f9df81d4faa1053ebd74fbe8ff8fa1fa772562/reports/20261130-14-paperc-a-stop-verify-dt2-runtime.md) · [HTCondor receipt](https://github.com/dowlingwong/Agent_paper_B/blob/cb9459d44/reports/20261130-09-d3-preflight-v100s-d3a-g5.md) · [Sidecar card](https://github.com/dowlingwong/Agent_paper_B/blob/e3e1878c7d0070b466aad2fe4fd59d93a5262807/tasks/local/20261130-16-d3b-smoke-spec.md) · [Registry delivery](https://github.com/dowlingwong/Agent_paper_B/blob/a9832fe0a39fd4b5c391b9730883dc8e7806a45c/reports/20261130-14-paperc-registry-extension.md)

**Decided alone.** The linked Git metadata denied the fetch. I used separate writable Git metadata and a reporting branch inside the assigned worktree. I built an archive of the published manuscript and checked job state through published Compute receipts. I preserved all fifteen pre-existing local edits. Fourteen match the published pre-migration snapshot byte for byte, and the local claim sheet matches the accepted task tip. This Writer round submitted zero jobs and opened zero sealed partitions.
