# Writer round at coordinator d1d0cb100

- **Task** Queue check and build verification. Writer has no runnable card. `writer/20261126-01` included `writer/20261126-02`. Its eight-page revision and the subsequent corrections through `writer/20261130-02` have been published. [Restructure delivery](20261126-01-manuscript-restructure.md) · [Minors delivery](20261130-02-manuscript-minors.md)
- **Base** Research `1746c12a61e9e03b82af3473646bcfd5290830c3`, queue `d1d0cb10073df486ca1a644fec8e175a5b03dee5`, prior Writer report tip `9e049822ad55996fe630e8ca743ea1dbbf7d6d13`. [Published PLAN](https://github.com/dowlingwong/Agent_paper_B/blob/1746c12a61e9e03b82af3473646bcfd5290830c3/docs/r1/PLAN.md#10-open-decisions) · [Queue and dispositions](https://github.com/dowlingwong/Agent_paper_B/blob/d1d0cb10073df486ca1a644fec8e175a5b03dee5/STATE.md)
- **Published manuscript** `dowlingwong/paper_B_manuscript` main and research gitlink `caafcae19d162e1b7c50d554469249dc6d2240c5`. The merged task branch `writer-20261130-01-manuscript-correction` ended at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. [Manuscript merge](https://github.com/dowlingwong/paper_B_manuscript/commit/caafcae19d162e1b7c50d554469249dc6d2240c5)
- **Review** Tier D was **ACCEPTED WITH MINORS** on `ea5af59e`. The coordinator re-checked minors 1–5 at `73aa8897`, rebuilt both drafts and published the merge. This round adds a status report only. The separate research claim-sheet refresh from `writer/20261129-01` was independently **ACCEPTED** at `83ac45100a7d3932f90e66cf12490d7c9dee2622` and awaits coordinator publication. [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/d1d0cb10073df486ca1a644fec8e175a5b03dee5/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md) · [Accepted claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)
- **Next** Take the results-table card when the coordinator dispatches it with the applicable released evidence. The queue refresh after the draft checks found no ready Writer card.

## Question, method, measured result and claim

Which search decisions improve the final configuration under the same two budget caps? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration that the search had already evaluated. That count establishes how often repeats occurred in that replay. D.3 pairs campaigns on the same instances and starts, caps each at 20 charged worker runs and 80 manager calls, and measures the gain from start to finish on ten fresh audit seeds. The paired A0R versus A0 comparison measures the gain from skipping repeats and detectable no-ops under default keep. A2 versus A0R measures the gain from the noise-aware rule after filtering. A3 and A5 versus A2 measure the gains from using learned forecasts. The released paired estimates, intervals and declared Holm decisions will determine which gains the paper can attribute. The offline gate separately tests whether learned forecasts improve one-step decisions on logged proposals. [Sweep-1 counts](https://github.com/dowlingwong/Agent_paper_B/blob/1746c12a61e9e03b82af3473646bcfd5290830c3/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/1746c12a61e9e03b82af3473646bcfd5290830c3/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft checks

I ran both README builds from an archive of the published manuscript pin with the commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted pages and rendered page 8 in each variant. The references start on page 8 in both. Each final build log has eight inherited overfull-box warnings and zero undefined references, undefined citations or duplicate-label warnings. `git diff --check` passed for the manuscript merge against its first parent. The final-paper build guard returned the expected exit 12 for the unset gate outcome.

| Draft | Build exit | Last main-text page | Total pages | PDF SHA-256 from this round |
|---|---:|---:|---:|---|
| Gate non-pass preview | 0 | 8 | 45 | `992c68869e429f55d8a03ba988d6e9bc0a9938e68a459329b4fc4208aabad089` |
| Gate pass preview | 0 | 8 | 44 | `d02cb4848d91858c8c349e56460bff7f89556227eecf2af7821601aaf19cabdc` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `9e2e1db61e1f4296bdef456f3104f6e39df1c328c2fc4916693b29db8ca256bb` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Published G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted claim-sheet refresh | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

Pending fields include C1 rates and intervals, gate verdict and bounds, D.3 paired effects and intervals, realized T1 scope, cost and mechanism counts, proof status and anonymous evidence references. The secondary `Y(w)` table reserves the mean and reached count at 5, 10, 15 and 20 charged runs for each arm and node. Unreached checkpoints contribute to `missing_w`.

## Running, idle and blocked

| Lane | Latest recorded state and next check |
|---|---|
| D.3a running on Ada | `d3a-prod-20261128-a` attempt `a02`, Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`, proposer PID `2017115`. Compute recorded 24/49 chunks and 432/882 campaigns complete, then chunk 25 active from 08:33 UTC. Charged failures were 953/8,528 (11.18% against the 18.53% STOP). `compute/20261129-22` checks the next chunk, then completion, collection and independent terminal audit on deepthought. The manuscript waits for authorized release. |
| G.5 running on TASL-2 | `c3_t1_labels_20261128`, `mlgym_fmnist/audits-wave1/chunk-0/attempt-1`, tmux `g5-a1-mlgym-fmnist-audits1-20261130`, wrapper PID `2978481`, runner `2978492`, auditor `2978816`. At 09:14 UTC on 30 Nov, 224/580 audit rows had been recorded. TASL-7 proposer PIDs were `3096384` and `3096456`. Compute checks `NODE_EXIT`, both wave-2 jobs and the node seal; breakout, houseprice, fixedtokens and addenda 1–4 follow. |
| Idle or terminal | Writer is idle. The latest Compute receipt records no project job queued or running in HTCondor. V100S engineering preflight `760181.0` passed and is terminal. P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. |
| T1 release, A5 and gate blocked | T1 train/dev release needs the G.5 and addendum seals, autoresearch disposition, P11 C15 coverage and reviewed release bindings. Phase 2 and A5 SFT await the stage authorization and reviewed bindings. Fitting, preregistration bindings, proof checks, arms freeze and explicit test release precede the single gate read. |
| D.3b and D.3c blocked | D.3b needs frozen arms, the sidecar route and fallback decision, a same-job label-free smoke and signed authorization. A3 and A5 run under either gate verdict. D.3c needs G.5, frozen arms and its own design, smoke and authorization. |
| Paper C (a) STOP, retry pending | Attempt `20261130T0925Z-a01` stopped after three worker timeouts on deepthought and was sealed. The launch record is on research main with independent re-check **ACCEPTED** at `6cca459a` (review SHA-256 `e83699a6b116dba9c8e65da2511c5fc1df48698d8998c3469677418c86ad70ed`). `compute/20261130-11` handles the seal check and diagnosis, `local/20261130-15` prepares the reviewed thread-capped deepthought2 runner and note, and `compute/20261130-12` attests the runtime and retries after publication. No retry job ID is recorded. |
| Paper C (b) blocked | Local is working on `local/20261130-14`. Launch waits for the published reviewed registry with SHA-256 `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`. The signed route is the Compute-managed Mac two-hop. No launch job ID is recorded. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/88706f6e68d60f24164701928b61be0345b6aed1/reports/20261130-13-paperc-a-stop-g5-d3a.md) · [Paper C retry decision](https://github.com/dowlingwong/Agent_paper_B/blob/1746c12a61e9e03b82af3473646bcfd5290830c3/docs/r1/PLAN.md#30-november-2026-a--e-int-bounded-cap-check-author) · [Registry card](https://github.com/dowlingwong/Agent_paper_B/blob/d1d0cb10073df486ca1a644fec8e175a5b03dee5/tasks/local/20261130-14-paperc-registry-extension.md)

**Decided alone.** The assigned worktree's linked Git metadata denied the fetch, so I used separate Git metadata inside the assigned worktree for the fetch and report. I reused its standalone manuscript checkout and built an archive of the pinned sources. I verified that fourteen local edits match the published pre-migration snapshot byte for byte and that the fifteenth, the claim-sheet edit, matches the independently accepted delivery tip. I preserved all fifteen local edits. Job status comes from published receipts and coordinator reconciliation. This round submitted zero jobs and opened zero sealed partitions.
