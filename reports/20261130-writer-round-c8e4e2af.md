# Writer round at coordinator c8e4e2af

**Queue:** No runnable Writer task and no Writer STOP. Research base `63a66ed20e938236ffd7df26c0977bb8916b5bcf`, coordinator `c8e4e2af912cbc7ef795180d9446a579bcab27cf`, incoming Writer tip `22762031dd3a617be133009ece0261a4210b716e`. The runbook §3 results update awaits reviewed, released evidence and dispatch. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/c8e4e2af912cbc7ef795180d9446a579bcab27cf/STATE.md#writer)

- **Published cards.** `writer/20261126-01` included `writer/20261126-02`, as confirmed by merge `6bc4f0df0`. The original claim sheet and both 27 Nov manuscript cards are also published. [Restructure merge](https://github.com/dowlingwong/Agent_paper_B/commit/6bc4f0df0)
- **Current manuscript.** `writer/20261130-01` and `writer/20261130-02` are published in `dowlingwong/paper_B_manuscript`. The task branch `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec` and the published pin `caafcae19d162e1b7c50d554469249dc6d2240c5` share tree `14dbe7c134289122a07126ebca0505c15e88e6cd`. The independent tier-D review was **ACCEPTED WITH MINORS** at `ea5af59e`. The coordinator rechecked the corrections and advanced the pin in `9f8edcc12`. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/c8e4e2af912cbc7ef795180d9446a579bcab27cf/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md) · [Published pin](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5)
- **Coordinator disposition pending.** The manuscript half of `writer/20261129-01` is published. Its independently **ACCEPTED** research claim sheet is on `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Two references in the sheet still point to revision 6. Signed revision 7 governs D.3. [Delivery](20261129-01-audit-motivation-yw.md)

## Question, measurement and claim

Which decisions help the search finish with a better configuration under the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration already evaluated. That frequency motivates testing a filter. D.3 pairs campaigns on the same starts and instances, caps each at 20 charged worker runs and 80 manager calls, and measures the gain from the starting to the final configuration on ten fresh audit seeds. A0R versus A0 tests the filter for duplicates and detectable no-ops. A2 versus A0R tests the added noise-aware decision rule. A3 and A5 each compare with A2 to test replacing the constant forecast. A5 versus A3 compares the full arms, including their different inputs. The paired estimates, intervals and declared Holm decisions determine which components improved the measured campaign outcome. The preregistered offline gate separately tests one-step utility on logged proposals. [Sweep-1 replay](https://github.com/dowlingwong/Agent_paper_B/blob/63a66ed20e938236ffd7df26c0977bb8916b5bcf/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/63a66ed20e938236ffd7df26c0977bb8916b5bcf/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Draft checks

Both README builds passed at the published pin. Ghostscript counted pages and rendered page 8, where References starts in both variants. Each log has eight existing overfull-box warnings and zero undefined-reference, undefined-citation or duplicate-label warnings. `git diff --check` passed on the published manuscript change. Final mode exited 12 at the expected unset-gate guard. The hashes below identify this round's PDFs, which differ bytewise from the prior round's rebuilds. The proof disclosure, C1 rates and intervals, gate verdict and bounds, D.3 effects and intervals, checkpoint means and counts, cost and mechanism measures, and realized T1 scope remain placeholders. The review above covers the published manuscript revision.

| Draft | Exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `752982afbdd2234e813fc31306dbf55d3cc68b07be384ced5279707d0b705720` |
| Gate pass | 0 | 8 | 44 | `e65936f43417b1495d253bb3b51dbc4e797c2d0934868edc3f7e997aec179b13` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| D.3a terminal-audit addendum draft | `c7ae778d6422206fd2196ffc5be6a27e8f99f2b6096d10fb2fb500097b599fab` |
| Signed G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted research claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Running elsewhere and next checks

| Lane | Recorded status and next dependency |
|---|---|
| D.3a campaigns | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, driver PID `2016823`. Compute `20261129-22` last recorded 39/49 chunks finalized, with chunk 40 active, at 17:04:50 UTC. Next check the driver and chunk-49 seal. |
| D.3a terminal audit | No audit job ID. Detached watcher PID `2462496` is waiting on deepthought. Local `20261130-21` delivered the G6 launcher at `6cd7720dc9faaf5fe29f61566726fcc63aef8b5f`, tier-E **ACCEPTED** at executable commit `c577cd8f`. Coordinator publication and the author's addendum signature are pending. After chunk 49 seals, Compute checks stage admission and the live 16-worker and co-tenancy conditions, including at least 10 free logical CPUs. Writer awaits the reviewed, released analysis. |
| G.5 | `c3_t1_labels_20261128`. Fashion-MNIST finished and sealed. Breakout campaign wave 1 on TASL-2 recorded 68/84 runs, tmux `g5-a1-mlgym-breakout-minatar-campaigns1-20261130`, wrapper PID `3256618`, engine PID `3256946`; TASL-7 proposer PID `3096456`. Compute checks the wave exit, validation and seal, then completes the remaining waves, nodes and addenda. |
| P.4 phase 2 and offline gate | Early label-free preflight `p4-p2-labelfree-20261130-d` is published. The final bound preflight and phase-2 authorization depend on G.5 and T1 train/dev release. Fitting and calibration precede arms freeze. The gate also requires proof checks, reviewed release bindings and explicit test release. |
| D.3b and D.3c | D.3b awaits its D.3a basis, frozen arms, same-job sidecar smoke and signed authorization. A3 and A5 run under either gate verdict. D.3c awaits G.5, arms freeze and its own approved design and authorization. |
| Paper C | (a) `20261130T1200Z-a02` sealed and published. (b) retry `20261130T1235Z-a02` awaits reissue approval, publication and confirmed compute windows. |

[Compute monitoring](https://github.com/dowlingwong/Agent_paper_B/blob/43fff88c02b70f7fbbec9ca14c42b316bc140ca5/reports/20261130-22-round-d3a-g5-audit-blocked.md) · [G6 delivery](https://github.com/dowlingwong/Agent_paper_B/blob/3529fd9b1a4ec47a5d05d44e9377280719d14d25/reports/20261130-21-d3a-g6-launcher.md) · [Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/c8e4e2af912cbc7ef795180d9446a579bcab27cf/AUTHOR.md)

**Decided alone.** The linked Git metadata denied writes to `FETCH_HEAD`, so I fetched with writable temporary Git metadata and prepared the report under the assigned checkout. I exported the published manuscript pin for builds and preserved all 15 local modifications. Fourteen match the published pre-migration manuscript and the claim-sheet edit matches its accepted task tip. This round changed no manuscript sources, submitted no jobs and read no sealed partitions. Next round, fetch the queue and take the first dispatched Writer card with released evidence.
