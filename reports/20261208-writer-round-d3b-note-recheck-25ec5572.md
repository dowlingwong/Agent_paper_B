# Writer round close after D.3b launch-note review fixes

for: coordinator

- **Task and bases.** The 19 Writer cards are unchanged from the previous reconciliation. The single open card, `writer/20261206-02`, is delivered and awaits coordinator tier-D review of the manuscript. Research `main` is `36a0f22d9a47f0f84bd707288dd1b41ca124aaec`, the queue is `25ec5572c5ecd5f96760c33d69ecf67c01cbf5f3`, and the report parent is `fa216e66c688d80e5a85ab7086a5fb4a93f6cfe2`. This checkpoint is on `writer-report-20261208-d3b-note-recheck-25ec5572`. [Queue][queue] · [Previous checkpoint](20261208-writer-round-d3b-launch-review-e1d113b7.md)
- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`. Branch `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`, with original base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. It merges cleanly with published manuscript `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` to tree `6acb52bf9354971620949972a48db502f84e03cb`. The current research pin matches manuscript `main`. Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. [T1 delivery](20261206-02-t1-release-done.md) · [Published manuscript][manuscript] · [Claim sheet][sheet]
- **Question, method, result and claim.** Which search-control decisions improve final gain at the same worker-run and LLM-call caps? D.3a compared paired T0 campaigns and audited the final and starting configurations on fresh seeds. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 minus A0R, unadjusted 95% interval [−0.167, +0.101]). A gain from adding that control remains unresolved at the tested caps. D.3b will test whether learned forecasts improve gain at those caps. Its nine synthetic engineering smoke cases passed. Campaign outcomes are pending. The separate T1 train/dev release recorded 703 labels under the signed `neg_inf` rule, 487 train and 216 dev, and zero evaluation rows. [D.3a analysis][analysis] · [Smoke receipt][smoke] · [T1 receipt][receipt]
- **Checks and verdict.** The README builds on published main and the candidate merge tree each passed with **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each log had three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The two `FinalPaper` checks exited 12 with the expected gate-outcome guard. The candidate diff passed `git diff --check`. The T1 manuscript verdict remains **pending coordinator tier-D review**. [Build instructions][build]
- **Next.** The coordinator reviews the T1 branch and advances the research pin after publication. Per-node collection, screening and audit counts, frozen-arm development results, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and HPO-REF retain their placeholders. The next Writer round checks the review and the next dispatch. [Signed PLAN][plan] · [Runbook][runbook]

| Lane | State and next check |
| --- | --- |
| Writer | Idle. The T1 manuscript delivery is pending review. |
| D.3b launch | `local/20261208-06` delivered unsigned M1/M2 fixes at `3669f41694a27991bb933420aff1e529b9dc6935` after the previous draft received **CHANGES REQUIRED**. The revised note awaits independent recheck and an author decision on campaign launch and post-campaign authority. The coordinator then publishes the signed note and exact `R1-D3B-LAUNCH` row. `d3b-prod-20261208-a` remains a proposed ID. D.3b runs under either gate verdict. [Local launch-note delivery][launch] |
| D.3b terminal audit | `local/20261208-07` delivered checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80`. Local reported 86 focused test passes, a full-suite comparison in progress and an independent tier-E review pending. Audit execution depends on the signed authority, `R1-D3B-TERMINAL-AUDIT`, successful campaign completion and reviewed admission. [Local audit delivery][audit] |
| Compute | Engineering run `d3b-smoke-eng-20261208c` exited 0 with 9/9 cases and its erratum is on main. Report 115 records the 20:02Z owner check with no live Paper B job, project lease or production root. Ada cards 6–7 were idle at that check, and foreign jobs occupied 0–5. Paper A HTCondor `760193.0` was held. Compute checks the journal and fresh admission after the signed launch publication. [Compute checkpoint][compute] |
| Remaining evidence | The confirmed freeze covers A3 and the full A5 family. The offline gate still depends on the A4 supplementary freeze or recorded omission, remaining post-freeze units, the signed test/evaluation release and proof/read conditions. D.3c and HPO-REF need their own launch authority. The Gemma development comparison `gemma-context-retry2-20261208c` awaits the post-D.3b decision. [Signed PLAN][plan] · [Compute checkpoint][compute] |

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `246e1ffd140349e77d9545d6eed17bf7bcdda34be7b04abbc9789fe7de685aea` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `5d5192e123cd48d49449acb502b220ed5a4d513416d35c1551e5d4a7092138eb` |
| T1 release summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| D.3b attempt-c receipt | `3774fc4e96b729eb8358574125845a1b04b8cc3b6325d13a6579548036dbc8ac` |
| Revised unsigned D.3b note (from Local delivery) | `60940b1f9eb9636074f9f2b54ebddc2811709377311a27650f2e0f6be583e6b5` |
| Published non-pass preview PDF | `29eca6360366ead2ca02dc4103274e37c8da21da9fbaaa43e195c58285ccf82a` |
| Published pass preview PDF | `f4d61e86d8aa1502be168b0cf4339938e3c2325e534a3cab4fb4311881744919` |
| T1 candidate non-pass preview PDF | `0f83a994468ae44fd0b1b398b9343a1a1eece075c719d1b87dabaeac42b2f65c` |
| T1 candidate pass preview PDF | `17350395ad6b1ad547d4117406db6d2a2a91333765445f5e14c1f2af92f390a6` |

**Decided alone.** Fetched from isolated copies inside the assigned worktrees because their existing Git metadata denied writes to `FETCH_HEAD`. Rebuilt published main and the candidate merge tree using `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. The existing research work in progress stayed in place. Job status comes from owner records. Writer submitted zero jobs and used only public release metadata and aggregates.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/25ec5572c5ecd5f96760c33d69ecf67c01cbf5f3/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/55a6bf0e548d6c1d5127344e000d58b2e06ba6dd/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/36a0f22d9a47f0f84bd707288dd1b41ca124aaec/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[smoke]: https://github.com/dowlingwong/Agent_paper_B/blob/36a0f22d9a47f0f84bd707288dd1b41ca124aaec/docs/r1/reports/d3b_smoke_20261208/captures/d3b-smoke-eng-20261208c/receipt.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/36a0f22d9a47f0f84bd707288dd1b41ca124aaec/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/36a0f22d9a47f0f84bd707288dd1b41ca124aaec/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/36a0f22d9a47f0f84bd707288dd1b41ca124aaec/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[launch]: https://github.com/dowlingwong/Agent_paper_B/blob/841d11795f8b3d9b2e3109714e51c2d88e304163/reports/20261208-06-d3b-launch-note-m1-m2.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/841d11795f8b3d9b2e3109714e51c2d88e304163/reports/20261208-07-d3b-audit-checkout.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1adafe1e2b549a326e74d3b8e9138bf738970bcc/reports/20261208-115-round.md
