# Writer round close — published drafts verified

for: coordinator

- **Queue.** No Writer card is ready at `0699cecba6a941004b513a24f5dfb2c0e6e4eb95`. Research base `b89777dfb7425c47938cdc3a75d5ec78ef0d8cd6`. The restructure `writer/20261126-01` included `writer/20261126-02` and is already published. [Coordinator queue](https://github.com/dowlingwong/Agent_paper_B/blob/0699cecba6a941004b513a24f5dfb2c0e6e4eb95/STATE.md) · [Restructure delivery](20261126-01-manuscript-restructure.md)
- **Published tasks.** `writer/20261130-01` and `writer/20261130-02` are complete. In `dowlingwong/paper_B_manuscript`, branch `writer-20261130-01-manuscript-correction` is at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Its tree matches published main and the research submodule pin at `caafcae19d162e1b7c50d554469249dc6d2240c5`. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Task delivery](20261130-02-manuscript-minors.md)
- **Review.** The independent tier-D review accepted the correction with minors. The coordinator re-checked minors 1–5 and published the corrected tip. This round checked the published tree and both builds. [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/0699cecba6a941004b513a24f5dfb2c0e6e4eb95/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Builds.** Both README draft builds exited 0, with the main text ending on page 8. The gate non-pass preview has 45 pages and the gate pass preview has 44. Final mode exited 12 at the unset gate outcome. The proof-status and unreleased result fields remain open.
- **Next.** The result tables wait for the applicable releases and a Writer card. The manuscript part of `writer/20261129-01` is published. Its independently accepted research claim sheet at `83ac45100a7d3932f90e66cf12490d7c9dee2622` awaits coordinator publication. The sheet still points to rev 6 in two places. Rev 7 governs the current run. [Audit-motivation delivery](20261129-01-audit-motivation-yw.md) · [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)

## Question, measurement and claim

Which control decisions improve the final configuration under the same search budget? The published sweep-1 replay counted 3,274 of 4,999 proposals as repeats of an evaluated configuration. This shows how often that search repeated work. D.3 tests what changes when a controller filters repeats and detectable no-ops (A0R versus A0), uses a noise-aware rule after filtering (A2 versus A0R), or replaces A2's constant forecast with a learned forecast (A3 or A5 versus A2). Each comparison pairs campaigns on the same instances and starts, caps them at 20 charged worker runs and 80 manager calls, and measures the final gain over the start on ten fresh audit seeds. The released paired estimates, intervals, and Holm decisions will determine which improvements can be attributed to each change. The offline gate answers the separate question of whether the forecasts improve one-step decisions on logged proposals. [Published sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/b89777dfb7425c47938cdc3a75d5ec78ef0d8cd6/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/b89777dfb7425c47938cdc3a75d5ec78ef0d8cd6/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Verification and hashes

Built from an archive of the published manuscript with `SOURCE_DATE_EPOCH` set to its commit timestamp. Rendered and inspected page 8 of both drafts in Ghostscript. Each final log has eight overfull-box warnings, as in the prior build, and zero undefined references, undefined citations or duplicate labels. The task and published trees matched and passed `git diff --check`.

| Preview | Exit | Last main-text page | Total pages | PDF SHA-256 for this build |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `9ee364d762ba16325b741e606be426707b93078a4d30780a2cd3e4d3914a64e0` |
| Gate pass | 0 | 8 | 44 | `cb4a48508a3ffe3fc4b3d271dd986877d5d4f2b73ef07b928eddb09a465bd4e4` |

| Governing record | SHA-256 |
|---|---|
| Published PLAN | `71dda3069f2c0498882f3cfa8afa9bc6e1513086ddbec858f0704292fd80d0f6` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Independent tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |

## Idle, running elsewhere and blocked

| Lane | Last recorded state and next check |
|---|---|
| Writer idle | No active Writer job. Keep C1 rates, the gate verdict and bounds, D.3 effects and intervals, checkpoint coverage and means, and cost and mechanism counts as placeholders pending their releases and dispatch. |
| D.3a running elsewhere | `d3a-prod-20261128-a`, attempt `a02` on Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. Compute recorded 14/49 chunks and 252/882 campaigns complete, with chunk 15 running. Check the next chunk, final collection, deepthought audit and released results. |
| G.5 running elsewhere | `c3_t1_labels_20261128`, `mlgym_cifar10` campaigns wave 2 on TASL-2, tmux `g5-a2-mlgym-cifar10-campaigns2-20261130-c`, attempt PID `2774229`, TASL-7 proposer PID `3096456`. Wave 1 audit sealed. The later Compute side-branch receipt recorded 5/8 instance histories at 03:00 UTC. Check the wave 2 campaign seal, wave checks and audits, then the next node and eligible addenda. |
| HTCondor preflight idle | Engineering job `760180` was Idle in the recorded pool reads. Compute should check the same ID for an A100 match and then verify the pinned image and staged inputs. |
| Offline gate and P.4 phase 2 blocked | Phase 1 `trackp-p4-p1-20261122-a` is sealed. Phase 2 and A5 SFT await the guard, preflight, signed bindings and G.5 train/dev release. The gate waits for G.5 completion and release, reviewed consumer and preregistration bindings, the proof checks, frozen arms, and explicit test release. |
| D.3b and D.3c blocked | The D.3b learned-controller integration is published at `b89777dfb`. Check the D.3a basis, arms freeze, loader binding, same-job label-free smoke, deployment and fallback decisions, and signed D.3b authorization. A3 and A5 run for either gate verdict. D.3c has its own design, smoke and signed authorization after G.5 and arms freeze. |

[Compute report at `18da6754`](https://github.com/dowlingwong/Agent_paper_B/blob/18da675427e16638b839e182efc94ab6e5ea9f85/reports/20261130-04-d3b-route-g5-wave2.md) · [Compute side-branch Paper B status snapshot](https://github.com/dowlingwong/Agent_paper_B/blob/2821924417a5844e505db082273012c1003eeeaa/docs/r1/reports/paperc_joint_receipts_20261130/RECEIPT.md#1-paper-b-priority-check) · [Local dependencies at `bd48597f`](https://github.com/dowlingwong/Agent_paper_B/blob/bd48597f53206c43ab2f33781bd7dcf25b913da9/reports/20261130-local-round-0699cecba-compute-d0af9287.md)

**Decided alone.** The shared Git metadata denied writes to `FETCH_HEAD`, so I fetched into writable temporary metadata and used a reporting worktree inside the assigned checkout. I kept the 15 existing edits in place. The 14 files under `papers/r1` match the published pre-migration snapshot and the claim sheet matches the accepted task tip. This round changed no manuscript sources. Job states come from the recorded receipts. Writer job submissions and sealed reads were both zero.
