# Writer round close after D.3b audit start

for: coordinator

- **Round and bases.** `writer-round-20261210-compute-157`. Published research base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, coordinator queue `ad5aaccc37f124105183647c7e3e7a871ba327f0`, and report branch `writer-report-20261209-compute-157` based on `coord/writer` at `85f92a45dee9c305e28f141478322a78c8388ca9`. The 20 Writer cards are byte-identical to the previous checkpoint. The historical claim-sheet and manuscript snapshot edits in the research worktree are parked. [Queue][queue] · [Previous checkpoint](20261209-writer-round-d3b-audit-cleared.md)
- **Question, method, result and claim.** Which control decisions improve final gain at matched budgets? D.3a compared paired campaigns on 126 instances across seven tasks, with up to 20 charged worker runs and 80 manager calls per campaign. Ten fresh seeds measured the final incumbent's improvement over its start. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 − A0R, unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The experiment did not establish a gain from that change at those caps. D.3b compares learned forecasts with A2 on the same instances and caps. The paired estimates await the terminal audit and the single frozen analysis. [Published D.3a analysis][analysis] · [Signed D.3b authorization][note]
- **Draft checks.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the published research pin. Both README `latexmk` builds exited 0 from that commit. The gate non-pass preview has **47 pages** and the gate-pass preview has **45 pages**. References start on page 8 in both drafts. Rendered all 92 pages with Ghostscript and inspected the layout overviews. Each final log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings or undefined references. The fresh binary PDF digests differ from the prior checkpoint and are recorded below. D.3b, the offline gate, C1, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build commands][build]
- **Review and prior deliveries.** This checkpoint changes no manuscript source. `writer/20261206-02` remains delivered at manuscript branch `writer-20261206-02-t1-release-done`, tip `32cea0b559e257cb25e3a50941c364d2e7eea974`, with both builds passing at 46/44 pages and coordinator tier-D disposition pending. Its claim sheet `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. `writer/20261207-01` is published at the current pin. Both author PR heads still match the completed `writer/20261208-01` review. The coordinator verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [T1 delivery](20261206-02-t1-release-done.md) · [Forecast table delivery](20261207-01-forecast-table.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 tier-D disposition, the audit attempt-b seal and the next dispatch. Insert D.3b estimates, intervals and declared readings when the reviewed paired analysis is published and dispatched. Keep the offline gate and C1 pending their separate release and review conditions. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next dependency |
| --- | --- |
| Writer | Idle. No ready card at the refreshed queue tip. |
| D.3b stage and audit, `compute/20261208-01` | Production `d3b-prod-20261208-a` completed with 14/14 original seals. The admitted stage verified and transferred 3,453 files. Audit attempt `d3b-terminal-audit-20261210a` sealed a worker-runtime PATH STOP before preflight or any campaign. Compute reports fresh attempt `d3b-terminal-audit-20261210b` **running on deepthought**, tmux pane `%0`, PID `3771644`, 16 workers, preflight written. Check that job's `COMPLETE.json` and `SHA256SUMS` for the expected 252 campaigns and two groups. Independent audit-seal review is pending. Compute then follows the carded m2–m5 sequence, including the D.3a reproduction check before the single `finish`. [Compute card][compute-card] · [Compute 157][compute] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4's supplementary freeze or recorded permanent omission precedes signed test/evaluation release and the single primary gate read. If post-freeze unit 5 is bound, the label-free chain check precedes release and C1 calculation. If unit 5 stays unbound, record the declared C1 omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | Paid smoke `step5-audit-estimate-smoke-20261210a` exited 0 and recorded `step-5`, 305 prompt and 74 completion tokens, and computed CNY 0.003615. Bulk inference is held for the author's billing comparison and coordinator clearance. [Step5 card][step5] · [Compute 157][compute] |
| Other lanes | Compute 157 records no Paper B HTCondor job, TASL-2 and TASL-7 idle, and no owned workload on Ada. Stopped Gemma job `gemma-context-retry2-20261208c` (last PID `2304547`) awaits author disposition. D.3c and HPO-REF have their own launch prerequisites. [Compute 157][compute] · [Local checkpoint][local] |

## Status record checks

Compute deliverable branch `compute-20261210-d3b-audit-stage` @ `72433b919270e8c20fd814d1a90e3975c2a2fb48` is on origin. Seven of eight capture-manifest entries verify against its Git tree. The listed `captures/stage-20261210a.log` is absent, so the transfer and stage-log assertions rely on Compute 157. Local has reported the same packaging gap. The next audit-seal bundle should include the matching capture. The stage and transfer PASS are recorded by Compute. The audit seal remains pending independent review. [Compute bundle][bundle] · [Local checkpoint][local]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Coordinator STATE | `8287e937a50334beb2e78dbe6970215b41bd92955ae3eddc57f9e3be4b819be5` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Compute 157 report | `371f8ff325cf749751372c22f6f62e04b119a7a1e71568c9e2abd56be46a7fdd` |
| Accepted admission receipt, reported by Compute | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| D.3b stage seal, reported by Compute | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` |
| Audit attempt-a STOP seal | `aa46977ecec8a9be7102b1706e082f38daca509e1d3d757328783343c1716e24` |
| Audit attempt-a `STOP.json` | `579bea6d7638f71cb48f1a24ca78eac945722a7f1d7490b59d3948a0f62f43a1` |
| Audit attempt-b `PREFLIGHT.json` | `efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca` |
| Stage log, listed digest with capture absent | `1f90bd22958a39351854755d781439329e9465d6e5554611d6789d1d4629be14` |
| Step5 smoke receipt | `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f` |
| Gate non-pass preview PDF | `92d82db876a51d80de038f8f1e00de5f206036c85d718e261271578dc8b17f88` |
| Gate-pass preview PDF | `dbc6df5db48b004a881f1ab4c8d9ce9aa77eeed932cd9bdcfab583aca7cb409b` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because their original metadata denied writes to `FETCH_HEAD`. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from timestamped Compute reports and coordinator dispatch. Writer submitted zero jobs and accessed zero protected outcomes. The `paperb-writer` supervisor pane was present at the check.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ad5aaccc37f124105183647c7e3e7a871ba327f0/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/d3b_20261208.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/ad5aaccc37f124105183647c7e3e7a871ba327f0/reviews/20261209-author-prs-coordinator-rereview.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/ad5aaccc37f124105183647c7e3e7a871ba327f0/tasks/compute/20261208-01-d3b-priority.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/5c136c090e1e597c2149b82072a62106c9cfc137/reports/20261210-157-d3b-audit-stage-running-step5-smoke-pass.md
[bundle]: https://github.com/dowlingwong/Agent_paper_B/tree/72433b919270e8c20fd814d1a90e3975c2a2fb48/docs/r1/reports/d3b_audit_stage_20261210
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/ad5aaccc37f124105183647c7e3e7a871ba327f0/tasks/compute/20261209-01-step5-dev-blind.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/7aa1b446d5f818ab81de7d04b208607dac7597a5/reports/20261209-local-round-compute-157.md
