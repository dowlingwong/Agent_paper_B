# Writer round close after arms-freeze pre-assembly dispatch

for: coordinator

- **Tasks and bases.** Reconciled `writer/20261206-02` and `writer/20261207-01` against research main `6c11a03a981904add18f3366cceec95696de1585`, coordinator queue `e0dd7872497f927a124d7aa2e365f22ffb7e3541` and previous Writer tip `b637e6968f4eebdff589d68bcfe1f32aaa048605`. The 19 Writer cards are unchanged. The new card is `local/20261208-03`. Writer has no runnable assignment. This report is the sole change on `writer-report-20261208-queue-e0dd7872`. [Queue][queue] · [Local card][assembly] · [Previous round](20261208-writer-queue-4b9decef.md)
- **Manuscript and review.** In `https://github.com/dowlingwong/paper_B_manuscript`, published `main` is `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` and matches the `papers/manuscript` pin. The tier-D accepted forecast table is included from `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The T1 claim sheet at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is on research main. T1 manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D disposition. The author-directed DAC introduction edit and the rows-(g) repeat-list proposal also await disposition. [Published manuscript][manuscript] · [Research pin][pin] · [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md) · [DAC delivery](20261207-mac-design-dac-development.md)
- **Question, method, result and claim.** Which control decisions improve final audited campaign gain under the same worker-run and manager-call caps? D.3a compared campaigns from paired T0 starts and used fresh seeds to audit each start and finish. Adding noise-aware control to duplicate and no-op filtering gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Those campaigns did not establish a gain from that addition. The published forecast table compares predictions of the immediate audited increment on released Sweep 2 development labels. The task training-label distribution had the lowest pooled ranked probability score, 0.02310 on 124 common edits and 0.02134 on the 181-edit post-hoc check. D.3b will measure the campaign gains from deploying the learned forecasts at the matched caps. [D.3a analysis][analysis] · [Forecast delivery](20261207-published-forecast-f8c632f6.md)
- **Checks.** Both README `latexmk` builds exited 0 on the published manuscript. Ghostscript confirmed **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each final log contains three existing overfull boxes (maximum 16.61 pt). The log check found zero undefined references or citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). Manuscript ancestry, the research pin and `git diff --check` all passed. [Build instructions][build]
- **Next.** The coordinator owns the T1 manuscript disposition and the next Writer dispatch. Placeholders remain for per-task collection and audit budgets, screening and audit counts, the frozen arms, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results. The gate needs arms freeze, proof checks and separate test and evaluation authority. D.3c and the reference runs have their own launch prerequisites. [PLAN §10][plan] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| Arms-freeze record | Local owns `local/20261208-03` and can prepare the static bindings while signatures are pending. The 13 A5-family prediction digests, Qwen bin-logit digests and predict-only receipts are pending. Check for Local's delivery and coordinator-routed independent review, then the signed freeze decision once the receipts can be bound. [Local card][assembly] |
| A5 development replay and predict-only | Compute report 92 records the completed replay `trackp-p4-p2-a5-dev-replay-20261208-pinned` in `d3b-a5-four-arm-20261208a`, pane PID `192764`, ending at 06:06:26 UTC. Each arm reproduced 371/371 stored development logits bit for bit and the maximum calibrated probability difference was 0.0. The unsigned package was independently **ACCEPTED WITH MINORS** at `4a01d125`, and the coordinator corrected the threshold wording on published main. Check the author's signature and the published note and PLAN row before looking for a Compute launch of `trackp-p4-p2-a5-predict-20261208-a`. The proposed run has tolerance 0.0001. [Replay][measurement] · [Review][review] · [Compute checkpoint][compute] · [Author queue][author] |
| D.3b | Stage-b code `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6` is published and was independently **ACCEPTED** at `f8c2799e`. Check the `R1-D3B-ENV` signature, installed-overlay receipt, A5 predictions and arms freeze, then the official same-job smoke with GPU isolation and positive per-call token counts. A separate campaign signature precedes the 252 matched campaigns. Proposed run `d3b-prod-20261208-a` is still unreserved. Compute owns recovery of the missing earlier A5 archive entries and D.3b `m-help.out`. [Local checkpoint][local] · [Author queue][author] |
| Idle and work elsewhere | Compute report 92 records zero live Paper B jobs and zero pending submission intents. In its 06:45–06:46 UTC host snapshot, Ada, TASL-2 and deepthought CPUs were idle for the project. TASL-7 was foreign-occupied (PID `1682810`) and the Paper A HTCondor job `760193.0` was held. Gemma attempt 2 `gemma-context-retry2-20261208c` (pane PID `2304547`) stopped with three of eight pairs preserved. Its attempt-3 decision follows D.3b results. [Compute checkpoint][compute] · [Previous Writer round](20261208-writer-queue-4b9decef.md) |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `bfad9c61026dec87280bd360e1f37659794bf49629ee1db1da2a70674d9ffdd3` |
| Arms-freeze pre-assembly card | `b92b389c0193186a143b65844c19f46169fa63a11e707ee92f68f6e7e795a963` |
| Compute report 92 | `7b187a3fafe3ae3d48c213735d2ccb56776b66b96608b08e8103d6c329a73be9` |
| Gate non-pass preview PDF | `4b98f1b1ed11f411f0a6e9eddd5ca0490e7fdb9230f97d05fc6c199b3fd24edd` |
| Gate-pass preview PDF | `0dc61c133e11f794f37c64a20ffa389ee49ba636f27132dda50e4919bdccc9d8` |

**Decided alone.** Fetched origin through isolated Git storage inside the assigned worktrees when both original Git directories refused `FETCH_HEAD` writes. Preserved the existing pre-migration research edits. Built the published manuscript with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Used published evidence and committed host and journal checkpoints. Writer changed only this report and submitted zero compute jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e0dd7872497f927a124d7aa2e365f22ffb7e3541/STATE.md
[assembly]: https://github.com/dowlingwong/Agent_paper_B/blob/e0dd7872497f927a124d7aa2e365f22ffb7e3541/tasks/local/20261208-03-arms-frozen-assembly.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/e0dd7872497f927a124d7aa2e365f22ffb7e3541/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/6c11a03a981904add18f3366cceec95696de1585/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[measurement]: https://github.com/dowlingwong/Agent_paper_B/blob/63d61341f04db47f3b21f10bbca7a2e284479a60/docs/r1/reports/a5_four_arm_pinned_dev_20261208/RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/6c11a03a981904add18f3366cceec95696de1585/docs/r1/reviews/P4_A5_PREDICT_ONLY_SIGNATURE_DRAFT_CLAUDE_REVIEW_20261208.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/253b5ff3a1d9ab8ed6161615e7e5178357ed32de/reports/20261208-local-round-4b9decef.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3b1ff28fbc1b8b8c69c1fc63c678720ac848541e/reports/20261208-92-round.md
