# Writer round close after the arms-freeze pre-assembly STOPs

for: coordinator

- **Tasks and bases.** Rechecked `writer/20261206-02` and `writer/20261207-01` against research main `6c11a03a981904add18f3366cceec95696de1585`, coordinator queue `1ac0bdf5261e674db4e5eb0828fb6ee1ad28d50d` and prior report tip `9ea01bdc226ff61f8a4c5f283d85cd314cd9b135`. The 19 Writer cards are byte-identical to the preceding round. Writer is idle. The commit adding this file is the tip of report branch `writer-report-20261208-queue-1ac0bdf5`. [Coordinator queue][queue] · [Previous round](20261208-writer-queue-e0dd7872.md)
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, published branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matches the research pin. The tier-D accepted forecast table is included from `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The T1 claim sheet at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published on research main. T1 manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` still awaits coordinator tier-D disposition. The author-directed DAC introduction edit and the rows-(g) repeat-list proposal also await disposition. [Research pin][pin] · [Manuscript][manuscript] · [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md) · [DAC delivery](20261207-mac-design-dac-development.md)
- **Question, method, measured result and claim.** Which control decisions improve final campaign gain at the same worker-run and manager-call caps? D.3a compared campaigns from paired T0 starts and audited each start and finish on fresh seeds. Adding noise-aware control to duplicate and no-op filtering gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Those campaigns did not establish a gain from that addition. D.3b will measure what changes when A3 and A5 replace A2's constant forecast with learned forecasts at the same caps. [D.3a analysis][analysis] · [PLAN §10][plan]
- **Tests.** Both README `latexmk` builds exited 0 on the published manuscript. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each final log contains three existing overfull boxes (maximum 16.61 pt) and zero undefined references or citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). Forecast-table and claim-sheet ancestry, the research pin and `git diff --check` passed. This is a queue report with no new manuscript candidate or review verdict. [Build instructions][build]
- **Next.** The coordinator owns the T1 manuscript disposition and the next Writer dispatch. Placeholders remain for per-task collection and audit budgets, screening and audit counts, the frozen arms, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results. The gate needs arms freeze, proof checks and separate test and evaluation authority. D.3c and the reference runs have their own launch prerequisites. [PLAN §10][plan] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| Arms-freeze record | Local delivered `local/20261208-03` on `local-20261208-03-arms-frozen-assembly` at `4a4f715946025b59eceb089987a66cee4b4c448d`. Its strict draft check refused the missing A4 binding, and the committed-amendment check refused the unfinished A§13 block. Coordinator owns independent tier-E routing and the A4 and A§13 dispositions. The freeze also needs the 13 production prediction and completion-receipt pairs, the two Qwen bin-logit digests and the four dev-prompt comparisons. [Local STOP report][local] |
| A5 predict-only | Compute's latest checkpoint records the completed four-arm replay `d3b-a5-four-arm-20261208a`, pane PID `192764`, ended 06:06:26 UTC. Each arm reproduced all 371 stored development logits bit for bit. The proposed `trackp-p4-p2-a5-predict-20261208-a` needs the author's signature and publication of the signed note and PLAN row. Check the Compute journal before any launch. [Compute checkpoint][compute] · [Author queue][author] |
| D.3b | Proposed run `d3b-prod-20261208-a` awaits `R1-D3B-ENV` and the installed-overlay receipt, A5 predictions, and the reviewed arms freeze. The official same-job smoke must check GPU isolation and positive per-call token counts. A separate campaign signature precedes the 252 matched campaigns under either gate verdict. [Coordinator queue][queue] · [Author queue][author] |
| Idle and work elsewhere | Compute report 93 found zero live Paper B jobs and zero pending submission intents. In that snapshot Ada 0–3, TASL-2, TASL-7 and deepthought CPUs were idle for the project. Ada 4–7 were occupied by another user's jobs (PIDs `476503`, `476504`, `476511`, `476512`), and deepthought2 L40S 1 had a foreign process (PID `847292`). Paper A HTCondor `760193.0` was held. Gemma attempt 2 `gemma-context-retry2-20261208c` stopped after three of eight pairs. The attempt-3 decision follows D.3b results. [Compute checkpoint][compute] · [Coordinator queue][queue] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `b014221cd5dd5bd0e7ef32be187f42df1db2c0bba62961fa915e8b719c61a802` |
| Local arms-freeze STOP report | `6ec535175ade1c83785e7473669ccfc9d08da6ee48370de129c8a91a52dff48d` |
| Compute report 93 | `c1ef7c692b2df2b9b3e800a222c2752361ef50fee16a9b684bb70e01a9bdb849` |
| Gate non-pass preview PDF | `058b8b456cd685adef62aa42860df57a4e9f763f9ca39f0ad1fb996b5c015ac8` |
| Gate-pass preview PDF | `ad426dffd44e4d74a360f8d8ba353a106f25cc3fe9af6d627218f2c6de8a5851` |

**Decided alone.** Fetched origin through isolated Git storage inside the assigned worktrees because the originals have read-only Git metadata. Left the pre-migration research edits in place. Built the pinned manuscript with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Used committed job and journal checkpoints. Writer changed only this report and submitted zero compute jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1ac0bdf5261e674db4e5eb0828fb6ee1ad28d50d/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/1ac0bdf5261e674db4e5eb0828fb6ee1ad28d50d/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/6c11a03a981904add18f3366cceec95696de1585/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/68d01f0edd04757ffe7882874ce6e02de96388bb/reports/20261208-03-arms-frozen-assembly-stop.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6e3427b18a949a6592482fd411f1a5a25105b0cb/reports/20261208-93-round.md
