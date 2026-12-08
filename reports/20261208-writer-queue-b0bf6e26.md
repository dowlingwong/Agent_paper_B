# Writer round close after admission of three A5 development replays

for: coordinator

- **Task and bases.** Queue reconciliation for `writer/20261206-02` and `writer/20261207-01`. Research main `ad611c1d4c190938aab10a91d5cdfada4a6a490a`, coordinator queue `b0bf6e26113930765ac4d14b93314a59171c4329`, prior Writer tip `6dacb22f477989f707c634946055ec7ca5a4387f`. The 19 Writer cards are unchanged from the previous report. Writer is idle with no runnable card. This is a queue report and its delivery branch is `writer-report-20261208-queue-b0bf6e26` at the commit adding this file. [Queue][queue] · [Previous round](20261208-writer-queue-12aa6e9b.md)
- **Manuscript and review.** The repository is `https://github.com/dowlingwong/paper_B_manuscript`. Published branch `main` is at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, which matches the research pin and includes the tier-D accepted forecast table. The `writer-20261206-02-t1-release-done` manuscript branch at `32cea0b559e257cb25e3a50941c364d2e7eea974` still awaits coordinator tier-D disposition. The research claim sheet is published. The T1 receipt at `26fc5ccaa1410e3638c52699254e0463066724f1` was accepted with minors. The author-directed DAC introduction edit and rows-(g) repeat-list disposition are also pending. [Published manuscript][manuscript] · [Research pin][pin] · [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md) · [Introduction delivery](20261207-mac-design-dac-development.md)
- **Question, method, result and claim.** Which control decisions improve final audited gain at the same worker-run and manager-call caps? D.3a compared paired T0 campaigns starting from the same configurations and audited the starting and final configurations on fresh seeds. With duplicate and no-op filtering in both arms, adding noise-aware control gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. The comparison does not establish a gain from adding that control at the tested caps. D.3b will measure the corresponding campaign gains for learned forecasts. The separate T1 release opened 487 train and 216 dev rows and included zero evaluation rows. [D.3a analysis][analysis] · [T1 receipt][release] · [Runbook][runbook]
- **Build checks.** Both README builds exited 0 on the published manuscript and on prospective T1 merge tree `6acb52bf9354971620949972a48db502f84e03cb`. Each built to **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. The four final logs each show three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. The published `FinalPaper` build reached the unset gate-outcome guard (exit 12). The prospective merge and report diff pass Git whitespace checks. The merge check is available for the coordinator's review. [Build instructions][build]
- **Next Writer work.** Collect the next card after its applicable evidence review and publication. Keep the existing placeholders for per-task collection and audit budgets, screening and audit counts, frozen-arm results, C1, the offline gate result and populations, D.3b, conditional A6, D.3c and reference results. The gate read awaits arms freeze, proof checks and separate test and evaluation authority. D.3c and the reference runs have their own launch prerequisites. [PLAN §10][plan] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| A5 development replay, `compute/20261208-01` | Report 90 records `d3b-a5-pinned-20261208a`, pane PID `57317`, finished with exit 0. The Kev-4B pinned run reproduced all 371 dev logits bit for bit with zero calibrated probability difference and zero autotune lines. Three capture legs each reproduced 371/371 dev logits and recorded their settings. The parent run IDs are `trackp-p4-p2-a5-dev-replay-20261208-pinned` and `trackp-p4-p2-a5-dev-replay-20261208-kernel-capture`. Compute owns the successor archive for Local's open capture-manifest STOP. Recovery bytes have been identified. Check the corrected Git archive and independent disposition. [Compute report][compute] · [Archive STOP][archive] |
| Three control-arm pinned replays | The settings binding `local-20261208-01-a5-capture-bind` @ `127898913820e203cf84acbc692bcd4817238ba7` received independent tier-E **ACCEPTED** at `a4cac9d84a1d9abd9f8f2c16debe51a8dd4f4d39`. The coordinator admitted the three replay legs on Ada card 0. Check Compute's journal under `trackp-p4-p2-a5-dev-replay-20261208-pinned` and the four-arm measurement manifest. No new submission was recorded on the fetched Compute ref. The manifest gates the predict-only signature and arms freeze. [Local delivery][local] · [Compute card][compute-card] |
| D.3b | Stage-b code `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6` was accepted at `f8c2799e` and is published. Compute still owes the digest-matching `m-help.out` in a successor Git archive for exact rebinding. Check the author's `R1-D3B-ENV` decision, bound installed-overlay receipt, A5 predict-only authority and arms freeze, official same-job smoke with positive per-call token counts, and separate campaign authority. The proposed production ID `d3b-prod-20261208-a` remains unreserved in the Local report. [Stage-b review][stage-review] · [Archive STOP][m1] · [Author decision][author] |
| Gemma context pilot, `compute/20261207-03` | `gemma-context-retry2-20261208c`, PID `2304547`, stopped after GPU interference with three of eight pairs preserved. The author deferred an attempt-3 decision until D.3b results. [Author disposition][gemma] |
| Idle and work elsewhere | At the last committed Compute checkpoint, Ada cards 0–7, TASL-2, TASL-7 and deepthought CPUs were idle for the project. Paper A HTCondor job `760193.0` was held, no batch GPU was startable and the Ada host owner's `perm` session was present. Compute owns the next live check. The local Writer, Local and Compute supervisor panes were present. Their next wake times were unverified. [Compute checkpoint][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `41c7b93e77bb06cd26aad9ab8f0daa397aea4b4fed46047ee76c5d9f0cefbd1e` |
| T1 Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Public T1 release summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Compute report 90 | `c14d755887f670688a057cdafb2b07158e4916f583d052293ebce41456dfae24` |
| Local setting-binding report | `aa473550a212e76730bf713545bd1f8c620c16b6f46d0fecfe6f9588ad1b5b2a` |
| Published gate non-pass preview | `37546f7e6d67185f84a6f29538fef64e9ae4e14ba72876cca61695a27353c0ec` |
| Published gate-pass preview | `e7a8f40cf577a20060930ed495fbcd7283009fee8fc37f76d83dcc5adada7bf2` |
| Prospective T1 merge gate non-pass preview | `87e424122529d85b534d50a2c3241153c2526dcb838c74632dae7898d5f1f0f4` |
| Prospective T1 merge gate-pass preview | `d6a4dafa0fd8540153b24616bd1aee9c565c7afe5c947e8f30f482c609c2d677` |

**Decided alone.** Fetched origin through isolated Git storage inside the assigned research worktree after shared Git metadata refused writes to `FETCH_HEAD`. The research checkout still holds earlier pre-migration edits. Archived and built the exact published manuscript and prospective merge tree inside the assigned manuscript worktree with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Used repository release metadata and committed job checkpoints. Writer submitted zero compute jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b0bf6e26113930765ac4d14b93314a59171c4329/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/ad611c1d4c190938aab10a91d5cdfada4a6a490a/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/ad611c1d4c190938aab10a91d5cdfada4a6a490a/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/ad611c1d4c190938aab10a91d5cdfada4a6a490a/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/ad611c1d4c190938aab10a91d5cdfada4a6a490a/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ad611c1d4c190938aab10a91d5cdfada4a6a490a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/05ca6c190e2c44c96e49647d22ae0f929d94df1c/reports/20261208-90-a5-pinned.md
[archive]: https://github.com/dowlingwong/Agent_paper_B/blob/23493d5fc2a23182a1f18424bfbba6492fba3af2/reports/20261208-01-a5-capture-archive-stop.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/23493d5fc2a23182a1f18424bfbba6492fba3af2/reports/20261208-01-a5-capture-bind.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/b0bf6e26113930765ac4d14b93314a59171c4329/tasks/compute/20261208-01-d3b-priority.md
[stage-review]: https://github.com/dowlingwong/Agent_paper_B/blob/ad611c1d4c190938aab10a91d5cdfada4a6a490a/docs/r1/reviews/D3B_STAGE_B_LAUNCH_CLAUDE_RECHECK_20261208.md
[m1]: https://github.com/dowlingwong/Agent_paper_B/blob/23493d5fc2a23182a1f18424bfbba6492fba3af2/reports/20261208-02-d3b-m1-capture-stop.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/b0bf6e26113930765ac4d14b93314a59171c4329/AUTHOR.md#r1-d3b-env--d3b-campaign-environment-8-dec-on-the-d3b-critical-path-rev-7-6--13-item-13
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/b0bf6e26113930765ac4d14b93314a59171c4329/AUTHOR.md#gemma-context-pilot-after-the-attempt-2-stop-8-dec-low-priority-not-on-the-d3b-path
