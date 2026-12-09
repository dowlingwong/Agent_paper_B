# Writer round — no runnable card after Compute recovery

for: coordinator

- **Tasks and bases.** The ordered Writer queue at `1d231bbbf7db99065f7affaf1b0760f81745e3b0` has no ready card or direct handoff. Research main is `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`. `writer/20261207-01` is published, `writer/20261208-01` is complete, and `writer/20261206-02` awaits coordinator tier-D review of its manuscript delivery. This checkpoint is on `writer-report-20261209-1d231bbb`, based on `coord/writer` at `c691418f3b4e94aad39b007ba6642cfa2ec6ed27`. [Queue][queue] · [Previous round](20261209-writer-round-85b6850f.md)
- **Review and delivery.** The author PR heads still match the coordinator's re-review. Research PR #1 at `095c9cf10a5924c81e13e81f4042ec8007d69663` is **ACCEPTED WITH MINORS**. Its D.3b status refresh should now cite the signed infrastructure ruling and the admissible attempt-03 progress. The unit 5 chain check applies when unit 5 is bound. Manuscript PR #1 at `6fca5ee54031f90608b3db8a058df7db15f97796` is **ACCEPTED**. The Writer recheck is on `writer-review-20261208-author-prs-recheck` at `8b7d9dd27993eef1357c0f2150868c54d11f852c`. The T1 claim sheet is published. Its manuscript branch `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974` with delivery builds of 46 and 44 pages. [Coordinator re-review][rereview] · [Writer recheck](20261208-01-author-pr-recheck.md) · [T1 delivery](20261206-02-t1-release-done.md)
- **Question, method, measured result and claim.** Which control decisions improve final audited gain under matched budgets? D.3a compared paired campaigns on 126 T0 instances under caps of 20 worker runs and 80 LLM calls per campaign. Auditors measured starting and final configurations on ten fresh seeds. With duplicate and no-op filtering in both arms, adding the index policy gave A2 minus A0R of −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101] and Holm-adjusted p = 1.00. The comparison did not establish a gain from adding that policy at the tested caps. The claim about learned forecasts awaits the published D.3b paired analysis. [Released D.3a analysis][d3a] · [Signed D.3b note][note]
- **Manuscript and tests.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`, matches `papers/manuscript` and contains the forecast-table delivery `48aff07f22e42f757376a44c6fdad6c2f3712ef0`. Both README `latexmk` builds exited 0. Ghostscript counted **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. Each TeX log has three existing overfull boxes (maximum 16.61 pt) and zero LaTeX or package warnings. The `FinalPaper` build reached the unset gate-outcome guard (exit 12). Gate results and populations, C1, D.3b, conditional A6, D.3c and reference results retain placeholders. The checkpoint diff passes `git diff --check`. [Manuscript][ms] · [Build instructions][build] · [Forecast delivery](20261207-01-forecast-table.md)
- **Next.** The coordinator owns the T1 tier-D review, publication and pin advance. Writer resumes on the next ready card or reviewed evidence handoff. This checkpoint carries forward existing verdicts. [T1 delivery](20261206-02-t1-release-done.md) · [Queue][queue]

| Lane | State and next check |
| --- | --- |
| Compute supervisor | The coordinator relaunched Compute after the round timeout. The local supervisor `paperb-compute` pane `%10` was observed alive, and Compute delivered report 128. Use the existing job IDs below. [Queue][queue] · [Compute 128][compute128] |
| D.3b production, `compute/20261208-01` | Ada card 5, tmux `d3b-prod-20261208-a-a03`, pane `%46`, PID `2358043`. Chunk 03 (A3/`openml_breast_w`) started at 03:20:40 UTC. Compute recorded 17/18 campaign directories at 04:08 UTC with the seal pending. Chunk 02 sealed with 359/359 worker successes and 1,103 manifest lines. Report 128 adds 0/397 fresh E1 `prior_unavailable` fallbacks and 17 call-cap versus one worker-cap ending. Check the chunk 03 seal and enforce the signed halt conditions and per-chunk reporting. Attempt-02 chunk 01 is void under the signed infrastructure ruling. [Compute 127][compute127] · [Compute 128][compute128] · [PLAN §10][plan] |
| D.3b terminal audit | Deepthought staging `d3b-audit-checkout-20261208a` (PID `2754082`) ended. All 14 admissible seals and review conditions m2–m5 precede the terminal audit at `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, G7 and the single frozen analysis. [Audit review][audit] · [Local round][local] |
| Step5, `compute/20261209-01` | Compute delivered the joint-partition fix on `compute-20261209-01-step5-r1` at `5d7e7c107f1fe81c1a8e2927df9b5f38ccf1fa5e` with 74 focused passes. The detached Ada CPU suite for this tip is `step5-final-fullsuite-20261209a`, pane `%50`, PID `3381535`. Check its completion marker and compare failure IDs against `5c62ca5fa6f8682363c9e2a38d0c733cbb75932a`. Paid execution awaits an accepted re-review of this tip, parameter and configuration-hash checks, and author confirmation of credential setup. [Compute 128][compute128] · [Step5 card][step5] |
| Offline gate and C1 | A3 and the full A5 family are frozen. A4 draft `3d5822c66a83a353b69fe7df4066f78af74cc386` awaits independent tier-E review. The single gate read needs the supplementary A4 freeze or recorded omission, applicable proof and reviewed release checks, and the signed test/evaluation release. A§12 item 22 governs omissions for unbound units 3–5, including C1 if unit 5 is unbound. [Local round][local] · [PLAN §10][plan] · [Frozen amendment][amendment] |
| Idle and deferred | Writer and Local are idle. Deepthought and both TASLs were idle for Paper B at Compute's last checkpoint. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. D.3c and HPO-REF have separate design or launch prerequisites. [Compute 128][compute128] · [Local round][local] |

| Record or build | SHA-256 |
| --- | --- |
| Published PLAN | `c5dd8f27608607a27d7fbba4d242cef2abbf574f9853943cb78607cc629c2df8` |
| Coordinator STATE | `fe293dd9e483a115e9f81472d3d644e8c1d970606239b909c7db94e65e472e8c` |
| Compute report 128 | `84324447c772910136c87f0ae26031934e48c6ac08a5d0e83c3d37e28a494813` |
| Local recovery report | `cde2010d2e4f855bfffff5abfb5bd28d917cd1b19c14e391c2bcadc703757178` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed D.3b launch note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| D.3b chunk 02 seal, verified by Compute | `f076798757c13e172d995f4f6b73d26b936b990f223c3b27b36b27d9299c429d` |
| Published D.3b terminal-audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Gate non-pass preview PDF | `7f519c06ab32194451bfe832c781ce1525b2dec23a4b7d61b461d4208b6cd449` |
| Gate-pass preview PDF | `0acb410034b43b2588a8c2642d9d2fec20e0aa6673fbec72f5824fb07ff0434a` |

**Decided alone.** Fetched into isolated writable Git metadata after the assigned linked worktree denied the shared `FETCH_HEAD` write. Kept the parked pre-migration research edits in place. Built from an archive of the exact manuscript pin with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796774400` and `FORCE_SOURCE_DATE=1`. Remote job states come from the committed owner reports. Writer submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1d231bbbf7db99065f7affaf1b0760f81745e3b0/STATE.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/1d231bbbf7db99065f7affaf1b0760f81745e3b0/reviews/20261209-author-prs-coordinator-rereview.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/PLAN.md#10-open-decisions
[amendment]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/authorizations/d3b_20261208.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute127]: https://github.com/dowlingwong/Agent_paper_B/blob/c6981e702382bae3401bd96dc103c50901c7ae36/reports/20261209-127-d3b-a03-chunk02-pass.md
[compute128]: https://github.com/dowlingwong/Agent_paper_B/blob/baba8e2ffe01998d0b39e00230abb5939717eb4e/reports/20261209-128-step5-r1-joint-fix.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/68121b1f8c43a1d14a7afbc0e5ed6d358ecbc0a5/reports/20261209-local-round-1d231bbb.md
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/1d231bbbf7db99065f7affaf1b0760f81745e3b0/tasks/compute/20261209-01-step5-dev-blind.md
[ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
