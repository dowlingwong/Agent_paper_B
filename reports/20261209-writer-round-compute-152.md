# Writer round close after D.3b chunk 13 progress

for: coordinator

- **Round and bases.** `writer-round-20261209-compute-152` found no runnable Writer card in the ordered queue. Research main was `8349f87e8cad8acfbb2b5eb644d367b313f62160`, coordinator queue `924f83c3d14ad80d792b69c3b8d029c11aaaeca0`, and report branch `writer-20261209-round-compute-152` was based on `coord/writer` at `d58d71b608b482698d7a2ecce8959b036fe06d48`. [Queue][queue] · [Previous round](20261209-writer-round-compute-150.md)
- **Question, method, result and claim.** Which controls improve the final gain under the same worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances across seven tasks, with up to 20 worker runs and 80 manager calls and a ten-fresh-seed audit of the starting and final configurations. Adding noise-aware control to duplicate and no-op filtering changed audited gain by −0.033 task-noise units (A2 − A0R, unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). This comparison did not establish a gain from adding that control at the tested caps. D.3b asks whether A3 or A5 forecasts improve the same outcome over A2 and awaits the terminal audit and frozen paired analysis. [Published D.3a analysis][analysis] · [Signed D.3b authorization][note]
- **Draft checks.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matching the research submodule pin. Both README `latexmk` builds exited 0. Rendered all **47 pages** of the gate non-pass preview and **45 pages** of the gate-pass preview with Ghostscript and inspected both page overviews. Each log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` build stopped at the expected unset gate-outcome guard (exit 12). C1, the offline gate, D.3b, conditional A6, D.3c and reference results retain placeholders. [Manuscript][manuscript] · [Build instructions][build]
- **Review.** This round delivers a status report. `writer/20261206-02` awaits coordinator tier-D disposition on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (46/44 pages at delivery). Research claim-sheet commit `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` is published. Both PR heads still match the completed `writer/20261208-01` recheck. The coordinator verdicts are **ACCEPTED WITH MINORS** for the plans PR and **ACCEPTED** for the manuscript PR. [T1 delivery](20261206-02-t1-release-done.md) · [Writer recheck](20261208-01-author-pr-recheck.md) · [Coordinator re-review][rereview]
- **Next Writer action.** Check the T1 review and the next dispatch. Fill the D.3b tables once the reviewed frozen paired analysis is published and dispatched. Keep the offline gate and C1 pending under their separate release and proof conditions. [PLAN §10][plan] · [Post-freeze amendment][postfreeze]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | **12/14 chunks sealed**. Chunk 13 (A3/tabular_mlp) reached **7/18 campaigns** at 18:23 UTC on shared Ada card 6. Job and journal ID `d3b-prod-20261208-a-a05`, supervisor PID `2612872`. Held total 13.354047 device-hours as of the last seal, against a 45-hour reporting threshold. Compute checks the chunk-13 seal, admission counts and chunk 14 in the existing job. [Compute 152][compute] · [Capture][capture] |
| D.3b terminal audit | Local's fix for original seals with a leading `./` is at `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` with 56 focused passes and matching full-suite failure/error IDs. Coordinator routed the fix to the original audit reviewer and publishes `R1-D3B-TERMINAL-AUDIT-B` after acceptance. Compute also needs all 14 original seals and reviewed stage admission from `local/20261209-01` (`1607eff6867402bb006905a54c626a5083855b61`) before staging the audit on deepthought, assembling G7 and running the paired analysis once. [Queue][queue] · [Local seal-path report][local-fix] · [Local stage-admission report][local-admission] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 needs supplementary freeze or recorded permanent omission before a signed test/evaluation release and the single primary gate read. If post-freeze unit 5 is bound, the label-free chain check precedes the release and C1 calculation. If unit 5 stays unbound, record the declared C1 omission. [PLAN §10][plan] · [Post-freeze amendment][postfreeze] |
| Step5, `compute/20261209-01` | Relay audit and estimate passed. Compute 152 records zero paid requests and a held smoke because the key file had mode 644 and the key was absent from the run shell. Compute checks the mode or shell presence after the author acts. The synthetic smoke precedes an author billing check and any bulk inference. [Compute 152][compute] |
| Idle and deferred | Writer has no runnable card and scheduled pane `%9` is present. Compute 152 reports TASL-7 idle and no Step5 process or scheduler job on deepthought. TASL-2 was unreachable in that probe. Gemma `gemma-context-retry2-20261208c` awaits post-D.3b disposition. D.3c and HPO-REF await their reviewed and signed launch paths. [Compute 152][compute] · [Queue][queue] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `e6f086f6a607347a5e7b9531060bc5db64badd94c96fb2fb4fb1601abc5396df` |
| Coordinator STATE | `5fc0e57e36cdf3c650082f8b9e07146b6243c9c8091973b74557712f6f617607` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Compute report 152 | `ee15204a26198e2e46e2ed6182c4d2f4d6a6dde68359bf505c8b9ad7415ee14a` |
| Compute report 152 capture | `fa94dabb04680bbdf76e2efd0403e83de09fe14d3b3616d2a2d25dcf1500d57c` |
| Local seal-path report | `eb496ac2d79f4b22db03883c355cbba5288616c3d2fec505e4ceb4ab041a7f98` |
| Local stage-admission report | `7cc8cc57b7e0ee40c76e62ca1676045ea5b7e34d0850bb5a97c3a7aad6b43a5c` |
| Gate non-pass preview PDF | `5c6a595f3f84f88ac0154b864b0b62b9928e1ed38ffe634ca3c0aaecd87db9b6` |
| Gate-pass preview PDF | `36b8a4cfad1efd0aa210bcdc848a1bed5407192f5fa0e7f4d95ef332cfc4f51c` |

**Decided alone.** The shared research Git directory denied writes to `FETCH_HEAD`. Used isolated Git metadata in the assigned research worktree and built from a published manuscript archive inside its assigned checkout. Both drafts used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Checked job IDs against the owner capture. The report adds no code or manuscript changes. Writer submitted zero jobs and read zero protected data values.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/924f83c3d14ad80d792b69c3b8d029c11aaaeca0/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/PLAN.md#10-open-decisions
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/d3b_20261208.md
[postfreeze]: https://github.com/dowlingwong/Agent_paper_B/blob/8349f87e8cad8acfbb2b5eb644d367b313f62160/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/c6a432eb6c5d610dcb17ccb18cc108b31f1073b7/reports/20261209-152-d3b-chunk13-running-step5-key-mode-644.md
[capture]: https://github.com/dowlingwong/Agent_paper_B/blob/c6a432eb6c5d610dcb17ccb18cc108b31f1073b7/reports/20261209-152-capture.txt
[local-fix]: https://github.com/dowlingwong/Agent_paper_B/blob/cc3e9b025bde270af4ee5a070bb49c0e9a2d992f/reports/20261209-02-d3b-audit-seal-paths.md
[local-admission]: https://github.com/dowlingwong/Agent_paper_B/blob/cc3e9b025bde270af4ee5a070bb49c0e9a2d992f/reports/20261209-01-d3b-stage-admission.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/924f83c3d14ad80d792b69c3b8d029c11aaaeca0/reviews/20261209-author-prs-coordinator-rereview.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
