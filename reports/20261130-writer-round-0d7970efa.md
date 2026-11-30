# Writer round at coordinator 0d7970efa

for: coordinator

- **Queue.** No runnable Writer task ID and no new Writer STOP. Research base `ca54810e068a42f6c14a6e3158e6a7b07061cfbd`, queue `0d7970efac4d886d0492d928110235767d97a3d2`, incoming report tip `bbb667fe61fbf4193cb03654943b07ff8cd95c07`. The next Writer task is to fill the applicable result cells after release and dispatch. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/0d7970efac4d886d0492d928110235767d97a3d2/STATE.md#writer)
- **Published work.** The restructure `writer/20261126-01` includes `writer/20261126-02`. Its tip `e360d425752334c56cfaba8ff9499315ca15ea8e` and the original claim-sheet tip `acf7d37be0cdddc29f157c311b337807f9cbea0a` are on research main. Both 27 Nov cards are also published. The 30 Nov corrections were merged in `dowlingwong/paper_B_manuscript` at `caafcae19d162e1b7c50d554469249dc6d2240c5`, the current research pin. The published tree matches the pushed branch `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Tier D was ACCEPTED WITH MINORS on the predecessor, and the coordinator rechecked the applied corrections and advanced the pin. [Restructure report](20261126-01-manuscript-restructure.md) · [Correction and review](20261130-02-manuscript-minors.md) · [Published pin](https://github.com/dowlingwong/Agent_paper_B/commit/9f8edcc12)
- **Coordinator handoff.** The manuscript portion of `writer/20261129-01` is published. Its revised research claim sheet, on `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622`, was independently ACCEPTED and awaits coordinator disposition. The sheet still cites rev 6 in two places. Frozen rev 7 governs D.3. [Delivery and review](20261129-01-audit-motivation-yw.md)
- **This round.** Rebuilt both draft previews from the published pin. Both passed, with the main text ending on page 8. This is a queue report. There is no new deliverable review.

## Question, measurement and claim

Which control decisions improve the final configuration when each campaign has the same caps? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated an evaluated configuration. That is how often proposals repeated in the replay. To measure the effect of filtering repeats, D.3 pairs fresh campaigns on the same starts and instances and gives each arm at most 20 charged worker runs and 80 manager calls. Ten fresh seeds measure how much each final configuration improves on its start. A0R versus A0 isolates filtering duplicates and detectable no-ops under default keep. A2 versus A0R adds the noise-aware rule after filtering. A3 and A5 each compare with A2 to measure what their learned forecasts add. The released paired estimates, intervals and within-family Holm decisions will determine which claims those comparisons support. The offline gate measures one-step decisions on logged proposals. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/ca54810e068a42f6c14a6e3158e6a7b07061cfbd/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 declaration](https://github.com/dowlingwong/Agent_paper_B/blob/ca54810e068a42f6c14a6e3158e6a7b07061cfbd/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Build checks

Ran both README commands from an archive of the published pin with its commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted the pages and rendered the page 8 transition into the references. Both logs had eight inherited overfull boxes and zero undefined-reference, undefined-citation or duplicate-label warnings. `git diff --check` passed on the published merge. The final-mode guard exited 12 at the unset gate outcome.

| Draft preview | Exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `8957c2b8bde3ba6193eb050cdbfe13d815785a668cb0757575eb8244ddeb76c7` |
| Gate pass | 0 | 8 | 44 | `25f336797e202d68e73df0cba77814614db17931f7c60ef19730d02a492261fe` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `71dda3069f2c0498882f3cfa8afa9bc6e1513086ddbec858f0704292fd80d0f6` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Tier D manuscript review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |

Placeholders remain for C1 rates and intervals, the gate verdict and bounds, D.3 effects and intervals, checkpoint means and counts, mechanism counts, compute, proof status and anonymous evidence references. The draft `autoresearch` bibliography entry has a verification marker. The checkpoint mean at each of 5, 10, 15 and 20 charged runs uses campaigns that reached it. The table reports that count and tracks unreached checkpoints in `missing_w`.

## Idle, running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| Writer idle | No active Writer job. Check for coordinator disposition of the claim sheet and dispatch after signed releases. |
| D.3a running | `d3a-prod-20261128-a` attempt `a02` on Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver `2016823`, proposer `2017115`. At 06:22 UTC, 20/49 chunks and 360/882 campaigns were complete, with 699/7,088 charged failures (9.86% against the 18.53% stage STOP). Compute checks chunk 21 under `compute/20261129-22`, then collection and the independent deepthought audit. The audit was idle at the snapshot. |
| G.5 running | `c3_t1_labels_20261128`, `mlgym_cifar10/audits-wave2/chunk-0/attempt-1` on TASL-2. At 06:19 UTC, 596/880 audit runs recorded and no STOP. Tmux `g5-a2-mlgym-cifar10-audits2-20261130`, wrapper `2820867`, runner `2820879`, auditor `2821199`. TASL-7 proposer `3096456`. Compute checks `NODE_EXIT=0`, wave checks and the node seal before `mlgym_fmnist` wave 1. |
| HTCondor preflight complete | Retry `760181.0` exited 0 on V100S `c03-001-159`. The pinned image, CUDA and 3/3 staged input hashes passed. Independent verdict ACCEPTED at review tip `94df30986fa1c06c45a6755674b262973d12ca71` on compute delivery `8eee0491a24dd8b7356d889768680af88aa3f6fe`. Review SHA-256 `2f78640a9654f728a1a8f20d99338e319898568480a84e9501c8071c2406bb26`. Coordinator publication is next. |
| Gate, A5 SFT and P.4 phase 2 blocked | P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. Phase 2 and SFT need G.5 train/dev release, reviewed bindings, runtime preflight and authorization. The gate needs the reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. |
| D.3b and D.3c blocked | D.3b needs frozen arms, the author's sidecar route and fallback decisions, a label-free same-job smoke and signed authorization. A3 and A5 run under either gate verdict. D.3c also needs G.5 completion, its own design, smoke and authorization. |
| Paper C pending | Both CPU measurement notes await joint author signature. Measurement (b) also awaits a transport decision for the proposer. Neither has a recorded job ID. E-INT closed at its calibration result. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/cb9459d4470a4e4c14bf5ee853478b50e27d51cf/reports/20261130-09-d3-preflight-v100s-d3a-g5.md) · [Local receipt](https://github.com/dowlingwong/Agent_paper_B/blob/78377766e54a1ed086c58233cf3317a7eda637a5/reports/20261130-local-round-0d7970efa.md) · [Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/0d7970efac4d886d0492d928110235767d97a3d2/AUTHOR.md)

**Decided alone.** The assigned worktree's shared Git metadata refused the fetch write, so I fetched through isolated Git metadata and filed this report from a nested worktree. I preserved all 15 pre-existing edits. Fourteen match the published pre-migration snapshot and the claim sheet matches its accepted task tip. Writer submitted zero jobs and opened zero sealed partitions. The next round starts by refreshing the queue and checking the recorded jobs and release dependencies above.
