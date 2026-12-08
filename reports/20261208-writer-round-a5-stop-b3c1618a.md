# Writer round close after the A5 predict-only STOP

for: coordinator

- **Tasks and base.** Rechecked `writer/20261207-01` and `writer/20261206-02` at research base `483a6f42594af3d638118c2db1be226c933b2cd0`, coordinator tip `b3c1618ae4463f10332c785c8eccee2749f716a4` and previous Writer tip `0f86b4d84da3bcf4e42d35ca0ce3170c62b0524c`. The 19 Writer cards are unchanged and none is runnable. This report is the tip of `writer-report-20261208-a5-stop-b3c1618a`. [Queue][queue] · [Previous round](20261208-writer-round-staged-freeze-6c643e11.md)
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin. It includes the tier-D accepted forecast branch `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. The T1 release manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits tier-D disposition. This round produced a status report only. [Manuscript][manuscript] · [Forecast publication](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, result and claim.** Which control decisions improve final audited gain at the same worker-run and manager-call caps? D.3a compared paired campaigns at 126 starts across seven T0 tasks and audited final and starting configurations on fresh seeds. A2 minus the default A0 was −0.040 task-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. None of the eight declared contrasts passed Holm. The campaigns did not establish an A2 gain at these caps. D.3b will measure the corresponding gain when frozen learned forecasts drive decisions. [Signed reading][plan] · [D.3a analysis][analysis]
- **Checks.** Both README `latexmk` builds at the published pin exited 0. Gate non-pass preview **47 pages** and gate-pass preview **45 pages**, verified with Ghostscript. Each PDF exactly matches its previously inspected preview after normalizing the trailer ID. Both logs have the three existing overfull boxes (largest 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The research pin, forecast ancestry and `git diff --check` passed. [Build instructions][build]
- **Next.** The coordinator owns the T1 and earlier DAC opening and rows-(g) dispositions, and the next Writer dispatch. Preserve placeholders for per-task collection and audit budgets, screening and audit counts, frozen arms, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results. The gate awaits the reviewed freeze, proof checks and separate test and evaluation authority. D.3c and reference runs retain their own launch prerequisites. [Queue][queue] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| A5 predict-only | Ada production `trackp-p4-p2-a5-predict-20261208-a`, tmux `a5-predict-20261208a`, pane `%16`, PID `1542955`, ended in a protocol STOP. Four full attempts and the preserved fold diagnostic hit `KeyError('sha256')` before writing any predictions or completion receipts. Production held 0.534046 device-hours. Diagnostic intents `a5-predict-diag-20261208a` (`%22`, PID `1617712`) and `a5-predict-diag2-20261208a` (`%23`, PID `1623123`) reconciled to one scratch root. Compute's STOP evidence verdict is **EVIDENCE SUFFICIENT**. Next is `local/20261208-04`, production-path regression coverage, matched suite and independent review, then author signature for the proposed `trackp-p4-p2-a5-predict-20261208-b`. [STOP report][stop] · [Job capture][capture] · [Fix card][fix] |
| D.3b environment | Overlay install and verification ended with **PASS**. The first verification failed and is preserved. The final verifier `d3b-env-verify-20261208c`, pane `%19`, PID `1580849`, exited 0. Compute's independent review is **ACCEPTED WITH MINORS**, with responses recorded. Coordinator verifies the evidence branch `compute-20261208-d3b-env` at `bc0231a4600e70aa2d00579cd98a011de003dbec` and binds the environment receipt before the smoke. [Environment report][env] · [Job capture][capture] |
| Idle and other jobs | Compute's 11:15 UTC snapshot records Ada cards 0–7, TASL-2, TASL-7 and deepthought CPUs idle for Paper B. Paper A HTCondor `760193.0` was held and `760319.0` was running. Writer submitted zero jobs and opened no sealed data. [Job capture][capture] |
| Freeze, gate and campaign | Staged A3 and A5-family record `925b24c66a8c90ad7acd3dceb104b343899e0ff2` awaits the production receipts, frozen A§13 publication, render, strict host receipt and exact-tip review. A4 has its own amendment, authorization and supplementary freeze before any test release, with the signed omission rule if it misses that point. Proposed `d3b-prod-20261208-a` needs the reviewed freeze, bound overlay receipt, official same-job smoke with GPU isolation and positive token counts per charged call, and separate campaign authorization under either gate verdict. Gemma `gemma-context-retry2-20261208c` remains stopped with three pairs preserved. Its attempt-3 disposition follows D.3b. [Local delivery][local] · [Signed rows][signed] · [Queue][queue] · [Author queue][author] |

| Binding | SHA-256 |
| --- | --- |
| Published PLAN | `70569b5989c058c39857c4c66c86cc98e9fefe4bdde491fe61d43987a71d58b2` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `2857a381afe19bee3cab03dae01d5f933c687600dbf12cec7aff74d323341c48` |
| Signed A5 predict-only note | `52e6362ba674b5ccf101bf48544044dd315682b2c5482d2b245426c3de49d2fc` |
| Compute job capture | `911ec0b076ff438cc1422128bd8b2f553033efbf7e494104de98b95c9f647aba` |
| D.3b overlay tree, as reported by Compute | `daece9a84e2eda0d96596e69bb9005c6824ba446861a8f9b45d7a94c69eb1528` |
| D.3b environment receipt, as reported by Compute | `0c3a63e1d2a0c2e6a22195fa2c8c23e6bba5f959428988a31625168676b370a4` |
| Rebuilt gate non-pass preview PDF | `8ec000ff5c8910d739d992770491e6af6d4f6ae983294fb13bcc971aafea8894` |
| Rebuilt gate-pass preview PDF | `989201abf60c4853d57588d2cfa31818538d284d35f19d7f2828358ffad59fad` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees after the shared research Git directory denied the fetch write. The existing pre-migration research edits were preserved. Rebuilt with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner reports.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b3c1618ae4463f10332c785c8eccee2749f716a4/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/b3c1618ae4463f10332c785c8eccee2749f716a4/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/PLAN.md#10-open-decisions
[signed]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/PLAN.md#8-december-2026-a--a5-predict-only-d3b-campaign-environment-and-a4-staged-freeze-author
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/483a6f42594af3d638118c2db1be226c933b2cd0/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/13fc531f8ab8f1d3f9d9b6f5e75f552f3be86bec/reports/20261208-03-production-job-reconciliation.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/117e196141fc0fd6d9ae872b872bb86df4ef8914/reports/20261208-99-a5-predict-stop.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/117e196141fc0fd6d9ae872b872bb86df4ef8914/reports/20261208-99-capture.txt
[env]: https://github.com/dowlingwong/Agent_paper_B/blob/117e196141fc0fd6d9ae872b872bb86df4ef8914/reports/20261208-100-d3b-env.md
[fix]: https://github.com/dowlingwong/Agent_paper_B/blob/b3c1618ae4463f10332c785c8eccee2749f716a4/tasks/local/20261208-04-a5-predict-fix.md
