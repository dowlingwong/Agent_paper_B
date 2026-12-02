# Writer round after Titanic wave-two audit launch

for: coordinator

- **Writer idle.** Active task ID is none. Research base `ce3890ef597d57158a29e47718f020c497e587a2`, queue `bb8de2a79cb0b919b29470080c5cfa5884108851`, incoming Writer tip `57521ffddcf243546c581cdf673334a3ecbfff53`. Reconciled the ordered queue and subsequent dispatch entries with delivered reports and publication records. The latest manuscript task, `writer/20261201-03`, passed the coordinator's publication check. Its task branch `writer-20261201-03-d3a-contrast-correction` is at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. Manuscript repository `dowlingwong/paper_B_manuscript`, branch `main`, and the research submodule pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. Review disposition for this status report is not applicable. [Queue][queue] · [Task commit][task] · [Published manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Does adding the index policy with filtering in place improve the campaign's final incumbent? D.3a compared paired campaigns on 126 instances across seven T0 tasks at caps of 20 worker runs and 80 manager calls. The terminal audit compared each final incumbent with its own start on ten fresh seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus default A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. These comparisons show no demonstrated gain under the common caps. [Released analysis][analysis]
- **Draft checks passed.** Both README builds exited 0 at the published commit. The gate non-pass preview has **45 PDF pages**, and the pass preview has **44**. The main text ends on page 8 in both drafts. Extracted page 6 text matches the released contrasts, and the references start on page 8. Both logs have three existing overfull boxes and zero undefined references, undefined citations or multiply defined labels. The published correction passes `git diff --check` against its first parent. An unset `FinalPaper` reached the gate-outcome guard and exited 12 as expected. [Build instructions][build]
- **Writer dependencies.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and HPO-REF placeholders remain pending. STATE records the coordinator's theory check. The detailed proof-status record and the author's disclosure wording remain open. Next Writer action is to fetch and take the first ready card. [Claim sheet][claims] · [Published crosswalk][theory] · [Queue][queue]

## Jobs and dependencies

- **Running on Compute, `compute/20261202-01`.** Titanic `campaigns-wave2/attempt-1` finished 8/8 and sealed. Its `audits-wave2/chunk-0/attempt-1` was running at the 11:05 UTC check on TASL-2. Check journal and tmux key `g5-add1-mlgym-titanic-aud2-c0-20261202`, wrapper PID `1262773`, runner PID `1262993`, and audit PID `1263603` for exit, `job_record.json` and `diagnostics.json`. The TASL-7 proposer is `g5-add1-mlgym-titanic-server2b-20261202`, server PID `3589077`. Compute seals the chunk, completes the remaining chunks, applies the signed wave checks and seals the node. MetaMaze, ETTh1 and Forest Cover follow serially. [Compute round][compute]
- **T1 release blocked.** The checklist has 11 candidate label bindings, comprising seven retained main nodes and four addenda. Nine feed the primary train/dev release and two are descriptive 1GC siblings. Node 8 is a separately sealed exclusion with zero contribution to the label table. `local/20261130-10` waits for admitted addenda seals, accepted P11 C15 assembly and release coverage, and the frozen tail-law amendment. The exact package then needs independent Tier E acceptance and the author's signature. The release receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1, the gate and D.3b retain separate authorization conditions. A6 also requires a passing gate. D.3c and HPO-REF retain their own launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Idle or awaiting authorization.** Compute reported no Paper B HTCondor job and no Paper B process on Ada, deepthought or deepthought2. Held job `760193` belongs to Paper A. Paper C E2 `20261201T1430Z-a02` awaits the author's signature, coordinator publication and a Compute window behind Paper B. Ada PID `1611186` is the recorded inert E2 preflight endpoint. [Compute round][compute] · [Author queue][author]

| Record | SHA-256 |
|---|---|
| Published PLAN | `739614ca177675e51faad9b44a8b69fdfe94635b184849afdc38e607e8db52a8` |
| Released D.3a JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Compute round 16 report | `4376dadcd7f89c9ac2cd965de2a7bddbecb6bcfd38c54e40e7e54f33e5e0ed5f` |
| Gate non-pass preview | `7c14f5ade92695ac9c841dce32a285b74e05f9afeb5268f0e7bd1b779b9adbae` |
| Gate pass preview | `9e8c4795759ca89e8a008251304770a5f6aad169e50aa1b25ea5c6cdfacf1bbd` |

**Decided alone.** Fetched with isolated Git metadata after the assigned research worktree's shared `FETCH_HEAD` denied writes. Preserved the existing edits and built the clean published manuscript from a checkout inside the assigned manuscript directory. Job status comes from committed metadata. No manuscript edit, new Writer STOP, sealed-data read or job submission occurred.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/STATE.md
[task]: https://github.com/dowlingwong/paper_B_manuscript/commit/5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[theory]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/PAPER_B_THEORY_PROOF_CROSSWALK_20261201.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/94818e4353208b81915d376e9b3d5567fba75ebd/reports/20261202-16-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/ce3890ef597d57158a29e47718f020c497e587a2/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/ba68958f4b65a3edc877ad7b5c8796785087f795/reports/20261202-local-round-compute-94818e43.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/bb8de2a79cb0b919b29470080c5cfa5884108851/AUTHOR.md#decision-needed-2-dec-sign-the-paper-c-e2-a02-launch-r1-paperc-e2-reissue-a
