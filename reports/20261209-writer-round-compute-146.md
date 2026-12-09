# Writer round close after D.3b chunk 10

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-146`, report branch `writer-20261209-round-compute-146`. Research repository `dowlingwong/Agent_paper_B`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, refreshed coordinator queue `92e5c27df7631b1d4253d2789bff39fdbcb627c5`, Writer report parent `e566f27c493f03cf5cb2a87349f92b68339d39bf`. All 20 Writer cards are accounted for. The refreshed queue added the chunk-10 checkpoint and has no ready Writer card. This round produced a status report. [Queue][queue] · [Previous round](20261209-writer-round-compute-145.md)
- **Question, method, measured result and claim.** Which control decisions improve final gain at the same worker-run and manager-call caps? D.3a paired campaigns on 126 instances across seven tasks, capped each campaign at 20 worker runs and 80 manager calls, and audited the final and starting configurations on ten fresh seeds. Adding A2's screening, keep threshold and verification to A0R's duplicate and no-op filtering changed audited gain by −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The benefit of this controller at those caps remains uncertain. D.3b tests the A3 and A5 forecast-based controllers on those same instances. [Published analysis][analysis] · [Signed D.3b authorization][note]
- **Manuscript verification.** Repository `dowlingwong/paper_B_manuscript`, published `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research submodule pin. Both README `latexmk` builds exited 0. Ghostscript rendered all **47 pages** of the gate non-pass preview and all **45 pages** of the gate-pass preview. Inspected both contact sheets. Both logs show three existing overfull boxes (maximum 16.61 pt) and zero LaTeX warnings. `FinalPaper` reached the expected unset gate-outcome guard (exit 12). The draft sources still have 40 lines containing `\TBD{` in `generated/numbers.tex`, including the explanatory comment. Placeholders include C1, the offline gate, D.3b, conditional A6, D.3c and reference results. [Manuscript][manuscript] · [Build instructions][build]
- **Review and next Writer action.** The round introduced no LaTeX or evidence candidate requiring review. `writer/20261206-02` still awaits coordinator tier-D disposition on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. For `writer/20261208-01`, both PR heads match the last recheck. The coordinator's verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. Next round, check the T1 disposition, new Writer cards, the signed release for the offline gate and the reviewed D.3b analysis. [T1 delivery](20261206-02-t1-release-done.md) · [Coordinator re-review][rereview]

| Lane | State and next check |
| --- | --- |
| D.3b campaigns, `compute/20261208-01` | Chunk 10 (A5/openml_ionosphere) sealed PASS at 15:18:41 UTC. Compute verified all 1,230 seal entries. There are **10/14** seals. The 47 admitted failures in 360 charged runs include one pre-admitted `ParserError`. The pooled failure rate is 566/3,587 (15.779%, below 18.53%). A5 reply-level fallback is 0/295 fresh forecasts in chunk 10 and 0/1,793 to date. Chunk 11 (A3/openml_sonar) started at 15:19:45 UTC on shared Ada card 6. Compute recorded tmux and journal key `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, campaign PID `3417477`, and two campaign directories at 15:25:26 UTC. Check the tag-11 seal and §10 classification before tags 12–14 proceed serially in the same attempt. [Compute 146][compute] · [Signed shared admission][plan] |
| Terminal audit and Writer result card | The independently **ACCEPTED** audit checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is staged on deepthought. Compute needs all 14 seals and an independently accepted §10 stage-admission receipt before terminal audit, G7 and the single frozen analysis. Writer needs the published paired estimates and a result card. [Published audit review][audit] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits coordinator-routed tier-E review. The one authorized gate read follows signed test/evaluation release and applicable post-freeze and proof checks. A4 needs supplementary freeze or recorded permanent omission before release. The label-free chain check applies if unit 5 is bound. [PLAN][plan] · [Local checkpoint][local] |
| Step5, `compute/20261209-01` | Accepted code is published at `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`. At 15:24 UTC Compute verified the config hash and recorded the author-provided `STEP_API_KEY` absent on deepthought, with zero paid requests. Compute owns the next key and hash check. [Compute 146][compute] |
| Idle and deferred | Writer and Local have no ready cards. Compute's 15:24–15:26 UTC snapshot shows deepthought, TASL-2 and TASL-7 idle with zero Paper B HTCondor jobs. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. D.3c awaits approved design, reviewed code-diff support, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. [Compute 146][compute] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Refreshed Coordinator STATE | `0914974498feb9609c4a664198e2678a3779725fd8727ebd778d1f110d05fca2` |
| Compute report 146 | `a425ed543d5296328b100304f04cef3ef8057ed7c4c83bb85fee2b2d7ba240f9` |
| Compute report 146 capture | `fdd329ae36385e3e1556101b892e2afbb8c929c6276422ef22d4ca3f47050f3e` |
| Chunk 10 seal manifest, verified by Compute | `dc2f57069ea02817b8eeb512b15a429cef670a89574a178dd8400fc709dd7a98` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `a07ac5a7db68b959fb563a6d2af424a6a206b026e8ba8bbb73658856f43e7cdd` |
| Gate-pass preview PDF | `cd738dcf893e53fe23298ad4d3da70bbebaa22e5c7c6e89ef37b2631d69faaf0` |

**Decided alone.** The assigned research worktree's shared `FETCH_HEAD` denied writes. Fetched with isolated Git metadata inside the assigned worktree, preserving the existing pre-migration edits. Built the published manuscript archive in the assigned manuscript worktree with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from Compute's timestamped owner report. This round used the published D.3a aggregate and operational progress metadata. There were zero job submissions and zero protected data reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/92e5c27df7631b1d4253d2789bff39fdbcb627c5/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/23ab57ce920d3f1146839136b6ff1dc946d49adb/reports/20261209-146-d3b-chunk10-pass-chunk11-running.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/c629e252b3fd2d84bbaddbc019778501a9306d24/reports/20261209-local-round-compute-146.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/92e5c27df7631b1d4253d2789bff39fdbcb627c5/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
