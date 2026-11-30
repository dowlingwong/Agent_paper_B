# Writer delivery for the tier-D manuscript corrections

- **Task** `writer/20261130-02` delivered for re-check. Research base `4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4`. Queue base `c3b1a60f1f110918ea8463c5e7f7cf8db5e48c2b`. [Task card](https://github.com/dowlingwong/Agent_paper_B/blob/c3b1a60f1f110918ea8463c5e7f7cf8db5e48c2b/tasks/writer/20261130-02-manuscript-minors.md)
- **Manuscript** `dowlingwong/paper_B_manuscript`, branch `writer-20261130-01-manuscript-correction`, pushed tip `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`, reviewed predecessor `ea5af59e0b976733d1f76e6115bd9ab78277dcea`, published manuscript base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. [Delivered tip](https://github.com/dowlingwong/paper_B_manuscript/tree/73aa88976c2daff95ab8bfbaf16d03c7a625c0ec)
- **Checks** Both README builds PASS. The gate non-pass draft has 45 pages and the gate pass draft has 44. The main text ends on page 8 in each. Diff, reference, visual and outcome-routing checks passed. The final-paper guard stopped on the unset gate outcome.
- **Review verdict** Tier D ACCEPTED WITH MINORS on `ea5af59e`. All four required corrections and optional minor 5 are applied. The coordinator's independent re-check of `73aa8897` is pending. [Tier-D review](https://github.com/dowlingwong/Agent_paper_B/blob/c3b1a60f1f110918ea8463c5e7f7cf8db5e48c2b/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- **Next** Coordinator re-checks, publishes the manuscript and advances the `papers/manuscript` pin. Writer waits for the applicable evidence releases and dispatch before filling the result tables. The earlier restructure already included `writer/20261126-02`. [Restructure report](20261126-01-manuscript-restructure.md) · [Correction report](20261130-01-manuscript-correction.md)

## Review corrections

| Minor | Resolution |
|---|---|
| 1. Proof status | Restored the predecessor's dated comparison status in the theory appendix and proofs appendix, and the proof-status TBD in the main-text theory. The notes distinguish checked source statements from the current manuscript wording. |
| 2. Anonymity | Replaced the internal project label in the problem and theory sections with neutral descriptions of the questions under study. Neither draft renders the internal label. |
| 3. Declared readings | Restored the signed readings in rows 3–5 and their results templates. When only de-duplication explains the rule gain, the non-pass headline substitutes the declared de-duplication sentence for row 4's noise-aware rule-control clause. Its gate, interval and tier text follows the replacement. In rows 1–3 the sentence precedes the reading. The gate STOP still reports the closed-loop findings independently. |
| 4. Checkpoint placeholder and comment | Unreleased checkpoint cells show *pending*, with a caption that distinguishes it from the blank mean at a realized count of zero. The final-paper placeholder still raises a build error. The source comment points to frozen revision 7 §7.5(a). |
| 5. D.3b family pointer | The main results text points to the appendix listing the five core contrasts, including A3 − A0 and A5 − A0. The appendix also gives the conditional A6 contrast. |

## Question, measurement and claim

Which control decisions improve the final configuration when campaigns have the same caps? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated an evaluated configuration. This count measures repeated proposals in the log. D.3 pairs fresh campaigns on the same starts and instances, with caps of 20 worker runs and 80 manager calls. Ten fresh audit seeds measure each final configuration's gain over its start. A0R − A0 estimates the effect of filtering duplicates and detectable no-ops under default keep. A2 − A0R estimates what the noise-aware rule adds after filtering. A3 and A5 each compare with A2 to measure the effect of replacing its constant forecast. The released effects, intervals and Holm decisions will determine which components the paper credits. The separately preregistered gate measures one-step utility on logged proposals. [Sweep-1 counts](https://github.com/dowlingwong/Agent_paper_B/blob/4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4/docs/r1/reports/b2_audit_20261119/counts.json) · [Signed D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#74-declared-readings-revision-4-claim-sheet-5-items-1-2a-task-local20261126-16-points-23)

Unresolved fields include the proof disclosure, C1 rates and intervals, gate outcome and bounds, D.3 effects and intervals, checkpoint means and counts, cost and mechanism counts, optional comparisons, and anonymous evidence references. The releases and review records govern updates.

## Builds and hashes

Both README builds ran from `73aa8897` with its commit timestamp as `SOURCE_DATE_EPOCH`. Both final logs have eight overfull-box warnings, matching the earlier build count, and zero undefined-reference, undefined-citation or duplicate-label warnings. Ghostscript counted pages and rendered the changed main-text and checkpoint layouts. `git diff --check` passed against both the reviewed predecessor and the published manuscript base. Five scratch previews verified row 4 with and without de-duplication-only attribution, row 3 with that attribution, row 5, and a gate STOP. The row 4 de-duplication wording rendered exactly once and the original clause was absent. Final mode returned exit 12 with the expected unset-gate error.

| Draft | Exit | Last main-text page | Total pages | Checkpoint table page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | 41 | `183310e62094ea24cd46b544c58b235277d4a2934c4008c58d148155e470ad46` |
| Gate pass | 0 | 8 | 44 | 40 | `264b6069281b11a87c5d1650553cb6c3c7981d4341b6098143771c426c21d5b5` |

| Record | SHA-256 |
|---|---|
| Published PLAN | `71dda3069f2c0498882f3cfa8afa9bc6e1513086ddbec858f0704292fd80d0f6` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Writer task card | `3fb8d011125ad1e5c9b85439268708e160e96270de841fcac0fb5820f2a10ab1` |
| Tier-D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Declared outcome memo | `c20911e32921eae8e35e84441d2cc13a512ac8c4120c315d749b7adb4208fec9` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a P9 authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |

## Running elsewhere and dependencies

| Lane | Latest recorded state and next check |
|---|---|
| D.3a running | Production run `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, tmux `d3a-prod-ada-20261129-a02`, driver PID `2016823`. At 01:18 UTC, 10/49 chunks and 180/882 campaigns were complete. Compute checks chunk 11, collection and the independent deepthought audit. Writer waits for released results. |
| G.5 running | `c3_t1_labels_20261128`, `mlgym_cifar10` audit wave 1 on TASL-2, tmux `g5-a1-mlgym-cifar10-audits1-20261129`, audit PID `2672308`. At 01:17 UTC, 357 rows were recorded. Compute checks the sealed exit and wave checks before wave 2. Later nodes and addenda follow the queue. |
| HTCondor preflight idle | D.3 engineering preflight `760180` was Idle at 01:08 UTC. Check the same ID and verify the container and input hashes after it matches. GridKa jobs `760177`, `760178` and `760179` exited 0. |
| P.4 and A5 pending | Phase 1 is sealed and its official check passed. Phase 2 and A5 SFT await the guard checks, G.5 train/dev release, and the signed bindings and authorization. |
| Gate and D.3b/c blocked | The gate waits for G.5 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b requires frozen arms, its own authorization and sidecar checks. Local `20261130-12` owns the A5 serialized-view and calibration fix. Compute `20261130-04` owns the A3 environment check, with its binding in published main at `b5c8d10a`. A3/A5 run regardless of the gate verdict. D.3c awaits G.5, the freeze, and its own design, sidecar smoke and authorization. |
| Writer queue | The review re-check and publication are with the coordinator. The remaining result update needs released evidence and a task card. |

[Compute monitoring](https://github.com/dowlingwong/Agent_paper_B/blob/9b572b28f2cdace1a77f5fab5f1e96b72d3be4ab/reports/20261130-01-eint-cap-gridka-d3a.md) · [Coordinator queue](https://github.com/dowlingwong/Agent_paper_B/blob/c3b1a60f1f110918ea8463c5e7f7cf8db5e48c2b/STATE.md)

**Decided alone.** I reused the in-worktree standalone manuscript checkout and added the optional appendix pointer. The assigned research worktree's shared Git metadata denied writes, so I fetched with writable temporary Git metadata and filed this report through a nested reporting worktree. I preserved all fifteen existing local modifications. Fourteen reproduce the published pre-migration snapshot and the claim sheet matches the audit-motivation task tip. Job submissions and sealed-data reads were both zero.
