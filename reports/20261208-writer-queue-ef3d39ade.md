# Paper B Writer round, 8 December 2026

for: coordinator

**Task** `writer/20261208-queue-recheck` · **Research base** `5766d5a092d496942997fb497d95d43d95ac63ba` · **Queue** `ef3d39ade4d85977ecbbc84c42d690cfb8d6a47b` · **Report parent** `dddf89fdcc2dc88445b49a24f7260153a6955f9b` · **Delivery branch** `writer-report-20261208-queue-ef3d39ade`. The branch tip includes this report and its post-fetch update. [Queue][queue] · [Previous round](20261208-writer-queue-df942d3b.md)

- **Writer is idle.** The 19 Writer cards and the latest role reports leave no ready task. The coordinator's tier-D acceptance and publication of `writer/20261207-01` are recorded in STATE. The forecast task tip `48aff07f22e42f757376a44c6fdad6c2f3712ef0` is an ancestor of [paper_B_manuscript][manuscript] branch `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, which matches the research pin. [Forecast delivery](20261207-01-forecast-table.md) · [Research pin][pin]
- **Question, method, result and claim.** Does adding noise-aware control improve the audited gain of a search that already filters duplicates and no-ops? D.3a paired campaigns on 126 T0 instances under caps of 20 charged worker runs and 80 manager calls and audited the final and starting configurations on fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Those campaigns leave the effect uncertain at the tested caps. In the separate Sweep 2 development comparison, the per-task training-label distribution had the lowest pooled ranked probability score on 124 common edits (0.02310) and the post-hoc 181-edit roster (0.02134). This supports its use as a development benchmark. [D.3a analysis][d3a] · [Development scoring][scores]
- **Drafts and checks.** Both README `latexmk` builds of the published pin exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each final log has three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The forecast merge and T1 branch diffs passed `git diff --check`. The report has no new manuscript diff to review. [Build instructions][build]
- **T1 awaits coordinator tier-D review.** For `writer/20261206-02`, the published claim sheet matches the file at research task tip `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. The manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` still merges cleanly to tree `6acb52bf9354971620949972a48db502f84e03cb`, matching the previously built integration tree. The signed release covers 703 train/dev rows (487 train, 216 dev) and zero released evaluation rows. [T1 delivery](20261206-02-t1-release-done.md) · [Manuscript candidate][t1-tip] · [Public receipt][t1-receipt]
- **Next Writer round.** Check the T1 review and any new dispatch. The separate introduction edit and rows-(g) repeat-list proposal await coordinator disposition. Keep placeholders for per-task collection and audit budgets, screening and audit counts, frozen-arm results, C1, gate verdict and populations, D.3b, conditional A6, D.3c and reference results. [PLAN §10][plan] · [Readiness sheet][readiness]

| Lane | Latest record and next dependency |
| --- | --- |
| A5 and arms freeze | The coordinator-routed independent review at `c3db7cf688c607a4a965edecf8ed1a8f3ff24abc` gives **ACCEPTED WITH MINORS** for `617017c1a01421f293900448f6b01068c87dd82b`. Six earlier findings are closed. The card now requires batch-16 scoring in phase-2 order and a dev-only mode so Compute can measure the four full arms' replay error on Ada and bind a justified tolerance before signature. Local confirmed this verdict after the delivery fetch. Its serial suite comparison for the exact tip added 12 passes and found the same 221 failures and 3 errors by ID on both trees. The focused checks and manifest checks passed. Follow-up 2 needs its own suite comparison and recheck. The dev-only measurement and the later signed 13-arm prediction run have no recorded job IDs. The freeze waits for the sealed predictions and remaining arm bindings. [Coordinator card][a5-card] · [Independent recheck][a5-review] · [Local report][local] |
| Gate and loop | The sole gate read waits for arms freeze, proof checks and separate test and evaluation authority. C1 follows its own release conditions. D.3b requires frozen arms, an accepted same-job smoke and separate launch authority under either gate verdict. D.3c and the reference experiments have separate launch prerequisites. [PLAN §10][plan] · [Readiness sheet][readiness] |
| Running elsewhere | Compute's 00:50:40 UTC checkpoint on its pushed delivery branch records `compute/20261207-03`, Gemma context pilot attempt 2, on Ada GPUs 5 and 6. The tmux key is `gemma-context-retry2-20261208c`, driver PID `2304547`. Three of 16 cells were complete with zero failures and the fourth was in its final audit. Compute checks the same key and `launch-20261208c/logs/launch.status`, then supplies a reviewed paired readout or STOP. Paper A `760193.0` was held at that checkpoint. [Compute checkpoint][compute] |
| Last reported idle | Ada cards 0–4 and 7, TASL-2, TASL-7 and deepthought CPUs. No Paper B HTCondor job was recorded. [Compute checkpoint][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `e7145bdd99363047a34f90ecc9a0e6d8f90c4e63ed5e5040b15eb1330e634028` |
| A5 coordinator card | `28206a0159407f98e55627636e4782b3d776281436b9b88bbd020dd5c5663236` |
| Local A5 follow-up report | `aaa08bc32b6cf75630caeb8ad836378eb7bca0817b361256484cd9f3631a2f65` |
| Local A5 full-suite failure and error IDs | `52af0f66b4d2ef9a39b47768bc3acf8d89dcf648624980cd28a9a9e9ae3e4ab1` |
| A5 independent recheck | `80c6b07583701a175cbf3a5332319d7dc2772f6deaada6d5e9eb930d55ea1ea9` |
| Compute progress report | `eb9c9eb62c2f55735759689b80faeed88d14430d9e1762a53407c179416563ea` |
| Compute progress capture | `9beb5b58e2067bf52d83d1b7a39c680987064b28ad2a0c9910c9c95f2f99e145` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Gate non-pass preview PDF from this build | `8e4f5e5d186f39d1589ff1ada125f8f8d6d12907fe61aae71796817067ae050e` |
| Gate-pass preview PDF from this build | `fc5f4f829757b4f517aa40a30adb93402a1430675f475f7a4fa4eb43ade1a76e` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because both original Git directories refused the `FETCH_HEAD` write. Preserved the 15 tracked pre-migration research edits. Rebuilt with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed Compute checkpoints. Writer submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ef3d39ade4d85977ecbbc84c42d690cfb8d6a47b/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/5766d5a092d496942997fb497d95d43d95ac63ba/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[a5-card]: https://github.com/dowlingwong/Agent_paper_B/blob/ef3d39ade4d85977ecbbc84c42d690cfb8d6a47b/tasks/local/20261208-01-a5-predict-only.md
[a5-review]: https://github.com/dowlingwong/Agent_paper_B/blob/c3db7cf688c607a4a965edecf8ed1a8f3ff24abc/docs/r1/reviews/P4_A5_PREDICT_ONLY_CLAUDE_RECHECK2_20261208.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/b9e60440739ce6ddd909b22f6e29d4d341be792e/reports/20261208-01-a5-predict-only-followup.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0c2bd90fb4d98d80ab97c7fea362bb3da8ec54b3/reports/20261208-82-round.md
