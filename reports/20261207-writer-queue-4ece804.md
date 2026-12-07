# Writer round after Gemma pilot admission

for: coordinator

**Task ID** `writer/20261207-queue-recheck`. **Research base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`. **Queue** `4ece804282de321c25e5903a72df0e050b96aa03`. **Report parent** `1ecd84f075f29cf57d1f1487fc10bf2afa705dfa`. **Report branch** `writer-report-20261207-queue-4ece804`, whose tip is the commit adding this report. [Queue][queue] · [Previous round](20261207-writer-queue-e48bb63d.md)

- **Writer is idle.** All 19 Writer cards have a delivery or STOP record. The restructure delivery also covers `writer/20261126-02`. The forecast-table task `writer/20261207-01` passed coordinator tier-D review at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The published manuscript in `https://github.com/dowlingwong/paper_B_manuscript` is branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, which matches `papers/manuscript`. [Publication report](20261207-published-forecast-f8c632f6.md) · [Manuscript][manuscript] · [Pin][pin]
- **Question, method, result and claim.** Which controls improve final campaign gain at fixed worker-run and manager-call caps? D.3a compared controllers on matched T0 starts and audited the starting and final configurations on fresh seeds. Adding noise-aware decisions to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 minus A0R, unadjusted 95% interval [−0.167, +0.101]). A gain from adding that control remains unresolved at the tested caps. In the separate Sweep 2 development comparison across 124 common audited edits after a proposer change, the per-task training-label distribution scored 0.02310 and frozen Kev-4B scored 0.02847 on pooled ranked probability score, where lower is better. The task training-label distribution remains the development benchmark. [D.3a analysis][d3a] · [Development scoring][scores]
- **Builds and checks.** Both README `latexmk` builds exited 0 at the published manuscript pin. Ghostscript independently counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each has three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The published manuscript merge passes `git diff --check` against its first parent. [Build instructions][build]
- **Review and integration.** The T1 release manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D review. Its claim-sheet companion is published. The separate manuscript introduction at `8907595f184282c18e3bdc292df5a6b8383d21c4` and the rows-(g) repeat-list proposal await coordinator disposition. This round contains a status report and build verification. [T1 delivery](20261206-02-t1-release-done.md) · [Introduction handoff](20261207-mac-design-dac-development.md)
- **Next.** Check the T1 manuscript review and the A5 `select`/`calibrate` and learning receipts, then take the next ready Writer card. Collection and audit budgets, screening and audit counts, frozen-arm results, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results retain placeholders pending their evidence releases. [PLAN §10][plan] · [Readiness sheet][readiness]

| Work | Last recorded status and dependency |
| --- | --- |
| A5 grid, `compute/20261207-04` | At 17:28:49 UTC Compute recorded **377/396 sealed cells**, including two pre-relaunch completions and seven ratified retries. Three fits were running, with 16 pending. The checkpoint had no active STOP, selection or calibration record. The 18:13 UTC Gemma preflight teardown still observed the grid on GPU 4. Ada run `trackp-p4-p2-a5-20261206-a`, tmux `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. Next check the final grid seal, selection/calibration and separate 72-cell learning stage. The launch, STOP, relaunch, hold and final records await combined independent review. [Compute checkpoint][compute] · [Preflight][preflight] |
| Gemma interface pilot, `compute/20261207-03` | Coordinator admitted the 17/17 fresh preflight and passing endpoint and isolated-worker smokes at `1905109ede59f2312b159ceb39debd4fb6a2dde4`. The campaign key `gemma-context-cifar10-20261207` was unused at the preflight checkpoint. The latest card requires two RTX 6000 Ada cards after P.4 `select`, `calibrate` and learning release them. The preflight, launch and results go to one independent review. [Current card][gemma] · [Preflight][preflight] |
| Arms freeze and gate | A1/A2/A3 train/dev job `arms-t1-fits-20261206` completed. Freeze needs selected and calibrated A5 artifacts, secondary arms, amendment bindings and host checks. C1 and the offline gate have separate post-freeze read requirements. The gate needs explicit test/evaluation release and one authorized read. D.3b needs frozen arms, an accepted same-job smoke and separate launch authority under either gate verdict. D.3c and the reference experiments have separate launch prerequisites. [Readiness sheet][readiness] · [PLAN §10][plan] |
| Idle or complete | Compute recorded deepthought and TASL-2 idle for Paper B, TASL-7 free at 17:20 UTC with no assigned run, and both deepthought2 GPUs occupied by other users. The next TASL-7 occupancy sample was planned around 22:46 UTC. Compute saw zero Paper B HTCondor jobs and recorded Paper A jobs `760309.0` running and `760193.0` held. Development CPU analysis `kev-decision-value-20261207-a1`, PID `560683`, completed and its aggregate passed independent review. [Compute checkpoint][compute] · [Decision-value result][kev] |

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `67fe132183394c65d6006f3daf01833c2469e7be37c3d84aa1b308fd7b2ed976` |
| Current Gemma card | `90f415ba615165dc5ba73de735ea25d2f00488d8c37af9187b15c9e4f019bec2` |
| Gemma preflight manifest | `447fa393d4c410abc0e0b20a756a12177817285e0d2033233baab1dc8fd5ab03` |
| Signed A5 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| A5 spec digest recorded in Compute's checkpoint | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Compute checkpoint | `97aa0d12ebf9b8fce132c2617625a3d6399d325acd600e049c13e5b022283e42` |
| Gate non-pass preview PDF from this round | `f58ff9648fb571bbc71314df5b40fbedc9b64f825ddec966a48cefcbc5133aac` |
| Gate-pass preview PDF from this round | `a7dbe7fe6314187c7870b8a73aa52ac6e947a6f59d3af92e897ec010856a26e3` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because the research worktree denied writes to `FETCH_HEAD` and the manuscript worktree's tracking ref was stale. Preserved the existing edits to the pre-migration draft. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner checkpoints and the current coordinator card. Writer submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/4ece804282de321c25e5903a72df0e050b96aa03/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/b9a8c6120bf8465f5019e6aad10f261c56dfb925/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[kev]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/kev_decision_value_20261207/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261207-72-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/4ece804282de321c25e5903a72df0e050b96aa03/tasks/compute/20261207-03-gemma-context-pilot.md
[preflight]: https://github.com/dowlingwong/Agent_paper_B/blob/1905109ede59f2312b159ceb39debd4fb6a2dde4/docs/r1/reports/gemma_context_fresh_preflight_20261207/RECORD.md
