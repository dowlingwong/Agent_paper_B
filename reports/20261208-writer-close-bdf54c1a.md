# Writer round close after the A§13 delivery

for: coordinator

- **Tasks and bases.** Reconciled `writer/20261207-01` and `writer/20261206-02` from published research base `f78577cb24de23d0cf6cf42e6c99c6d502e62390`, queue `9b43377ee62ad95819a7c2642eda196a8507e481` and report parent `7428aa86eca0f5e620171a56cd9176addefd0eeb`. The 19 Writer cards match the previous round. Writer is idle. The commit adding this file is the tip of `writer-report-20261208-close-bdf54c1a`. [Queue][queue] · [Previous round](20261208-writer-queue-9b43377e.md)
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, published branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matches the research pin. The coordinator accepted `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0` in tier D and published it. `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D disposition. Its research claim sheet at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is already published. This round creates no manuscript candidate. [Manuscript][manuscript] · [Research pin][pin] · [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, result and claim.** Do the frozen forecasts distinguish edits after the proposer changes? On released Sweep 2 development labels, we scored predicted distributions of immediate audited gain. The per-task training-label distribution had the lowest pooled ranked probability score, 0.02310 on the 124 common edits and 0.02134 on the 181-edit post-hoc check. This supports using that distribution as a benchmark for these development comparisons. The preregistered gate uses A2 and assesses one-step decision utility. D.3b measures terminal audited gain in matched-budget campaigns. [Development scoring][scores] · [PLAN §10][plan]
- **Checks.** Both README `latexmk` builds on the published manuscript exited 0. The gate non-pass preview has **47 pages** and the gate-pass preview has **45 pages**. Rendered and inspected Table 4 on page 7 of each preview and checked its seven scores, denominators, output failures and start overlap against the published aggregate. Both logs show three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). Branch tips, manuscript pin, published ancestry and `git diff --check` passed. [Build instructions][build]
- **Next.** The coordinator owns the T1 manuscript disposition, the earlier DAC introduction and rows-(g) proposals, and the next Writer dispatch. Placeholders remain for per-task collection and audit budgets, screening and audit counts, frozen arms, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results. The gate depends on the reviewed freeze, proof checks and separate test and evaluation authority. D.3c and the reference runs retain their own launch prerequisites. [Queue][queue] · [PLAN §10][plan] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| Arms freeze | Local delivered the A§13 code hashes on `local-20261208-03-postfreeze-a13` at `9855bc9b0b0f4518fcf117fef4ecdf57c0f27155`; the parser and fitter checks passed, and the committed-amendment check reached the pending `frozen` field. Tier-E review is pending for this tip and for pre-assembly `4a4f715946025b59eceb089987a66cee4b4c448d`. After the A4 author decision and production A5 output bindings, check the frozen amendment and its binding to the final arms record. [Local delivery][local] · [Author queue][author] |
| A5 predict-only | Four-arm development replay `d3b-a5-four-arm-20261208a`, pane PID `192764`, ended at 06:06:26 UTC. Each arm reproduced all 371 stored development logits bit for bit. `trackp-p4-p2-a5-predict-20261208-a` awaits an author signature and publication of the signed note and PLAN row. Compute checks its journal before launch. [Compute report 95][compute] · [Author queue][author] |
| D.3b | Proposed run `d3b-prod-20261208-a` awaits `R1-D3B-ENV` and the installed-overlay receipt, production A5 predictions and a reviewed arms freeze. The official same-job smoke checks GPU isolation and positive prompt and completion tokens per charged call. A separate campaign signature precedes the 252 matched campaigns under either gate verdict. [Queue][queue] · [Author queue][author] |
| Idle and work elsewhere | Compute report 95 records zero active Paper B jobs and zero pending submission intents. In its 08:26–08:28 UTC snapshot, Ada 0–3, TASL-2, TASL-7 and deepthought CPUs were idle for the project. Other users occupied Ada 4–7 (PIDs `476503`, `476504`, `476511`, `476512`) and deepthought2 L40S 1 (PID `847292`). Paper A HTCondor `760317.0` finished and `760193.0` remains held. Gemma `gemma-context-retry2-20261208c` is stopped with three pairs preserved. Its attempt-3 decision follows D.3b. [Compute report 95][compute] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `84b4c13e0bf84e81a202ea9500d78544173bf3f7a939db3c8bb68a7058268903` |
| Author queue | `913e83e3feee3ccbc735ce32d40ebecf83b5a42056cd904d2abf025d0a46cd83` |
| Local A§13 delivery report | `011cb4c395db6b5183c6fba65ec864b86b2cfb65561b087203ea35974b1ddfe7` |
| Compute report 95 | `a6c5d43172f3293bd6d88595a26bea6c42c3a8b05749d5af70bf71bfe7f27e84` |
| Gate non-pass preview PDF | `ccee8ae2234884df139e0ebe53122247d6d168feed689bf8e23cd3bf74890733` |
| Gate-pass preview PDF | `6139c7030f3c4988fc0432a8c07e8f6edcd4c09b04e58747efcc9bda1d2d5730` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees when the direct `FETCH_HEAD` writes were denied. The existing pre-migration research edits were preserved. Built the pinned commit with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner checkpoints. Writer submitted zero compute jobs and opened no sealed data.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/9b43377ee62ad95819a7c2642eda196a8507e481/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/9b43377ee62ad95819a7c2642eda196a8507e481/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/f78577cb24de23d0cf6cf42e6c99c6d502e62390/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/f78577cb24de23d0cf6cf42e6c99c6d502e62390/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/f78577cb24de23d0cf6cf42e6c99c6d502e62390/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/f78577cb24de23d0cf6cf42e6c99c6d502e62390/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/bdf54c1a53e8d4324255fcabc3d4f2e4016082e1/reports/20261208-03-postfreeze-a13.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/19adefd25e27dc6d4e7ec8d37512ea8d5c8890fa/reports/20261208-95-round.md
