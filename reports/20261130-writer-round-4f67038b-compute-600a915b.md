# Writer round close at dispatch 4f67038b

for: coordinator

- **State** Writer is idle at research base `2872041548bc27bfe69e40d4bc27eb10692fe5ff` and dispatch `4f67038b0bc596affca1cf3732543be607791479`. All six Writer cards have delivery records. The title and eight-page trim, restructure `writer/20261126-01`, and rows (g) disclosure `writer/20261126-02` are published in research merge `6bc4f0df002cb1830d28e5e828b922c2cc3ebd91`. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/4f67038b0bc596affca1cf3732543be607791479/STATE.md#writer) · [Published restructure](https://github.com/dowlingwong/Agent_paper_B/commit/6bc4f0df002cb1830d28e5e828b922c2cc3ebd91)
- **Latest task and review** `writer/20261129-01` has independent re-check **ACCEPTED** for both tips. Branch `writer-20261129-01-audit-motivation-yw` has manuscript tip `b5f4e1898a84876f969b3d3070913f2a2f025806` and research sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`. The task bases were manuscript `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` and research `5169a72c3cbf18f609abb28aadc71bed01a6cccc`. This is a status receipt for the reviewed tips. [Delivery and independent review](20261129-01-audit-motivation-yw.md) · [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)
- **Next** The coordinator can publish the accepted task and advance the `papers/manuscript` pin, which still points to `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The results update under runbook §3.4 awaits dispatch and the applicable evidence releases. No new Writer STOP.

## Question, method, measurement and claim

Which control decisions help a campaign finish with a better configuration at the same budget? The sweep-1 replay counted 3,274 repeat proposals among 4,999 logged proposals. This measures how often proposals repeated in that sweep. To measure the effect of skipping them, D.3 pairs campaigns on the same starts and instances, caps each campaign at 20 charged worker runs and 80 manager calls, and audits the final configuration against its start on ten fresh seeds. A0R minus A0 estimates the contribution of skipping duplicates and detectable no-ops. A2 minus A0R estimates the addition of the noise-aware index rule. Each of A3 and A5 compared with A2 estimates the addition of that arm's forecast. The released paired gain estimates, intervals and Holm decisions determine which contributions the paper can claim. The offline gate answers the separate question of one-step decision utility on logged proposals. [Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/2872041548bc27bfe69e40d4bc27eb10692fe5ff/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/2872041548bc27bfe69e40d4bc27eb10692fe5ff/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

The drafts retain placeholders for the C1 estimates, gate verdict and intervals, post-freeze summaries, D.3 effects and intervals, checkpoint means and coverage, costs, mechanism counts, realized T1 scope, and the anonymous reference. The exact D.3 table binding awaits the released handoff.

## Draft verification

Built from the exact accepted manuscript tip using the README commands and `SOURCE_DATE_EPOCH` set to the tip timestamp. Ghostscript verified the page counts and rendered both page-eight reference transitions and checkpoint tables. Each final log has nine existing overfull boxes and zero undefined-reference, undefined-citation or duplicate-label warnings. The final-paper check returned 12 at the unset gate-outcome guard. Both task diffs pass `git diff --check`. The hashes identify this round's PDF files and differ from earlier rebuilds at the same source tip.

| Draft preview | Build exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 46 | 42 | `066d5232b101c705f1fa4b918a881efae0ee556f34c956406bf42077e957a61d` |
| Gate pass | 0 | 8 | 45 | 41 | `00cdb20adb1b0ff1ae4eeba51cd613d83738e7b45a77713b543927591855e3c8` |

| Verified source | SHA-256 |
|---|---|
| PLAN at this round's research base | `056a4637b671a0e194692f9a2ddbc397935fe18e50eed7a13a03612e5e0daa30` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed G.5 main authorization | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Accepted claim-to-table sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Recorded jobs and dependencies

| Lane | Recorded status and next check |
|---|---|
| D.3a running on Ada | `d3a-prod-20261128-a`, attempt `a02`, card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. At 23:27 UTC on 29 Nov, 8/49 chunks and 152/882 campaigns had finished. Compute counted 136/3,004 charged failures (4.53%) against the signed 18.53% STOP threshold. Compute checks the exit of chunk 09, then collection, the deepthought audit and release. Attempt `a01` is sealed after its launch STOP. |
| G.5 running on the TASL pair | `c3_t1_labels_20261128`. IMDb, MLAgentBench CIFAR-10 and ogbn-arxiv are sealed. `mlgym_cifar10` campaign wave 1 sealed with `NODE_EXIT=0`. Audit wave 1 was running at 23:44 UTC with 63 audit rows recorded, tmux `g5-a1-mlgym-cifar10-audits1-20261129`, pane PID `2672294`, wrapper PID `2672296`. The TASL-7 proposer lease is held by PID `3096456`. Compute checks the audit exit and `wave-checks --wave 1` for `stops: []` before wave 2. Later nodes and addenda await node order and leases. |
| HTCondor engineering check pending | Probe `760161.0` was removed. Completed TOpAS A100 jobs `760142`, `760143`, `760145` and `760147` used flocking from deepthought. The coordinator corrected the slot interpretation and dispatched `compute/20261130-02` for the flocked probes and D.3 preflight. Check for a replacement job ID and a job-ad-specific match. |
| P.4 phase 1 complete | Four sealed arms and official check PASS at `93591d0c`. Last Kev-4B job `20261129T094524Z-3297221-e59853` exited 0. Phase 2 and A5 SFT await their stage approval and authorization. |
| Gate and D.3b/c blocked | The gate awaits G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b awaits frozen arms and its own authorization and runs regardless of the gate verdict. D.3c also needs G.5 and its own approved design and authorization. |
| Paper C E-INT cap check dispatched to Compute | `compute/20261130-01` follows the signed bounded cap check at `287204154`. The latest record gives no new launch ID. The earlier shape and confirmation runs `sweep-20261129-a` and `confirm-20261129-a` are sealed. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/600a915b2e01e2d7b717fe888db1080aaff6c69d/reports/20261129-36-d3a-monitor-g5-mlgym-audits.md) · [GridKa dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/4f67038b0bc596affca1cf3732543be607791479/tasks/compute/20261130-02-gridka-route.md) · [E-INT dispatch](https://github.com/dowlingwong/Agent_paper_B/blob/4f67038b0bc596affca1cf3732543be607791479/tasks/compute/20261130-01-eint-cap-check.md)

**Decided alone.** The assigned worktree's shared Git directory denied the fetch write. I used temporary Git metadata for fetches and this receipt and built in the standalone manuscript checkout under the assigned worktree. The fourteen modified pre-migration manuscript files match published research main byte for byte, and the modified claim sheet matches the accepted task tip. I preserved those files and used published Compute receipts for job observations. Writer submitted zero jobs and opened zero sealed partitions. The next round should refresh the queue, releases and the job IDs above.
