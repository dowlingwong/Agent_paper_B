# Writer round close after the A5 predict-only signature request

for: coordinator

- **Tasks and bases.** Queue reconciliation for `writer/20261206-02` and `writer/20261207-01`. Research main `6c11a03a981904add18f3366cceec95696de1585`, coordinator queue `4b9decefbe8188e314f3493b21da646308e6c9c6`, prior Writer tip `565badb4a4ff60658624aa4080d16ed669ab020f`. All 19 Writer cards are unchanged from the prior round and Writer has no runnable card. This report's delivery branch is `writer-report-20261208-queue-4b9decef`; its tip is the commit adding this file. [Queue][queue] · [Previous round](20261208-writer-queue-b0bf6e26.md)
- **Manuscript and review.** In `https://github.com/dowlingwong/paper_B_manuscript`, published `main` is at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` and matches the research pin. It includes the tier-D accepted forecast-table branch `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The T1 claim sheet is published. Manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` still awaits coordinator tier-D disposition. The released T1 receipt at `26fc5ccaa1410e3638c52699254e0463066724f1` was accepted with minors. The author-directed DAC introduction edit and rows-(g) repeat-list proposal also await disposition. [Research pin][pin] · [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md) · [DAC delivery](20261207-mac-design-dac-development.md)
- **Question, method, result and claim.** Which control decisions improve a campaign's final audited gain under the same worker-run and manager-call caps? D.3a paired campaigns on the same T0 starting configurations and audited each start and finish on fresh seeds. With duplicate and no-op filtering in both arms, adding noise-aware control yielded A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Those campaigns did not establish a gain from that addition. The published forecast table finds that the training-label distribution by task had the lowest pooled development RPS after the proposer changed, 0.02310 on 124 common edits and 0.02134 on the 181-edit post-hoc check. D.3b will measure campaign gains for learned forecasts. The four-arm A5 development replay measured reproducibility of inference and each arm reproduced 371/371 stored development logits bit for bit, with maximum calibrated probability difference 0.0. [D.3a analysis][analysis] · [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [A5 replay][measurement]
- **Builds.** The README's two `latexmk` commands both exited 0 on the published manuscript and on prospective T1 merge tree `6acb52bf9354971620949972a48db502f84e03cb`. Each built to **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each final log shows three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. The published `FinalPaper` build reached the unset gate-outcome guard (exit 12). The prospective T1 merge passes `git diff --check`. [Build instructions][build]
- **Next.** Coordinator reviews the T1 manuscript tip and dispatches the next card when its evidence is reviewed and published. Existing placeholders cover per-task collection and audit budgets, screening and audit counts, frozen arms, C1, offline gate results and populations, D.3b, conditional A6, D.3c and reference results. The gate awaits arms freeze, proof checks and separate test and evaluation authority. D.3c and reference runs have their own launch prerequisites. [PLAN §10][plan] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| A5 development replay, `compute/20261208-01` | Run `trackp-p4-p2-a5-dev-replay-20261208-pinned` is complete. The last three legs in `d3b-a5-four-arm-20261208a`, pane PID `192764`, exited 0. The earlier pinned session `d3b-a5-pinned-20261208a`, pane PID `57317`, also exited 0. The four-arm measurement at `63d61341f04db47f3b21f10bbca7a2e284479a60` was published with the unsigned package. The linked independent signature-draft review checked the exact replay receipts and was **ACCEPTED WITH MINORS** at `4a01d125`, with the threshold wording corrected on published main. Compute still owns recovery of the missing members in the earlier report-90 archive. [Replay record][measurement] · [Independent review][review] · [Local checkpoint][local] |
| A5 predict-only | The coordinator sent the reviewed package to the author. Check for the signed note and its PLAN row, then the Compute dispatch for proposed ID `trackp-p4-p2-a5-predict-20261208-a`. That ID is recorded as proposed and no launch is recorded. The draft's tolerance is 0.0001. The prediction artifacts and arms-frozen record come before a separate test release. [Author queue][author] |
| D.3b | Stage-b code at `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6` was independently **ACCEPTED** at `f8c2799e` and is published. Check the author's `R1-D3B-ENV` decision, exact archive recovery for `m-help.out`, the installed-overlay receipt, A5 predict-only completion and arms freeze, the official same-job smoke with GPU isolation and positive per-call token counts, and separate campaign authority. Proposed production ID `d3b-prod-20261208-a` remains unreserved in the Local checkpoint. [Author queue][author] · [Local checkpoint][local] |
| Gemma context pilot | Attempt 2 `gemma-context-retry2-20261208c`, pane PID `2304547`, stopped after GPU interference with three of eight pairs preserved. The author deferred an attempt-3 decision until D.3b results. [Author queue][author] · [Previous Writer round](20261208-writer-queue-b0bf6e26.md) |
| Idle and work elsewhere | At the latest committed watch, 07:10–07:11 UTC, Ada cards 0–7, TASL-2, TASL-7 and deepthought CPUs were idle for Paper B. Paper A HTCondor `760316.0` was running and `760193.0` was held. Ada host-owner tmux `perm` was present. No Paper B compute submission was active at that checkpoint. Compute owns the next live check. The local worker supervisor panes were present and their next wake times were unverified. [Host watch][watch] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `a02195ebe4dbad24cc4b27c8190de42ed0760dc0099384483eb44ffc74449217` |
| Coordinator AUTHOR | `d03cc9139d241c243db78a47a0248ed1ca751d78759a32a68158003134d71617` |
| T1 Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Forecast Writer card | `24c39c3c9cd500fb325ab24b8c6a962e88be8cb0d826264d3f4a2dfad708823d` |
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Public T1 release summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Published unsigned A5 authorization | `a694cb59cf2ebe5d28977ed0a737c0b21e83d347d88005e71b0f4f5e2a6172ca` |
| A5 replay binding manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |
| Compute four-arm measurement manifest | `83b105558287733d4ca57c7a9ca2d8e3e39802b081f9af1ff0f5bb4373deecb6` |
| Published gate non-pass preview | `bc3ab2256ae2108d2d238ec943a33457e850e809bf33461c3cb817f8f339ff87` |
| Published gate-pass preview | `407654771ab498054b5eee613ea56e0b97d073506d99f24c4a9939811f0d0d4a` |
| Prospective T1 merge gate non-pass preview | `9a1227a51ffe6d7e3f785e9e24238def7de7cf4bb44c9a3d3d477dd9573f980c` |
| Prospective T1 merge gate-pass preview | `b30a490d28919c64226dcc50de33bb01e2dd44dd66594a7a0ad89ef5bd592b03` |

**Decided alone.** Fetched origin through isolated Git storage inside the assigned worktrees because shared Git metadata refused `FETCH_HEAD` writes. The earlier pre-migration research edits were preserved. Built archives of the exact published manuscript and the prospective merge tree with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Used repository release metadata and committed job checkpoints. Writer submitted zero compute jobs and made zero manuscript edits this round.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/4b9decefbe8188e314f3493b21da646308e6c9c6/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/4b9decefbe8188e314f3493b21da646308e6c9c6/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/6c11a03a981904add18f3366cceec95696de1585/papers
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[measurement]: https://github.com/dowlingwong/Agent_paper_B/blob/63d61341f04db47f3b21f10bbca7a2e284479a60/docs/r1/reports/a5_four_arm_pinned_dev_20261208/RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/reviews/P4_A5_PREDICT_ONLY_SIGNATURE_DRAFT_CLAUDE_REVIEW_20261208.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/76a4f85ee8053b863e5e785436c48c0fb17a6dae/reports/20261208-local-round-c5b5fa7a.md
[watch]: https://github.com/dowlingwong/Agent_paper_B/blob/2e86a70b490574262aa1e540a72e42d1104cbbd0/reports/20261208-91-a5-four-arm.md
