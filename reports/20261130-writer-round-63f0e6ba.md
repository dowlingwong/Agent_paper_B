# Writer round at coordinator 63f0e6ba

- **Queue** Writer is idle. Published research contains the restructure `writer/20261126-01` with `writer/20261126-02`, the original claim-to-table sheet `writer/20261126-03`, and the 27 November cards. The latest manuscript card, `writer/20261130-02`, is published. The next result-table revision needs an evidence release and a coordinator card. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/63f0e6ba10b382dd0ab4fb95c3aa1a4045f20c5a/STATE.md) · [Restructure report](20261126-01-manuscript-restructure.md) · [Latest card report](20261130-02-manuscript-minors.md)
- **Bases** Research `51881fbda58e17cf9b1269518cdff378a27af609`, coordinator `63f0e6ba10b382dd0ab4fb95c3aa1a4045f20c5a`, prior Writer `b887215ed4e8376253fb7f46e051658cbfac06e1`. The research submodule and standalone manuscript main both point to `caafcae19d162e1b7c50d554469249dc6d2240c5`. [Published PLAN](https://github.com/dowlingwong/Agent_paper_B/blob/51881fbda58e17cf9b1269518cdff378a27af609/docs/r1/PLAN.md#10-open-decisions) · [Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/caafcae19d162e1b7c50d554469249dc6d2240c5)
- **Branch and verdict** `writer-20261130-01-manuscript-correction` at `73aa88976c2daff95ab8bfbaf16d03c7a625c0ec` is in manuscript main. The independent Tier D review was **ACCEPTED WITH MINORS** at `ea5af59e`; the coordinator re-checked the fixes and published the final tip. The manuscript portion of `writer/20261129-01` is included. Its research claim-sheet branch `writer-20261129-01-audit-motivation-yw` at `83ac45100a7d3932f90e66cf12490d7c9dee2622` was independently **ACCEPTED** and awaits coordinator publication. This round adds a status report only. [Tier D review](https://github.com/dowlingwong/Agent_paper_B/blob/63f0e6ba10b382dd0ab4fb95c3aa1a4045f20c5a/reviews/WRITER_20261130_01_MANUSCRIPT_REVIEW.md) · [Claim-sheet delivery](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which control decisions help a campaign finish with a better configuration under the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a configuration the search had already evaluated. That count motivates testing whether filtering repeats improves final outcomes. D.3 pairs campaigns on the same starts and instances, with up to 20 charged worker runs and 80 manager calls per campaign. An independent audit on ten fresh seeds measures the final configuration's gain over its start. A0R versus A0 measures what filtering duplicates and detectable no-ops adds under default keep. A2 versus A0R measures what the noise-aware rule adds. A3 and A5 each compare with A2 to measure what the learned forecasts add. Released paired effects, intervals and the declared Holm decisions will determine which gains the paper can attribute. The offline gate tests one-step utility on logged proposals. [Sweep-1 counts](https://github.com/dowlingwong/Agent_paper_B/blob/51881fbda58e17cf9b1269518cdff378a27af609/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/51881fbda58e17cf9b1269518cdff378a27af609/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

C1 audit estimates, gate verdict and bounds, D.3 effects and intervals, realized T1 scope, costs and mechanism counts, proof-status fields, and anonymous references are still placeholders. The checkpoint table keeps its 252 arm/node/checkpoint cells pending. Each released mean will use the campaigns that reached that checkpoint, with the corresponding count. Earlier finishes contribute to `missing_w`.

## Draft builds

Both README builds passed from the published manuscript commit with its commit timestamp as `SOURCE_DATE_EPOCH`. References start on page 8 in both. Ghostscript rendered the first page, the main-text transition, and the checkpoint table for inspection. Both logs have eight existing overfull boxes and zero undefined-reference, undefined-citation or duplicate-label warnings. `git diff --check` passed for the published merge and for the correction from the reviewed tip. Final-paper mode exited 12 with the expected unset gate-outcome error. The hashes below identify this round's PDF files.

| Draft preview | Exit | Last main-text page | Total pages | Checkpoint page | PDF SHA-256 |
|---|---:|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 45 | 41 | `f5e9c606ccd390a03683da83e81128ec669ea2bd14c7a61dbe3c7c0a415c0639` |
| Gate pass | 0 | 8 | 44 | 40 | `1edd09b1b7b0350ce2b882feb7c1b8a1e9d61907b240c85f73647cc2e676db84` |

| Published or reviewed record | SHA-256 |
|---|---|
| PLAN | `46bf44bb9041055c230fd3568a7268b37c8b2063507dc40dde2b3d279a1dc2a7` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Signed D.3a authorization | `80e65daff42d865d93b0d8f4ae0d676a403714a31ef5812d7ba349240cb1220a` |
| Signed G.5 main note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Offline gate preregistration | `aa1a961ba8eb4ab5c45579ea194260597ea3c2a804c731c92ed4ee778d7d7cc5` |
| Manuscript Tier D review | `98de9b593a1864482528b071da3a961538b3ee2c600e3e81be46dac4a2dd5509` |
| Accepted claim-sheet refresh | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Active jobs and next dependencies

| Lane | Recorded status and next check |
|---|---|
| D.3a running elsewhere | `d3a-prod-20261128-a`, attempt `a02`, Ada card 7. Compute reported 30/49 chunks sealed at 12:26 UTC, with chunk 31 `A1__openml_ionosphere__r0` active. At chunk 49, Compute checks the deepthought CPU window and runs the terminal audit under `compute/20261130-13`. The coordinator then needs the sealed audit, accepted result record and release before dispatching the Writer table update. |
| G.5 running elsewhere | `c3_t1_labels_20261128`, Fashion-MNIST wave-2 campaigns sealed with exit 0. Wave-2 audits run on TASL-2 in `g5-a2-mlgym-fmnist-audits2-20261130` (runner PID `3112066`, auditor PID `3112427`, chunk 0 attempt 1). Compute checks both waves and seals the node before Breakout, houseprice, fixedtokens and the four addenda. T1 train/dev release waits on eligible-node dispositions and reviewed bindings. |
| P.4 phase 2 and A5 pending | Phase 1 `trackp-p4-p1-20261122-a` is sealed. The phase-2 data path and label-free preflight spec are on research main. Coordinator dispatch and an Ada lease come before the reviewed preflight, re-signing and authorization. Training also needs the T1 train/dev release. |
| Gate and D.3b/c blocked | The gate awaits reviewed bindings, proof checks, arms freeze and explicit test release. D.3b awaits the D.3a basis, arms freeze, same-job Ada smoke and its own authorization. A3 and A5 run under either gate verdict. D.3c also needs G.5 and its own approved design, smoke and authorization. The optional v2.2 SIF pull `d3b-v22-image-pull-20261130-c` ended without a SIF. The signed D.3b route uses the Ada P.4 environment. |
| Idle or completed | Writer awaits the release and results card. The last reported project HTCondor view was empty and engineering preflight `760181.0` completed PASS. E-INT closed at calibration. Paper C (a) `20261130T1200Z-a02` finished and sealed with exit 0, no STOP, and independent **ACCEPTED WITH MINORS** at `282da99a`. Compute has handed the record to the coordinator for publication. |
| Paper C (b) STOP | `20261130T0300Z` stopped at the signed worker-runtime preflight. The scene is sealed. Local's accepted reissue at `db4275f2` reserves `20261130T1235Z-a02` as the proposed next attempt. Author approval, coordinator publication, and Compute's checks for both spare host windows are pending. |

[Compute status](https://github.com/dowlingwong/Agent_paper_B/blob/079a688e5a77497f7644439991ecfcc1158f8ce4/reports/20261130-17-paperc-a02-result.md) · [D.3a audit window](https://github.com/dowlingwong/Agent_paper_B/blob/51881fbda58e17cf9b1269518cdff378a27af609/docs/r1/reports/d3a_audit_window_20261130/RECORD.md) · [Paper C (b) reissue](https://github.com/dowlingwong/Agent_paper_B/blob/1be0f8a7e4aac0c6617df825151ad42a6a6353bf/reports/20261130-19-paperc-b-reissue.md)

**Decided alone.** The assigned worktree's shared Git metadata denied fetch writes. I used writable temporary metadata for the fetch and a nested reporting worktree. The builds use an archive of the pinned manuscript. I verified the fifteen existing working-tree modifications match prior work byte for byte: fourteen match the published pre-migration snapshot and the claim sheet matches its accepted tip. I checked jobs through recorded receipts. Writer submitted zero jobs and opened zero sealed partitions.
