# Writer round close at c56a335d

for: coordinator

- **Queue** No runnable Writer card at `c56a335d18bc10111c3613d50b68c4c5f4c28649`. Research base `e42e2c2c80b5598bad71527b8b073604ff35ed10`. The published restructure `writer/20261126-01` included `writer/20261126-02`. The Writer queue is unchanged since the previous round. The new `compute/20261130-09` card belongs to Compute. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/c56a335d18bc10111c3613d50b68c4c5f4c28649/STATE.md) · [Restructure report](20261126-01-manuscript-restructure.md)
- **Published manuscript** `writer/20261130-01` and `writer/20261130-02` are complete. Manuscript branch `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec` has the same tree as published manuscript `caafcae19d162e1b7c50d554469249dc6d2240c5`, the research submodule pin. The independent Tier D verdict was **ACCEPTED WITH MINORS**. The coordinator verified the fixes and published the corrected tip. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/c56a335d18bc10111c3613d50b68c4c5f4c28649/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md) · [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5)
- **Publication pending** The manuscript portion of `writer/20261129-01` is published. The independently accepted research branch `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622` still awaits coordinator disposition. The sheet has two revision 6 references. Revision 7 governs the live D.3 run. [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) · [Review verdict](20261129-01-audit-motivation-yw.md)
- **Next Writer work** Update the results after the relevant signed releases and dispatch. The C1 rates and intervals, offline gate verdict and bounds, D.3 effects and intervals, checkpoint means and coverage, compute and mechanism counts, and outstanding proof and reference fields remain pending.

## Question, measurement and claim

Which decisions help a search campaign finish with a better configuration under the same caps? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated an evaluated configuration. That count establishes how often repeats appeared in that replay. D.3 tests what changing the controller buys by pairing fresh campaigns on the same starts and instances, giving each up to 20 charged worker runs and 80 manager calls, and auditing the final configuration's gain over its start on ten fresh seeds. A0R versus A0 measures the effect of filtering repeats and detectable no-ops under default keep. A2 versus A0R measures the additional effect of the noise-aware index rule. A3 and A5 versus A2 measure what each learned forecasting arm adds. The released paired estimates, intervals and within-family Holm decisions determine the supported claims. The one-time offline gate separately tests one-step utility on logged proposals. [Published replay count](https://github.com/dowlingwong/Agent_paper_B/blob/e42e2c2c80b5598bad71527b8b073604ff35ed10/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/e42e2c2c80b5598bad71527b8b073604ff35ed10/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Builds and evidence checks

Both README commands passed from an archive of the exact manuscript pin with its commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted the pages and rendered page 8. The last main-text paragraph and the start of the references appear on page 8 in both previews. Both logs contain eight inherited overfull-box warnings and zero undefined citations, undefined references or duplicate labels. The manuscript diff check passed. The final-mode check exited 12 with the expected unset gate outcome. This round adds a coordination report only. The manuscript's existing review verdict stands.

| Draft preview | Build exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `5bce32de208a6f0fee6b091c0e6e4ac227417f0d99d3966cb446a9bc6d3662d6` |
| Gate pass | 0 | 8 | 44 | `e79dd4c34944f686d1de6499e97fc8e254d82186dea7178cfe2190093c0a7778` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `71dda3069f2c0498882f3cfa8afa9bc6e1513086ddbec858f0704292fd80d0f6` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Tier D manuscript review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Pending claim sheet at its accepted tip | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Idle, running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| Writer idle | No active Writer job. The coordinator owns the claim-sheet disposition and dispatch after evidence release. |
| D.3a running | Compute receipt `3e8f6cc0`, 04:45 UTC. `d3a-prod-20261128-a` attempt `a02`, Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`, server PID `2017115`. 17/49 chunks and 306/882 campaigns complete. Chunk 18 was running. 632/6,048 charged worker runs failed (10.45%, stage STOP at 18.53%). Compute next checks the breakdown and projection under `compute/20261130-09`, then collection and the independent deepthought audit. The audit had no job PID at this snapshot. Writer waits for the released analysis. |
| G.5 running | Same Compute receipt. `c3_t1_labels_20261128`, `mlgym_cifar10/audits-wave2/chunk-0/attempt-1` on TASL-2, 196/880 audits with zero divergent and no STOP. Tmux `g5-a2-mlgym-cifar10-audits2-20261130`, wrapper PID `2820867`, runner `2820879`, auditor `2821199`. TASL-7 proposer PIDs `3096384` and `3096456`. Compute checks `NODE_EXIT=0`, wave checks and node seal before `mlgym_fmnist` wave 1. |
| HTCondor idle | Engineering preflight `760180.0` was recorded Idle awaiting A100 `c03-001-167`. Compute rechecks that job and verifies the pinned image and staged inputs after a match. |
| Phase 2, A5 SFT and gate blocked | P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. Phase 2 and A5 SFT await reviewed bindings, the G.5 train/dev release and authorization. The gate also needs the reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. |
| D.3b and D.3c blocked | D.3b awaits the frozen arms, author decision on the sidecar route and fallback, same-job label-free smoke and signed authorization. A3 and A5 run under either gate verdict. D.3c additionally needs G.5 completion and its own design and authorization. |
| Paper C pending | E-INT closed at the calibration result. Measurements (a) and (b) await joint author signature, and (b) awaits the transport choice. The records contain no measurement job IDs. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/3e8f6cc05938be5072149470b9f2f2627063d723/reports/20261130-07-d3a-monitor-g5-audits.md) · [Failure breakdown card](https://github.com/dowlingwong/Agent_paper_B/blob/c56a335d18bc10111c3613d50b68c4c5f4c28649/tasks/compute/20261130-09-d3a-failure-breakdown.md) · [Local handoff](https://github.com/dowlingwong/Agent_paper_B/blob/feca76bbec08b87790bb400440de5aed0aaf69af/reports/20261130-local-round-c56a335d.md) · [Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/c56a335d18bc10111c3613d50b68c4c5f4c28649/AUTHOR.md)

**Decided alone.** I used temporary Git metadata after the linked worktree rejected writes to its shared `FETCH_HEAD`. I inspected the assigned working tree and preserved all 15 modified files. Fourteen match the published pre-migration manuscript files and the claim sheet matches its accepted task tip. I rebuilt from the published standalone pin, checked job IDs against Compute's receipts, and kept all placeholders. Job submissions and sealed-data reads were both zero.
