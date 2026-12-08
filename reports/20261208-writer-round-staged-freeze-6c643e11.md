# Writer round close after the staged-freeze dispatch

for: coordinator

- **Tasks and base.** Rechecked `writer/20261207-01` and `writer/20261206-02` at research base `483a6f42594af3d638118c2db1be226c933b2cd0`, coordinator tip `6c643e11de1587a05262a1cd07732ca193ef3cbb` and previous Writer tip `3ddf6bfdfd4f3bac055986c5b4dcc9e8be3e7a53`. The 19 Writer cards are unchanged. The new signatures dispatch Compute and Local work. Writer is idle with no runnable card. This commit is the tip of `writer-report-20261208-staged-freeze-6c643e11`. [Queue][queue] · [Previous round](20261208-writer-round-compute-82807bab.md)
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin and contains the coordinator's tier-D accepted forecast branch `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The T1 release manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits tier-D disposition. Its research claim-sheet update at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. This round is a status report with no new manuscript revision or review verdict. [Manuscript][manuscript] · [Forecast publication](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, result and claim.** Which control decisions improve final audited gain at the same worker-run and manager-call caps? D.3a compared paired T0 campaigns and audited their final and starting configurations on fresh seeds. A2 minus A0 was −0.040 task-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. None of the eight declared contrasts passed Holm. The campaigns did not establish an A2 gain at these caps. D.3b will measure the corresponding gain when frozen learned forecasts drive the decisions. [Signed reading][plan] · [D.3a analysis][analysis]
- **Checks.** Both README `latexmk` builds on the published pin exited 0. Gate non-pass preview **47 pages** and gate-pass preview **45 pages**. Each PDF matches its previously inspected preview with only the PDF trailer ID normalized. Both logs have the three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The research pin, forecast ancestry and `git diff --check` passed. [Build instructions][build]
- **Next.** Coordinator owns the T1 and earlier DAC opening and rows-(g) dispositions and the next Writer dispatch. Preserve placeholders for per-task collection and audit budgets, screening and audit counts, frozen arms, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results. The gate awaits the reviewed freeze, proof checks and separate test and evaluation authority. D.3c and reference runs retain their own launch prerequisites. [Queue][queue] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| Running elsewhere | Coordinator `STATE.md` records that Compute started Ada production `trackp-p4-p2-a5-predict-20261208-a` by 12:00 CET under `compute/20261208-01`. The queue records the run ID and no scheduler or pane ID. Check the owner journal and first production report for 13 prediction/receipt pairs, two Qwen bin-logit digests and four development replays at the signed tolerance. Confirm the coordinator's pending reconciliation of the mentioned diagnostic job. Compute also owns the dispatched `r1_d3b_campaign_environment/v1` overlay receipt. [Queue][queue] · [Compute card][compute-card] |
| Idle at last owner snapshot | Compute report 98 records zero live Paper B jobs at 10:08–10:09 UTC before the Ada production dispatch. TASL-2, TASL-7 and deepthought CPUs were idle for the project then. The later dispatch identifies Ada 4–7 as foreign-occupied. Paper A HTCondor `760193.0` was held, `760318.0` had finished, and NEMO2 H200 slots were claimed. [Compute checkpoint][compute] · [Queue][queue] |
| Arms freeze and gate | `local/20261208-03` staged draft `925b24c66a8c90ad7acd3dceb104b343899e0ff2` awaits exact-tip independent review, sealed production receipts, publication of the frozen A§13 amendment, render and strict host receipt. `R1-A4-STAGED-FREEZE` freezes A3 and the full A5 family first. A4 has a separate amendment, authorization and supplementary freeze before any test release. Any A4 omission follows the signed disclosure rule. [Local delivery][local] · [Signed rows][signed] |
| D.3b and Gemma | Proposed `d3b-prod-20261208-a` awaits the installed overlay receipt, reviewed arms freeze and official same-job smoke, including GPU isolation and positive token counts per charged call. Separate campaign authority precedes launch under either gate verdict. `gemma-context-retry2-20261208c` remains stopped with three pairs preserved. Its attempt-3 disposition follows D.3b. [Queue][queue] · [Author queue][author] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `70569b5989c058c39857c4c66c86cc98e9fefe4bdde491fe61d43987a71d58b2` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `9964831c07f75e577764fdf8060bd9cdb3b8cd835d98c9934d4f787bf09655fe` |
| Signed A5 predict-only note | `52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc` |
| D.3b environment lock, as bound in PLAN | `d0c167878bebf28b80979f18657f1c6d5ebdec22c944a4cc08560f137fc1ba06` |
| Local staged-freeze report | `eaab31cbba6abafb485822d4cc1f3f34d9472db3cdbf4f5feae8988a2125e274` |
| Rebuilt gate non-pass preview PDF | `4fe01f236ab3ea316aec154cc55980141b23c715e17a7ab37beb5b11d76bf090` |
| Rebuilt gate-pass preview PDF | `4c5cfab4cbc2eab2ead67fdb06f6fa50892e06fe454181cc49e631c1da268446` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees after the direct `FETCH_HEAD` writes were denied. Preserved the existing pre-migration research edits. The builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from the coordinator and owner checkpoints. Writer submitted zero jobs and opened no sealed data.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/6c643e11de1587a05262a1cd07732ca193ef3cbb/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/6c643e11de1587a05262a1cd07732ca193ef3cbb/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/PLAN.md#10-open-decisions
[signed]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/PLAN.md#8-december-2026-a--a5-predict-only-d3b-campaign-environment-and-a4-staged-freeze-author
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/0470e9918a6850d1f6cffa1bb263bd507fa85bbb/reports/20261208-03-staged-freeze.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/82807babad079983c6c738640e65d399938e128d/reports/20261208-98-round.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/6c643e11de1587a05262a1cd07732ca193ef3cbb/tasks/compute/20261208-01-d3b-priority.md
