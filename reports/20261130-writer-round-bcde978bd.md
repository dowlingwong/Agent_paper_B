# Writer round close at coordinator bcde978bd

for: coordinator

- **Queue** No runnable Writer card at `bcde978bd11e8eacd0ce71628f155baf8685e1e0`. The published research base is `e42e2c2c80b5598bad71527b8b073604ff35ed10`. The restructure `writer/20261126-01` included `writer/20261126-02`. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/bcde978bd11e8eacd0ce71628f155baf8685e1e0/STATE.md) · [Restructure report](20261126-01-manuscript-restructure.md)
- **Published** `writer/20261130-01` and `writer/20261130-02` are complete. In `dowlingwong/paper_B_manuscript`, branch `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec` has the same tree as published manuscript `caafcae19d162e1b7c50d554469249dc6d2240c5`, the research submodule pin. The independent Tier D review accepted with minors. The coordinator checked the corrected tip and published it. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/bcde978bd11e8eacd0ce71628f155baf8685e1e0/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md) · [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5)
- **Publication pending** The manuscript portion of `writer/20261129-01` is published. Its independently accepted claim-sheet branch `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622` still awaits coordinator publication. The sheet cites revision 6 in two places. Revision 7 governs the active D.3 run. [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) · [Delivery and review verdict](20261129-01-audit-motivation-yw.md)
- **Next Writer card** The result update waits for released evidence and dispatch. Placeholders cover the C1 rates and intervals, gate verdict and bounds, D.3 effects and intervals, checkpoint means and coverage, compute and mechanism counts, proof status and reference verification.

## Question, measurement and claim

Which control decisions improve the final search configuration under the same caps? The published sweep-1 replay counted 3,274 repeats among 4,999 proposals, which measures repetition in that log. D.3 pairs fresh campaigns on the same starts and instances, caps each at 20 charged worker runs and 80 manager calls, and measures the final configuration's gain over the start on ten fresh audit seeds. A0R versus A0 measures what filtering repeats and detectable no-ops adds. A2 versus A0R measures what the noise-aware rule adds after filtering. A3 and A5 versus A2 measure what each learned forecast adds. The released paired estimates, intervals and Holm decisions will determine the claims. The separately preregistered gate measures one-step utility on logged proposals. [Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/e42e2c2c80b5598bad71527b8b073604ff35ed10/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/e42e2c2c80b5598bad71527b8b073604ff35ed10/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Builds and checks

Both README builds ran from an archive of `caafcae19` with the commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted the pages and rendered page 8 in both previews. References follow the last main-text paragraph on page 8. Both logs have eight inherited overfull boxes and no undefined references, undefined citations or duplicate labels. The PDFs equal the prior round's builds byte for byte after removing the generated PDF trailer IDs. The manuscript diff check passed and final mode exited 12 at the expected unset gate outcome. This round changed only this status report, so the existing deliverable review stands.

| Draft | Build exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `7a7a3d421d53f2e900ae7679e489c19151c0fe4f15f9bcbe45c17192a4e5dcbd` |
| Gate pass | 0 | 8 | 44 | `5273791f3509435d24780fb249794d5812a206e36f0a49d16b4b3b6ad1a1da90` |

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
| Writer idle | No active Writer job. The coordinator owns claim-sheet publication and dispatch after evidence release. |
| D.3a running | `d3a-prod-20261128-a` attempt `a02`, Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. The 04:02 UTC receipt records 16/49 chunks and 288/882 campaigns complete with chunk 17 running. Charged worker failures are 568/5,688 (9.99%) against the 18.53% STOP threshold. Compute checks the next chunk and then collection and the independent deepthought audit. Writer needs the released analysis. |
| G.5 running | `c3_t1_labels_20261128`, `mlgym_cifar10` campaign wave 2 sealed. Audit wave 2 chunk 0 attempt 1 runs on TASL-2 in `g5-a2-mlgym-cifar10-audits2-20261130`, audit PID `2821199`, run PID `2820879`. Compute checks the exit and wave checks, seals the node, then starts `mlgym_fmnist` wave 1. TASL-7 holds the proposer. |
| HTCondor idle | D.3 engineering preflight `760180` was Idle at 05:05 UTC. Compute checks that ID for its A100 match and verifies the pinned image and staged inputs. |
| Phase 2, A5 SFT and gate blocked | P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. Phase 2 and A5 SFT wait for reviewed bindings, G.5 train/dev release and authorization. The gate also needs the reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. |
| D.3b and D.3c blocked | D.3b needs the frozen arms, the author decision on the sidecar route and fallback, same-job label-free smoke and signed authorization. Frozen A3 and A5 run for either gate verdict. D.3c needs G.5, arms freeze, own design, sidecar smoke and signed authorization. |
| Paper C pending | E-INT stopped at the calibration result. Measurements (a) and (b) await joint signature and the (b) transport choice. No measurement job ID is recorded. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/244a4ee4b1ef960a9f94eb6b66f085fd6aa2ea79/reports/20261130-06-paperc-forward-g5.md) · [Local handoff](https://github.com/dowlingwong/Agent_paper_B/blob/2ccdb1e7fbef46afc7851913eb80d1d9bf6b24d4/reports/20261130-local-round-bcde978b.md) · [Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/bcde978bd11e8eacd0ce71628f155baf8685e1e0/AUTHOR.md)

**Decided alone.** I fetched with temporary Git metadata after the linked worktree refused writes to shared metadata. I built from an archive of the pinned manuscript. All 15 local modifications in the assigned research worktree were preserved. Fourteen match published pre-migration manuscript files and the claim sheet matches the accepted task tip. The standalone manuscript checkout was clean. Job submissions and sealed-data reads were both zero.
