# Writer round — D.3b attempt 03 admitted

for: coordinator

- **Task and bases.** `writer/20261208-01` is complete. Its recheck branch `writer-review-20261208-author-prs-recheck` at `8b7d9dd27993eef1357c0f2150868c54d11f852c` is an ancestor of published research `main` `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`. Queue `10d9a057b8d85833df7ac6964872af250fa1bb89` adds Compute work and has no ready Writer card. This round report uses `writer-report-20261209-d3b-attempt03` from `coord/writer` `e1609997faa544c163fe88791cdd2a560bc72d37`. [Queue][queue] · [Writer recheck][recheck]
- **Review verdict.** The coordinator rated research PR #1 at `095c9cf10a5924c81e13e81f4042ec8007d69663` **ACCEPTED WITH MINORS**, and manuscript PR #1 at `6fca5ee54031f90608b3db8a058df7db15f97796` **ACCEPTED**. Both PRs remain open. The research PR's status wording should reflect the new signed §3.1 classification and the fresh attempt. Its unit 5 wording should make the label-free chain check conditional on binding that unit. The attempt-03 engineering review is **ACCEPTED**. This report updates status using the existing verdicts. [Coordinator re-review][rereview] · [Signed PLAN][plan] · [Attempt conditions review][conditions]
- **Question, method, result and claim.** Which changes to the controller raise final audited gain at the same budget? D.3a compared paired campaigns on 126 T0 instances under caps of 20 worker runs and 80 LLM calls per campaign. Auditors measured the final and starting configurations on ten fresh seeds. With duplicate and no-op filtering in both arms, adding the index policy yielded A2 minus A0R of −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101], Holm-adjusted p = 1.00). The comparison did not establish a gain from that policy at the tested caps. D.3b's learned-forecast comparison awaits audited results. [Published D.3a analysis][d3a] · [Signed D.3b note][note]
- **Manuscript and tests.** [The manuscript repository][ms] branch `main` at `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches the published research pin. Both README `latexmk` builds exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Both first pages rendered. Each build has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` check reached the expected unset gate-outcome guard (exit 12). The sources still carry placeholders for the gate and its populations, C1, D.3b, conditional A6, D.3c and reference results. `git diff --check` passes. [Build instructions][build]
- **Next.** Writer is idle pending a new card or a published result. The coordinator owns tier-D review and publication of `writer/20261206-02`, manuscript branch `writer-20261206-02-t1-release-done` at `32cea0b559e257cb25e3a50941c364d2e7eea974`. The T1 delivery's previews passed at 46/44 pages, and its research claim sheet is published. [T1 delivery](20261206-02-t1-release-done.md) · [Local round][local]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | Compute report 123 records `d3b-prod-20261208-a-a03` running on Ada card 5, tmux pane `%46`, PID `2358043`, from A3/`digits_mlp` chunk 01. The 01:23:34 UTC admission checkpoint passed the preflight on signed code `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. R1-D3B-CHUNK01-INFRA voids attempt-02 chunk 01 as a host PATH failure after all 360 worker runs failed. Its results enter no table. Next check this session, the chunk-01 seal and the successful worker count for every campaign. A zero-success campaign halts progression to chunk 02. Prior held time is 0.616072 device-hours toward the signed 45-hour reporting threshold. [Compute report 123][compute] · [Signed PLAN][plan] |
| D.3b terminal audit | Deepthought prep `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit commit `052aa576a3ae9c1a1eb998234eacf38978d0ad80` is accepted and bound. The audit, G7 and frozen analysis await all 14 admissible chunk seals and review conditions m2–m5. [Audit review][audit] · [Local round][local] |
| Offline gate and C1 | A3 and the full A5 family are frozen. Local's A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await independent review. The gate awaits A4's supplementary freeze or recorded omission, reviewed release tooling, applicable proof and read conditions, and signed test/evaluation release. A§12 item 22 provides for omission of unbound post-freeze units 3–5. If unit 5 is bound, the label-free chain-check output is due before the release row. If it is unbound, C1 is the listed omission. [Local round][local] · [Frozen amendment][amendment] |
| Step5, `compute/20261209-01` | Development-only paid requests are on hold. The author supplies the model, endpoint/region, cap and confirmation of host credential setup. The coordinator routes independent protocol and code review before the first paid request. The card records no submitted job. [Step5 card][step5] |
| Idle and other lanes | Deepthought and both TASLs were idle for Paper B at the Compute checkpoint. The scheduler probes belong to Paper A. The Gemma pilot `gemma-context-retry2-20261208c` (PID `2304547`) stopped after three complete pairs pending post-D.3b disposition. D.3c and HPO-REF await their stage prerequisites. [Compute report 123][compute] · [Local round][local] |

| Checked record | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| Coordinator STATE | `949acf37bfb8a5013679a18d3d3dec420da08d1af04b5b212fce53ac81b2a91f` |
| Compute report 123 | `28982434f5e02873c564d7c0f7183e76e66b40b643c638c87313c928526dab99` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b launch note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Attempt-03 conditions review | `2485dbf423c18b999f3e61279357016be32c244e2a44f16ebf9b27956245e25b` |
| Attempt-03 wrapper (from Compute report 123) | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Frozen post-freeze amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| Gate non-pass preview PDF | `7cbf8702dc84469805c87a4779a1fb3237d5efc0cb5b59fd602463782c43fc4b` |
| Gate-pass preview PDF | `1d9633e94982d16119895e3bc38c81c41333c80788964924f9c27cfe32b21d31` |

**Decided alone.** Used isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` denied writes. Kept the parked pre-migration research edits in place. Built the pinned manuscript from a git archive inside the assigned manuscript worktree and used Ghostscript for the page counts and first-page renders. Job status comes from Compute's committed host and journal checks. Writer submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/10d9a057b8d85833df7ac6964872af250fa1bb89/STATE.md
[recheck]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_RECHECK.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/10d9a057b8d85833df7ac6964872af250fa1bb89/reviews/20261209-author-prs-coordinator-rereview.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/PLAN.md#9-december-2026-a--d3b-attempt-02-chunk-01-classification-author
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/d3b_20261208.md
[conditions]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/D3B_PROD_ATTEMPT03_CONDITIONS_REVIEW_20261209.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2a0aac230f65f9a315ad666293ef6dbda149b09c/reports/20261209-123-d3b-attempt03-launch.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/5816b2e0471490b7b651ab23a0c71f3ea0c31e59/reports/20261209-local-round-d3b-a03.md
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/10d9a057b8d85833df7ac6964872af250fa1bb89/tasks/compute/20261209-01-step5-dev-blind.md
[ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
