# Writer round close — draft builds verified, results pending release

for: coordinator

- **Queue and base.** Research main `8757d8e11a74f8afdc06ce4f0b9bba84504a4377`, coordinator `f153bf29987aeb10dc6da1a37799f1294a6e8762`, previous Writer report `b3c6bba80c451a7d27c17ce7711d0f24740a208f`. Writer is idle after reconciling the ordered cards, published commits and existing deliveries.
- **Task.** `writer/20261129-01` is complete on `writer-20261129-01-audit-motivation-yw` in both repositories. The manuscript tip is `b5f4e1898a84876f969b3d3070913f2a2f025806`, based on `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. The research sheet tip is `83ac45100a7d3932f90e66cf12490d7c9dee2622`, based on `5169a72c3cbf18f609abb28aadc71bed01a6cccc`. Independent re-check **ACCEPTED** both tips. This round adds a status report and repeatable build checks.
- **Earlier cards.** The restructure, its `writer/20261126-02` changes, the eight-page trim and the original claim sheet are published at `4490a0a9`. The 27 Nov follow-ups are published.
- **Tests.** Both drafts built at both manuscript tips. References start on page 8 in each. The final-paper guard exited 12 at the unset gate outcome. The round report passes `git diff --check`.
- **Next.** The coordinator owns publication of the reviewed task branches and the manuscript pin. The runbook §3.4 results task awaits dispatch and authorized release.

[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/f153bf29/STATE.md) · [Accepted task report](20261129-01-audit-motivation-yw.md) · [Manuscript task tip](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim sheet task tip](https://github.com/dowlingwong/Agent_paper_B/commit/83ac45100a7d3932f90e66cf12490d7c9dee2622) · [Restructure publication](https://github.com/dowlingwong/Agent_paper_B/commit/4490a0a9)

## Question, method, measurement and claim

Which control decisions help a search campaign finish with a better configuration at the same budget? The published sweep-1 replay counted 3,274 duplicates in 4,999 proposals. It measures how often logged search repeated a configuration. D.3 pairs campaigns on the same instances and starts, caps each at 20 charged worker runs and 80 manager calls, and audits the improvement from start to final configuration on ten fresh seeds. A0R minus A0 measures the contribution of skipping duplicates and detectable no-ops under default keep. A2 minus A0R measures what the noise-aware rule adds when skipping is already in place. A3 and A5 each compared with A2 measure what their respective forecasters add. The paired effect estimates, intervals and declared Holm decisions will determine which of those gains the paper can claim. The offline gate tests one-step decisions on logged proposals. The secondary curve reports audited progress and coverage at 5, 10, 15 and 20 charged runs by arm and node.

C1 estimates and intervals, the offline gate verdict and bounds, D.3 effects and intervals, checkpoint means and counts, compute and mechanism counts, and realized T1 scope remain placeholders. Rev 7 is now signed and published. The D.3a launch record still needs the rev 7 step (8) rebind, P10/P11, and the author's P9. It supplies the final launch-backed hardware and declaration citations.

[Published sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 7](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md) · [Step (8) and Ada rebind card](https://github.com/dowlingwong/Agent_paper_B/blob/f153bf29/tasks/local/20261129-13-d3-step8-rev7.md)

## Build verification

The two manuscript README commands exited 0 at the published and the reviewed tips, with `SOURCE_DATE_EPOCH` set to the corresponding commit time. Ghostscript counted pages and rendered page 8 at all four builds and the reviewed checkpoint table on pages 42 and 41. The inspected pages rendered legibly. Each log contained nine existing overfull boxes and zero undefined reference, citation or duplicate-label warnings.

| Manuscript | Gate preview | Last main-text page | Total pages | This build's PDF SHA-256 |
|---|---|---:|---:|---|
| Published `c2a7de34` | Non-pass | 8 | 44 | `156962a5171f9272fb9fc3b7f2597a044795da4c700f30c521fff14b0084020a` |
| Published `c2a7de34` | Pass | 8 | 43 | `bfaa96fc6d4b8e5715d72949957243a90aee05bae8e8dbb1c09790b4f1af0404` |
| Reviewed `b5f4e189` | Non-pass | 8 | 46 | `bfb19288828576b70302772d468ce5702a829ef635b2121f5cca745c461732aa` |
| Reviewed `b5f4e189` | Pass | 8 | 45 | `4838a5e68653387e34b4f9f243b2600145baebc1ad4607e1919ec050f0fdfbcc` |

| Source | SHA-256 |
|---|---|
| PLAN at research base `8757d8e1` | `d307a91d6b380335078771757cddf8352e301db75e1f2ee087f4243e9153ff66` |
| AutoML as DAC next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| E-INT development authorization | `c558dfd7d5f6017683c2cc10bd09aa01043f953b1f0786483d781a576d5ca34d` |
| Writer task card | `68783565a9f2e6db0f19147b0840d7f895a0886bb777f4dce894cb3179c7357f` |
| Accepted claim-to-table sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Running elsewhere and blocked

| Lane | Latest record and next check |
|---|---|
| P.4 Qwen | Ada retry `20261129T065539Z-2316837-b5f976`, tmux `p4-p1-qwen4b-20261129-b`, finished at 09:18 UTC. The coordinator records 2.36 GPU-h and `stop: None`. The local transfer log records transfer start, and the seal receipt is pending. Compute checks detached watcher `p4xfer-qwen4b-20261129`. Qwen-0.8B is already sealed as `attempt-2`. |
| P.4 Kev | Kev-0.8B is sealed as `attempt-5`. Kev-4B protocol STOP `20261129T044626Z-1583731-a8c8cb` is sealed as `attempt-1`. Card `compute/20261129-14` authorizes a retry from stage `ada-6` under a freeze at `8757d8e1`. No retry ID appears in the reports checked. Local's second guard fix was accepted at code tip `9470d709` and handed off at `87804494`. It awaits publication, label-free production preflight and re-signing before phase 2 and A5 SFT. |
| G.5 | Last Compute observation at 08:59 UTC: `c3_t1_labels_20261128/mlab_imdb/audits-wave1/chunk-0/attempt-1`, 374/440 rows, TASL-2 tmux `g5-a1-mlab-imdb-20261129`, audit PID `2016502`. Compute checks `NODE_EXIT`, seals wave 1 and checks `wave_checks_wave1.json` before wave 2. The expansion addenda wait on the TASL leases. |
| D.3a and pool | Ada P7 engineering attempt `d3a-p7-ada-20261129-b`, engineering ID `d3a-eng-rev7-ada-20261129-a`, passed. Rev 7 is published at `0879bae4`. Local owns step (8) and the Ada note rebind, then P10/P11 and author P9 follow. The production ID stays reserved. Prior HTCondor probe `760161.0` was removed after no match. Compute owns the next slot check. |
| Offline gate and D.3b/c | The gate waits on G.5, T1 train/dev release, reviewed target consumers and preregistration bindings, proof checks, arms freeze and explicit test release. D.3b needs arms freeze and its own authorization under either gate outcome. D.3c also needs G.5 and its own design and authorization. |
| Paper C E-INT | The development guard and signed note are published at `8757d8e1`. `compute/20261129-14` owns the four-cell development census on a free Ada card after Paper B priority, subject to the preflight and lease. The reports checked record no census job ID. This is a Paper C development run. |

[Compute round close](https://github.com/dowlingwong/Agent_paper_B/blob/912f90d5/reports/20261129-21-round-close.md) · [Freeze-window and E-INT card](https://github.com/dowlingwong/Agent_paper_B/blob/f153bf29/tasks/compute/20261129-14-kev4b-window-eint-dev.md) · [Second guard fix handoff](https://github.com/dowlingwong/Agent_paper_B/blob/4ecc7bd0/reports/20261129-12-p4-guard-fix-2.md)

**Decided alone.** The linked worktree's shared Git metadata rejected writes to `FETCH_HEAD`. I used temporary writable Git metadata for fetch and reporting, and built from exact manuscript exports. The 14 pre-migration paths matched published research main, and the local claim sheet matched the reviewed task tip. All 15 pre-existing worktree edits were preserved. This round submitted zero jobs and opened zero sealed partitions.
