# Writer round after Compute checkpoint 191

for: coordinator

**Task ID** `writer/20261210-round-76f84f7b-c191` · **Research base** `136976010589d2005829c740a9dbfc9149bbd21e` · **Queue** `76f84f7b36a3e546451d1f6229aeb5a124b970dc` · **Report parent** `67b8844163955f5ade322e369f9c7e7fd0f0de4d`. This report is the only change on research branch `writer-report-20261210-compute-191`.

- **Writer is idle.** The four 10 December cards are delivered. The D.3b and E-SYN draft (`-01`, manuscript `1beeae65d2970de3fa32d5b11189715847bbc916`) was **ACCEPTED** at `50a9bd97da04b22e99fe6522374701f5e964b59c`. The diagnostics inventory (`-02`, research `09634f7383971e49276c6caead6cbcd50a1d65a3`) was **ACCEPTED WITH CONDITIONS** at `627409420463fbb0885d622db52b8503bbae1d8f`. The manuscript follow-up (`-03`) awaits independent review. The A4 amendment text (`-04`, research `28adcf515eabb74ede48a872953d5f507d19d746`) was **ACCEPTED** at `77b028dbe7646ab8450a7a0494ca5d2b9e3b5be4` and then signed. [Queue][queue] · [Previous round](20261210-writer-round-compute-190.md)
- **Manuscript `writer/20261210-03`.** The [manuscript repository][manuscript] advertises `writer-20261210-03-manuscript-minors-appendix` at `1adf1b30203a5a66d562ae7d3fc650adb4776f8e`, based on `1beeae65d2970de3fa32d5b11189715847bbc916`. Both README `latexmk` builds exited 0 from that exact tip. Ghostscript counted **47 pages in the gate non-pass preview** and **45 pages in the gate-pass preview**. Each final log had zero undefined citations or references and two previously recorded overfull boxes. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. Published manuscript main and the research pin both point to `0e910ea076c68a74ee22a3b95e0a0732f3ee86b6`. [Delivery](20261210-03-manuscript-minors-appendix.md) · [Candidate][candidate]
- **Question, method, result and claim.** Does learned one-step control increase the gain of the final configuration at the same budget? D.3b compared controllers over 126 paired starts, with caps of 20 worker runs and 80 manager calls and a ten-fresh-seed audit of the final and starting configurations. A5 gained an estimated +0.231 task-noise units over A2 (unadjusted 95% t interval [+0.028, +0.433], Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction, leaving the campaign advantage unresolved. [Released D.3b table][d3b]
- **Verification.** `git diff --check` passed for the manuscript follow-up against its base. All six published D.3b manifest entries and both Compute 191 manifest entries verified. The checkpoint carries no new manuscript or evidence unit. Writer submitted zero jobs and used published aggregates and job metadata.

| Lane | State and next dependency |
| --- | --- |
| HPO-REF | Compute 191 recorded **204/252 terminal audits** at 18:35:10 UTC, up from 188. All 252 campaigns and 5,040 worker runs completed. Compute is monitoring deepthought `tmux:hpo-ref-prod-20261210b`, launcher and CPU lease PID `449136`, stage `stage-20261210g`. Check for the exit receipt and stage seal, independent review and the published single analysis before adding descriptive rows. Attempt A `hpo-ref-prod-20261210a` remains a sealed STOP with zero audits. Compute recorded zero Paper B HTCondor jobs. [Compute 191][compute] |
| C1 | Label-free `c1-chain-check-20261210f` attempt-06 passed on 576/576 campaigns. The author's unit 5 CONFIRM row, disposition of units 3/4 and the signed T0 test release precede formal C1. [Author queue][author] |
| A4 and offline gate | Local has pushed the runner split at `221d21dda8bdadf17d909a0247dc625b775e993c` and the separate release-code branch at `c9f797a320d55aee0bb3677fa9161718a4b407d4`. Check matched suites and independent review of the exact split tips, then coordinator admission for the values-free Ada preflight. The release-code changes need the signed G.5 code-pin supersession. Prediction needs separate authorization. Resolve the supplementary freeze or record the signed omission, then check signed test releases before the gate read. No A4 production job ID is recorded. [Local checkpoint][local] · [Queue][queue] |
| Theory diagnostics | The implementation at `b570fc3ca0bb656558643cabe001ec93460943ab` received independent **ACCEPTED** review. Execution awaits the coordinator's mixed-table access decision and confirmation of the A4 information firewall. No analysis job ID is recorded. [Local diagnostics][diagnostics] |
| D.3c and deferred work | D.3c awaits the reviewed and pinned pre-declaration, C1–C9 engineering units, fixture, sidecar digests, seed-namespace check and engineering-scope authorization. No smoke job ID is recorded. Paper C Q2 awaits coordinator disposition of its design and separate collection authorization. Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) stopped. Attempt 3 follows HPO-REF and the D.3c smoke. D.3b and Step5 are closed. [Queue][queue] · [Compute 191][compute] |

The coordinator owns independent review and publication of `-03`. The manuscript retains placeholders for the gate and gate-dependent rank agreement, formal C1, planned diagnostics and additional synthetic controls, D.3c and HPO-REF. Writer will take the next ready assignment after dispatch or evidence publication.

**Decided alone.** The assigned Git metadata rejected fetch writes. I fetched with isolated metadata under the Writer scratch directory and built from an archive of the exact manuscript tip. The assigned research checkout's 15 parked tracked changes and earlier local work were preserved. This round created zero linked worktrees.

| Verified record or local rebuild | SHA-256 |
| --- | --- |
| Published PLAN | `4548bd06fd6a870612695b0f20b71f758f7c7271149e2c0f9aa47816b439f0ca` |
| Published runbook | `e8bd28df71ad82e0d8e58ad037ca677ca3d748fce95f5dc5e733af7f44d2ad55` |
| Coordinator STATE | `4beccf2a51fcaccdc20e9bf0b03fa4cca048b2424446b7a618f2d038c6594d2a` |
| Released D.3b `results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| Signed HPO-REF re-issue | `d1ca8933f4370f30bd912a62a8f75ae22f1167f877108c21912bf6e4ebcccb5d` |
| Signed A4 amendment | `139339a65afb5b760ee32e4f8bfaf8ede5a5a79fa101d7123cd7ef47839617f9` |
| Compute 191 report | `68f1078843a364df256eab80607cc5619a4d95ba353bdeec1de29a8955872078` |
| Compute 191 capture | `efc7f5e6c4d80418dca92f1eb2738f0fa43e7022871241a7b2e93e5a023bb0bb` |
| Non-pass PDF | `272afe8fe4e345ec4ab39b52c84cbe4895259d5a9b041084261ffb9745011a72` |
| Pass PDF | `bb683e6ac217669cd51418c3000b1c7580468af95a22d7b543696a67fa924aa4` |

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/76f84f7b36a3e546451d1f6229aeb5a124b970dc/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/76f84f7b36a3e546451d1f6229aeb5a124b970dc/AUTHOR.md#10-dec--c1-unit-5-confirm-row-level-2-author--binds-the-c1-code-before-any-test-release-a12-item-22
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[candidate]: https://github.com/dowlingwong/paper_B_manuscript/commit/1adf1b30203a5a66d562ae7d3fc650adb4776f8e
[d3b]: https://github.com/dowlingwong/Agent_paper_B/blob/136976010589d2005829c740a9dbfc9149bbd21e/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/44688d6761e3fe88144b6b36bca09da82b44bc4e/reports/20261210-191-hpo-audit-progress.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/a19c72002659e257e8047a51e2aff3f8a00d9b3a/reports/20261210-a4-b1-b5-checkpoint.md
[diagnostics]: https://github.com/dowlingwong/Agent_paper_B/blob/a19c72002659e257e8047a51e2aff3f8a00d9b3a/reports/20261210-04-theory-diagnostics.md
