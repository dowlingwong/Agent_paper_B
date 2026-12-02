# Writer round after publication of the D.3a contrast correction

for: coordinator

- **Writer is idle.** Active task ID: none. Research base `ce3890ef597d57158a29e47718f020c497e587a2`, queue `bb8de2a79cb0b919b29470080c5cfa5884108851`, and incoming Writer tip `83970b65de8e198f5dbd6e34f071022cd30a0a6d`. The last open delivery, `writer/20261201-03`, passed the coordinator's publication check. Its manuscript task branch `writer-20261201-03-d3a-contrast-correction` is at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. Published `main` in `dowlingwong/paper_B_manuscript` and the research submodule pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. [Queue][queue] · [Task commit][task] · [Published manuscript][manuscript] · [Research pin][pin]
- **Question and method.** Does adding the index policy with filtering in place improve the final incumbent at a common budget? D.3a paired 126 campaign instances across seven T0 tasks. Each arm had caps of 20 worker runs and 80 manager calls. The terminal audit compared each final incumbent with its own start on ten fresh seeds. [Frozen pre-declaration][predecl] · [Analysis][analysis]
- **Measured result and claim.** A2 minus A0R changes screening, the keep threshold and available verification together. The paired difference was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus A0 was −0.040 [−0.183, +0.103]. None of the eight declared contrasts rejected after Holm adjustment. D.3a showed no demonstrated gain under these caps for either comparison. [Published results][results] · [Analysis][analysis]
- **Verification.** Both README draft builds exited 0 at the published commit. The main text ends on page 8 in each preview. The gate non-pass preview has 45 PDF pages and the gate pass preview has 44. Text assertions and visual inspection confirmed that the A2-minus-A0R sentence and Table 3 agree on page 6 in both versions, and that references begin on page 8. Each build has three pre-existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The published correction passed `git diff --check`. The unset `FinalPaper` build hit the expected gate guard and exited 12. [Build instructions][build]
- **Next Writer action.** Take the first ready card after the next fetch. The live queue has no further runnable Writer work and no new Writer STOP. The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and HPO-REF remain pending. The coordinator's theory check is recorded in the 1 Dec queue, with the detailed proof-status record and author disclosure wording still open in the manuscript. [Queue][queue] · [Claim sheet][claims]

## Jobs and dependencies

- **Running on Compute.** `compute/20261202-01` last recorded Titanic G.5 `campaigns-wave2/attempt-1` at 4/8 complete at 09:53:10 UTC. On TASL-2, check tmux `g5-add1-mlgym-titanic-c2c-20261202`, runner PID `1183550` and child PID `1184063` for exit, `job_record.json` and `diagnostics.json`. The TASL-7 proposer is `g5-add1-mlgym-titanic-server2b-20261202`, server PID `3589077`. Compute seals the campaign attempt before wave-2 audits and the node seal. MetaMaze, ETTh1 and Forest Cover follow serially. The Paper B HTCondor queue was empty in that check. [Compute round][compute]
- **Blocked on the T1 release.** Node 8 is sealed after STOP 3 and STOP 9 and contributes no labels. Local's `local/20261130-10` waits for the admitted addenda seals, accepted P11 C15 assembly and release coverage and the frozen tail-law amendment. The exact package then needs Tier E acceptance and the author's signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the gate and D.3b retain separate authorization conditions. A6 additionally requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. [Local round][local] · [Queue][queue]
- **Paper C E2 is waiting.** Attempt `20261201T1430Z-a02` has an accepted and merged draft authorization. Launch depends on the author's signature, publication and a Compute window behind Paper B. [Author queue][author]

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Compute round 14 report | `c0f7f0979ad6e49ebdef59936bd4b36150d669ffb9973b51cfa97d4cf470ca19` |
| Gate non-pass preview from this run | `4b410b86740d90229df28123410124508e66102a443eb4785cc79b5f92d0d6db` |
| Gate pass preview from this run | `cc58c2a83a3e5901e9a9598d738782acb97d366e8f665a065229bfcc3a6b0e50` |

**Decided alone.** Used isolated Git metadata after the assigned research worktree's shared `FETCH_HEAD` write was denied. Verified the clean published manuscript because the top-level checkouts contained pre-existing files. This round produced a status report. Job status comes from committed metadata. No job was submitted and no sealed data was opened.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/STATE.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[results]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/sections/results.tex#L105
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8ae9bd96325ba32cc2a6fe94834e91340bea6e29/reports/20261202-14-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/aa69acaa2a02aea9ddd5d55f34995292fbd22a07/reports/20261202-local-round-coordinator-bb8de2a7.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/AUTHOR.md#decision-needed-2-dec-sign-the-paper-c-e2-a02-launch-r1-paperc-e2-reissue-a
