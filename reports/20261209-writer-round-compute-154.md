# Writer round close after D.3b chunk 13 sealed

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-154` found no runnable Writer card in the ordered queue. Published research base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, coordinator queue `b1b25837eebe8eaf41fadb7d4a906f44d699518e`, and report branch `writer-20261209-round-compute-154` based on `coord/writer` at `d9055c5690f3d4c8cf65a1d9cf13dfd15392816a`. [Queue][queue] · [Previous round](20261209-writer-round-compute-153.md)
- **Question, method, result and claim.** Which control decisions improve final audited gain at the same worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances across seven tasks, with up to 20 worker runs, 80 manager calls and a ten-fresh-seed audit of the starting and final configurations. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 − A0R, unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). This comparison did not establish a gain from adding that control at the tested caps. D.3b tests whether A3 or A5 forecasts improve the same outcome over A2. Its audited result is pending. [Published analysis][analysis] · [Signed D.3b note][note]
- **Draft tests.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the published research pin. Both README `latexmk` builds exited 0. Rendered all **47 pages** of the gate non-pass preview and **45 pages** of the gate-pass preview and inspected the page overviews. Each final TeX log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` build reached the expected unset gate-outcome guard (exit 12). C1, the offline gate, D.3b, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build instructions][build]
- **Review.** This round delivers a status report. The T1 release manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D disposition. Both drafts passed at 46/44 pages at delivery. Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Both PR heads still match the completed `writer/20261208-01` recheck. Coordinator verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [T1 delivery](20261206-02-t1-release-done.md) · [Writer recheck](20261208-01-author-pr-recheck.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 review and the next dispatch. Fill the D.3b result tables when the reviewed frozen paired analysis is published and dispatched. Keep the offline gate and C1 placeholders pending their separate release and review conditions. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | **13/14 chunks sealed**. Chunk 13 (A3/tabular_mlp) passed at 19:15 UTC with 354/354 charged worker runs successful. The pooled worker failure rate through chunk 13 was 673/4,661 (14.439%), below the 18.53% stage limit. At 19:44 UTC chunk 14 (A5/tabular_mlp) had 3/18 campaigns completed. It is running in `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, on shared Ada card 6. Held time at the last seal was 14.826739 device-hours against the 45-hour reporting threshold. Compute checks the final seal, driver exit and A5 forecast accounting in the existing job. [Compute 154][compute] · [Capture][capture] |
| D.3b admission and terminal audit | Builder `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9` is **ACCEPTED WITH CONDITIONS C1–C6** at review `956fdfa9a462dc8480208bdb3c78daff70465690`. The Local serial comparison added 14 passes with the same failure and error IDs. Compute still needs all 14 original seals, the completion projection and independent acceptance of the exact admission receipt. Audit checkout job `d3b-audit-b-checkout-20261209b` exited successfully and the authority check passed at detached audit B `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` on deepthought. After the coordinator posts the accepted admission digest, Compute follows the carded staging order, terminal audit, G7 assembly and single frozen paired analysis. The audit job has yet to start. [Local handoff][local] · [Builder review][admission-review] · [Compute card][compute-card] · [Audit B review][audit-review] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4's supplementary freeze or recorded permanent omission precedes a signed test/evaluation release and the single primary gate read. If post-freeze unit 5 is bound, the label-free chain check precedes the release and C1 calculation. If unit 5 stays unbound, record the declared C1 omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | The relay audit and estimate passed. The smoke is held while the key file is mode 644 and the key is absent from the run shell. Compute recorded zero paid requests and no Step5 process. Check mode or shell presence after the author acts. The smoke precedes the author billing check and bulk inference. [Compute 154][compute] |
| Idle and deferred | Writer is idle with no runnable card. The scheduled Writer pane was present. TASL-7 has no Paper B assignment. The latest Compute probe did not reach TASL-2 and did not re-query the scheduler. Gemma `gemma-context-retry2-20261208c` awaits post-D.3b disposition. D.3c and HPO-REF await their reviewed and signed launch paths. [Compute 154][compute] · [Queue][queue] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Coordinator STATE | `91d483a8315d618b5bb4913958d85a47f1cf9abf1c9999f58fb71fc45c23a3ac` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Admission builder review | `feed95830e9ae83781996506c24ad077cf39eea8afdad249e2ed2b5f83eb2ec4` |
| Local stage-admission handoff | `82e22874ac6b4b06f9241657c4981702be91968bd594d87214e2da784acdf18e` |
| Compute report 154 | `e6d533add045b186d9c9c6631123e555a26ff8233596fe46b532cf3ffe5da9b3` |
| Compute report 154 capture | `aebea422f163025c7aaee4293a8946b0f94cfd85d06b4bd648a150537ecdfaaf` |
| Chunk 13 original seal (Compute-verified) | `7ed2af8f2b49ef75a33b9cf4320c91e45bc41a426af5d5260e5b83ac501dfe44` |
| Gate non-pass preview PDF | `6782466e32daa79b7ecd601f6360ff077c929238a104263bb2bb8835b1d64885` |
| Gate-pass preview PDF | `281730594ecea52fe3ac5bf9b4c58e7b03768f356b42dfd8cbadda0bbf15a567` |

**Decided alone.** The assigned research worktree denied the write to `FETCH_HEAD`. Used isolated Git metadata in the assigned worktrees so the parked edits stayed intact. Built from the published manuscript pin with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job state comes from the owner's committed checkpoint. Writer submitted zero jobs and read zero protected data values.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b1b25837eebe8eaf41fadb7d4a906f44d699518e/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/d3b_20261208.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0a96a5696dd4c40e2f9075950b41f952648b0c37/reports/20261209-154-d3b-chunk13-pass-chunk14-running-audit-checkout-b.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/0a96a5696dd4c40e2f9075950b41f952648b0c37/reports/20261209-154-capture.txt
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/a998a12aed2e988584405451b01c053f76d1552d/reports/20261209-01-d3b-stage-admission.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/b1b25837eebe8eaf41fadb7d4a906f44d699518e/tasks/compute/20261208-01-d3b-priority.md
[admission-review]: https://github.com/dowlingwong/Agent_paper_B/blob/956fdfa9a462dc8480208bdb3c78daff70465690/docs/r1/reviews/D3B_STAGE_ADMISSION_CLAUDE_REVIEW_20261209.md
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/b1b25837eebe8eaf41fadb7d4a906f44d699518e/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
