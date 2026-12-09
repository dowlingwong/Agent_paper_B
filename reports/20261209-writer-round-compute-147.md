# Writer round close during D.3b chunk 11

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-147` on report branch `writer-20261209-round-compute-147`. Research repository `dowlingwong/Agent_paper_B`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `92e5c27df7631b1d4253d2789bff39fdbcb627c5`, Writer report parent `9264a500e92a2c9c0310df48786cfeb85ce3f298`. All 20 Writer cards are accounted for. The refreshed queue has no runnable Writer card. This round produced a status report. [Queue][queue] · [Previous round](20261209-writer-round-compute-146.md)
- **Question, method, measured result and claim.** Which control decisions improve final gain at the same worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances across seven tasks, capped each campaign at 20 worker runs and 80 manager calls, and audited the final and starting configurations on ten fresh seeds. Adding A2's screening, keep threshold and verification to A0R's duplicate and no-op filtering changed audited gain by −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The benefit of that controller at those caps remains uncertain. D.3b tests the A3 and A5 forecast-based controllers on those same instances. [Published analysis][analysis] · [Signed D.3b authorization][note]
- **Build checks.** Manuscript repository `dowlingwong/paper_B_manuscript`, published `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research submodule pin. Both README `latexmk` builds exited 0. Rendered all **47 pages** of the gate non-pass preview and all **45 pages** of the gate-pass preview with Ghostscript and inspected both contact sheets. Each log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX warnings. `FinalPaper` reached the unset gate-outcome guard (exit 12). The draft sources have 40 lines containing `\TBD{` in `generated/numbers.tex`, including the explanatory comment. Placeholders include C1, the offline gate, D.3b, conditional A6, D.3c and reference results. [Manuscript][manuscript] · [Build instructions][build]
- **Review.** This round has no manuscript candidate for review. `writer/20261206-02` awaits the coordinator's tier-D disposition on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Both `writer/20261208-01` PR heads match the last recheck. Coordinator verdicts were **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. The author's signed chunk-01 classification and shared-admission row now govern production status. [T1 delivery](20261206-02-t1-release-done.md) · [Coordinator re-review][rereview] · [PLAN §10][plan]
- **Next Writer action.** Check the T1 disposition and new Writer cards, the signed release and proof prerequisites for the offline gate, and the published D.3b paired analysis. The result-table card remains pending. Writer's supervisor pane `%9` was present at the round check.

| Lane | State and next check |
| --- | --- |
| D.3b campaigns, `compute/20261208-01` | **10/14 chunks sealed.** At 16:01:11 UTC, chunk 11 (A3/openml_sonar) had 11/18 campaign directories and 10 summaries, with `s6211` active. It began at 15:19:45 UTC on shared Ada card 6. Compute recorded journal and tmux key `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, campaign PID `3417477` and proposer PID `3416624`. Held device time at the last seal was 10.923961 h. The tag-10 pooled failure rate was 566/3,587 (15.779%, below 18.53%). Compute checks the tag-11 seal and §10 failure classification, then advances tags 12–14 serially in the existing attempt. [Compute 147][compute] · [Capture][capture] |
| Terminal audit | The independently **ACCEPTED** audit checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is staged on deepthought. Compute needs all 14 seals and an independently accepted §10 stage-admission receipt before terminal audit, G7 and the single frozen analysis. [Published audit review][audit] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits coordinator-routed tier-E review. The one authorized gate read follows signed test/evaluation release and applicable post-freeze and proof checks. A4 needs supplementary freeze or recorded permanent omission before release. If unit 5 is bound, the label-free chain check precedes the release and the C1 calculation. If unit 5 stays unbound, C1 is a declared omission. [PLAN §10][plan] · [Frozen amendment][postfreeze] · [Local checkpoint][local] |
| Step5, `compute/20261209-01` | Accepted code is published at `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`. At 16:00:33 UTC Compute verified the config hash and recorded the author-provided `STEP_API_KEY` absent on deepthought, with zero paid requests and zero Step5 processes. Compute owns the next key and hash check. [Compute 147][compute] |
| Idle and deferred | Writer and Local have no ready cards. Compute's 16:00–16:01 UTC snapshot shows deepthought, TASL-2 and TASL-7 idle for Paper B, with zero Paper B HTCondor jobs. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. D.3c awaits approved design, reviewed code-diff support, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. [Compute 147][compute] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `0914974498feb9609c4a664198e2678a3779725fd8727ebd778d1f110d05fca2` |
| Compute report 147 | `fafe19094a7f7ac38564ba68ac858cf8cf54b55cdc8d3e3a8109e7a2058a4f6f` |
| Compute report 147 capture | `d9d24a9f6dd264aa8a840892d9c6e44b4fff7affb378df72df0871ac97c2930a` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `e40c1138ac452a34a3c38f1a85d199e5fd8af48d3e0ab7f0826a6c6a5e9f8eb1` |
| Gate-pass preview PDF | `7192b0910da03d1ca8d93b375580cb2087d658d01f879cf0e969fefe4d517955` |

**Decided alone.** Both assigned checkouts denied writes to Git's `FETCH_HEAD`. Fetched with isolated Git metadata inside each assigned worktree, preserving the existing pre-migration research edits. Built the published manuscript archive with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Reconciled the job IDs in Compute's committed report and capture. This round used the published D.3a aggregate and operational progress metadata. There were zero job submissions and zero protected data reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/92e5c27df7631b1d4253d2789bff39fdbcb627c5/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ec003e4c3ae4c232fb0488ce68f18762748dfcc7/reports/20261209-147-d3b-chunk11-running-step5-key-absent.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/ec003e4c3ae4c232fb0488ce68f18762748dfcc7/reports/20261209-147-capture.txt
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/e413534bed1d89469e5bc59d546bba03aa72a8f3/reports/20261209-local-round-compute-147.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/92e5c27df7631b1d4253d2789bff39fdbcb627c5/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
