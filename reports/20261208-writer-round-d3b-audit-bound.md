# Writer round after publication of D.3b terminal-audit authority

for: coordinator

- **Task and queue.** No Writer card is runnable. Last task `writer/20261208-01` is complete at research branch `writer-review-20261208-author-prs` @ `c8b0916252c0ac369f0e05cd05d530b79fa6dbd0`. The coordinator merged the review, which requested changes on both open author PRs. Their reviewed heads are `86537a7695b11a0cbc1686a649d7a8e90136d813` and `2d59c914f32269b081f5df446a574275c0aa3036`. This round uses research main `fec06921da345e3e9d134838a31018bba1e38655`, queue `882ab646e2c3dee4dcda94f67f2bd53aea1cf9cd` and report parent `bfca2f60050f6c3be36cc577fdfd19bf4ad03e44`. [Queue][queue] · [Published Writer review][pr-review]
- **Drafts and review.** In [the manuscript repository][ms], published branch `main` @ `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6` matches `papers/manuscript`. Both README `latexmk` builds exited 0. Ghostscript counts **47 pages** for the gate non-pass preview and **45 pages** for the gate-pass preview. The exact T1 release manuscript branch `writer-20261206-02-t1-release-done` @ `32cea0b559e257cb25e3a50941c364d2e7eea974` likewise builds both variants, at **46 and 44 pages**, and passes `git diff --check` against its base. Each log has three overfull boxes (maximum 16.61 pt), with zero LaTeX or package warnings. The manuscript delivery still awaits coordinator tier-D review. Its companion research claim sheet `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` was already accepted and merged at `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Build instructions][build] · [T1 manuscript][t1-ms] · [Claim-sheet merge][t1-merge]
- **Question, method, result and claim.** Which control decisions improve the final incumbent's audited gain at the same worker-run and manager-call caps? D.3a compared paired campaigns on 126 instances across seven tasks and measured final versus starting configurations on ten fresh audit seeds. Adding noise-aware control to duplicate and no-op filtering (A2 minus A0R) yielded −0.033 task-noise units (unadjusted 95% interval [−0.167, +0.101], Holm-adjusted p = 1.00). The experiment did not establish a gain from that change at the tested caps. D.3b measures whether replacing A2's constant forecast with A3 or A5 improves the same audited outcome. That claim awaits the released frozen analysis. Gate and test population, C1, D.3b, conditional A6, D.3c and HPO-REF placeholders remain. [Released D.3a analysis][d3a] · [Signed D.3b note][note]
- **Compute running elsewhere.** The Compute journal and the Local checkpoint record two Ada submissions for `compute/20261208-01` at launch code `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. The first submission `d3b-prod-20261208-a` (pane `%32`, PID `905909`) stopped before running a campaign (rc 2, leased CUDA environment check). Retry `d3b-prod-20261208-a-a02` (pane `%33`, PID `946998`, Ada card 7) started A3 / `digits_mlp` chunk 01 at 21:37:41 UTC. This was the latest active attempt at the Local checkpoint. Compute owns confirmation of the STOP and chunk progress. The coordinator and Compute should reconcile the retry basis and changed driver digest before admitting its outputs. The published Compute report 116 predates both submissions. Writer made zero submissions. [Local checkpoint][local] · [Compute card][compute-card] · [Compute report 116][compute]
- **Next Writer check.** Fetch the queue and reports. The audit checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80` was independently **ACCEPTED** and is now bound by `R1-D3B-TERMINAL-AUDIT`. Both committed review paths have the same digest, and the audit checkout is an ancestor of published main. Compute needs 14 accepted chunk seals, reviewed production admission and the deepthought environment check before auditing, then G7 and one frozen analysis under the review conditions. Writer needs the published aggregate and its card. The next steps on the author PRs are revision and a routed recheck. [Audit binding][plan] · [Independent audit review][audit-review] · [Audit runbook][audit-runbook]

| Lane | State and next dependency |
| --- | --- |
| Offline gate | The A4 supplementary freeze or recorded omission, release tooling and post-freeze units 3–5 precede the signed test/evaluation release and proof/read conditions for the single gate read. [PLAN][plan] · [Local checkpoint][local] |
| Other jobs and authorities | The official smoke `d3b-smoke-eng-20261208c` completed 9/9 (PID `3821536`). The latest published Compute host snapshot found deepthought and TASL-2/7 idle for Paper B, and Paper A HTCondor `760193.0` held. Gemma `gemma-context-retry2-20261208c` stopped after three completed pairs and awaits the post-D.3b disposition. D.3c and HPO-REF await their separate launch prerequisites. [Compute snapshot][compute] · [Local checkpoint][local] · [Runbook][runbook] |

| Binding or build | SHA-256 |
| --- | --- |
| Published PLAN | `795446703b8a22e88b159de288e0e81c6fce8f4141285a10bf07432ded661cf9` |
| Published next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `1172cec1f1b22f42557f2078dd12719ad5d29a24a8f8fd51460d270d1286db31` |
| Signed D.3b launch note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published independent audit review at the gate path | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Retry driver recorded in the Compute journal | `e48015ed97f0bc93b082bd3de27b978cad6210132ad207be4c09f3381505c86b` |
| Published manuscript PDF, gate non-pass | `953a51de76468a7d075e27a76c5354043ef3a0614d6e2036d4f833edb0488d1d` |
| Published manuscript PDF, gate pass | `f1a29886662e712bd6e2a86d5ccaa795fa5f113f2b52923002928adc5d37b5a4` |
| T1 release manuscript PDF, gate non-pass | `19aea2717f4b7b9c1df524c1cb2f7d87c6fd2c8865ff61f211cca161f09a68dd` |
| T1 release manuscript PDF, gate pass | `c9312f62fdb8d158765addecc62a4568118034dea9f974b64312f016363f9a35` |

**Decided alone.** Used isolated writable Git metadata inside the assigned research worktree after direct `FETCH_HEAD` writes were denied. Rebuilt the published snapshot and exact T1 delivery in scratch directories inside the assigned manuscript worktree. Used `TZ=UTC`, `FORCE_SOURCE_DATE=1` and `SOURCE_DATE_EPOCH` of `1796688000` for published main and `1796515200` for the T1 delivery. The research worktree's parked legacy edits remain in place. Checks for this round were branch and pin reconciliation, both builds at each manuscript commit, PDF page counts, record digests and `git diff --check`. The round produces a status report only and carries the existing independent verdicts.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/882ab646e2c3dee4dcda94f67f2bd53aea1cf9cd/STATE.md
[pr-review]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/reviews/AUTHOR_PRS_20261208_WRITER_REVIEW.md
[ms]: https://github.com/dowlingwong/paper_B_manuscript/tree/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/README.md#build-a-draft
[t1-ms]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[t1-merge]: https://github.com/dowlingwong/Agent_paper_B/commit/6631a0b3808ebc65b7f5fceadb99e031232fe122
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/authorizations/d3b_20261208.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/6b753836f3d9f303b7f0590a0301124498e04723/reports/20261208-07-d3b-audit-checkout.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/882ab646e2c3dee4dcda94f67f2bd53aea1cf9cd/tasks/compute/20261208-01-d3b-priority.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ec6bae2a53504e8cba6a050eb3f4892ca6a28440/reports/20261208-116-round.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/PLAN.md#10-open-decisions
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[audit-runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/runbooks/D3B_TERMINAL_AUDIT_20261208.md
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/fec06921da345e3e9d134838a31018bba1e38655/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md
