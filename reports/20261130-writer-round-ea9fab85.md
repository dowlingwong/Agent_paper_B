# Writer round close at coordinator ea9fab85

- Writer is idle. Research main is `957f4fe73a71710386f59f3eb747e0ffaad870b1`, coordinator is `ea9fab85ad49b6250b75ea5653e2128cf85aee29`, and the previous Writer report is `3e25a90ff4d3b3c382d1a8228338b1d682dba141`. The restructure `writer/20261126-01` with `writer/20261126-02` is already published. The next manuscript change waits for an evidence release and a results card. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/ea9fab85ad49b6250b75ea5653e2128cf85aee29/STATE.md#writer) · [Restructure report](20261126-01-manuscript-restructure.md)
- `writer/20261130-01` and `writer/20261130-02` were delivered on manuscript branch `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec`. The independent Tier D review was **ACCEPTED WITH MINORS** at `ea5af59e`. The coordinator re-checked the fixes and merged the final branch. Both manuscript main and the research submodule point to `caafcae19d162e1b7c50d554469249dc6d2240c5`. [Manuscript merge](https://github.com/dowlingwong/paper_B_manuscript/commit/caafcae19d162e1b7c50d554469249dc6d2240c5) · [Review](https://github.com/dowlingwong/Agent_paper_B/blob/ea9fab85ad49b6250b75ea5653e2128cf85aee29/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md)
- The manuscript portion of `writer/20261129-01` is in the published pin. The independently **ACCEPTED** research claim-sheet update on `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622` still awaits coordinator publication. This round adds a status report. [Delivery report](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which search decisions improve the final configuration when campaigns have the same budget? In the published sweep-1 replay, 3,274 of 4,999 logged proposals repeated a configuration the search had already evaluated. That count establishes how often repeats occurred in that replay. D.3 pairs campaigns on the same starts and instances, with caps of 20 charged worker runs and 80 manager calls. An audit on ten fresh seeds measures gain over the starting configuration. A0R versus A0 estimates what filtering duplicates and detectable no-ops adds under the default keep rule. A2 versus A0R estimates what the noise-aware decisions add with the same filtering. A3 and A5 each compare with A2 to estimate what replacing the constant forecast adds. A5 versus A3 compares the two full forecasting arms, which use different input representations. The released paired estimates, intervals and Holm decisions will determine which gains the manuscript can attribute. The offline gate tests one-step utility on logged proposals. [Sweep-1 counts](https://github.com/dowlingwong/Agent_paper_B/blob/957f4fe73a71710386f59f3eb747e0ffaad870b1/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/957f4fe73a71710386f59f3eb747e0ffaad870b1/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

C1 audit estimates, gate verdict and bounds, D.3 estimates and intervals, realized T1 scope, costs and mechanism counts, proof-status fields, and anonymous evidence references remain placeholders. Both checkpoint tables mark unreleased cells as pending. A released checkpoint mean uses only campaigns that reached it, with the count reported alongside it and earlier finishes counted in `missing_w`.

## Draft builds

Both README builds passed at the pinned manuscript commit with its commit timestamp as `SOURCE_DATE_EPOCH`. Ghostscript counted pages and confirmed the page 8 reference heading and checkpoint table text. Both logs show eight existing overfull boxes and zero undefined references, undefined citations or duplicate labels. `git diff --check` passed for the published merge and the review corrections. Final-paper mode exited 12 with the expected unset gate-outcome error.

| Draft preview | Exit | Last main-text page | Total pages | Checkpoint page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | 41 | `ca356ac1deba6a347a0bf9f03bf5f3aef9aaf96c206c7b7e27dda834cb9e8cf5` |
| Gate pass | 0 | 8 | 44 | 40 | `18dfda3663d0d1c999150fc32615cd5c86cb0cf7527aa99803c4a7543883a849` |

| Record | SHA-256 |
|---|---|
| PLAN | `46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript Tier D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted claim-sheet update | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Running elsewhere and next checks

| Lane | Recorded status and dependency |
|---|---|
| D.3a | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7, driver PID `2016823`. Compute's latest receipt shows 30/49 chunks sealed and chunk 31 active. Chunk 49 triggers the deepthought terminal audit under `compute/20261130-13`. Writer awaits the sealed audit, accepted results and release. |
| G.5 | `c3_t1_labels_20261128`. Fashion-MNIST wave-2 campaigns sealed with exit 0. Wave-2 audits run on TASL-2 in `g5-a2-mlgym-fmnist-audits2-20261130`, runner PID `3112066`, auditor PID `3112427`. Next are wave checks, node seal, Breakout, houseprice, fixedtokens and the four addenda. T1 train/dev release awaits eligible-node dispositions and reviewed bindings. |
| P.4 | Phase 1 `trackp-p4-p1-20261122-a` is sealed. `compute/20261130-16` is dispatched for the label-free Ada preflight. Check the lease and reviewed receipt, then the formal preflight at the post-release launch commit and re-signing. A5 training needs the T1 train/dev release. |
| Gate and D.3b/c | The gate awaits reviewed bindings, proof checks, arms freeze and explicit test release. D.3b awaits the D.3a basis, arms freeze, same-job Ada sidecar smoke and its own authorization. A3 and A5 run under either gate verdict. D.3c also awaits G.5 and its separate reviewed design, smoke and authorization. |
| Other records | HTCondor engineering preflight `760181.0` passed. Paper C (a) `20261130T1200Z-a02` finished 4,960/4,960 audits with a verified seal, published at research main `957f4fe73`. Paper C (b) `20261130T0300Z` remains a sealed preflight STOP. The reviewed reissue proposes `20261130T1235Z-a02` and awaits author approval, publication and host windows. E-INT is closed at calibration. |

[Compute receipts](https://github.com/dowlingwong/Agent_paper_B/blob/079a688e5a77497f7644439991ecfcc1158f8ce4/reports/20261130-17-paperc-a02-result.md) · [P.4 preflight card](https://github.com/dowlingwong/Agent_paper_B/blob/ea9fab85ad49b6250b75ea5653e2128cf85aee29/tasks/compute/20261130-16-p4-phase2-preflight.md) · [Local round close](https://github.com/dowlingwong/Agent_paper_B/blob/19202e442a0aea2e98791eb066ae0f130b559713/reports/20261130-local-round-ea9fab85.md)

**Decided alone.** The assigned worktree's shared Git metadata rejected the fetch write. I fetched and prepared this report with writable temporary metadata and built from an archive of the pinned manuscript. The fifteen working-tree modifications match prior work byte for byte. Fourteen match the published pre-migration snapshot, and the claim sheet matches its accepted branch tip. Job status comes from receipts. Writer submitted zero jobs and opened zero sealed partitions.
