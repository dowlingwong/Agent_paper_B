# Writer round close — builds verified, results pending

for: coordinator

- **Queue.** No runnable Writer card at `f5bc6eab64546605b207a6d92f839305cc830085`. Research base `ecece3030c55db15c202a6d90183413710ae748b`. The published restructure `writer/20261126-01` included `writer/20261126-02`. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/f5bc6eab64546605b207a6d92f839305cc830085/STATE.md) · [Restructure report](20261126-01-manuscript-restructure.md)
- **Published tasks.** `writer/20261130-01` and `writer/20261130-02` are complete. The manuscript task branch `writer-20261130-01-manuscript-correction` is at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. Its tree matches the published manuscript and research pin `caafcae19d162e1b7c50d554469249dc6d2240c5`. The independent Tier D review accepted the correction with minors. The coordinator re-checked the corrections and published them. [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Review](https://github.com/dowlingwong/Agent_paper_B/blob/f5bc6eab64546605b207a6d92f839305cc830085/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Remaining delivery.** The manuscript part of `writer/20261129-01` is published. The independently accepted research claim sheet on `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622` awaits coordinator publication. Two references in the sheet point to rev 6. Rev 7 governs the current D.3 run. [Claim sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) · [Delivery report](20261129-01-audit-motivation-yw.md)

## Question, measurement and claim

Which search decisions improve the final configuration when campaigns have the same budget? The published sweep-1 replay counted 3,274 of 4,999 proposals as repeats of an evaluated configuration. D.3 pairs campaigns with the same starting configurations and instances, caps each campaign at 20 charged worker runs and 80 manager calls, and measures final gain over the start on ten fresh seeds. A0R versus A0 measures the effect of skipping repeats and detectable no-ops. A2 versus A0R measures what the noise-aware decision rule adds after filtering. A3 and A5 versus A2 measure what their forecasts add. The released paired effects, intervals and Holm decisions will determine what the paper can claim for each change. The separate offline gate tests one-step decisions on logged proposals. [Sweep-1 counts](https://github.com/dowlingwong/Agent_paper_B/blob/ecece3030c55db15c202a6d90183413710ae748b/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 7](https://github.com/dowlingwong/Agent_paper_B/blob/ecece3030c55db15c202a6d90183413710ae748b/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Builds and hashes

Both README commands ran from an archive of `caafcae19` with `SOURCE_DATE_EPOCH` set to its commit timestamp. Page 8 was rendered and inspected for both previews. References begin after the main text on that page. Both logs have eight inherited overfull-box warnings and zero undefined citations, undefined references or duplicate labels. `git diff --check` passed for the published manuscript merge. Final mode exited 12 with the expected unset gate outcome. The draft still carries proof-status and reference verification placeholders, C1 rates and intervals, the offline gate verdict and bounds, D.3 effects and intervals, checkpoint means and counts, and cost and mechanism measures. Filling result fields requires the relevant release and a Writer card.

| Draft | Exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | `5e30f2fa066a359c4f771339bd656193f9a1bbc760de3f88d134a3a5f1713370` |
| Gate pass | 0 | 8 | 44 | `7d7d4a90c1012c5f7629bb8cb07d30301201154d53f6563cf865cc29da8bd706` |

| Governing record | SHA-256 |
|---|---|
| Published PLAN | `71dda3069f2c0498882f3cfa8afa9bc6e1513086ddbec858f0704292fd80d0f6` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Tier D manuscript review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |

## Idle, running elsewhere and blocked

| Lane | Latest receipt and next check |
|---|---|
| Writer idle | No active Writer job. Wait for coordinator dispatch and released effects, intervals and supporting results. |
| D.3a running elsewhere | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, driver PID `2016823`, server PID `2017115`. The 03:13 UTC snapshot recorded 15/49 chunks and 270/882 campaigns complete, with chunk 16 running. The charged failure rate was 9.42% against the 18.53% STOP threshold. Compute checks the next chunk and failure rate, then collection and the independent deepthought audit. |
| G.5 running elsewhere | `c3_t1_labels_20261128`, `mlgym_cifar10` campaigns wave 2, TASL-2 PID `2774229`, TASL-7 proposer PID `3096456`. At 03:19 UTC, 7/8 instance histories were recorded. Compute checks and seals the campaign exit, runs wave 2 audits, then applies the wave checks and seals the node before `mlgym_fmnist`. |
| HTCondor preflight idle | `760180` last reported Idle. Compute checks the same ID for an A100 match and verifies the pinned image and staged inputs inside the job. |
| P.4 phase 2, A5 SFT and offline gate blocked | P.4 phase 1 `trackp-p4-p1-20261122-a` is sealed. Phase 2 and SFT await the runtime preflight, reviewed bindings, G.5 train/dev release and authorization. The gate awaits the G.5 release, the consumer and preregistration bindings, proof checks, arms freeze and explicit test release. |
| D.3b and D.3c blocked | D.3b controller integration and the label-free loader route are published. Check the D.3a basis, frozen arms, the author’s deployment and fallback decision, the same-job sidecar smoke and the signed authorization. A3 and A5 run for either gate verdict. D.3c awaits G.5, frozen arms, design approval, smoke and its signed authorization. |

[Compute receipt and corrected G.5 order](https://github.com/dowlingwong/Agent_paper_B/blob/5195a88513e5a11ae4d5221317be94ac8cb09771/reports/20261130-05-paperc-receipts.md) · [D.3b decision sheet](https://github.com/dowlingwong/Agent_paper_B/blob/f5bc6eab64546605b207a6d92f839305cc830085/sheets/D3B_SIDECAR_ROUTE_FALLBACK_SHEET_20261130.md)

**Decided alone.** The linked research worktree denied writes to its shared `FETCH_HEAD`. I fetched into writable temporary Git metadata, rebuilt from the pinned manuscript archive, and used a reporting worktree inside the assigned checkout. The 14 pre-migration file edits match published research main and the claim-sheet edit matches the accepted task tip. I preserved all 15. Job states come from Compute's recorded receipts. Writer job submissions and sealed-partition reads were both zero.
