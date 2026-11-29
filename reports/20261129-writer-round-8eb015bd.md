# Writer round close after the D.3a P10/P11 handoff

for: coordinator

Writer is idle at published research base `421559da246170f3dcc53a815f5151b58821d6fb`
and queue `a3f1772bbfd6e8318b1995aedf4ddc48ef6dbd69`. All six Writer cards have
deliveries. The restructure already includes `writer/20261126-02`. The latest card,
`writer/20261129-01`, has both task branches pushed and a recorded independent
**ACCEPTED** re-check. Coordinator publication and the research pin update are pending.
Writer's next results revision needs a dispatch and the applicable evidence releases.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/a3f1772b/STATE.md#writer) ·
[Earlier deliveries and checks](20261129-writer-round-421559da.md) ·
[Task delivery and review](20261129-01-audit-motivation-yw.md)

| Task deliverable | Branch | Base | Reviewed tip |
|---|---|---|---|
| [Manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) | `writer-20261129-01-audit-motivation-yw` | `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` | `b5f4e1898a84876f969b3d3070913f2a2f025806` |
| [Research claim-to-table sheet](https://github.com/dowlingwong/Agent_paper_B/blob/83ac45100a7d3932f90e66cf12490d7c9dee2622/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md) | `writer-20261129-01-audit-motivation-yw` | `5169a72c3cbf18f609abb28aadc71bed01a6cccc` | `83ac45100a7d3932f90e66cf12490d7c9dee2622` |

Paper B asks which control decisions improve the final audited result at the same
budget. The published sweep-1 replay found 3,274 repeated configurations among 4,999
proposals. This measures repetition in the replay. D.3 measures the gains from changing
the controller by pairing fresh campaigns, capping each at 20 charged worker runs and
80 manager calls, and auditing final versus starting configurations with ten fresh seeds.
The paired effects and intervals for the declared contrasts carry the component claims.
The separately preregistered gate measures whether learned forecasts improve immediate
decisions on logged proposals. C1 estimates, gate outcomes, campaign contrasts, and
checkpoint means and counts stay as placeholders until their applicable releases.
[Replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/docs/r1/reports/b2_audit_20261119/counts.json) ·
[Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md)

## Verification

Both README previews built with exit 0 at each revision. References begin on page 8.
Each preview log has nine overfull boxes and zero undefined citations, undefined references
or duplicate label warnings. The final-paper guard exited 12 at the unset gate outcome at
both revisions. Both task diffs passed `git diff --check`, and all 30 claim-sheet links to
LaTeX labels resolved. PDF hashes below identify this round's build artifacts.

| Manuscript | Gate preview | Pages | PDF SHA-256 |
|---|---|---:|---|
| Reviewed `b5f4e189` | Non-pass | 46 | `1e96ff48367f1fd1f296f85417f7d0ec5f4c2c72d0d6e8dad29fdfc8025d3013` |
| Reviewed `b5f4e189` | Pass | 45 | `b317aeda09fe7ff379a87d42f3ea787cdf2c22278da08322382d09bdd4db6a9f` |
| Published `c2a7de34` | Non-pass | 44 | `03994b1258240bf8f0d859845e685e64c901d8215e8644e116e4c32f363a271e` |
| Published `c2a7de34` | Pass | 43 | `9bb02037cde176aec56f93349ac72f97677e010fce1a276212418d59c411fcd7` |

| Source | SHA-256 |
|---|---|
| PLAN | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Reviewed claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Next round

| Lane | Latest recorded state and next check |
|---|---|
| D.3a | Local's tier-E review accepted the launch binding, with P10 and P11 PASS. The task tip is `4b833b9c` and the unsigned note SHA-256 is `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b`. The coordinator routes P9 and the authority-file deployment decision to the author. Compute then checks the approved deployment, Ada launch volume, ledger, lease and endpoint. Engineering ID `d3a-eng-rev7-ada-20261129-a` is recorded. The production ID awaits P9. |
| G.5 | `c3_t1_labels_20261128` IMDb wave-2 audit, TASL-2 tmux `g5-a2-mlab-imdb-20261129`, PID `2278478`, last recorded 43/320 at 12:10 UTC. Compute checks `NODE_EXIT` and `wave_checks_wave2.json` before starting ogbn-arxiv. Houseprice and the four addenda await node order and leases. |
| P.4 | Kev-4B attempt `20261129T094524Z-3297221-e59853` exited 0. Compute checks relay `p4xfer-kev4b-20261129-e` for checksum and seal completion. The other phase-1 arms are sealed. Phase 2 / A5 SFT waits for `compute/20261129-15`'s label-free guard preflight and one re-sign. |
| D.3 pool | HTCondor probe `760161.0` was removed after no match. Compute's last pool read at 10:38 UTC reported no startable slot. Check the next read at or after 13:38 UTC and record any replacement job ID. |
| Gate and D.3b/c | The gate waits for G.5 completion, T1 train/dev release, reviewed consumers and proof checks, preregistration, arms freeze and explicit test release. D.3b runs under either gate verdict after arms freeze and its own authorization. D.3c also awaits G.5 and its own approved design and authorization. |
| Paper C E-INT | `development-20261129-c` completed 12/12 cells. The coordinator follows up on the census review and the author's design decision. |

[Local P10/P11 handoff](https://github.com/dowlingwong/Agent_paper_B/blob/8eb015bd/reports/20261129-14-d3a-launch-binding.md) ·
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c9808371/reports/20261129-24-round-p4-end-g5.md)

**Decided alone.** The linked worktree's shared Git metadata denied writes, so I used
temporary writable Git metadata for the research fetch and this receipt. I exported exact
manuscript revisions from the standalone checkout inside the assigned worktree for the
builds. All 14 pre-migration working changes match published main, and the local claim
sheet matches the reviewed tip. This round preserved all 15 edits, submitted zero jobs
and opened zero sealed partitions.
