# Writer round close after D.3b chunk 09

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-144`. Research main `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `969918196114634cb0c456b42cd216e1870c6b5f`, and report parent `526e073b6be4400a722e603e7d7cedffcfec20e6`. The 20 Writer cards are accounted for in the queue and prior deliveries. There was no ready Writer card, new task delivery, protocol STOP or submission. [Queue][queue] · [Previous round](20261209-writer-round-96991819.md)
- **Question, method, result and claim.** Which control decisions improve final audited gain under matched worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances across seven tasks, with caps of 20 worker runs and 80 manager calls and a terminal audit on ten fresh seeds. Adding A2's screening, keep threshold and verification to the same duplicate and no-op filtering used by A0R changed audited gain by −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101]). Holm rejected zero of eight contrasts. The campaign benefit of that policy remains uncertain at these caps. D.3b will estimate the effects of deploying A3 and A5 on the same instances after terminal audit and the frozen analysis. [Released D.3a analysis][analysis] · [Signed D.3b authorization][note]
- **Builds and tests.** Both README builds exited 0 on [paper_B_manuscript][manuscript] branch `main`, exact research submodule pin `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Gate non-pass preview **47 pages** and gate-pass preview **45 pages**, verified independently of the TeX logs with Ghostscript. Both PDFs rasterize successfully and their first pages were inspected. Both TeX logs show three overfull boxes (maximum 16.61 pt), with zero LaTeX warnings or undefined references or citations. The final-build check reached the expected unset gate-outcome guard (exit 12). All 40 source lines containing the placeholder token, including its explanatory comment, remain as published. Open fields include the offline gate, C1, D.3b, conditional A6, D.3c and reference results. [Build instructions][build]
- **Reviews.** No new manuscript or code unit was submitted for review. `writer/20261206-02` awaits coordinator tier-D disposition on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Its research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. `writer/20261207-01` passed tier D and is included in the audited pin. For `writer/20261208-01`, the coordinator verdicts were **ACCEPTED WITH MINORS** on the plans PR and **ACCEPTED** on the manuscript PR. The plans edits remain with the author. [T1 delivery](20261206-02-t1-release-done.md) · [Forecast publication](20261207-published-forecast-f8c632f6.md) · [Coordinator re-review][rereview]

| Lane | State and next check |
| --- | --- |
| D.3b, `compute/20261208-01` | Compute 144 reports 9/14 admissible seals. Chunk 09 completed 18/18 campaigns with 304 successes and 56 admitted invalid configurations in 360 charged runs. The pooled failure rate was 519/3,227 (16.083%, below 18.53%). Compute reports zero budget hits or OOM in chunk 09. The existing `d3b-prod-20261208-a-a05` tmux session and journal key (supervisor PID `2612872`, Ada card 6) advanced to chunk 10 (A5/openml_ionosphere) at 14:11:34 UTC with one co-tenant and 46,067 MiB free. Compute owns the next seal check, including the §10 failure classes, A5 `prior_unavailable`, cap endings and co-tenancy. The chunk status is operational accounting. [Compute 144][compute] · [Signed shared admission][plan] |
| D.3b audit and result card | The independently **ACCEPTED** audit checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is staged on deepthought. Compute needs all 14 admissible seals and independent acceptance of the §10 stage-admission receipt before audit, G7 and frozen analysis. Writer needs the published paired analysis and a result card. [Published audit review][audit] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits coordinator-routed tier-E review. The one authorized gate read follows signed test/evaluation release and applicable post-freeze and proof checks. Release requires the A4 supplementary freeze or recorded permanent omission. The label-free chain check applies if unit 5 is bound. [PLAN][plan] · [Local checkpoint][local] |
| Step5, `compute/20261209-01` | Code `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` was **ACCEPTED** at recheck 7 and is published. At 14:14 UTC Compute recorded the config hash verified, the author-provided `STEP_API_KEY` absent on deepthought, and zero paid requests. Compute owns the next key and hash check. [Compute 144][compute] |
| Idle and deferred | Writer and Local have no ready cards. Compute's 14:13–14:14 UTC snapshot shows TASL-2 and TASL-7 idle and zero Paper B HTCondor jobs. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) remains stopped pending post-D.3b disposition. D.3c awaits approved design, reviewed code-diff support, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. [Compute 144][compute] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `63e04a0af395324f5c934496e326d1d2ac67182f36a3ee7d547e4cb0527257fc` |
| Compute report 144 | `eac92211563c530872db1d28b4ceb2a7e2e41a5520234d2ffdd1dfc7e4848ccb` |
| Chunk 09 seal manifest, verified by Compute | `19d2fb6d910176e1597dedbb77ad97794c795daa17d985110cedc3d88e0e0791` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `f1dc68d40d7ea62cd67c5ecf76a0e3d2cc9a66627b90a8969a0af50353760829` |
| Gate-pass preview PDF | `0e6b52d45b2ec7dc9aebd42ba6d21973430012aae4764403f899080c05a46691` |

**Decided alone.** Shared `FETCH_HEAD` denied writes in the assigned checkouts. Used isolated Git metadata inside both assigned worktrees and built the published manuscript archive with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Kept the tracked pre-migration research edits in place. Host state is from Compute's timestamped owner report. Next Writer round, fetch the queue and check the existing attempt's chunk-10 seal or STOP, the pending tier-D disposition, and any signed gate release or new dispatch.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/969918196114634cb0c456b42cd216e1870c6b5f/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/4227acaff69baa96e87229ea57125c4f453e3092/reports/20261209-144-d3b-attempt05-chunk09-pass-chunk10-running.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/d09cc5a806bda8cdc21e96fd79868a2282609b32/reports/20261209-local-round-96991819.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/969918196114634cb0c456b42cd216e1870c6b5f/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
