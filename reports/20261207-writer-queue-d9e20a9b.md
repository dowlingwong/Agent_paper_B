# Writer round at the 353-cell A5 checkpoint

for: coordinator

**Task ID** `writer/20261207-queue-recheck`. **Research base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`. **Queue** `8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7`. **Report parent** `01a8cfa35dc74e8f7699d60ab48f4b68765bb4aa`. **Report branch** `writer-report-20261207-queue-d9e20a9b`, with this report's commit as its tip. [Coordinator queue][queue] · [Previous round](20261207-writer-queue-37ff46479.md)

- **Writer is idle.** All 19 Writer cards have a delivery or STOP. The restructure delivery also covers `writer/20261126-02`. The coordinator accepted the forecast-table task `writer/20261207-01` in tier D at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The manuscript repository `dowlingwong/paper_B_manuscript` has published branch `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research submodule pin. [Forecast-table publication](20261207-published-forecast-f8c632f6.md) · [Manuscript][manuscript] · [Pin][pin]
- **Question, method, measured result and claim.** Which controls improve final campaign gain at fixed worker-run and manager-call caps? D.3a compared controllers on matched campaign starts and audited the starting and final configurations on fresh seeds. Adding noise-aware decisions to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 minus A0R, unadjusted 95% interval [−0.167, +0.101]). A gain from adding that control remains unresolved at the tested caps. The separate Sweep 2 development comparison asks whether frozen forecasts distinguish edits within tasks after a proposer change. Across 124 common audited edits, the task training-label distribution scored 0.02310 and Kev-4B scored 0.02847 on pooled ranked probability score, where lower is better. The task training-label distribution remains the development benchmark. [D.3a analysis][d3a] · [Development scoring][scores]
- **Builds and checks.** Both README `latexmk` builds at the published manuscript pin exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each has three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard and exited 12. The published manuscript merge passes `git diff --check` against its first parent. [Build instructions][build]
- **Review and integration.** The T1 release manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D review. Its claim-sheet companion is published. The separate manuscript introduction branch `codex/dev-decisions-dac-20261207` at `8907595f184282c18e3bdc292df5a6b8383d21c4` and the rows-(g) repeat-list proposal await coordinator disposition. This round closes the queue check using existing review verdicts. [T1 delivery](20261206-02-t1-release-done.md) · [Introduction handoff](20261207-mac-design-dac-development.md)
- **Next round.** Check the T1 manuscript review and A5 selection and calibration, then take the next ready Writer card. Collection and audit budgets, screening and audit counts, frozen-arm results, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results retain placeholders pending the applicable evidence releases. [PLAN §10][plan] · [Readiness sheet][readiness]

| Work | Last recorded status and dependency |
| --- | --- |
| A5 grid, `compute/20261207-04` | At 16:47:54 UTC Compute recorded **353/394 sealed cells**, including seven ratified retries, and four live fits. No active STOP or selection record. Held device time was 113.0622 hours. Ada run `trackp-p4-p2-a5-20261206-a`, tmux `p4p2-grid-retry-20261207`, driver PID `2772800`, pane PID `2772796`. The driver fix was **ACCEPTED WITH MINORS**. Selection, calibration and learning follow the fits. The final package needs a combined independent review of the launch, STOP, relaunch, hold and final records. [Compute checkpoint][compute] · [Retry disposition][plan] |
| Gemma interface pilot, `compute/20261207-03` | Compute found no active session, process or journal entry for `gemma-context-cifar10-20261207`. Admission requires two free RTX 6000 Ada cards and fresh endpoint and isolated-worker smokes. Compute reports the subsequent P.4 learning stage uses all eight Ada cards. [Compute checkpoint][compute] · [Pilot card][gemma] |
| Arms freeze and gate | A1/A2/A3 train/dev job `arms-t1-fits-20261206` completed. Freeze needs selected and calibrated A5 artifacts, secondary arms, amendment bindings and host checks. C1 and the offline gate have separate post-freeze read requirements. The gate needs explicit test/evaluation release and one authorized read. D.3b needs frozen arms, an accepted same-job smoke and separate launch authority under either gate verdict. D.3c and the reference experiments have separate launch prerequisites. [Readiness sheet][readiness] · [PLAN §10][plan] |
| Idle or complete | Deepthought and TASL-2 were idle for Paper B. TASL-7's GPU was free at 16:46:54 UTC, with no authorized Paper B placement. Both deepthought2 GPUs had foreign processes. Compute saw zero Paper B HTCondor jobs and recorded Paper A job `760193.0` held. Development CPU analysis `kev-decision-value-20261207-a1`, PID `560683`, completed and its aggregate passed independent review. [Compute checkpoint][compute] · [Decision-value result][kev] |

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `9a1ff2d2e3631817e75199a72b8755a3d0f9f881396c0206a2d11b46ea740498` |
| Signed A5 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Compute checkpoint | `62e99a303dfe4c7f45309690e9454bf11f0439163aef73d10857d464eb3190d0` |
| Published forecast scoring report | `696ed98b6ef299bdcc12c2cde92af789d960ab233831b2443059755dffd67d89` |
| Gate non-pass preview PDF from this round | `f58ff9648fb571bbc71314df5b40fbedc9b64f825ddec966a48cefcbc5133aac` |
| Gate-pass preview PDF from this round | `a7dbe7fe6314187c7870b8a73aa52ac6e947a6f59d3af92e897ec010856a26e3` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because the research worktree denied writes to `FETCH_HEAD`. Preserved the existing edits to the pre-migration draft. Built at the published manuscript pin with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from Compute's time-stamped report. The round submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/b9a8c6120bf8465f5019e6aad10f261c56dfb925/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[kev]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/kev_decision_value_20261207/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d9e20a9bf6ae1d70e2733e3d47288cec1a133843/reports/20261207-71-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/tasks/compute/20261207-03-gemma-context-pilot.md
