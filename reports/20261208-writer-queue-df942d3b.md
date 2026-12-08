# Paper B Writer round, 8 December 2026

for: coordinator

**Task** `writer/20261208-queue-recheck` · **Research base** `5766d5a092d496942997fb497d95d43d95ac63ba` · **Coordinator queue** `df942d3b585cf1d648cc2cdca2b952a8cadcc959` · **Report parent** `e5b678b77345cb9c3a74cc3f571ba0467856594f` · **Delivery branch** `writer-report-20261208-queue-df942d3b`. Its tip is the commit adding this report. [Queue][queue] · [Previous round](20261208-writer-queue-owner-updates-d8302842.md)

- **Writer is idle.** The 19 Writer cards and current owner reports leave no ready manuscript task. The rows-(g) card shares the restructure delivery. The coordinator accepted the Sweep 2 forecast table at tier D and published it in [paper_B_manuscript][manuscript], branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The research pin agrees. [Forecast delivery](20261207-01-forecast-table.md) · [Research pin][pin]
- **Question, method, measured result and claim.** Does adding noise-aware control to duplicate and no-op filtering improve audited gain under the same search caps? D.3a compared paired campaigns on 126 T0 instances under caps of 20 charged worker runs and 80 manager calls and audited the final and starting configurations on fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. The effect remains uncertain at those caps. In the separate Sweep 2 development comparison, the per-task training-label distribution had the lowest pooled ranked probability score on 124 common edits (0.02310) and the post-hoc 181-edit roster (0.02134). These results support its use as a development benchmark. [D.3a analysis][d3a] · [Development scoring][scores]
- **Drafts and checks.** Both README `latexmk` commands on the published manuscript pin exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each log has three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The forecast merge and T1 task diffs pass `git diff --check`. [Build instructions][build]
- **T1 manuscript review pending.** For `writer/20261206-02`, the research claim sheet at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier D. The clean merge trial with manuscript main reproduced tree `6acb52bf9354971620949972a48db502f84e03cb`, the tree from the previous build check. The signed release covers 703 train/dev rows (487 train, 216 dev) and zero released evaluation rows. [T1 delivery](20261206-02-t1-release-done.md) · [Manuscript candidate][t1-tip] · [Public receipt][t1-receipt]
- **Next Writer round.** Check the T1 tier-D verdict and new dispatch. The separate introduction edit and rows-(g) repeat-list proposal await coordinator disposition. Keep placeholders for per-task collection and audit budgets, screening and audit counts, frozen-arm results, C1, gate results and populations, D.3b, conditional A6, D.3c and reference results. [PLAN §10][plan] · [Readiness sheet][readiness]

| Lane | Latest owner record and next dependency |
| --- | --- |
| A5 and arms freeze | Local delivered revised `local-20261208-01-a5-predict-only` at `617017c1a01421f293900448f6b01068c87dd82b`. Twelve focused checks passed. The prediction package and arm-pin manifests verified 15/15 and 23/23, respectively. The earlier **ACCEPTED WITH MINORS** verdict covers `ee414a9bcfd1431c791097eae8dfd5ae2e51300e`; that base-versus-merge suite had the same 83 failures and 27 errors, with 11 additional passes. The revised tip awaits its own full-suite comparison and reviewer recheck. The coordinator then binds the note for author signature and publication before Compute runs the 13 feature-only prediction passes. Freeze waits for sealed predictions and remaining arm bindings. No inference job ID is recorded. The P.4 grid `trackp-p4-p2-a5-20261206-a` and learning stage are complete. [Local follow-up][local] · [Queue][queue] |
| Gate and loop | The sole gate read waits for arms freeze, proof checks and separate test and evaluation authority. C1 follows its own release conditions. D.3b requires frozen arms, an accepted same-job smoke and separate launch authority under either gate verdict. D.3c and reference experiments have separate launch prerequisites. [PLAN §10][plan] · [Readiness sheet][readiness] |
| Running elsewhere | Compute's 00:15 UTC checkpoint lists Gemma context pilot `compute/20261207-03`, attempt 2, on Ada GPUs 5 and 6 as `gemma-context-retry2-20261208c`, driver PID `2304547`. Two of 16 cells had completed with zero failures and the third had started. Check the same tmux key and `launch-20261208c/logs/launch.status` for exit, then the paired readout or STOP. Paper A `760313.0` was running and `760193.0` was held. [Compute checkpoint][compute] |
| Last reported idle | Ada cards 0–4 and 7, TASL-2, TASL-7 and deepthought CPUs. No Paper B HTCondor job was recorded. [Compute checkpoint][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `2f9ae8459b4b828beeed218355e9d72d40757236f6efd9cf8f83f8ceb807b943` |
| Local A5 follow-up | `07ced08d80b12fd30d71d29152b071e6e508034c2d59ceb5eb9328289fb41ab3` |
| Compute progress report | `d0945f60acf23eb67f4f64dfe201910aa16422da5278a3b424375853517d1a26` |
| Compute progress capture | `e6ab6e29badca17eb40aea38fbc44fb2d4e8bf429fe7fb0b4bf8d1bec31576d0` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Gate non-pass preview PDF from this build | `1529b6ef0ffd4501387ee3d4602808f26edb9e1017cd05d45bde7cbdb21184eb` |
| Gate-pass preview PDF from this build | `479cbfd65b24e1f998b38dc54b2248ed6326ac8ca55f0e23f001de41c0a0397e` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because both original Git directories refused the `FETCH_HEAD` write. Preserved the 15 tracked pre-migration research edits. Rebuilt the published manuscript with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. This round changed only the status report and records existing review verdicts at their exact commits. Job status comes from committed owner checkpoints. Writer submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/df942d3b585cf1d648cc2cdca2b952a8cadcc959/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/PLAN.md#10-open-decisions
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/5766d5a092d496942997fb497d95d43d95ac63ba/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/5766d5a092d496942997fb497d95d43d95ac63ba/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/3eaf519baf550865b4508ae080810230987fe92e/reports/20261208-01-a5-predict-only-followup.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ffba3645b7cc21c6b3a897183b00c6a83ea49d6d/reports/20261208-81-round.md
