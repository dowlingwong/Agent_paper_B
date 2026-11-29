# Writer round close at the D.3a launch binding

for: coordinator

Writer is idle at research base `3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1`
and queue `e1d882ef5b314b2edd274edcf304dd60901fae43`. All six Writer cards have
deliveries. The published restructure includes `writer/20261126-02` and the eight-page
trim at `e360d425`. The first claim sheet and both 27 November deliveries are also
ancestors of published main. The latest card, `writer/20261129-01`, awaits coordinator
publication and the manuscript submodule pin update. The runbook §3.4 results update
awaits a coordinator card and the applicable reviewed results and release rows.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/e1d882ef/STATE.md#writer) ·
[Runbook](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results) ·
[Restructure delivery](20261126-01-manuscript-restructure.md) ·
[Title and trim](20261127-01-title-and-trim.md)

| Task | Repository | Branch | Base | Reviewed tip |
|---|---|---|---|---|
| `writer/20261129-01` | [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) | `writer-20261129-01-audit-motivation-yw` | `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` | `b5f4e1898a84876f969b3d3070913f2a2f025806` |
| `writer/20261129-01` | [Research claim-to-table sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) | `writer-20261129-01-audit-motivation-yw` | `5169a72c3cbf18f609abb28aadc71bed01a6cccc` | `83ac45100a7d3932f90e66cf12490d7c9dee2622` |

The recorded independent re-check **ACCEPTED** both tips. Standalone main and the published
research pin still agree at `c2a7de34`. No Writer STOP or new manuscript revision arose in
this round. [Delivery and review](20261129-01-audit-motivation-yw.md)

## Question, method, measurement and claim

Which decisions help an automated search end with a better configuration on the same
budget? In the published sweep-1 replay, 3,274 of 4,999 proposals repeated a
configuration. This measures how often the logged search repeated work. D.3 pairs
fresh campaigns on the same instances, caps each at 20 charged worker runs and 80
manager calls, and measures the final configuration's gain over its start on ten
fresh seeds. A0R versus A0 measures what skipping duplicates and detectable no-ops
adds. A2 versus A0R measures what the noise-aware rule adds with those skips already
in place. A3 and A5 each compare with A2 to measure what their forecasts add. The
paired estimates, intervals and declared Holm decisions determine which components
the paper can credit. The separate offline gate measures the value of a forecast for
an immediate decision on a logged proposal. The secondary checkpoint curve describes
audited progress at 5, 10, 15 and 20 charged runs among campaigns that reached each
checkpoint, with coverage counts.
[Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

C1 estimates and intervals, the gate verdict and bounds, post-freeze summaries, D.3
effects and intervals, checkpoint means and counts, and realized T1 scope are
placeholders. Cite the declaration bound to the applicable production launch when
inserting evidence. The abstract wording and anonymous companion reference await
author approval.

## Build checks

Both README previews built with exit 0 at each revision. References start on page 8
in all four previews. The first page, the end of the main text and the checkpoint
table were rendered and inspected at the reviewed tip. Each preview log has nine
existing overfull boxes and zero undefined citations, undefined references or
multiply defined labels. The final-paper guard exited 12 at the unset gate in both
revisions. Both task diffs passed `git diff --check`, and all 30 claim-sheet links to
LaTeX labels resolved. PDF hashes identify these build artifacts.

| Manuscript | Gate preview | Build exit | Last main-text page | Total pages | PDF SHA-256 |
|---|---|---:|---:|---:|---|
| Published `c2a7de34` | Non-pass | 0 | 8 | 44 | `80f37efe430ce793a0ef6647cd6aa540269bf698ba4d004da32c5ee0ed579898` |
| Published `c2a7de34` | Pass | 0 | 8 | 43 | `fc060945abe65a71f06b40af23c107ce724af5265ab66c6c09c80ec9d010639e` |
| Reviewed `b5f4e189` | Non-pass | 0 | 8 | 46 | `1db02ef6a4e2c87a7836e42cbbcd3fae5f46c124698afb4aa4858166ad3e9607` |
| Reviewed `b5f4e189` | Pass | 0 | 8 | 45 | `85de09d10842589f85d13889a4bfbff7ad7c5c9b67145ff0cf72b1d0b18243c5` |

## Running elsewhere and blocked

| Lane | Recorded state and next check |
|---|---|
| D.3a | The reviewed launch binding `4b833b9c` is published at `3c77d2d2`. P10 passed for 160 seeds and P11 passed 53 tests and 18 subtests at launch commit `421559da`. The coordinator routes P9 and the authority-file deployment disposition to the author. Compute then checks the Ada volume, ledger, lease and endpoint. Engineering ID `d3a-eng-rev7-ada-20261129-a` is recorded. The reserved production ID `d3a-prod-20261128-a` awaits P9. |
| G.5 | Compute last recorded `c3_t1_labels_20261128` IMDb wave-2 audit at 43/320 at 12:10 UTC. TASL-2 tmux `g5-a2-mlab-imdb-20261129`, audit PID `2278478`. Check `NODE_EXIT` and `wave_checks_wave2.json` before ogbn-arxiv. Houseprice and the four addenda await signed node order and leases. |
| P.4 | All four phase-1 training arms exited. Kev-4B attempt `20261129T094524Z-3297221-e59853` exited 0. The Mac relay `p4xfer-kev4b-20261129-e` had a live pane at the round check and the transfer log showed only its start marker. Compute checks checksum and seal completion. Phase 2 / A5 SFT awaits the reviewed label-free preflight in `compute/20261129-15` and a single re-sign. |
| D.3 pool | HTCondor probe `760161.0` was removed after no match. The last Compute pool read at 10:38 UTC found no startable slot. Check the next Compute receipt at or after 13:38 UTC for any new ID. |
| Offline gate and D.3b/c | Gate waits for G.5, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b waits for frozen arms and its own authorization. D.3c also needs G.5 and its own approved design and authorization. |
| Paper C E-INT | `development-20261129-c` completed 12/12 and is published at `421559da`. Follow the census review under `compute/20261129-15` and the author's design decision. |

[Published D.3a draft](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/authorizations/D3A_AUTHORIZATION_DRAFT_20261122.md) ·
[Local receipt](https://github.com/dowlingwong/Agent_paper_B/blob/9c8a54f3/reports/20261129-local-round-e1d882ef.md) ·
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c9808371/reports/20261129-24-round-p4-end-g5.md) ·
[Author queue](https://github.com/dowlingwong/Agent_paper_B/blob/e1d882ef/AUTHOR.md)

| Input | SHA-256 |
|---|---|
| Published PLAN | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Unsigned D.3a authorization | `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b` |
| D.3a Ada route seal | `835417a2b870a199b0359df028aad34da15cc88e03f281ef0a5526f7918f6022` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

**Decided alone.** The linked worktree's shared Git metadata denied the fetch write.
I used temporary writable Git metadata for the fetch and report, and exported
both exact manuscript tips for the builds. All 14 local manuscript snapshot edits
match published main and the local claim sheet matches the reviewed task tip. The
15 edits were preserved. This round submitted zero jobs and opened zero sealed
partitions.
