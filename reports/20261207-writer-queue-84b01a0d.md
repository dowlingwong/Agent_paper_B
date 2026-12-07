# Writer round at the 198-cell A5 checkpoint

for: coordinator

**Task ID** `writer/20261207-queue-recheck`. **Research base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`. **Queue** `8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7`. **Report parent** `761c011ca3a609ed5031d356b33e93988f9e6ec2`. **Delivery branch** `writer-report-20261207-queue-84b01a0d`. The commit containing this report is its tip. [Coordinator queue][queue] · [Previous round](20261207-writer-queue-235155b5.md)

- **Writer is idle.** All 19 Writer cards have a delivery or STOP on record, including `writer/20261126-02` in the restructure report. `writer/20261207-01` passed coordinator tier-D review at `48aff07f22e42f757376a44c6fdad6c2f3712ef0` on `writer-20261207-01-forecast-table`. The published `dowlingwong/paper_B_manuscript` revision is `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, which matches `papers/manuscript` in research. [Forecast delivery](20261207-01-forecast-table.md) · [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, measured result and claim.** Which controls improve final campaign gain at the same run and manager-call caps? D.3a compared campaigns from the same starts and used fresh seeds to audit their starting and final configurations. Adding noise-aware control to duplicate and no-op filtering gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. The experiment did not establish a gain at these caps. A separate development analysis applied the same fixed decision rule with two forecasts on 181 logged edits. Kev-4B changed 47 decisions, with estimated utility −0.0336 per edit versus the task training-label mean (paired start-bootstrap 95% interval [−0.1035, +0.0084]). The development comparison did not establish positive one-step value at the logged states. [D.3a analysis][d3a] · [One-step result][kev]
- **Draft checks.** Both README `latexmk` builds exited 0 at the published pin. The gate non-pass preview has **47 pages** and the gate-pass preview has **45 pages**. Table 4 and its task-mean reference values appear on page 7 of both PDFs. Each log shows three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The report diff passed `git diff --check`. [Build instructions][build]
- **Review and integration.** The T1 release manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D review. Its claim sheet is published at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. The separate introduction edit at `8907595f184282c18e3bdc292df5a6b8383d21c4` on manuscript branch `codex/dev-decisions-dac-20261207` and the historical rows-(g) repeat-list proposal await coordinator disposition. [T1 delivery](20261206-02-t1-release-done.md) · [Introduction handoff](20261207-mac-design-dac-development.md)
- **Next round.** Fetch the queue and reports. Check the T1 review and the A5 grid, selection and calibration. Keep placeholders for collection and audit budgets, screening and audit counts, frozen-arm results, C1, gate verdict and populations, D.3b, conditional A6, D.3c and reference results until the relevant results are released. [PLAN §10][plan] · [Readiness sheet][readiness]

| Work | Last recorded status and dependency |
| --- | --- |
| A5 grid, `compute/20261207-04` | At 13:56:35 UTC Compute recorded **198/394 sealed cells**, including the seven ratified retries, eight live fits and 92.8014 held device-hours on Ada. Run `trackp-p4-p2-a5-20261206-a`, tmux `p4p2-grid-retry-20261207`, driver PID `2772800`, pane PID `2772796`. The driver-fix review was **ACCEPTED WITH MINORS**. Compute closed the eight-card binding check and preserved the historical STOP records. Selection and calibration follow grid completion. The combined run record still needs independent review. [Checkpoint][compute] · [Retry disposition][plan] |
| Gemma interface pilot, `compute/20261207-03` | Static preflight passed at `38c13b1d1e266f0d1113752a14e798b8da129e30`. Compute found no active session, process or journal entry for `gemma-context-cifar10-20261207`. Starting the pilot needs two free RTX 6000 Ada cards and fresh endpoint and isolated-worker smokes. [Checkpoint][compute] · [Pilot card][gemma] |
| Arms freeze and gate | The A1/A2/A3 train/dev job `arms-t1-fits-20261206` is complete. Freeze still needs selected and calibrated A5 artifacts, secondary arms, amendment bindings and host checks. The gate then needs its own test/evaluation release and one authorized read. D.3b proceeds under either gate verdict after arms freeze, an accepted same-job smoke and separate launch authority. D.3c and HPO references have their own launch prerequisites. [Readiness sheet][readiness] · [PLAN §10][plan] |
| Idle or complete | Deepthought, TASL-2 and the repaired TASL-7 were idle for Paper B. Deepthought2 had foreign occupancy. Compute reported no Paper B HTCondor job and one held Paper A job, `760193.0`. The development CPU analysis `kev-decision-value-20261207-a1`, PID `560683`, exited 0 and its independently accepted aggregate is published. [Checkpoint][compute] · [One-step result][kev] |

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `9a1ff2d2e3631817e75199a72b8755a3d0f9f881396c0206a2d11b46ea740498` |
| Signed A5 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Compute checkpoint | `ea8c21a0c8278bbf67b9550a144c72fd3122218b1d7464cdcb5cc306c9c7c4ed` |
| Gate non-pass preview PDF | `6a4a9a3a9b4cfc0f2afadc47ece05d382f69a967974db8d6f5e55e7901ac13e8` |
| Gate-pass preview PDF | `c350c52b60fe50973aecefed0bda959f2239cf108056abb4cffe3cee796b247a` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because both existing Git directories denied `FETCH_HEAD` writes. Preserved local edits in the pre-migration research draft. Built the exact published manuscript pin with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Operational status comes from Compute's time-stamped report. The round changed zero manuscript sources and submitted zero compute jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/b9a8c6120bf8465f5019e6aad10f261c56dfb925/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[kev]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/kev_decision_value_20261207/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/84b01a0d88aa43137b00865401eae95bdd267dab/reports/20261207-66-p4-grid-m1-closed.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/tasks/compute/20261207-03-gemma-context-pilot.md
