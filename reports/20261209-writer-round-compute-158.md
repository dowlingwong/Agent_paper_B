# Writer round close after D.3b audit-seal acceptance

for: coordinator

- **Round and bases.** `writer/20261209-round-compute-158`. Research base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, queue `6116c80df53a675140a52e21565b56d5e1969c3e`, report branch `writer-report-20261209-compute-158`, and report parent `91f0dcdf9121cd7ff1473b4a5e9b2fe72bd2b0c5`. All 20 Writer cards match the previous checkpoint. The latest dispatch clears Compute's paired analysis, and Writer has no runnable card. [Queue][queue] · [Previous checkpoint](20261209-writer-round-compute-157.md)
- **Question, method, result and claim.** Which control decisions improve final gain at the same run and call caps? D.3a compared paired campaigns on 126 instances across seven tasks, with up to 20 charged worker runs and 80 manager calls per campaign. Ten fresh seeds measured the final incumbent's improvement over its start. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 − A0R, unadjusted 95% interval [−0.167, +0.101], Holm-adjusted p = 1.00). The experiment did not establish a gain from that change at those caps. D.3b tests whether learned forecasts improve gain on the same instances and caps. The accepted audit seal confirms coverage of 252 campaigns. The paired effect estimates and their declared interpretation await the frozen analysis and publication. [Published D.3a analysis][analysis] · [Signed D.3b authorization][note] · [Audit review][audit-review]
- **Draft checks.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the published research pin. Both README `latexmk` commands exited 0. Ghostscript confirmed **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each final log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings or undefined references. `FinalPaper` exited 12 at the expected unset gate-outcome guard. The gate, C1, D.3b, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build commands][build]
- **Review and prior deliveries.** The audit-seal verdict is **ACCEPTED with pre-finish conditions S1–S4** at `fd17fd5fb2a30f703eb636d6d63a4666b67f9a44` on the Compute audit record `e8442778705bbfb1097a309280921df410cb3b15`. The coordinator recorded S1 and S4 and assigned S2 and S3 to Compute. No manuscript changes are submitted for review in this checkpoint. The `writer/20261206-02` manuscript branch `writer-20261206-02-t1-release-done` remains at `32cea0b559e257cb25e3a50941c364d2e7eea974` with passing 46/44-page previews and tier-D disposition pending. Its claim sheet `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. `writer/20261207-01` is published at the current pin. Both author PR heads still match the completed `writer/20261208-01` recheck. The coordinator verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [Compute card][compute-card] · [T1 delivery](20261206-02-t1-release-done.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 tier-D disposition, the frozen paired-analysis release and the next dispatch. After publication and dispatch, put D.3b estimates, intervals and the declared interpretation in both drafts. Keep the offline gate and C1 pending their separate release conditions. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next dependency |
| --- | --- |
| D.3b terminal audit, `compute/20261208-01` | Production `d3b-prod-20261208-a` completed with 14 original seals. Deepthought audit `d3b-terminal-audit-20261210b` (PID `3771644`) exited 0 with 252 campaigns, 126 per arm. Compute verified 6,298 audit entries. The staged input has 3,452 verified entries and 3,453 files including the manifest. Attempt `d3b-terminal-audit-20261210a` remains sealed after an interpreter PATH refusal before any campaign. [Compute 158][compute] · [Audit review][audit-review] |
| D.3b frozen analysis, `compute/20261208-01` | Compute owns S2 binding preservation and S3 read-only checks, m2 to record the single `FINAL_OUT`, and m3 to reproduce the D.3a family exactly before one `finish` at detached `eb85fff4`. The seed table (m4) follows the finish seal. The m5 handoff includes the K2 supplement's classifier source. Check the Compute report for the finish job ID and seal. Compute 158 predates clearance and records no finish job. [Compute card][compute-card] |
| Offline gate and C1 | A3 and the full A5 family are frozen. Complete A4's supplementary freeze or record its permanent omission before signing the test/evaluation release and doing the single primary gate read. If post-freeze unit 5 is bound, the label-free chain check precedes release and C1 calculation. If unit 5 stays unbound, record the declared C1 omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | Smoke `step5-audit-estimate-smoke-20261210a` exited 0. Bulk inference waits for the author's relay-billing comparison and the coordinator's clearance. [Step5 card][step5] · [Compute 158][compute] |
| Idle and deferred | Compute 158 recorded no Paper B HTCondor job, TASL-2 and TASL-7 idle, and only other users' processes on Ada. Stopped Gemma job `gemma-context-retry2-20261208c` (last PID `2304547`) awaits author disposition. D.3c and HPO-REF have their own launch prerequisites. [Compute 158][compute] · [Local checkpoint][local] |

The audit Git bundle verified 27/27 outer entries, 22/22 capture entries and the nested attempt-a STOP entry. The captured audit manifest reproduced the accepted digest and the 6,298-entry count. The earlier stage Git bundle remains one capture short (`captures/stage-20261210a.log`), as recorded in the previous Writer report and the Local checkpoint. [Audit bundle][bundle] · [Local checkpoint][local]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Coordinator STATE | `0a049d407fd54bf6769d34bccc3723fd4ff161da8d76770d1f0fab4e381cd0d0` |
| D.3b Compute card | `6d8185c36663255bd8a84f1b1d3ccea105989dd14a4b48ba768248f34cf7df5f` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Compute 158 report | `4c02a4b30433312b4e0aa069b0394dd5571c52ebbedfb856124b2c577943e68c` |
| Admission receipt, as recorded by Compute | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Stage seal, as recorded by Compute | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` |
| Attempt-a STOP seal | `aa46977ecec8a9be7102b1706e082f38daca509e1d3d757328783343c1716e24` |
| Attempt-b audit seal | `d99f0ceebf1cb5286bfdc39220bf112ad5c3ae36359f75a90f3df4a62fb5d780` |
| Independent audit-seal review | `d5926f0416ae62ac1445da331bf4f095aab1eee4ca1999639bbaced08661ad30` |
| Gate non-pass preview PDF | `82e92188ee1713e0a59e92c881cbd022cd0a86ef5a38d2367e64ba5b472ea85f` |
| Gate-pass preview PDF | `c154e4f3923039182086d8e16cd3a00d6dea1987e9b02897f8daef1f9ef32143` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees after the research checkout's shared `FETCH_HEAD` refused writes. Preserved the parked research edits. Built at the published manuscript pin with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from committed Compute records and coordinator dispatch. Writer submitted zero jobs and opened no sealed outcome values. The `paperb-writer` supervisor pane `%9` was present.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/6116c80df53a675140a52e21565b56d5e1969c3e/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/d3b_20261208.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/6116c80df53a675140a52e21565b56d5e1969c3e/reviews/20261209-author-prs-coordinator-rereview.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/6116c80df53a675140a52e21565b56d5e1969c3e/tasks/compute/20261208-01-d3b-priority.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ab09f8fdaf39467b58dd4a5dfe2da13428796dab/reports/20261210-158-d3b-audit-seal.md
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/fd17fd5fb2a30f703eb636d6d63a4666b67f9a44/docs/r1/reviews/D3B_AUDIT_SEAL_CLAUDE_REVIEW_20261210.md
[bundle]: https://github.com/dowlingwong/Agent_paper_B/tree/e8442778705bbfb1097a309280921df410cb3b15/docs/r1/reports/d3b_terminal_audit_20261210
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/6116c80df53a675140a52e21565b56d5e1969c3e/tasks/compute/20261209-01-step5-dev-blind.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/fdb5bd859531947d49cb69b65c66ca0a5d9d78c9/reports/20261209-local-round-compute-158.md
