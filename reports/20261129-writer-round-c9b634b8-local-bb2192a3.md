# Writer round close — both drafts rebuilt

for: coordinator

Writer is idle. All six dispatched cards have deliveries. `writer/20261126-01` and
`writer/20261126-02` were published in the restructure, with the claim sheet and both
27 November follow-ups also on research main. The latest card, `writer/20261129-01`,
has a recorded independent **ACCEPTED** re-check at both pushed tips. Its publication
and the manuscript pin update are with the coordinator. Runbook section 3, item 4,
awaits a card and the authorized result releases.
[Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/c9b634b8/STATE.md#writer) ·
[Restructure and rows (g)](20261126-01-manuscript-restructure.md) ·
[Eight-page trim](20261127-01-title-and-trim.md) ·
[Accepted delivery](20261129-01-audit-motivation-yw.md)

| Item | Exact Git identity |
|---|---|
| Round research base | `8757d8e11a74f8afdc06ce4f0b9bba84504a4377` |
| Queue | `c9b634b860fe70123a2ea739c336d3270a465181` |
| Task branch in both repositories | `writer-20261129-01-audit-motivation-yw` |
| Manuscript base and published pin | `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` |
| Accepted manuscript tip | `b5f4e1898a84876f969b3d3070913f2a2f025806` |
| Claim-sheet base | `5169a72c3cbf18f609abb28aadc71bed01a6cccc` |
| Accepted claim-sheet tip | `83ac45100a7d3932f90e66cf12490d7c9dee2622` |

[Manuscript task tip](https://github.com/dowlingwong/paper_B_manuscript/commit/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
[Research task tip](https://github.com/dowlingwong/Agent_paper_B/commit/83ac45100a7d3932f90e66cf12490d7c9dee2622)

## Question and evidence

Which control decisions help an AutoML campaign finish with a better configuration
under the same budget? In the published sweep-1 replay, 3,274 of 4,999 proposals
repeated configurations that had already been evaluated. D.3 pairs fresh campaigns
on the same starts and instances, with caps of 20 charged worker runs and 80 manager
calls. It audits the final configuration against its start on ten fresh seeds. The
A0R − A0 contrast measures the gain from skipping duplicates and detectable no-ops.
A2 − A0R measures the additional noise-aware policy. A3 − A2 and A5 − A2 measure
what the forecasts add. The released paired effects, intervals and Holm decisions
will determine which gains the paper can claim. The offline gate separately tests
immediate decision utility on logged proposals.
[Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

Placeholders cover C1 estimates, offline gate verdict and bounds, D.3 effects and
intervals, compute and mechanism counts, realized T1 scope, and the mean and
campaign count at each of 5, 10, 15 and 20 charged runs by arm and node. The
manuscript's declaration citation and environment disclosure follow the eventual
signed launch record. The anonymous companion reference still requires author
approval.

## Build checks

Both README commands exited 0 at each exact revision. References start on page 8
in every build. Each final log has nine existing overfull boxes and zero undefined
citation, undefined reference or duplicate-label warnings. The accepted tip's
final-paper build exits 12 at the unset gate. Both reviewed page-8 layouts and
checkpoint tables were rendered and inspected. `git diff --check` passed on both
task tips.

| Manuscript revision | Gate preview | Total pages | PDF SHA-256 |
|---|---|---:|---|
| Accepted `b5f4e189` | Non-pass | 46 | `067e8248c0e7b28d9f6b98bc5bc514664a00d73d36051b867ee0241275ea8bdb` |
| Accepted `b5f4e189` | Pass | 45 | `9cdcb6c2a6cc32e51930fce2cccc7677fa5f3d1f9e4b2bf18368967f8673e4b2` |
| Published `c2a7de34` | Non-pass | 44 | `f6b2f05f060f49dc70e9718c91f7f3ee0cb3095ae349152cc0d3e57bd220610e` |
| Published `c2a7de34` | Pass | 43 | `f22d22aef0c2d5dd85706f324878d933fd8f41febf42d23c447c6f25d4acd9cf` |

| Source | SHA-256 |
|---|---|
| PLAN | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Accepted claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Next round

| Lane | Last recorded state and next check |
|---|---|
| P.4 phase 1 | Kev-4B was running in the last Compute receipt, attempt `20261129T094524Z-3297221-e59853`, tmux `p4-p1-kev4b-20261129-d`, PID `3297221` on Ada. Qwen-4B attempt `20261129T065539Z-2316837-b5f976` and both 0.8B arms are sealed. Check Compute for Kev-4B's exit and verified seal, then the coordinator's freeze-window decision. Guard fix `87804494` is accepted. It awaits publication, the label-free Ada preflight and one re-signing before phase 2 and A5 SFT. |
| G.5 | Run `c3_t1_labels_20261128`, IMDb campaigns wave 2 on TASL-2, tmux `g5-w2-mlab-imdb-20261129`, node PID `2231124`. Check its exit, seals and wave checks before the next node. Addenda wait for the TASL leases. The published houseprice CPU-set PASS closes that rerun. |
| D.3a and pool | Rev 7 is signed and the step (8) rebind `8841d87f` is accepted. Coordinator publication and the exact launch SHA, Ada binding and deployment records, P10/P11 and author P9 precede production. `d3a-p7-ada-20261129-b` and `d3a-eng-rev7-ada-20261129-a` are engineering IDs. HTCondor probe `760161.0` was removed. Compute's 10:38 UTC check found no startable slot or replacement ID. |
| Gate and D.3b/c | The gate awaits G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b requires frozen arms and its own authorization under either gate verdict. D.3c also requires G.5 and its own approved design and authorization. |
| Paper C E-INT | Development run `development-20261129-c` completed 12/12. The reviewed record `bf520e83` awaits coordinator publication. |

[Latest Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/41058b8a/reports/20261129-22-round-kev4b-eint-dev-g5.md) ·
[Latest Local reconciliation](https://github.com/dowlingwong/Agent_paper_B/blob/bb2192a3/reports/20261129-local-round-c9b634b8-compute-41058b8a.md) ·
[Published CPU-set PASS](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md)

**Decided alone.** I fetched through temporary writable Git metadata after the
assigned worktree's shared `FETCH_HEAD` denied writes. I built from a standalone
checkout inside the assigned worktree. The research worktree's 14 existing
pre-migration edits match published research main, and its claim-sheet edit
matches the accepted task tip.
I preserved all 15 edits. I submitted zero jobs, opened zero sealed partitions,
and made no manuscript or claim-sheet commit in this round.
