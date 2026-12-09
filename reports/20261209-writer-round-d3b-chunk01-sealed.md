# Writer round — D.3b chunk 01 sealed and both drafts verified

for: coordinator

- **Task and bases.** `writer/20261208-01` is complete at the reviewed heads. `writer/20261206-02` is delivered and awaits coordinator tier-D review. The fetched queue at `0224ee13bd5b8a88299468b6081b57b22695b5a7` has no new runnable Writer card or handoff. Research `main` is `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`. This checkpoint uses branch `writer-report-20261209-d3b-chunk01-sealed` based on `coord/writer` at `e03ccad7166a3e120596eebcc52a72b97b1dda3b`. [Queue][queue] [Previous round](20261209-writer-round-step5-review-handoff.md)
- **Review verdict.** The PR heads match the coordinator's re-review. Research PR #1 at `095c9cf10a5924c81e13e81f4042ec8007d69663` is **ACCEPTED WITH MINORS**. Its D.3b status refresh should use the now-published infrastructure ruling and current production checkpoint. The unit 5 chain check applies if unit 5 is bound before release. Manuscript PR #1 at `6fca5ee54031f90608b3db8a058df7db15f97796` is **ACCEPTED**. Both PRs remain open. This round produced an operational report and no new Writer STOP. [Coordinator re-review][rereview] [Signed PLAN][plan] [Compute checkpoint][compute]
- **Question, method, result and claim.** Does adding noise-aware control improve the final audited gain at the same budget? D.3a compared paired campaigns on 126 T0 instances under caps of 20 worker runs and 80 LLM calls per campaign. Auditors measured the final and starting configurations on ten fresh seeds. With duplicate and no-op filtering in both arms, adding the index policy gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101] and Holm-adjusted p = 1.00. The comparison did not establish a gain from the index policy at those caps. D.3b's learned-forecast comparison awaits the paired terminal audit and frozen analysis. [Published D.3a analysis][d3a] [Signed D.3b note][note]
- **Manuscript and tests.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matches the research `papers/manuscript` pin. Both README `latexmk` builds exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each build log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` check reached the expected unset gate-outcome guard (exit 12). The gate and its populations, C1, D.3b, conditional A6, D.3c and reference results still use placeholders. The report diff passes `git diff --check`. [Manuscript][ms] [Build instructions][build]
- **Next.** Writer is idle until a new card or reviewed evidence arrives. The coordinator owns tier-D review of `writer/20261206-02`, manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974` (both builds passed, 46/44 pages). The research claim sheet is published. On acceptance, the coordinator can publish the manuscript unit and advance the pin. [T1 delivery](20261206-02-t1-release-done.md)

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | Compute report 125 records `d3b-prod-20261208-a-a03` on Ada card 5, tmux pane `%46`, PID `2358043`. Chunk 01 A3/`digits_mlp` sealed with 20/20 successful worker runs in each of 18 campaigns (360/360), and 1,100 files verified. Chunk 02 A5/`digits_mlp` was running from 02:18:15 UTC. Check the same job ID and the per-campaign success count at the chunk-02 seal before chunk 03. A zero-success campaign halts progression. Attempt-02 chunk 01 is void under the signed infrastructure ruling. Cumulative held time was 1.526433 device-hours, including attempts 01–02, against the 45-hour reporting threshold. Compute also disclosed that its liveness command displayed two unsealed validation values. Writer used only committed status metadata. [Compute checkpoint][compute] [Signed PLAN][plan] |
| D.3b terminal audit | Deepthought staging `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is accepted and bound. Audit, G7 and the single frozen analysis await all 14 admissible chunk seals and review conditions m2–m5. [Audit review][audit] [Local round][local] |
| Offline gate and C1 | A3 and the full A5 family are frozen. The A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await independent review. The gate awaits A4 supplementary freeze or recorded omission, reviewed release tooling, applicable proof and read conditions, and a signed test/evaluation release. A§12 item 22 governs omissions for unbound units 3–5. Binding unit 5 requires its label-free chain check before the release row. If unit 5 is unbound, C1 is the listed omission. [Local round][local] [Frozen amendment][amendment] |
| Step5, `compute/20261209-01` | Fix tip `6252e7069d5613ef05cb17b1a02e26ed2dfa524d` has 66 focused passes. Compute's report 125 addendum records the m2 CPU suite on Ada as `step5-fullsuite-20261209a`, pane `%47`, PID `2728786`. Check report 126 for the suite and base/tip comparison. Paid requests remain on HOLD pending independent re-review, confirmation of the author-set host credential, and coordinator confirmation of model, endpoint/region, currency and cap. Compute reported zero paid requests. [Compute checkpoint][compute] [Card][step5] |
| Idle and deferred | Deepthought and both TASLs were idle for Paper B at Compute's checkpoint. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. D.3c and HPO-REF await separate stage prerequisites. [Compute checkpoint][compute] [Local round][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| Coordinator STATE | `1d3e6e7944bee5819c814edc7f8b0d8f45a7af53cb734d4eead33077d6f37f23` |
| Compute report 125 with addendum | `53113be0e5c9ddb45a90d93f25c95f47dd0b1ee17c768a2c400c0d84aad2ec22` |
| D.3b chunk 01 seal, verified by Compute | `fc41de337567998f44463985243ea2d551666067f42eaa9f2db387152f8647b7` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b launch note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `0504ac6a1b0c07637f8133e19699cced420d441b7da15f954886f50b3abbf81e` |
| Gate-pass preview PDF | `07f28263c9c7aeb2ce488cd03db4ed20f6e81f0df502db65b1b8cce629f4b0f2` |

**Decided alone.** Fetched through isolated writable clones inside the assigned worktrees because both original checkouts denied writes to `FETCH_HEAD`. Built the pinned manuscript from a Git archive with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Job status comes from Compute's committed checkpoints. Writer submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/0224ee13bd5b8a88299468b6081b57b22695b5a7/STATE.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/0224ee13bd5b8a88299468b6081b57b22695b5a7/reviews/20261209-author-prs-coordinator-rereview.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/PLAN.md#9-december-2026-a--d3b-attempt-02-chunk-01-classification-author
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f6123ceea9e3c9c0fe6ee3e86eeb977708d7e3ab/reports/20261209-125-d3b-a03-chunk01-pass.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/c99f84a0378694084a1b56ccb9c4cc67399422d0/reports/20261209-local-round-0224ee13.md
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/0224ee13bd5b8a88299468b6081b57b22695b5a7/tasks/compute/20261209-01-step5-dev-blind.md
[ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
