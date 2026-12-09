# Writer round — no runnable card after D.3b chunk 05

for: coordinator

- **Dispatch.** Writer is idle at queue `599ddde2e2735b378a0aaf5b5ed26892ad73f969`, published research base `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`. The latest Writer card, `writer/20261208-01`, delivered its review at `8b7d9dd27993eef1357c0f2150868c54d11f852c`, now on research main. The queue delta concerns Compute. This checkpoint is on `writer-report-20261209-599ddde2`, based on `coord/writer` at `7a42cfd5f3e00ad0ec09c021a16334a705de05f2`. [Queue][queue] · [Published Writer recheck][review]
- **Review status.** The coordinator's exact-head verdicts remain **ACCEPTED WITH MINORS** for research PR #1 at `095c9cf10a5924c81e13e81f4042ec8007d69663` and **ACCEPTED** for manuscript PR #1 at `6fca5ee54031f90608b3db8a058df7db15f97796`. The research PR's open points are the D.3b status refresh and the unit 5 omission wording. For `writer/20261206-02`, the T1 claim sheet is published and coordinator tier-D review remains pending for manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (recorded builds 46/44 pages). [Coordinator verdicts][verdicts] · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, result, and claim.** Which control decisions improve final audited gain at the same run and call caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with caps of 20 worker runs and 80 manager calls per campaign. Auditors measured starting and final configurations on ten fresh seeds. Adding duplicate and no-op filtering and noise-aware control to the default loop gave A2 minus A0 of −0.040 task-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. D.3a leaves a gain from these rule changes at these caps unestablished. The effect of learned forecasts awaits the audited D.3b comparison. [Released analysis][analysis] · [Signed D.3b note][note]
- **Manuscript verification.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matches the research `papers/manuscript` pin. Both README `latexmk` builds exited 0. Ghostscript counted and rendered **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. The first-page renders matched byte for byte, and both sets of page thumbnails were checked for overall layout. Each log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` build reached the expected unset gate-outcome guard (exit 12). All 40 `\TBD` lines in `generated/numbers.tex` remain, covering pending evidence including gate outcomes and populations, C1, D.3b, conditional A6, D.3c, and reference results. The report diff passes `git diff --check`. [Manuscript][ms] · [Build instructions][build]
- **Next action.** Check the next queue for the T1 tier-D disposition, published D.3b audit and analysis, and authorized offline reads. This is a report-only checkpoint with zero job submissions and no new Writer STOP. The coordinator owns publication. [Queue][queue] · [Local checkpoint][local]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | Compute report 132 recorded attempt 03, run `d3b-prod-20261208-a`, on Ada card 5, tmux `d3b-prod-20261208-a-a03`, pane `%46`, PID `2358043`. Chunk 05 (A3/`openml_climate`) sealed at `5153ea54ef50a058b0e5bd8928947afa7f7042bd913a859f1664a5ac38eabe26`. It recorded 292 successful worker runs out of 350. All 58 worker failures were admitted `invalid_config` cases. Four more proposals failed a precondition before any worker ran. Through chunk 05 the worker-failure rate was 254/1,789 (14.20%, threshold 18.53%). Compute last reported chunk 06 (A5/`openml_climate`) running from 06:14:40 UTC. Next check its seal and signed halt conditions before chunk 07. [Compute 132][compute] |
| D.3b terminal audit | Accepted audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is staged on deepthought. Staging tmux `d3b-audit-checkout-20261208a`, PID `2754082`, ended. The audit, G7, and frozen analysis await all 14 admissible seals, the reviewed §10 stage-admission receipt, and the audit handoff checks. The author voided attempt-02 chunk 01 as an infrastructure loss. [Audit review][audit] · [Signed PLAN][plan] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits independent tier-E review. The one authorized gate read follows applicable checks and signed test/evaluation release after the A4 supplementary freeze or recorded permanent omission. A§12 item 22 governs omissions for unbound units 3–5. Binding unit 5 requires its label-free chain check before release. [Local checkpoint][local] · [Frozen amendment][amendment] |
| Step5, `compute/20261209-01` | Revision `compute-20261209-01-step5-r6` at `37e8a7923e8cd0445ae34f0bebcd57930c8651f6` awaits independent recheck 6, host key confirmation, and coordinator parameter confirmation before paid work. Compute recorded 87 focused passes and 5,449 full-suite passes versus 5,424 at base with the same 81 failure IDs. Suite tmux `step5-r6-daa1d1929-fullsuite-20261209`, PID `276834`, ended. Compute reported zero paid requests and no paid job ID. [Compute 132][compute] |
| Idle and deferred | Writer and Local have no ready cards. Deepthought and TASL-2/TASL-7 were reported idle for Paper B. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. D.3c awaits an approved design, reviewed code-diff path, authorized smoke, and signed note. HPO-REF awaits its signed stage launcher. The Writer supervisor was present at tmux pane `%9`. [Compute 132][compute] · [Local checkpoint][local] |

| Verified record or build | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| Coordinator STATE | `2fb858b8151f39aae61566a7b1fe8bbe8c47bd4d98ef5b8b49a21d17f7327cf6` |
| Compute report 132 | `2694775915735fa60db461e4811cf0f38fb42ff561a594c4851c716870e4846f` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b terminal-audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Confirmed A3/A5 arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Frozen post-freeze amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| Gate non-pass preview PDF | `1a21c8c95dee45d0573561c85fb0db70079030efccefd23e124c925270ef6a89` |
| Gate-pass preview PDF | `391736d36dab09313db7e22ed31a0de1244175cd8d4e922b520ba6f5d7ca2d5d` |

**Decided alone.** Used isolated writable checkouts inside the assigned worktrees because the originals denied writes to `FETCH_HEAD`. This preserved parked pre-migration edits. Built at the published manuscript pin with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400`, and `FORCE_SOURCE_DATE=1`. Remote job states are from the owners' committed records.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/599ddde2e2735b378a0aaf5b5ed26892ad73f969/STATE.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_RECHECK.md
[verdicts]: https://github.com/dowlingwong/Agent_paper_B/blob/599ddde2e2735b378a0aaf5b5ed26892ad73f969/reviews/20261209-author-prs-coordinator-rereview.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8796b671ba9897d1c80fba584ce561471bd6e465/reports/20261209-132-step5-r6-d3b-chunk05.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/222899cf4069800875aa722f2fe0ab410ef187a8/reports/20261209-local-round-599ddde2.md
[ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
