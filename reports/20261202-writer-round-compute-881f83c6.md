# Writer round after Compute round 20261202-15

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `ce3890ef597d57158a29e47718f020c497e587a2`, queue `bb8de2a79cb0b919b29470080c5cfa5884108851`, incoming `coord/writer` `eabb56cc1d41930057737e6ff0873654a3a52621`. The latest manuscript delivery, `writer/20261201-03`, passed the coordinator's publication check. Task branch `writer-20261201-03-d3a-contrast-correction` is at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. Published `dowlingwong/paper_B_manuscript` branch `main` and the research pin both point to `bf572f459e1f44c81f7376614db32559819de70f`. No new unit requires a review. [Queue][queue] · [Previous verification](20261202-writer-round-coordinator-bb8de2a7.md) · [Task commit][task] · [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Does adding the index policy with filtering in place improve the final incumbent? D.3a matched arms on 126 instances across seven T0 tasks with caps of 20 worker runs and 80 manager calls. The terminal audit compared each final incumbent with its own start on ten fresh seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus default A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. These comparisons show no demonstrated gain under the common caps. [Released analysis][analysis]
- **Draft verification.** Both README builds exited 0 at the published commit. The main text ends on page 8 in each draft, where references begin. The gate non-pass preview has **45 PDF pages**, and the gate pass preview has **44**. Extracted text and source checks agree with the released contrasts on page 6. Each final log has three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The published correction passes `git diff --check` against its first parent. An unset `FinalPaper` exited 12 with the expected gate guard. [Build instructions][build]
- **Writer dependencies.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and HPO-REF placeholders remain pending. The coordinator's theory check is recorded in STATE. The detailed proof-status record and author disclosure wording remain open. Next Writer action is to fetch and take the first ready card. [Claim sheet][claims] · [Queue][queue]

## Jobs and dependencies

- **Running on Compute.** `compute/20261202-01` recorded Titanic G.5 `campaigns-wave2/attempt-1` at 6/8 complete at 10:27 UTC. On TASL-2, check tmux `g5-add1-mlgym-titanic-c2c-20261202`, wrapper PID `1183445`, runner PID `1183550` and child PID `1184063` for exit, `job_record.json` and `diagnostics.json`. The TASL-7 proposer is `g5-add1-mlgym-titanic-server2b-20261202`, server PID `3589077`. Compute next seals the campaign attempt, runs the wave-2 audits and seals the node after the signed wave checks. MetaMaze, ETTh1 and Forest Cover follow serially. The Paper B HTCondor queue was empty in the recorded snapshot. Held job `760193` belongs to Paper A. [Compute round][compute]
- **T1 release blocked.** The published checklist has 11 candidate release bindings: seven retained main nodes and four addenda. Nine feed the primary train/dev release and two are descriptive 1GC siblings. Node 8 is a separately sealed exclusion with zero contribution to the label table. `local/20261130-10` waits for the admitted addenda seals, accepted P11 C15 assembly and release coverage, and the frozen tail-law amendment. The exact package then needs independent Tier E acceptance and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the gate and D.3b retain separate authorization conditions. A6 also requires a passing gate. D.3c and HPO-REF retain their own launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Paper C E2 waiting.** Attempt `20261201T1430Z-a02` awaits the author's signature, coordinator publication and a Compute window behind Paper B. The last report logs the idle preflight endpoint on Ada as PID `1611186`. [Author queue][author] · [Compute round][compute]

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Compute round 15 report | `a2604ccb0c4531a2adc94085a1d8479a8021d016ed236c912dc7acaee264142c` |
| Gate non-pass preview from this run | `8c141e15d2de5743e47f0f1e5e39090436a12126d4d31d336213785b86aff405` |
| Gate pass preview from this run | `2cbe5e8f555fa0229da64ded6d04a6d637430029e4e59a78079b4570cbbf53d8` |

**Decided alone.** Used isolated Git metadata in the assigned worktrees when the shared research `FETCH_HEAD` denied writes. Kept the pre-existing edits in place, including the older local claim sheet, and built the clean published manuscript. Job status comes from committed metadata. This round records status and build checks. No job was submitted and no sealed data was opened.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/STATE.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/881f83c6837b3ccc92cc720441159b5624e751c3/reports/20261202-15-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/b785cc991413dd2623f35d850320dd63d07aa483/reports/20261202-local-round-compute-881f83c6.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/AUTHOR.md#decision-needed-2-dec-sign-the-paper-c-e2-a02-launch-r1-paperc-e2-reissue-a
