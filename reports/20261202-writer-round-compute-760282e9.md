# Writer round after Compute round 20261202-20

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `ce3890ef597d57158a29e47718f020c497e587a2`, queue `bb8de2a79cb0b919b29470080c5cfa5884108851`, and incoming `coord/writer` `6371f94ab6dff4b4171cc76500928ae42ec17ed7`. All 16 dispatched cards have delivery records, including the combined `writer/20261126-01` and `-02` report. The latest manuscript delivery, `writer/20261201-03`, passed the coordinator's Tier D check. Its task branch in `dowlingwong/paper_B_manuscript` is `writer-20261201-03-d3a-contrast-correction` at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. Manuscript `main` and the research pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. [Queue][queue] · [Task commit][task] · [Manuscript][manuscript] · [Research pin][pin]
- **Question and method.** Does adding the index policy with filtering in place improve the final configuration at a common budget? D.3a paired campaigns on 126 instances across seven T0 tasks with caps of 20 worker runs and 80 manager calls. The terminal audit evaluated each campaign's final configuration against its own start on ten fresh seeds. [Frozen design][predecl] · [Released analysis][analysis]
- **Measured result and claim.** A2 minus A0R changes screening, keeping and available verification together. The paired difference was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default loop was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. These comparisons show no demonstrated gain under the common caps. [Released analysis][analysis] · [Published results][results]
- **Builds and checks.** Both README draft builds exited 0 at the published commit. The gate non-pass preview has 45 PDF pages and the gate pass preview has 44. Both end the main text and begin references on page 8. Extracted text on page 6 confirms the A2-minus-A0R contrast in both drafts. Each final log has three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The published correction passed `git diff --check` against its first parent. `FinalPaper` with the gate unset exited 12 at the expected guard. [Build instructions][build]
- **Next Writer action.** Fetch the next queue and take the first ready card. Keep pending fields for realized T1 scope, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. The coordinator's theory check is recorded in STATE. The detailed proof-status record and the author's disclosure wording remain open. No new manuscript delivery or Writer STOP. [Claim sheet][claims] · [Queue][queue]

## Jobs and dependencies

- **Running on Compute, `compute/20261202-01`.** At 13:19:34 UTC, Titanic G.5 `audits-wave2/chunk-0/attempt-1` was 118/319, with all 118 completed rows marked `ok`. TASL-2 journal and tmux key `g5-add1-mlgym-titanic-aud2-c0-20261202`, runner and lease holder PID `1262993`, auditor `1263603`. TASL-7 proposer `g5-add1-mlgym-titanic-server2b-20261202`, lease holder `3588967`, server `3589077`. Compute checks normal exit and `job_record.json` plus `diagnostics.json`, seals chunk 0, completes and seals chunks 1 and 2, then runs the signed wave-2 checks and seals Titanic. MetaMaze, ETTh1 and Forest Cover cleared their launch-binding checks and follow serially. [Compute round][compute]
- **T1 release blocked, `local/20261130-10`.** The published checklist specifies 11 candidate bindings, seven main nodes and four addenda. Nine feed the primary train/dev release and two are descriptive 1GC siblings. Node 8 is a separately sealed STOP and contributes zero labels. The exact package awaits the four admitted addenda seals, accepted P11 C15 assembly and release coverage, the frozen tails amendment, Tier E review and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the offline gate and D.3b retain their separate authorization requirements. A6 additionally requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Idle or awaiting authorization.** The Compute snapshot records no Paper B job on Ada, deepthought, deepthought2 or ETP HTCondor. Held job `760193` is Paper A. Paper C E2 `20261201T1430Z-a02` awaits the author's separate launch signature, coordinator publication and a Compute window behind Paper B. [Compute round][compute] · [Author queue][author]

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 20 report | `f817b57633e7e65db58c31c2735609ed0ad23137f91f0ad78b94e9dbd2145fa1` |
| Gate non-pass preview | `b93d649f274b54f381e0e5a13465831898df48107a017af1a02875073ee59ba0` |
| Gate pass preview | `d728b1e02c35c458a47a4a52fb5661c6af9cd1cb1aae3408c05c26232d72483b` |

**Decided alone.** Used isolated Git metadata inside the assigned directories after both checkouts denied writes to `FETCH_HEAD`. In the research worktree, the 14 modified pre-migration manuscript files match published `main`. The local claim-sheet edit matches the older `83ac45100a7d3932f90e66cf12490d7c9dee2622` version, and the current claim sheet was published under `writer/20261202-01`. Preserved the existing worktree changes. Task and review status come from the published records. No job was submitted and no sealed partition was opened. The report branch is `writer-round-20261202-compute-760282e9`, based on the incoming `coord/writer` commit above.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/STATE.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[results]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/sections/results.tex#L105
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/760282e95a75ab26efc1bff8fa07bd41815231e5/reports/20261202-20-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/09b165126f2aea6906f81d8293ceea23892db94b/reports/20261202-local-round-compute-760282e9.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/AUTHOR.md#decision-needed-2-dec-sign-the-paper-c-e2-a02-launch-r1-paperc-e2-reissue-a
