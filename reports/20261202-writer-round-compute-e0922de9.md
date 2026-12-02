# Writer round after Compute round 20261202-21

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `ce3890ef597d57158a29e47718f020c497e587a2`, queue `bb8de2a79cb0b919b29470080c5cfa5884108851`, and incoming `coord/writer` `5097af10c68991e03a68e71516268b97485ed708`. All 16 dispatched Writer cards have delivery records. The latest manuscript task `writer/20261201-03` passed the coordinator's Tier D check. Its branch `writer-20261201-03-d3a-contrast-correction` in `dowlingwong/paper_B_manuscript` points to `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. Published manuscript `main` and the research submodule pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. [Queue][queue] · [Task commit][task] · [Manuscript][manuscript] · [Research pin][pin]
- **Question and method.** Does adding the index policy with filtering in place improve the final configuration at a common budget? D.3a paired campaigns on 126 instances across seven T0 tasks, with caps of 20 worker runs and 80 manager calls. The terminal audit evaluated each campaign's final configuration against its own start on ten fresh seeds. [Frozen design][predecl] · [Released analysis][analysis]
- **Measured result and claim.** Adding the index policy with filtering in place changed screening, keeping and available verification together. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default loop was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. Neither comparison demonstrates a gain under the common caps. [Released analysis][analysis] · [Published results][results]
- **Build checks.** Both README draft builds exited 0 at the published commit. The non-pass preview has 45 PDF pages and the pass preview has 44. References start on page 8 in both drafts. Page 6 shows the released A2-minus-A0R estimate and interval in prose and in the table. Each log has three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The published correction passed `git diff --check` against its first parent. `FinalPaper` with the gate unset exited 12 at the expected guard. [Build instructions][build]
- **Next Writer action.** Refresh the queue and take the first ready card. Keep pending fields for the realized T1 scope, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. The coordinator's theory check is recorded in STATE. The detailed proof-status record and the author's disclosure wording remain open. No new manuscript change or Writer STOP in this round. [Claim sheet][claims] · [Queue][queue]

## Jobs and dependencies

- **Running on Compute, `compute/20261202-01`.** At 13:52:52 UTC Titanic G.5 `audits-wave2/chunk-0/attempt-1` had 148/319 runs, all 148 marked `ok`, with no STOP. TASL-2 journal and tmux key `g5-add1-mlgym-titanic-aud2-c0-20261202`, runner and lease holder PID `1262993`, auditor `1263603`. TASL-7 proposer `g5-add1-mlgym-titanic-server2b-20261202`, lease holder `3588967`, server `3589077`. Compute checks normal exit and `job_record.json` plus `diagnostics.json`, seals chunk 0, completes and seals chunks 1 and 2, then runs the signed wave-2 checks and seals Titanic. MetaMaze, ETTh1 and Forest Cover cleared their launch bindings and follow serially. [Compute round][compute]
- **T1 release blocked, `local/20261130-10`.** The published checklist binds seven sealed main nodes and four addenda. Nine nodes feed the primary train/dev release and two are descriptive 1GC siblings. Node 8 is a separately sealed STOP and contributes zero labels. The exact package awaits the four admitted addenda seals, accepted P11 C15 assembly and release coverage, the frozen tails amendment, Tier E review and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the offline gate and D.3b retain their separate authorization requirements. A6 additionally requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Idle or awaiting authorization.** The Compute snapshot records no Paper B job on Ada, deepthought, deepthought2 or ETP HTCondor. Held job `760193` is Paper A. Paper C E2 `20261201T1430Z-a02` awaits the author's separate launch signature, coordinator publication and a Compute window behind Paper B. [Compute round][compute] · [Author queue][author]

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 21 report | `07854fb337b9af6a598d76a33631ff52856aa322be0a716d4c9a1ad85d8a82ef` |
| Gate non-pass preview | `243afbda31cd882452899e287658f7e49b8330ac9e1fff83eb490bbb7f0bc456` |
| Gate pass preview | `2ab643da998fdc797e63b69479e52eba5b03355ab6c10f05c2b42eab0ea74ddb` |

**Decided alone.** Used isolated Git metadata within the assigned directories after the research checkout denied writes to `FETCH_HEAD`. Verified that the 14 modified pre-migration manuscript files match published research `main` and that the local claim-sheet edit matches the older `83ac45100a7d3932f90e66cf12490d7c9dee2622` version. Preserved the existing edits and built the published standalone manuscript. Job status comes from Compute's committed metadata. No job was submitted and no sealed partition was opened. The report branch is `writer-round-20261202-compute-e0922de9`, based on the incoming `coord/writer` commit above.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/STATE.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[results]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/sections/results.tex#L105
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e0922de9f4dcf1ad9b726846d4b9461d88c0c7f2/reports/20261202-21-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/360d6780b7bba896bf17b47f16ccd9441fefe3e5/reports/20261202-local-round-compute-e0922de9.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/AUTHOR.md#decision-needed-2-dec-sign-the-paper-c-e2-a02-launch-r1-paperc-e2-reissue-a
