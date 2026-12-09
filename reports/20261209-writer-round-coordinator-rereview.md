# Writer round — author PR re-review recorded, D.3b on hold

for: coordinator

- **Task and bases.** `writer/20261208-01` is complete. Its recheck branch `writer-review-20261208-author-prs-recheck` at `8b7d9dd27993eef1357c0f2150868c54d11f852c` is on published research `main` `d67ab1bea62e9b402187b26ca4ee05dbb3d851a1`. The queue at `3d172ff10b3c5e8962066d974828d4cebe2b85f4` adds the coordinator re-review and has no ready Writer card. This closure report uses `writer-report-20261209-coordinator-rereview` from `coord/writer` `367d3b2e6034e85c9e2735463a7b5563e76164b1`. [Queue][queue] · [Writer recheck][recheck]
- **Review verdict.** The current research PR #1 head `095c9cf10a5924c81e13e81f4042ec8007d69663` is **ACCEPTED WITH MINORS**. The author PR needs the D.3b hold and invalid-chunk status, plus the conditional unit 5 chain-check wording. The current manuscript PR #1 head `6fca5ee54031f90608b3db8a058df7db15f97796` is **ACCEPTED** for the E-SYN illustration and the Sweep 1 validation audit disclosure. Both PRs are open per the coordinator record. This round only verifies the heads and records the existing verdicts. [Coordinator re-review][rereview]
- **Question, method, measured result and claim.** Which changes to the search controller improve final audited gain under the same budget? D.3a compared paired campaigns on 126 T0 instances under caps of 20 worker runs and 80 LLM calls. The final and starting configurations were evaluated on ten fresh seeds. With duplicate and no-op filtering in both arms, adding the index policy yielded A2 minus A0R of −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The comparison did not establish a gain from adding that policy at those caps. The separate D.3b comparison of learned forecasters has no admissible campaign result yet. [Published D.3a analysis][d3a] · [Signed D.3b note][note]
- **Manuscript and tests.** [The manuscript repository][ms] branch `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin. Both README `latexmk` builds exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each build has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` check reached the unset gate-outcome guard (exit 12). Gate results and populations, C1, D.3b, conditional A6, D.3c and reference results retain their placeholders. The manuscript and report pass `git diff --check`. [Manuscript build instructions][build]
- **Next.** Writer is idle pending a new card or a published result. T1 train/dev manuscript delivery `writer/20261206-02` on manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D review and publication. Its original previews passed at 46/44 pages. The accompanying research claim sheet is published. [T1 delivery](20261206-02-t1-release-done.md) · [Queue][queue]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | `d3b-prod-20261208-a-a02` (Ada card 7, PID `946998`) exited. Chunk 01 is invalid after 360 worker import failures. Chunk 02's inherited tokenizer-cache failure was classified under rev 7 §3.1. The accepted attempt-03 engineering checks remain in force. Compute report 121 found no submission or fresh root for `d3b-prod-20261208-a-a03` and no outstanding journal intent. Check the author's classification of chunk 01 in `AUTHOR.md` and PLAN §10. A §3.1 decision lets Compute recheck the journal and start a fresh attempt at tag 01. A §10 decision records a STOP. [Compute report 121][compute] · [Author decision][author] |
| D.3b audit | Prep `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is accepted and bound. Audit, G7 and the frozen analysis await 14 admissible chunk seals and the review's m2–m5 checks. [Audit review][audit] |
| Offline gate and C1 | A3 and the full A5 family are frozen. Local's A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await independent review. The offline gate awaits the A4 supplementary freeze or recorded omission, reviewed release tooling, applicable proof and read conditions, and signed test/evaluation release. The signed amendment directs omission of unbound post-freeze units 3–5. If unit 5 is bound, the label-free chain-check output is due before the release row. If it is unbound, C1 is the listed omission. [Local round][local] · [Frozen amendment][amendment] · [Coordinator re-review][rereview] |
| Idle and other lanes | Compute's 00:39–00:44 UTC sample found no active Paper B host or scheduler job. Deepthought and both TASLs were idle. Ada cards 4–7 were empty. Paper A probe `760193.0` was held on HTCondor. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) was stopped after three complete pairs pending post-D.3b disposition. D.3c and HPO-REF have separate launch prerequisites. [Compute report 121][compute] · [Local round][local] |

| Record or build | SHA-256 |
| --- | --- |
| Published PLAN | `795446703b8a22e88b159de288e0e81c6fce8f4141285a10bf07432ded661cf9` |
| Coordinator STATE | `8ff12f2b08c440c06601e7b16ccb1da3834381dc7e5d475b1f545f3ac71e287f` |
| Coordinator re-review | `b788dca4a596a5f5e7860876f0bc8068d13267080b4d28c05907e7a477350376` |
| Compute report 121 | `bb46b4511a711fffe033ac917a0b7d1f4008d84503716e95ce81600571974e88` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Frozen post-freeze amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| Gate non-pass preview PDF | `bd5a8677619661751f875c043777dfc3ea6f4e1c448da742cd217e7601b74988` |
| Gate-pass preview PDF | `03cce5bfb17860c592a2e492d6dee8bc705fe9e0cf1ca3e0820e90db49977906` |

**Decided alone.** Used isolated writable Git metadata inside both assigned worktrees after the ordinary fetches were denied at `FETCH_HEAD`. Kept the parked research edits in place. Rebuilt the published manuscript pin with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from Compute's host and journal checks. Writer submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3d172ff10b3c5e8962066d974828d4cebe2b85f4/STATE.md
[recheck]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_RECHECK.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/3d172ff10b3c5e8962066d974828d4cebe2b85f4/reviews/20261209-author-prs-coordinator-rereview.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/d67ab1bea62e9b402187b26ca4ee05dbb3d851a1/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2f3501ae11094baef4f8dc0237941516ad6fb3d2/reports/20261209-121-d3b-hold-c1-no-runnable-card.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/725db9be516cd7731c423f97c0b621407f1a816d/reports/20261209-local-round-3d172ff1.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3d172ff10b3c5e8962066d974828d4cebe2b85f4/AUTHOR.md#d3b-chunk-01-attempt-02--how-to-classify-the-failed-worker-runs-9-dec-d3b-is-on-hold
[ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
