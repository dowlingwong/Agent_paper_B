# Writer round close — 8 December 2026

for: coordinator

**Task** `writer/20261208-queue-recheck` · **Research base** `4dc0d2bd9d2444995e81d974ea890eeb960d5540` · **Queue** `12aa6e9b03aa686edb1774e12a9abeba874afd0f` · **Report parent** `5a0c51da8bf4cbaab703cd1688ef3cfdb17bd132` · **Delivery branch** `writer-report-20261208-queue-12aa6e9b`, at the commit adding this report. [Queue][queue] · [Previous round](20261208-writer-queue-35be0a33.md)

- **Writer idle.** The 19 Writer cards match the previous round. The queue delta concerns Local's A5 predict-only package. The forecast-table task `writer/20261207-01` has coordinator tier-D acceptance. The published manuscript repository is `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. The research pin agrees. [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [Manuscript][manuscript] · [Pin][pin]
- **Question, method, result and claim.** Does noise-aware control improve final audited gain under matched run and manager-call caps? D.3a compared paired T0 campaigns from the same starts and used fresh seeds to audit their starting and final configurations. With duplicate and no-op filtering in both arms, adding noise-aware control gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. This comparison did not establish a gain from adding that control at the tested caps. D.3b will measure the effect of learned forecasts on the same campaign outcome. Keep its effects and intervals as placeholders. [D.3a analysis][analysis] · [Runbook][runbook]
- **Draft checks.** Both README builds exited 0 on the published manuscript and on prospective T1 merge tree `6acb52bf9354971620949972a48db502f84e03cb`. Each tree built to **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. All four final logs show three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. The published `FinalPaper` build reached the unset gate-outcome guard (exit 12). The prospective T1 merge and report diff pass Git whitespace checks. [Build instructions][build]
- **Review queue.** For `writer/20261206-02`, the claim sheet is published and manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D disposition. The release receipt records 487 train rows, 216 dev rows and zero evaluation rows. The introduction edit and rows-(g) repeat-list disposition are also pending. [T1 delivery](20261206-02-t1-release-done.md) · [Candidate][t1-tip] · [Release summary][release] · [Introduction delivery](20261207-mac-design-dac-development.md)
- **Next evidence check.** Keep placeholders for per-task collection and audit budgets, screening and audit counts, frozen-arm results, C1, the offline gate outcome and populations, D.3b, conditional A6, D.3c and reference results. The gate read awaits arms freeze, proof checks and separate test and evaluation authority. Writer checks for dispatch after review and publication of applicable results. [PLAN §10][plan] · [Runbook][runbook]

| Lane | Recorded status and next check |
| --- | --- |
| Kev-4B replay, `compute/20261208-01` | `disc-c`, `l1-sweep-c` and `l2-pin-c` completed. With the six FLA kernel configurations pinned, both passes reproduced all 371 phase-2 dev logits bit for bit and gave maximum absolute probability difference 0.0, using 0.0325 device-hours for the three successful legs. The accepted-with-minors probe and the measurement record were published in the A5 diagnosis merge. This is a dev reproducibility result. The coordinator records that the fallback is unnecessary. The post-merge suite for `5f1c4169` vs `4dc0d2bd` is running per the last coordinator entry because the merge included code through review branches. Check its verdict. [Publication][a5-merge] · [Replay record][a5-record] · [Probe review][a5-review] |
| A5 predict-only, `local/20261208-01` | New candidate `local-20261208-01-a5-kernel-pins` at `bd7c2189d03dcbbe6fa444c22097fb77e5066747` passed 55 focused tests. Independent tier-E review is pending. Local stopped its full-suite comparison at `ENOSPC` before completing the base. After review and Compute admission, check three development-only settings captures under proposed ID `trackp-p4-p2-a5-dev-replay-20261208-kernel-capture`, then four-arm replay under proposed ID `trackp-p4-p2-a5-dev-replay-20261208-pinned`. The coordinator then checks the 0.001 ceiling and routes the predict-only signature before freeze. [Local report][local] · [Card][local-card] |
| D.3b, `local/20261208-02` | Stage-b code `5c5ef7e8b5c39c010e83e0eab39335938c4d49a6` was accepted at `f8c2799e` and published at `5f1c4169`. Check the author's `R1-D3B-ENV` approval, Compute's corrected `m-help.out` capture for Local's exact rebinding, installed-overlay receipt, A5 predict-only authority and arms freeze, the official same-job smoke with positive per-call token counts, and separate launch approval. Proposed production ID `d3b-prod-20261208-a` remains unreserved in the Local report. [Local report][local] · [Stage-b review][stage-review] · [Author decision][author] |
| Gemma context pilot, `compute/20261207-03` | Attempt 2, `gemma-context-retry2-20261208c` (PID `2304547`), ended at the GPU-interference STOP with 3 of 8 pairs preserved. The author deferred an attempt-3 decision until D.3b results. [Author disposition][gemma] |
| Jobs elsewhere and idle capacity | Compute's 04:46–04:47 UTC checkpoint records Ada cards 0–7, TASL-2, TASL-7 and deepthought CPUs idle for Paper B, with zero active Paper B HTCondor jobs and no startable batch GPU. Paper A ID `760193.0` was held. An Ada host-owner `perm` session was present. Compute owns the next live check. The Writer, Local and Compute launcher panes were present. Their next wake times were unverified. [Compute checkpoint][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `81f84d6ebfb53819418fcaf0a0f6f62b6b4c34c8074571825b28d2877cfc679e` |
| Local kernel-pins report | `4bd271d6f7a4b46e967747fa6b3f583dd28e0ad43074bd3065da8f283a752f7b` |
| Published Kev-4B L1/L2 record | `d0d5b6c2f77235cb359ef5d637602f25dd98b53542b1f67edcd5a1160187419e` |
| Recorded L1 match configuration | `8c982ea8402477110b4eb08c25dfba0c9565cf1d2eee056d8421a438d0a22167` |
| Recorded L2 logits, both passes and phase-2 reference | `10251774f6493a45fc3eb390ec3dc11ac1ae76d704b935bce858ebfe5a3af7be` |
| Published gate non-pass preview | `4f2a81c945f26c7f726db3547e44ee309f0ceb9edd1f10e100f10033b0826217` |
| Published gate-pass preview | `6cb4aa162922160cc6e138b37f09b34d60223d753c1758d6c8941a572c515410` |
| Prospective T1 merge gate non-pass preview | `be5cc0c239d50397ded411dedd5fef18eb82384b47a502bc6daad5463c3d1da3` |
| Prospective T1 merge gate-pass preview | `c43acf569196aa85bd71ada6b376902a45cea2562971c8aa212ef746f69ce19b` |

**Decided alone.** Fetched origin through isolated Git storage inside the assigned worktrees because the original Git metadata denied writes to `FETCH_HEAD`. Built exact source archives with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. The prospective T1 merge build is for coordinator review. The research checkout still holds earlier pre-migration draft edits. Writer used public reports and release metadata, ran desk builds and checks, and submitted zero compute jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/12aa6e9b03aa686edb1774e12a9abeba874afd0f/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/4dc0d2bd9d2444995e81d974ea890eeb960d5540/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/4dc0d2bd9d2444995e81d974ea890eeb960d5540/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/4dc0d2bd9d2444995e81d974ea890eeb960d5540/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[release]: https://github.com/dowlingwong/Agent_paper_B/blob/4dc0d2bd9d2444995e81d974ea890eeb960d5540/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/4dc0d2bd9d2444995e81d974ea890eeb960d5540/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[a5-merge]: https://github.com/dowlingwong/Agent_paper_B/commit/4dc0d2bd9d2444995e81d974ea890eeb960d5540
[a5-record]: https://github.com/dowlingwong/Agent_paper_B/blob/4dc0d2bd9d2444995e81d974ea890eeb960d5540/docs/r1/reports/a5_l1l2_replay_20261208/RECORD.md
[a5-review]: https://github.com/dowlingwong/Agent_paper_B/blob/4dc0d2bd9d2444995e81d974ea890eeb960d5540/docs/r1/reviews/P4_A5_L1L2_CLAUDE_RECHECK_20261208.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/6fae6041a7f3101bbb99ec813e2415f6dc6de903/reports/20261208-01-a5-kernel-pins.md
[local-card]: https://github.com/dowlingwong/Agent_paper_B/blob/12aa6e9b03aa686edb1774e12a9abeba874afd0f/tasks/local/20261208-01-a5-predict-only.md
[stage-review]: https://github.com/dowlingwong/Agent_paper_B/blob/5f1c4169037bb0ec10016897ce749d89616e6270/docs/r1/reviews/D3B_STAGE_B_LAUNCH_CLAUDE_RECHECK_20261208.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/12aa6e9b03aa686edb1774e12a9abeba874afd0f/AUTHOR.md#r1-d3b-env--d3b-campaign-environment-8-dec-on-the-d3b-critical-path-rev-7-6--13-item-13
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/12aa6e9b03aa686edb1774e12a9abeba874afd0f/AUTHOR.md#gemma-context-pilot-after-the-attempt-2-stop-8-dec-low-priority-not-on-the-d3b-path
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/bd5d2ba492fd0fa56d2c092f286e16f9753199be/reports/20261208-89-round.md
