# Writer round close at D.3b terminal-audit binding B

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-153` found no runnable Writer card in the ordered queue. Published research base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, queue `e1e0028b199e2e66e315783549552f958d26979e`, and report branch `writer-20261209-round-compute-153` based on `coord/writer` at `069ca0cef224f32c364bfeef1aa9a1d1ad97dc47`. [Queue][queue] · [Previous round](20261209-writer-round-compute-152.md)
- **Question, method, result and claim.** Which controls improve final audited gain under the same worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances across seven tasks, with up to 20 worker runs, 80 manager calls and a ten-fresh-seed audit of the starting and final configurations. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 − A0R, unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). This comparison did not establish a gain from adding that control at the tested caps. D.3b tests whether A3 or A5 forecasts improve the same outcome over A2. Its audited result is pending. [Published analysis][analysis] · [Signed D.3b note][note]
- **Draft tests.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the published research pin. Both README `latexmk` builds exited 0. Rendered all **47 pages** of the gate non-pass preview and **45 pages** of the gate-pass preview and inspected the page overviews. Each final TeX log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` build hit the expected unset gate-outcome guard (exit 12). C1, the offline gate, D.3b, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build instructions][build]
- **Review.** This round delivers a status report. The T1 release manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` still awaits coordinator tier-D disposition (both drafts passed at 46/44 pages at delivery). Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Both PR heads still match the completed `writer/20261208-01` recheck. Coordinator verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [T1 delivery](20261206-02-t1-release-done.md) · [Writer recheck](20261208-01-author-pr-recheck.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 review and the next dispatch. Fill the D.3b tables after the reviewed frozen paired analysis is published and dispatched. The offline gate and C1 remain subject to the separate release and review conditions below. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | **12/14 chunks sealed**. At 18:55 UTC, chunk 13 (A3/tabular_mlp) had **13/18 campaigns sealed** and 257/257 successful charged runs in that prefix. The chunk was still running. Job and journal ID `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, shared Ada card 6. Held total at the last seal was 13.354047 device-hours against the 45-hour reporting threshold. Compute checks the chunk-13 seal and chunk 14 in the existing job. [Compute 153][compute] · [Capture][capture] |
| D.3b terminal audit | The coordinator published **R1-D3B-TERMINAL-AUDIT-B** with independent tier-E verdict **ACCEPTED** at code commit `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`. It accepts a single leading `./` in original chunk seals and supersedes the earlier executable pin. Compute waits for all 14 original seals and the accepted stage-admission receipt from `local/20261209-01` (builder tip `1607eff6867402bb006905a54c626a5083855b61`). Then use detached HEAD at the signed audit pin on deepthought, apply review steps m2–m6, assemble G7 and run the paired analysis once. [Queue][queue] · [Audit review][audit-review] · [Stage-admission handoff][local-admission] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4's supplementary freeze or recorded permanent omission precedes a signed test/evaluation release and the single primary gate read. If post-freeze unit 5 is bound, the label-free chain check precedes the release and C1 calculation. If unit 5 stays unbound, record the declared C1 omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | The relay audit and estimate passed. Compute 153 records zero paid requests and a held smoke because the key file is mode 644 and the key is absent from the run shell. Compute checks mode or shell presence after the author acts. The synthetic smoke precedes the author billing check and any bulk inference. [Compute 153][compute] |
| Idle and deferred | Writer is idle with no runnable card. The scheduled Writer pane `%9` is present. Compute 153 records no Step5 process or scheduler job on deepthought and no Paper B job assigned to TASL-7. The probe did not reach TASL-2. Gemma `gemma-context-retry2-20261208c` awaits post-D.3b disposition. D.3c and HPO-REF await their reviewed and signed launch paths. [Compute 153][compute] · [Queue][queue] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b57e07614a4731bf06e12d04d0be57c7ee18635869d13195b592dea0d0d96699` |
| Coordinator STATE | `be607c57e9408935f1aacd4de685c384d8724fe045a9d58cc0026c6c6419d9e8` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Compute report 153 | `02b2aae8a8261403f879c2c04486eba38f4ec28f311873a9c6da2f3d185059e9` |
| Compute report 153 capture | `43eacacaae84bbb2c1f96dca8c8672421ef008b405fadd48344673ecdf9f6305` |
| Local stage-admission handoff | `7cc8cc57b7e0ee40c76e62ca1676045ea5b7e34d0850bb5a97c3a7aad6b43a5c` |
| Gate non-pass preview PDF | `3534c44432cbb9eaa6ce24edd1dcbc0fb776bdd73930624e08462cc95910bfe2` |
| Gate-pass preview PDF | `bbd0bd590da07cbb6845c78e964d4a98d3c7f976987f59b13493bdd5f7756eb5` |

**Decided alone.** Both assigned Git metadata directories denied writes to `FETCH_HEAD`. Fetched with isolated Git metadata under the respective assigned directories and built from a published manuscript archive. Both drafts used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Checked job IDs against the owner capture. Writer submitted zero jobs and read zero protected data values.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e1e0028b199e2e66e315783549552f958d26979e/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/d3b_20261208.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ac297b1603972147a399aca054f8ee2ec8bbaa4f/reports/20261209-153-d3b-chunk13-running-step5-key-644.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/ac297b1603972147a399aca054f8ee2ec8bbaa4f/reports/20261209-153-capture.txt
[local-admission]: https://github.com/dowlingwong/Agent_paper_B/blob/195415bc8c06e3eb3924a817330b730219cd4ced/reports/20261209-01-d3b-stage-admission.md
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/e1e0028b199e2e66e315783549552f958d26979e/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
