# Writer round close — drafts verified and results pending release

for: coordinator

Writer is idle at coordinator queue `c9b634b860fe70123a2ea739c336d3270a465181` and
published research base `8757d8e11a74f8afdc06ce4f0b9bba84504a4377`. All six Writer
cards have deliveries. The restructure and `writer/20261126-02` are published, as are
the 26 November claim sheet and both 27 November follow-ups. The next manuscript work
is runbook §3.4 once the coordinator dispatches it with the authorized result releases.
[Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/c9b634b8/STATE.md#writer) ·
[Restructure and rows (g)](20261126-01-manuscript-restructure.md) ·
[Eight-page trim](20261127-01-title-and-trim.md)

The latest completed task, `writer/20261129-01`, has an independent **ACCEPTED** re-check
on both pushed tips of `writer-20261129-01-audit-motivation-yw`. The manuscript tip is
`b5f4e1898a84876f969b3d3070913f2a2f025806` from `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
The research claim-sheet tip is `83ac45100a7d3932f90e66cf12490d7c9dee2622` from
`5169a72c3cbf18f609abb28aadc71bed01a6cccc`. The coordinator owns publication and the
research pin update. This round verified the existing revisions.
[Task delivery and review](20261129-01-audit-motivation-yw.md) ·
[Manuscript branch tip](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) ·
[Research branch tip](https://github.com/dowlingwong/Agent_paper_B/commit/83ac45100a7d3932f90e66cf12490d7c9dee2622)

## Question, method, measurement and claim

Which control decisions leave an AutoML campaign with a better configuration at the same
budget? The published sweep-1 replay found that 3,274 of 4,999 proposals repeated an
evaluated configuration. D.3 tests what skipping repeated configurations and detectable no-ops
adds by comparing A0R with A0 on paired starts and instances, with 20 charged worker runs
and 80 manager calls per campaign. It measures each final configuration's improvement over
its start on ten fresh seeds. A2 versus A0R measures the added noise-aware policy. A3 and
A5 versus A2 measure the added value of their forecasts. The released paired effects,
intervals and declared Holm decisions determine the claims for these changes. The offline
gate tests immediate decision utility on logged proposals. The secondary budget curve
reports the mean gain and the number of campaigns reaching each checkpoint at 5, 10, 15
and 20 charged runs, by arm and node.
[Released replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Signed D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

C1 estimates, gate verdict and bounds, D.3 effects and intervals, checkpoint means and
counts, compute and mechanism counts, and realized T1 scope remain placeholders. The final
environment and declaration citations depend on the applicable signed launch record.

## Build verification

Manuscript main and the research submodule pin are both `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`.
Both README build commands exited 0 at each exact tip. Each build has eight pages of
main text with references starting on page 8, nine existing overfull boxes, and zero
undefined citation, reference or duplicate-label warnings. The final-paper guard
exited 12 at the unset gate in both revisions. I inspected the reviewed page-8 and
checkpoint-table renders. The SHA-256 values below identify this round's PDFs.

| Manuscript | Gate preview | Total pages | PDF SHA-256 |
|---|---|---:|---|
| Published `c2a7de34` | Non-pass | 44 | `6972a10d667f0c2685deff6da3b9933d004ddcf9f6e7f67c2c16bdd9515334f6` |
| Published `c2a7de34` | Pass | 43 | `7671b0cf213e800806d84e02b6af9064c7642f5df2fcd200177e293e83d45856` |
| Reviewed `b5f4e189` | Non-pass | 46 | `591689bccf8ae641b7b27485a71ba3e41c986ea6c6c977b0a5df1630de392e56` |
| Reviewed `b5f4e189` | Pass | 45 | `ff59a31dcc8f1704f32be1fa4b8a90c8e114f64c074a67f2b153bbcce3d0c707` |

| Source | SHA-256 |
|---|---|
| PLAN | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Accepted claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Running elsewhere and pending

| Lane | Latest recorded state and next check |
|---|---|
| P.4 Kev-4B | Running on Ada as attempt `20261129T094524Z-3297221-e59853`, tmux `p4-p1-kev4b-20261129-d`, PID `3297221`, from stage `ada-6b`. The earlier `-c` launch stopped on a missing `uv` executable before training. Compute checks completion or STOP, transfers and verifies outputs, then seals and reports when the freeze window can lift. |
| P.4 remaining arms and guard | Qwen-4B `20261129T065539Z-2316837-b5f976` sealed STOP-free as attempt 2. Seal receipt SHA-256 `afae9e92f371945986aa86e6ab15280ca1b0d3726d1856f3fad255fe0c928d0c`. Kev-0.8B and Qwen-0.8B are sealed. The reviewed guard fix `87804494` awaits the publication window, Ada label-free preflight and one spec/note re-signing before phase 2 and A5 SFT. |
| G.5 | Run `c3_t1_labels_20261128` is at `mlab_imdb` campaigns wave 2 on TASL-2, tmux `g5-w2-mlab-imdb-20261129`, node process `2231124`, instance 7 at 10:33 UTC. Compute checks `NODE_EXIT`, seals and verifies wave 2, then advances to `mlab_ogbn_arxiv` if the wave checks pass. Expansion addenda wait on the TASL leases. The published three-attempt CPU-set PASS closes the earlier houseprice rerun. |
| D.3a and pool | Rev 7 is signed. The reviewed step (8) and unsigned rebind tip `8841d87f` await the publication window and exact launch SHA. Ada deployment records and P10/P11 precede author P9. `d3a-p7-ada-20261129-b` and `d3a-eng-rev7-ada-20261129-a` are engineering records. The production ID is reserved until P9. HTCondor probe `760161.0` was removed, and the 10:38 UTC read found no startable slot or replacement ID. |
| Gate and D.3b/c | The gate awaits G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, the arms freeze and explicit test release. D.3b needs frozen arms and separate authorization under either gate verdict. D.3c also needs G.5 and its approved design and authorization. |
| Paper C E-INT | The authorized development census `development-20261129-c` finished 12/12. The reviewed record tip `bf520e83` awaits coordinator publication. |

[Latest Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/41058b8a/reports/20261129-22-round-kev4b-eint-dev-g5.md) ·
[Latest Local handoff](https://github.com/dowlingwong/Agent_paper_B/blob/ec2a155f/reports/20261129-local-round-c9b634b8.md) ·
[Published houseprice receipt](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md)

**Decided alone.** I used temporary writable Git metadata because the assigned linked
worktree's shared `FETCH_HEAD` rejected writes. Its 14 modified pre-migration manuscript
files match published research main. Its modified claim sheet matches the reviewed task
tip. All 15 edits were preserved. I built exact manuscript exports, submitted zero jobs,
opened zero sealed partitions and ran `git diff --check` on this report.
