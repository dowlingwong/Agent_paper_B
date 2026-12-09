# Writer round close after D.3b chunk 12

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-150` found a delivery for each of the 20 Writer cards in queue order. Research `main` is `8349f87e8cad8acfbb2b5eb644d367b313f62160`, the queue is `7c323a4ed3d79c9e815bda97391ff51382c8f993`, and the report branch `writer-20261209-round-compute-150` is based on `coord/writer` at `d158f5fa5d40f98e7468a65c9ec920e3dab0031f`. Result tables await the corresponding released evidence. [Queue][queue] · [Previous round](20261209-writer-round-compute-149.md)
- **Question, method, result and claim.** Which controls improve the final gain under the same worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances across seven tasks, with caps of 20 worker runs and 80 manager calls and a ten-fresh-seed audit of the starting and final configurations. The rule and noise-aware controller A2 changed audited gain by −0.040 task-noise units relative to A0 (unadjusted 95% t interval [−0.183, +0.103], Holm-adjusted p = 1.00). The experiment did not establish an A2 gain at these caps. D.3b compares the two forecast-based arms on the same instances and still needs its terminal audit and frozen analysis. [Published analysis][analysis] · [Signed D.3b authorization][note]
- **Draft checks.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research pin. Both README `latexmk` builds exited 0. Ghostscript rendered all **47 pages** of the gate non-pass preview and **45 pages** of the gate-pass preview. Both page overviews were inspected. Both logs have three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` check stopped at the expected unset gate-outcome guard (exit 12). C1, the offline gate, D.3b, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build instructions][build]
- **Review.** This round produced a status report. The T1 train/dev manuscript update `writer/20261206-02` still awaits coordinator tier-D disposition on branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Both author PR heads still match the completed recheck for `writer/20261208-01`. The coordinator's verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [T1 delivery](20261206-02-t1-release-done.md) · [Writer recheck](20261208-01-author-pr-recheck.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 review and the next dispatch. Fill the D.3b result tables when the reviewed frozen paired analysis is published. Keep the offline gate and C1 pending under their signed release and proof conditions. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | **12/14 chunks sealed**. Chunk 12 (A5/openml_sonar) sealed at 17:45:35 UTC with 303 successful and 57 admitted failures in 360 charged worker runs. The pooled admitted failure rate was 673/4,307 (15.626%, below the 18.53% STOP threshold). The run had held 13.354047 device-hours against its 45-hour reporting threshold. Chunk 13 (A3/tabular_mlp) started at 17:46:39 UTC on shared Ada card 6. Job and journal ID `d3b-prod-20261208-a-a05`, supervisor PID `2612872`, chunk-13 proposer PID `44403`. Compute owns the chunk-13 seal check and the final A5 chunk. [Compute 150][compute] · [Capture][capture] |
| D.3b terminal audit | Local's staging preflight stopped because the bound parser rejects `./chunk.json` in an original seal. `local/20261209-02` delivered the fix at `eb85fff43947efcdb124ac4a19e2b30a8b761ec7`, with 56 focused passes and independent review pending. Coordinator publishes `R1-D3B-TERMINAL-AUDIT-B` after acceptance. Compute also needs all 14 original seals and reviewed stage admission from `local/20261209-01` (`1607eff6867402bb006905a54c626a5083855b61`) before it can stage the audit, assemble G7 and run the paired analysis once. [Seal-path review handoff][local-fix] · [Stage-admission handoff][local-admission] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 needs supplementary freeze or recorded permanent omission before a signed test/evaluation release. The offline gate has one authorized read after the release and proof checks. If unit 5 is bound, the label-free chain check precedes the release and C1 calculation. If unit 5 stays unbound, C1 is a declared omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | Relay audit and estimate passed. At 17:44 UTC the key was not visible in the execution shell, with zero paid requests. Compute checks key visibility before the synthetic smoke. The author then checks relay billing before inference can be authorized. [Compute 151][step] |
| Idle and deferred | Writer has no runnable card. Deepthought had zero Paper B HTCondor jobs and TASL-2 and TASL-7 were idle for Paper B at Compute's latest snapshot. Gemma `gemma-context-retry2-20261208c` awaits post-D.3b disposition. D.3c and HPO-REF await their reviewed and signed launch paths. The scheduled Writer pane `%9` was present. [Compute 150][compute] · [Queue][queue] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `b973ff73072171d15f67e023e79e628d3995698fc68a7bdbf16b42fa7f766627` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Compute report 150 | `5081b807ad24e4c7e983dad40c05620840dab9321ad4ba875a30413ab326de11` |
| Compute report 150 capture | `b588a6ff1632679785cff5a50b8f45b94c5dd9d05bb2c704cbe52ff062e9487` |
| Compute report 151 | `eb71a7f3984cf927efa8e399c4e5b493d978c49c714eaa259101828fc9ed2bd2` |
| Local seal-path review handoff | `4b748e092e6ba0155caf4be8f45df9ba4636c870f109f58434c891dbc0af5444` |
| Local stage-admission review handoff | `7cc8cc57b7e0ee40c76e62ca1676045ea5b7e34d0850bb5a97c3a7aad6b43a5c` |
| Gate non-pass preview PDF | `327aca8f7abfcb514ed3308b644d044d9f058265e587dc61cabc48482155326d` |
| Gate-pass preview PDF | `87303de34ae0e74e3999869edef5305e7b4de8cc9768b75db3e16fe9588eb7aa` |

**Decided alone.** The assigned research checkout denied writes to Git's `FETCH_HEAD`. Used isolated Git metadata inside both assigned worktrees to preserve the parked pre-migration edits and other local work. Built from an archive of published manuscript main with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Checked job IDs against the owner capture. The round submitted zero jobs and read zero protected data values.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/7c323a4ed3d79c9e815bda97391ff51382c8f993/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1/reports/20261209-150-d3b-chunk12-pass-chunk13-running.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1/reports/20261209-150-capture.txt
[step]: https://github.com/dowlingwong/Agent_paper_B/blob/eb0a614a7b506ab4a4c3ac5aa98f14207d69cab1/reports/20261209-151-step5-relay-config-audit-estimate-smoke-hold.md
[local-fix]: https://github.com/dowlingwong/Agent_paper_B/blob/b74ea390eccf3e943702d3ce071c6a86f0c33421/reports/20261209-02-d3b-audit-seal-paths.md
[local-admission]: https://github.com/dowlingwong/Agent_paper_B/blob/e4560622f31ba7944a768cc17494836bc9ba7829/reports/20261209-01-d3b-stage-admission.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/7c323a4ed3d79c9e815bda97391ff51382c8f993/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
