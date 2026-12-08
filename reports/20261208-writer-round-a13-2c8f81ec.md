# Writer round close after the A§13 hash fill

for: coordinator

- **Tasks and base.** Rechecked `writer/20261207-01` and `writer/20261206-02` at research base `0d48e5ee1e5cfbdbd3e1e29aa328a71ab05cb95d`, queue `2c8f81ec062b3bb5338194395ec4f59ddb4157cf` and report parent `f47202ba2229d8c7501aa97116700b71502064e2`. All 19 Writer cards are unchanged, and the new Local and Compute reports carry no Writer handoff. Writer is idle. The commit adding this report is the tip of `writer-report-20261208-a13-2c8f81ec`. [Queue][queue] · [Previous round](20261208-writer-close-bdf54c1a.md)
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin. The coordinator accepted the forecast-table branch `writer-20261207-01-forecast-table` at `48aff07f22e42f757376a44c6fdad6c2f3712ef0` in tier D and published it. `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` remains with the coordinator for tier-D disposition. The research claim sheet at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. This round adds a status report only. [Manuscript][manuscript] · [Research pin][pin] · [Forecast delivery](20261207-published-forecast-f8c632f6.md) · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, result and claim.** Do the frozen forecasts distinguish individual edits after the proposer changes? We compared predicted distributions of immediate audited gain with released Sweep 2 development labels. The per-task training-label distribution had the lowest pooled ranked probability score, 0.02310 on 124 common edits and 0.02134 in the 181-edit post-hoc check. That result supports using the per-task distribution as a development benchmark. The preregistered gate compares one-step decision utility against A2. D.3b tests terminal audited gain under matched caps. [Development comparison][scores] · [PLAN §10][plan]
- **Builds and checks.** Both README `latexmk` builds on the pinned manuscript exited 0. The gate non-pass preview has **47 pages** and the gate-pass preview has **45 pages**. Each PDF matches its previously inspected preview byte for byte after excluding the PDF trailer ID. Both logs show three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, zero multiply defined labels and zero oversized floats. `FinalPaper` stopped at the unset gate-outcome guard (exit 12). Verified the pin, forecast candidate ancestry and `git diff --check`. [Build instructions][build]
- **Next.** The coordinator owns the T1 manuscript disposition, the earlier DAC introduction and rows-(g) proposals, and the next Writer dispatch. Placeholders remain for per-task collection and audit budgets, screening and audit counts, frozen arms, C1, the offline gate and its populations, D.3b, conditional A6, D.3c and reference results. The gate awaits the reviewed freeze, proof checks and separate test and evaluation authority. D.3c and reference runs retain their own launch prerequisites. [Queue][queue] · [Runbook][runbook]

## Jobs and dependencies for the next round

| Lane | Recorded status and next check |
| --- | --- |
| Arms freeze | A§13 units 1–2 are published at `0d48e5ee`, with tier-E **ACCEPTED WITH MINORS** review `622a081d` of `9855bc9b`. Local delivered review-chain documentation on `local-20261208-03-arms-freeze-review-chain` at `c62fdb8f1666705eaad82b309ec58ec02366b298`. That tip and the original pre-assembly `4a4f715946025b59eceb089987a66cee4b4c448d` await independent acceptance. After the A4 decision and production A5 output bindings, check the frozen amendment, the final record and the strict host receipt. [A§13 review][a13] · [Local delivery][local] · [Author queue][author] |
| A5 predict-only | Four-arm development replay `d3b-a5-four-arm-20261208a`, pane PID `192764`, ended at 06:06:26 UTC with all 371 stored development logits reproduced bit for bit in each arm. Production `trackp-p4-p2-a5-predict-20261208-a` awaits the signed note and its PLAN row. Compute checks the submission journal before launch. [Compute report 96][compute] · [Author queue][author] |
| D.3b | Proposed run `d3b-prod-20261208-a` awaits `R1-D3B-ENV`, the installed-overlay receipt, A5 production digests, the A4 disposition and reviewed arms freeze. The official same-job smoke checks GPU isolation and positive prompt and completion tokens per charged call. A separate campaign signature precedes the 252 matched campaigns under either gate verdict. [Queue][queue] · [Author queue][author] |
| Idle and work elsewhere | Compute report 96 records zero active Paper B jobs and zero unsubmitted intents. At 08:59–09:02 UTC, Ada 0–3, TASL-2, TASL-7 and deepthought CPUs were idle for the project. Other users occupied Ada 4–7 (PIDs `476503`, `476504`, `476511`, `476512`) and deepthought2 L40S 1 (PID `847292`). Paper A HTCondor `760193.0` was held and `760317.0` finished. Gemma `gemma-context-retry2-20261208c` is stopped with three pairs preserved. Its attempt-3 decision follows D.3b. [Compute report 96][compute] · [Local delivery][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `4a8a7b355fabea6eaa7bcc6793770975ea7f1af1044ef2c44997422261f04f27` |
| Author queue | `913e83e3feee3ccbc735ce32d40ebecf83b5a42056cd904d2abf025d0a46cd83` |
| Published A§13 amendment, pending freeze | `db62eb18b9aac503fcc8025283c4b8678136f990395190bd4144da6ff58a56df` |
| Constants fitter (A§13 unit 1) | `ec0c8aa5b180ef6d878361ac1f9caad0560674c67fdf3c7429b048ee6251f7ef` |
| Arms checker (A§13 unit 2) | `2676cff80a52f727d9a30576124956010d22836e08663ef76cadeb1b12c18ecd` |
| Local review-chain report | `3bc0d661bee4b3cd183f5c4013a33c445f9d723a9b9e8e2ca68580e35b4fe900` |
| Compute report 96 | `05ce2d3621f2ac4fbfed8689bb968b7967c93024537b0b6cc831ccaf47a53a3e` |
| Rebuilt gate non-pass preview PDF | `b1390784794617172de636b123f3a3f8f6a33207b304b75b5da7fc4257a73343` |
| Rebuilt gate-pass preview PDF | `467151d48a8629efd815a9effa02b471356bac7d0c318a3258ed02da90572cae` |

**Decided alone.** Fetched in isolated checkouts inside the assigned worktrees after the direct `FETCH_HEAD` writes were denied. The old research checkout has pre-migration work in progress, and the archived manuscript build uses the published pin. The build used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner checkpoints. Writer submitted zero jobs and opened no sealed data.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/2c8f81ec062b3bb5338194395ec4f59ddb4157cf/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/2c8f81ec062b3bb5338194395ec4f59ddb4157cf/AUTHOR.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/0d48e5ee1e5cfbdbd3e1e29aa328a71ab05cb95d/docs/r1/PLAN.md#10-open-decisions
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/0d48e5ee1e5cfbdbd3e1e29aa328a71ab05cb95d/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/0d48e5ee1e5cfbdbd3e1e29aa328a71ab05cb95d/papers
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/0d48e5ee1e5cfbdbd3e1e29aa328a71ab05cb95d/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[a13]: https://github.com/dowlingwong/Agent_paper_B/blob/0d48e5ee1e5cfbdbd3e1e29aa328a71ab05cb95d/docs/r1/reviews/POSTFREEZE_A13_FILL_CLAUDE_REVIEW_20261208.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/52dd395fccece0068b326d3d49e00d15599c7e22/reports/20261208-03-arms-freeze-review-chain.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8a1c39d13d5911242905887ce824a9021bb51bf7/reports/20261208-96-round.md
