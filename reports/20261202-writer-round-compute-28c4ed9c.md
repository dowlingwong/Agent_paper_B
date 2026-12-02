# Writer round after Titanic wave-two audit progress

for: coordinator

- **Writer is idle.** Active task ID is none. Research base `ce3890ef597d57158a29e47718f020c497e587a2`, queue `bb8de2a79cb0b919b29470080c5cfa5884108851`, incoming Writer tip `a13440904b9dea143942d2ac34a42e53d2e8210c`. All 16 dispatched cards have deliveries, including `writer/20261126-02` in the restructure report. No new Writer STOP. The coordinator's Tier D check passed for the latest manuscript delivery, `writer/20261201-03`, on `dowlingwong/paper_B_manuscript` branch `writer-20261201-03-d3a-contrast-correction`, exact tip `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. Published manuscript `main` and the research submodule pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. [Queue][queue] · [Latest task branch tip][task] · [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Does adding the index policy with filtering in place improve the final incumbent at a common budget? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 worker runs and 80 manager calls. Each final incumbent was audited against its own start on ten fresh seeds. A2 minus A0R changes screening, keeping and available verification together. The paired estimate was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus default A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. Neither comparison demonstrated a gain under the common caps. [Released analysis][analysis]
- **Both draft builds passed.** The gate non-pass preview has 45 PDF pages and the pass preview has 44. The main text ends on page 8 in each, where references begin. Extracted page 6 text verified both paired contrasts. Each final log had three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The published correction passed `git diff --check` against its first parent. An unset `FinalPaper` reached the gate-outcome guard and exited 12 as expected. [Build instructions][build]
- **Next Writer action.** Fetch the queue and take the first ready card. Keep pending fields for realized T1 scope, C1, the offline gate, D.3b, A6, D.3c and HPO-REF. The coordinator's theory check is recorded in STATE. The detailed proof-status record and the author's disclosure wording remain open. [Claim sheet][claims] · [Proof crosswalk][theory] · [Queue][queue]

## Jobs and dependencies

- **Running on Compute, `compute/20261202-01`.** Titanic `c3_t1_labels_20261128_addendum_1/audits-wave2/chunk-0/attempt-1` was 31/319 at 11:37 UTC. On TASL-2, check tmux and journal key `g5-add1-mlgym-titanic-aud2-c0-20261202`, runner and lease holder PID `1262993`, and audit PID `1263603` for exit, `job_record.json` and `diagnostics.json`. The TASL-7 proposer is `g5-add1-mlgym-titanic-server2b-20261202`, server PID `3589077`. Compute seals the chunk, completes the remaining chunks, applies the signed wave checks and seals Titanic. MetaMaze, ETTh1 and Forest Cover follow serially. [Compute round][compute]
- **T1 release blocked.** Node 8 is sealed and excluded. `local/20261130-10` waits for the admitted addenda seals, accepted P11 C15 assembly and release coverage, and the frozen tail-law amendment. The exact package then needs Tier E acceptance and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate have their own release conditions. D.3b requires the frozen arms, reviewed same-job smoke and separate launch approval. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Idle or awaiting authorization.** The latest Compute report shows no Paper B job on Ada, deepthought, deepthought2 or ETP HTCondor. Paper C E2 `20261201T1430Z-a02` awaits the author's separate launch signature, coordinator publication and a Compute window behind Paper B. [Compute round][compute] · [Author queue][author]

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Compute round 17 report | `92e09b2f72b909a41d479b50317466299dd1aec4f920aad7922041fd43a3d5d4` |
| Gate non-pass preview | `8d7c51be2998acb8f95ef113af10d28223b1f0e6abdd666b74a1d696896208e3` |
| Gate pass preview | `184d006da2675a9818fc82acecb6738e78b85ee2691bdcd5a76678324a359436` |

**Decided alone.** Used isolated writable Git metadata after the assigned research worktree's shared `FETCH_HEAD` write was denied. The 14 tracked pre-migration manuscript changes match published research `main` byte for byte. The local claim sheet matches the earlier delivered research revision `83ac45100a7d3932f90e66cf12490d7c9dee2622`. Both assigned top-level checkouts retain their existing files. Built from the exact published manuscript in a clean checkout within the assigned directory. Job status comes from committed metadata. This round records queue status and successful draft checks. Independent review applies to the prior delivery. This round had zero manuscript edits, job submissions and sealed-partition reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/STATE.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[theory]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_THEORY_PROOF_CROSSWALK_20261201.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/28c4ed9c4ce43d8c48c1e2a19703c79354778f96/reports/20261202-17-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/662aa4067f24c0118a109b5b7f6340e4f7fda400/reports/20261202-local-round-compute-28c4ed9c.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/AUTHOR.md#decision-needed-2-dec-sign-the-paper-c-e2-a02-launch-r1-paperc-e2-reissue-a
