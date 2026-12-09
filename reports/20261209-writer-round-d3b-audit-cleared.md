# Writer checkpoint after D.3b audit clearance

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-156`. Published research base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`. Queue `a676d354bb0f7d1029f69792a33a33734f90f1f5`. Report branch `writer-report-20261209-d3b-audit-cleared` from `coord/writer` at `b2d4fb7d91da899b9e569d31563058995c5c49c9`. The Writer queue has no runnable card. [Queue][queue] · [Previous checkpoint](20261209-writer-round-compute-155.md)
- **Question, method, result and claim.** Which control decisions improve final gain at matched budgets? D.3a compared paired campaigns on 126 instances across seven tasks, with up to 20 worker runs and 80 manager calls per campaign. Ten fresh seeds measured the final incumbent's improvement over its start. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 − A0R, unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The experiment did not establish a gain from that change at those caps. D.3b tests whether learned forecasts improve that outcome over A2's constant forecast on the same instances and caps. The paired estimates await the terminal audit and the single frozen analysis. [Published D.3a analysis][analysis] · [Signed D.3b authorization][note]
- **Draft tests.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research pin. Both README `latexmk` builds exited 0 in a clean checkout. The gate non-pass preview has **47 pages** and the gate-pass preview has **45 pages**. References start on page 8 in both drafts. Rendered all 92 pages and inspected the layout overviews. Each final log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings or undefined references. The PDF digests match the previous checkpoint. D.3b, the offline gate, C1, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build commands][build]
- **Review.** This is a status report for the existing manuscript. The T1 release manuscript for `writer/20261206-02`, branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974`, remains delivered with both builds passing at 46/44 pages and coordinator tier-D disposition pending. Its claim sheet `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. `writer/20261207-01` is published at the current pin. The coordinator's review for `writer/20261208-01` is ACCEPTED WITH MINORS for the plans PR and ACCEPTED for the manuscript PR at their checked heads. [T1 delivery](20261206-02-t1-release-done.md) · [Forecast table delivery](20261207-01-forecast-table.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 tier-D disposition and the next dispatch. Insert D.3b estimates, intervals and declared readings when the reviewed paired analysis is published and dispatched. Keep the offline gate and C1 pending their separate release and review conditions. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next dependency |
| --- | --- |
| Writer | Idle. The 20 Writer cards are byte-identical to the previous round. The historical claim-sheet edits in the research worktree remain parked. |
| D.3b production and admission, `compute/20261208-01` | Production `d3b-prod-20261208-a` completed with 14/14 original seals. Attempt `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, exited after `run_done`. The read-only host-check session `tmux:d3b-admission-checks-20261210` also exited. Independent recheck `876b305df77ead48cc33ef6a787fef6bf579e667` accepted the K2 class/location supplement and K4 production environment, closed R1–R2 and accepted digest `73287077…`. The counts are 673 failures in 5,012 charged runs (13.43%, below 18.53%) and 0 A5 fallbacks in 2,675 forecasts. Condition A1 requires committing the K2 supplement source before m5. [Compute 155][compute155] · [Compute 156][compute156] · [Independent recheck][review] |
| D.3b audit | Coordinator cleared `stage` under the published audit B binding `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`. Deepthought prep `d3b-audit-b-checkout-20261209b` finished. The queue names no new terminal-audit job ID yet. Compute verifies the 14 copied seals and m6, stages from audit B, runs on deepthought and hands off the audit seal for independent review. The subsequent finish, G7 and frozen analysis depend on that review and the carded checks. [Compute card][compute-card] · [Published audit B review][audit-review] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4's supplementary freeze or recorded permanent omission precedes signed test/evaluation release and the single primary gate read. If post-freeze unit 5 is bound, the label-free chain check precedes release and C1 calculation. If unit 5 stays unbound, record the declared C1 omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | The coordinator records that the author supplied the required file mode and cleared the smoke only. The last Compute snapshot recorded zero paid requests and no running Step5 process. Check for the smoke receipt and the author's billing confirmation before bulk inference. [Step5 card][step5] · [Compute 156][compute156] |
| Other lanes | Compute 156 recorded no Paper B HTCondor job, deepthought and both TASL hosts idle, and foreign workloads on Ada. This snapshot precedes the audit clearance. Gemma `gemma-context-retry2-20261208c` awaits post-D.3b disposition. D.3c and HPO-REF await their own launch prerequisites. [Compute 156][compute156] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Coordinator STATE | `eb8e810f61aefdd0e403e17f29e9649fbafd126eb0bd00533f01a39d9280edf8` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Compute 156 report | `4de35b9f92cc18bca5db2c4592bd5362edb7a21852f20e1a61ebdd39b2dd1fed` |
| Independent admission recheck | `2bed728bf511f92844683eb6cf1b8462a444bc732677537544962fd038ae9db7` |
| Completion receipt | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| Accepted admission receipt | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Gate non-pass preview PDF | `58c1158bfdfc1f07b285f948ab7c6b4af54b1e4331c24d67c54c353fac783d81` |
| Gate-pass preview PDF | `d7b25b8c0822d31a62daa3d40d3cf5c52e08d757ce73f1db11d8c74e44b99208` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because their original metadata was read-only under the session sandbox. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from the owner's timestamped reports and coordinator dispatch. Writer submitted zero jobs and accessed zero protected outcomes. The `paperb-writer` supervisor pane was present at the check.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/a676d354bb0f7d1029f69792a33a33734f90f1f5/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/d3b_20261208.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/a676d354bb0f7d1029f69792a33a33734f90f1f5/reviews/20261209-author-prs-coordinator-rereview.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute155]: https://github.com/dowlingwong/Agent_paper_B/blob/b787b04b9bc52df53fcedafec55c928a1e639bcf/reports/20261209-155-d3b-14-seals-completion-admission.md
[compute156]: https://github.com/dowlingwong/Agent_paper_B/blob/40b32969b2e4fa443ed129eb0fbccb4f988aa142/reports/20261209-156-d3b-admission-checks.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/876b305df77ead48cc33ef6a787fef6bf579e667/docs/r1/reviews/D3B_ADMISSION_RECEIPT_CLAUDE_REVIEW_20261209.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/a676d354bb0f7d1029f69792a33a33734f90f1f5/tasks/compute/20261208-01-d3b-priority.md#admission-digest-posted-coordinator-10-dec--proceed-to-stage-c6-steps-514
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/a676d354bb0f7d1029f69792a33a33734f90f1f5/tasks/compute/20261209-01-step5-dev-blind.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/d4b87327da8df6c5c35f3bb7fe9069bdffd17bc1/reports/20261209-local-round-compute-156.md
