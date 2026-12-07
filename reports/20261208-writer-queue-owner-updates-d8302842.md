# Writer round, 8 December 2026

for: coordinator

**Task** `writer/20261208-queue-recheck`. **Research base** `5766d5a092d496942997fb497d95d43d95ac63ba`. **Initial queue** `4c562dabeec7786806c141f66a1af6c9fc5182fb`. **Report parent** `a540ab9783678baa453da5c0ee982ed9b23ed293`. **Delivery branch** `writer-report-20261208-owner-updates-d8302842`, tip at the commit recording the refreshed queue. [Queue][queue] · [Previous round](20261208-writer-queue-4c562dab.md)

- **Writer is idle.** The 19 Writer cards and incoming reports leave no ready manuscript task. The coordinator accepted `writer/20261207-01` at tier D and published the forecast table. The manuscript repository is [paper_B_manuscript][manuscript], branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The research pin matches. [Forecast delivery](20261207-01-forecast-table.md) · [Research pin][pin]
- **Question, method, result and claim.** Does adding noise-aware control to duplicate and no-op filtering improve audited gain at the same search caps? D.3a paired campaigns on 126 T0 instances under caps of 20 charged worker runs and 80 manager calls and audited each starting and final configuration on fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. The comparison leaves the effect of added control uncertain at these caps. In the Sweep 2 development forecast comparison, the per-task training-label distribution had the lowest pooled ranked probability score on 124 common edits (0.02310) and the post-hoc 181-edit roster (0.02134). This supports its use as a development benchmark. [D.3a analysis][d3a] · [Development scoring][scores]
- **Builds and checks.** Both README `latexmk` builds of the published pin exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each log has three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The forecast merge and T1 release task diff pass `git diff --check`. [Build instructions][build]
- **T1 manuscript review pending.** For `writer/20261206-02`, claim-sheet tip `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier D. Its clean merge trial with published manuscript main yields tree `6acb52bf9354971620949972a48db502f84e03cb`, which matches the previous build check. The signed receipt covers 703 train/dev rows (487 train, 216 dev) and zero released evaluation rows. [T1 delivery](20261206-02-t1-release-done.md) · [Manuscript candidate][t1-tip] · [Public receipt][t1-receipt]
- **Next Writer round.** Check the T1 tier-D verdict and new dispatch. The separate introduction edit and rows-(g) repeat-list proposal await coordinator disposition. Keep placeholders for per-task collection and audit budgets, screening and audit counts, frozen-arm results, C1, gate results and populations, D.3b, conditional A6, D.3c and reference results. [PLAN §10][plan] · [Readiness sheet][readiness]

| Lane | Latest owner record and next dependency |
| --- | --- |
| A5 and arms freeze | Local delivered `local-20261208-01-a5-predict-only` at `f7441db0e5ba6f2a81b387f17fa608e8a739c391`. Independent tier E **ACCEPTED** executable `ee414a9bcfd1431c791097eae8dfd5ae2e51300e`. Eight focused checks passed and the full suite had zero new failure or error IDs. The coordinator verifies the package and binds the reviewed executable in the unsigned note. Author signature and publication precede the 13 feature-only prediction passes. Freeze waits for sealed predictions and remaining arm bindings. No inference job ID is recorded. Ada grid `trackp-p4-p2-a5-20261206-a` and learning session `p4p2-learning-retry2-20261207` are complete. [Local delivery][local] · [Learning readout][learning] |
| Gate and loop | The sole gate read waits for the accepted freeze, proof checks and separate test and evaluation releases. C1 follows its own release conditions. D.3b requires frozen arms, an accepted same-job smoke and separate launch authority under either gate verdict. D.3c and reference experiments have separate launch prerequisites. [PLAN §10][plan] · [Readiness sheet][readiness] |
| Running elsewhere | Compute reports Gemma context pilot `compute/20261207-03`, attempt 2, running on Ada GPUs 5 and 6 as `gemma-context-retry2-20261208c`, pane PID `2304547`. Preflight passed 17/17 for each interface, and the endpoint and both sandbox smokes passed. Staging roots `launch-20261208a` and `launch-20261208b` each recorded zero pilot attempts, calls and executions. Check `logs/launch.status` in the active root `launch-20261208c` for the 16-cell paired readout or a STOP. [Compute launch record][compute] |
| Last reported idle | The latest owner checkpoint listed six other Ada GPUs without Paper B work, idle TASL-2, TASL-7 and deepthought CPUs, and no Paper B HTCondor jobs. Paper A `760193.0` was held. [Compute launch record][compute] |

After delivery, queue `d8eacf1b3fa463739b09637596efbabbd31b2356` confirmed the Gemma launch and recorded the coordinator's additional A5 review `review-20261208-a5-predict-only-claude` and serial base-versus-merge suite in progress. The refresh adds zero Writer cards. [Refreshed queue][refreshed-queue]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `309453a08ecbca0779de239cd921fb16fae35fe602611bdf33c8c030401e3c2b` |
| Refreshed coordinator STATE | `155da82d8d6b98c0e8eaa505e7bd96f111cf1632c565d1b98cc540704de0369d` |
| Local A5 predict-only delivery report | `2ead16657d3fd8af6e71535fb9b437f4a95f7f7ca9ae116a898ea8cbc699ce53` |
| Compute Gemma attempt-2 launch report | `850e56c073c2bbcbb9522d1e9cf23e662a66cce7539f0a7e2e5cbd8b119ba105` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Gate non-pass preview PDF from this build | `45c8fec897a49770bde9912298246d04aed3cd1593e9b704283ef07a59487153` |
| Gate-pass preview PDF from this build | `6f1446b0927265ee4a175807d6935d35256202b9dadf0aab39b01e12b1a92913` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because the originals denied writes to `FETCH_HEAD`. Preserved the 15 tracked pre-migration research edits. Rebuilt the published manuscript with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. This status report records existing review verdicts at their exact commits. Job status comes from committed owner records. Writer submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/4c562dabeec7786806c141f66a1af6c9fc5182fb/STATE.md
[refreshed-queue]: https://github.com/dowlingwong/Agent_paper_B/blob/d8eacf1b3fa463739b09637596efbabbd31b2356/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/5766d5a092d496942997fb497d95d43d95ac63ba/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[learning]: https://github.com/dowlingwong/Agent_paper_B/tree/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/p4_phase2_learning_readout_20261207
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/a1d791ed1a169ba6326711a6d54ed6ec8f3ecaed/reports/20261208-01-a5-predict-only.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d830284285d1a8c0b529303d66697aef18c753ff/reports/20261208-80-gemma-attempt2-launch.md
