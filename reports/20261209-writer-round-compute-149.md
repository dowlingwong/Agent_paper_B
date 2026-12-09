# Writer round close after the D.3b audit staging preflight

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-149` reconciled the 20 Writer cards in queue order. All have a delivery, including the joint `writer/20261126-01` and `-02` report. The result-table work awaits released evidence. Research main is `8349f87e8cad8acfbb2b5eb644d367b313f62160`, the queue is `efc6432b200420ae9cb58e97e33b914010fd7c43`, and this checkpoint is on task branch `writer-20261209-round-compute-149`, based on `coord/writer` at `8e8a8f87b89562fab94fa16fc019a6f71417de54`. [Queue][queue] · [Previous round](20261209-writer-round-compute-148.md)
- **Question, method, result and claim.** Which control decisions improve final gain when campaigns have the same limits on worker runs and manager calls? D.3a compared paired campaigns on 126 instances across seven tasks, with caps of 20 worker runs and 80 manager calls and a ten-fresh-seed audit of the starting and final configurations. Adding A2's screening, keep threshold and verification to A0R's duplicate and no-op filtering changed audited gain by −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The estimate leaves the gain from adding these controls uncertain at these caps. D.3b tests A3 and A5 on the same instances and awaits the final audit and frozen analysis. [Published analysis][analysis] · [Signed D.3b authorization][note]
- **Manuscript checks.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the published research pin. Both README `latexmk` builds exited 0. Ghostscript rendered all **47 pages** of the gate non-pass preview and **45 pages** of the gate-pass preview. Both page overviews were inspected. Both logs have three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` check reached the expected unset gate-outcome error (exit 12). C1, the offline gate, D.3b, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build instructions][build]
- **Review.** This round produced a status report. `writer/20261206-02` awaits the coordinator's tier-D decision on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Both `writer/20261208-01` PR heads match the previous recheck. The coordinator's verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [T1 delivery](20261206-02-t1-release-done.md) · [Writer recheck](20261208-01-author-pr-recheck.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 review and the next dispatch. Fill the result tables after the corresponding reviewed aggregates are published. Use the signed release and proof conditions for the offline gate and C1. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | **11/14 chunks sealed** at Compute 149. Chunk 12 (A5/openml_sonar) was at 10 of 18 campaigns at 17:11:57 UTC, on shared Ada card 6. Job and journal ID `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, proposer PID `3807470`, sidecar PID `3807746`. The recorded held device time through chunk 11 is 12.124764 h. Compute owns this attempt and checks the chunk-12 seal, §10 classifications and A5 forecast accounting before continuing serially through chunks 13–14. [Compute 149][compute] · [Capture][capture] |
| D.3b terminal audit | Compute's provenance preflight passed at the accepted audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80` on deepthought. Local subsequently reported an audit staging STOP: the bound parser rejects `./chunk.json` in an original seal. The finding awaits independent review and coordinator disposition. Stage admission also needs all 14 original seals and the accepted §10 receipt. Local delivered candidate `1607eff6867402bb006905a54c626a5083855b61` for review. After those checks, Compute owns the terminal audit, G7 and the one frozen paired analysis. [Audit review][audit] · [Staging STOP][local-stop] · [Local delivery][local-delivery] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits supplementary freeze or recorded permanent omission before a signed test/evaluation release. The one authorized gate read follows the applicable post-freeze and proof checks. If unit 5 is bound, the label-free chain check precedes the release and the C1 calculation. If unit 5 stays unbound, C1 is a declared omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | Accepted code `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6` is published and the configuration hash passed. At 17:06 UTC, Compute recorded `STEP_API_KEY` absent on deepthought and zero paid requests. Compute owns the next key and hash check. [Compute 149][compute] |
| Idle and deferred | Writer has no runnable card. Deepthought, TASL-2 and TASL-7 were idle for Paper B at the latest owner snapshot, with zero project HTCondor jobs. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. D.3c awaits approved design, reviewed code-diff support, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. The Writer supervisor was present at pane `%9`. [Compute 149][compute] · [Queue][queue] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `e6ba0c606d25b6bb78d52f17b7cb9518971783e8318c58c74109945c67dde582` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Compute report 149 | `a702d135d62fe07007e2820bb562189dbc68d9dd8db74620fdaf69ccd5e98f4d` |
| Compute report 149 capture | `55e7d8218373cc4ffac9bb66283c0dc10761d33f2de64ffeb9437a3688c10910` |
| Local staging STOP | `be87a2baccb12dc0bd936c03e33781599d48a015e20951516fe0a7a75b89082d` |
| Local delivery | `837b3f6f85a56d43221544bce5b03e094bc732fd0ac74d2656b5d6b85fcef22b` |
| Gate non-pass preview PDF | `91987e9b413eaf6f571afcf089a51e5d21220a40f8bf39e0f3ab72b61a3b24be` |
| Gate-pass preview PDF | `397525cfee55cfe82adfe23eeba202e86702a017c0124ac61b9aae4da2e18958` |

**Decided alone.** Both assigned checkouts denied writes to Git's `FETCH_HEAD`. Used isolated Git metadata inside each assigned worktree to preserve parked pre-migration edits and other work. Built from an archive of published manuscript main under `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Checked the job IDs against Compute's report and capture. This round used the published D.3a aggregate and status records, with zero job submissions and zero protected data reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/efc6432b200420ae9cb58e97e33b914010fd7c43/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/9a187ba6a369eb1b1e911799646cc27012e9f962/reports/20261209-149-d3b-chunk12-running-audit-preflight.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/9a187ba6a369eb1b1e911799646cc27012e9f962/reports/20261209-149-capture.txt
[local-stop]: https://github.com/dowlingwong/Agent_paper_B/blob/062a276efecf64360fac3eb359902d435b20f9ae/reports/20261209-01-d3b-stage-seal-stop.md
[local-delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/e4560622f31ba7944a768cc17494836bc9ba7829/reports/20261209-01-d3b-stage-admission.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/efc6432b200420ae9cb58e97e33b914010fd7c43/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
