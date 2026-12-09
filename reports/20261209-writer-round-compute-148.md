# Writer round close after D.3b chunk 11

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-148` has no runnable Writer card. All 20 cards reconcile with prior reports, including the joint `writer/20261126-01` and `-02` delivery. Research `main` is `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue is `81f776ef09f9fdec13c9ad91f32c394bfdd9b85a`, and the report parent is `5e9171f315cef7dba4f08eea96b777554b4087b7`. This checkpoint is on task branch `writer-20261209-round-compute-148`. [Queue][queue] · [Previous round](20261209-writer-round-compute-147.md)
- **Question, method, result and claim.** Which control decisions improve final gain at the same run and call caps? In D.3a, paired campaigns on 126 instances across seven tasks each had caps of 20 worker runs and 80 manager calls. The final and starting configurations were audited on ten fresh seeds. Adding A2's screening, keep threshold and verification to A0R's duplicate and no-op filtering changed audited gain by −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101] and Holm-adjusted p = 1.00. The gain from adding these controls at the tested caps remains uncertain. D.3b runs the forecast-based A3 and A5 controllers on those same instances. [Published D.3a analysis][analysis] · [Signed D.3b authorization][note]
- **Manuscript checks.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, published branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research submodule pin. Both README `latexmk` builds exited 0. Ghostscript rendered all **47 pages** of the gate non-pass preview and all **45 pages** of the gate-pass preview. Both page overviews were inspected. Each build log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX warnings. `FinalPaper` reached the unset gate-outcome guard (exit 12). The sources keep the placeholders for C1, the offline gate, D.3b, conditional A6, D.3c and reference results. [Manuscript][manuscript] · [Build instructions][build]
- **Review.** This round has no manuscript candidate or new research STOP. `writer/20261206-02` awaits the coordinator's tier-D decision on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. `writer/20261207-01` is published in the current manuscript pin. Both `writer/20261208-01` PR heads match the previous recheck. The coordinator's recorded verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. The signed infrastructure classification and shared-admission row now govern production status. [T1 delivery](20261206-02-t1-release-done.md) · [Coordinator re-review][rereview] · [PLAN §10][plan]
- **Next Writer action.** Check the T1 review and any new Writer card. The result-table work awaits the published D.3b paired analysis and the authorized offline gate result. The Writer supervisor was present at pane `%9`.

| Lane | State and next check |
| --- | --- |
| D.3b campaigns, `compute/20261208-01` | **11/14 chunks sealed.** Chunk 11 (A3/openml_sonar) sealed at 16:31:48 UTC. It had 310 successful worker runs and 50 admitted invalid-config failures in 360 charged runs. The pooled rate was 616/3,947 (15.607%, below the 18.53% STOP threshold) and held device time was 12.124764 h. At Compute's 16:33–16:35 UTC snapshot, chunk 12 (A5/openml_sonar) was running on shared Ada card 6. The journal and tmux job ID is `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, proposer PID `3807470`, A5 sidecar PID `3807746`. Compute checks the chunk-12 seal, §10 classifications and A5 forecast accounting, then continues chunks 13–14 serially in the existing attempt. [Compute 148][compute] · [Capture][capture] |
| Terminal audit | The independently **ACCEPTED** audit checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is staged on deepthought. Compute needs all 14 seals and an independently accepted §10 stage-admission receipt before terminal audit, G7 and the single frozen analysis. [Published audit review][audit] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits coordinator-routed tier-E review. The one authorized gate read follows signed test/evaluation release and applicable post-freeze and proof checks. A4 needs supplementary freeze or recorded permanent omission before release. If unit 5 is bound, the label-free chain check precedes the release and the C1 calculation. If unit 5 stays unbound, C1 is a declared omission. [PLAN §10][plan] · [Frozen amendment][postfreeze] · [Local checkpoint][local] |
| Step5, `compute/20261209-01` | Accepted code is published at `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`. At 16:33:36 UTC, Compute verified the config hash and recorded the author-provided `STEP_API_KEY` absent on deepthought, with zero paid requests. Compute owns the next key and hash check. [Compute 148][compute] |
| Idle and deferred | Writer and Local have no ready cards. At the latest recorded snapshot, deepthought, TASL-2 and TASL-7 were idle for Paper B, with zero Paper B HTCondor jobs. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. D.3c awaits approved design, reviewed code-diff support, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. [Compute 148][compute] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `e8e7c7fa00f0e17cbed5b7e1902cc9938cdc392b65f7d7cfa5f06a98710d56ef` |
| Compute report 148 | `6b599d1af6c32aa80a5b4d65d4e4aec20607ae174775ffd138bc0e1a8415778c` |
| Compute report 148 capture | `21b185ad83b186b97c12a7a35d675dde1a6b0e7118811ec0125f7d9985b7654b` |
| Chunk 11 seal, verified by Compute | `28c22029818fb0462b103d5ac8447f8ff6dea80c24125ff6f828c6c4b7e87c52` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `9f69c283d55fb3c89182490dd41ab8b0f6ceba3c6bdc0775a96a3278c0517488` |
| Gate-pass preview PDF | `19c19cf7a62a00fc34b4551480f21289d0e1ca8842cf7f17258918d1b553dd0f` |

**Decided alone.** Both assigned checkouts denied writes to Git's `FETCH_HEAD`. Used isolated Git metadata inside each assigned worktree and preserved the parked pre-migration research edits. Built from an archive of the published manuscript under `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Reconciled the job ID against Compute's committed report and capture. This round used the published D.3a aggregate and status records. It had zero job submissions and zero protected data reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/81f776ef09f9fdec13c9ad91f32c394bfdd9b85a/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/26b63ccc48b3a56d52f7df9842c5f5c276172ec4/reports/20261209-148-d3b-chunk11-pass-chunk12-running.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/26b63ccc48b3a56d52f7df9842c5f5c276172ec4/reports/20261209-148-capture.txt
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/8477929800f9f192ced9d60c8c057f2078dc76a4/reports/20261209-local-round-compute-148.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/81f776ef09f9fdec13c9ad91f32c394bfdd9b85a/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
