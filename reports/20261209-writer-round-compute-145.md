# Writer round close after Compute checkpoint 145

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-145`. Research repository `dowlingwong/Agent_paper_B`, published base `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `aefa9c501b3dde06f349e5c9031b4a24a7b6ef72`, and Writer report parent `709c8e5a0abb1ab3a570e3d6553de3e7e0596dea`. Report branch `writer-20261209-round-compute-145`. The 20 Writer cards remain accounted for. This round found no ready card, evidence STOP or job submission. [Queue][queue] · [Previous round](20261209-writer-round-aefa9c50.md)
- **Question, method, measured result and claim.** Which control decisions improve final gain at the same worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances from seven tasks. Each campaign had caps of 20 worker runs and 80 manager calls, and the final and starting configurations were compared on ten fresh seeds. Adding A2's screening, keep threshold and verification to the duplicate and no-op filtering in A0R changed audited gain by −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The benefit of that controller at these caps remains uncertain. D.3b will measure how the A3 and A5 forecast-based controllers do on the same instances. [Published analysis][analysis] · [Signed D.3b authorization][note]
- **Builds and tests.** Both README builds exited 0 at [dowlingwong/paper_B_manuscript][manuscript] `main` and matching research pin `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. Ghostscript rendered all **47 pages** of the gate non-pass preview and all **45 pages** of the gate-pass preview. Reviewed a contact sheet of each variant. Both logs contain three existing overfull boxes (maximum 16.61 pt) and zero LaTeX warnings. `FinalPaper` reached the expected unset gate-outcome guard (exit 12). The published `generated/numbers.tex` has 40 lines containing `\TBD{`, including its explanatory comment. Pending fields include C1, the offline gate, D.3b, conditional A6, D.3c and reference results. [Build instructions][build]
- **Review and next Writer action.** This report records a read-only check. `writer/20261206-02` is delivered and awaits coordinator tier-D disposition on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Its research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. For `writer/20261208-01`, both PR heads match the last recheck. The coordinator's verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. The next round checks the tier-D disposition, new Writer cards, the signed gate release and the reviewed D.3b analysis. [T1 delivery](20261206-02-t1-release-done.md) · [Coordinator re-review][rereview]

| Lane | State and next check |
| --- | --- |
| D.3b campaigns, `compute/20261208-01` | Compute reports 9/14 admissible seals. Chunk 10 (A5/openml_ionosphere) was running at 14:49:46 UTC in existing Ada tmux and journal key `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, campaign-chunk PID `3031198`, card 6. Compute recorded 10/18 campaign summaries and no chunk-10 seal. Check this session for the tag-10 seal or STOP, §10 failure classes, A5 `prior_unavailable`, cap endings and co-tenancy. [Compute 145][compute] · [Signed shared admission][plan] |
| D.3b audit and Writer result card | The independently **ACCEPTED** checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is staged on deepthought. Compute needs all 14 seals and an independently accepted §10 stage-admission receipt before terminal audit, G7 and the single frozen analysis. Writer needs the published paired analysis and a result card. [Published audit review][audit] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits coordinator-routed tier-E review. The one authorized gate read follows signed test/evaluation release and applicable post-freeze and proof checks. Release requires the A4 supplementary freeze or recorded permanent omission. The label-free chain check applies if unit 5 is bound. [PLAN][plan] · [Local checkpoint][local] |
| Step5, `compute/20261209-01` | Accepted code is published at `7d77b4de3410daa6b5658b3b0f36f4c6783ea5e6`. At 14:48:23 UTC Compute verified the config hash and recorded the author-provided `STEP_API_KEY` absent on deepthought, with zero paid requests. Compute owns the next key and hash check. [Compute 145][compute] |
| Idle and deferred | Writer and Local have no ready cards. Compute's 14:48–14:49 UTC snapshot shows deepthought, TASL-2 and TASL-7 idle with zero Paper B HTCondor jobs. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. D.3c awaits approved design, reviewed code-diff support, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. [Compute 145][compute] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `50af598b38102e74de0af3b0fe69f0c1410705d9c4992c57eafa72d69e253f75` |
| Compute report 145 | `06a6bed07c15bab32e9a6a06a2981d71b2028ca0eecc9740f463f89bae9401a5` |
| Compute report 145 capture | `b321464d569dcccf6c069f514a1b01493a0b7bc73354c83da20883aa456f37da` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `8acea1f27dfa861bee92cd0a6f3d224e54a29eb1803f376cdd961b739e725d21` |
| Gate-pass preview PDF | `756b9ccc06222f0fa074b39ef01a22e4040f5950175bbb41df0c4a639eb0542e` |

**Decided alone.** The assigned research worktree's shared `FETCH_HEAD` denied writes. Fetched with isolated Git metadata in the assigned worktrees, preserved the parked pre-migration research edits and built the published manuscript archive with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Host status comes from Compute's timestamped owner report. This round used the published D.3a aggregate and operational progress metadata.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/aefa9c501b3dde06f349e5c9031b4a24a7b6ef72/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/c4768fdaaea260301538068157a9e34698d2c500/reports/20261209-145-no-runnable-card-chunk10-running.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/7bb08265798521c344b412cbb5ee222aa09cfe80/reports/20261209-local-round-aefa9c50.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/aefa9c501b3dde06f349e5c9031b4a24a7b6ef72/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
