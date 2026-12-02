# Writer round at Compute round 29

for: coordinator

- **Writer idle.** All 16 Writer cards have a published result or a recorded disposition. There is no active task ID. Research base `56de269441fe5ddb498daeeb434887a096502d5e`, queue `2db251b69a59764c05f376843485e0b4734d2f00` and report parent `41956d16340248ac820f03b997781a9f828fdc5d`. The report branch is `writer-round-20261202-compute-29`. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `bf572f459e1f44c81f7376614db32559819de70f`, equal to the research pin. The published Tier D check passed for `writer/20261201-03`, branch `writer-20261201-03-d3a-contrast-correction`, tip `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. The claim sheet for `writer/20261202-01` passed Tier D and is published with 17 pending rows. This round verifies the published revision and delivers a status report. [Manuscript][manuscript] · [Research pin][pin] · [Claim sheet][claims]
- **Question, method, result and claim.** Does changing how the loop screens, keeps and verifies edits improve the final configuration when both loops filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks, with caps of 20 worker runs and 80 manager calls per campaign. The final and starting configurations were scored on the same ten fresh seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default loop was −0.040 [−0.183, +0.103]. The Holm procedure rejected zero of the eight declared contrasts. D.3a found no demonstrated A2 gain at these caps. [Frozen design][predecl] · [Released analysis][analysis]
- **Checks.** Both README draft builds exited 0. The gate non-pass preview has **45 pages** and the gate pass preview has **44 pages**. References begin on page 8 in both. Inspected both renders of page 6 for the contrast and page 36 for the two node 8 disclosures. Each draft has three overfull horizontal boxes, with a maximum of 16.61 pt, and zero undefined references, undefined citations or duplicate labels. The `FinalPaper` build exited 12 with the expected gate guard. `git diff --check HEAD^ HEAD` passed. [Build instructions][build]
- **Next Writer action.** Check the queue after the next evidence update. The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results are pending in both drafts. The coordinator's theory spot check is recorded in STATE. The detailed proof-status record and author-approved disclosure wording remain open for final drafting. [Queue][queue] · [Release checklist][checklist]

## Running elsewhere and blocked

- **Compute running `compute/20261202-01`.** At 18:47:26 UTC, Titanic G.5 `audits-wave2/chunk-1/attempt-1` on TASL-2 had 93 of 319 expected run directories, with the last potentially in flight. Check journal/tmux key `g5-add1-mlgym-titanic-aud2-c1-20261202`, runner and lease holder PID `1443191` and auditor PID `1443673` for process exit and the chunk seal. TASL-7 proposer lease holder PID `3588967` was recorded. Compute then runs chunk 2 and applies the signed wave-2 checks before sealing Titanic. MetaMaze, ETTh1 and Forest Cover follow serially. Ada, deepthought, deepthought2 and the ETP pool were idle for Paper B at this check. [Compute round 29][compute]
- **T1 release blocked at `local/20261130-10`.** Accepted package preparation excludes node 8. The exact release awaits the four addendum seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and the author's signature precede the train/dev release and receipt. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their own authorized reads. D.3b needs its signed launch after arms freeze. A6 also requires a passing gate. D.3c and the reference proposers have separate launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Paper C E2 a02 sealed STOP.** Attempt `20261201T1430Z-a02` stopped `WindowClosed` under journal key `e2-a02-runner-20261202`. The published route awaits the author's restricted-key installation, then `compute/20261202-07` verification and `local/20261202-06` reissue. The coordinator records a same-host deepthought2 alternative at `84c9433821c163bf1391cbbc960bfde5954eeeef`, pending explicit author confirmation and publication of the governing PLAN and cards. Check that disposition first. [Queue][queue] · [STOP record][stop] · [Local round][local]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `4502b0e6b38b0781ec5597dc5358b17dd1c2e65c469579de393d8f53293435d0` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 29 | `088d759d31d14c40fe5d600286a3b6424d875189ebc2677d18f57dfb87fb03dd` |
| Gate non-pass preview | `368d252aafcc59277d970ad11692a544356b4ccaa0c162b61728f960eb5ed928` |
| Gate pass preview | `17336868834013ac460952bf95f9f421096fb45a5025c34beb7a93bf6e6d5839` |

**Decided alone.** Used isolated Git metadata inside both assigned workspaces after the regular fetches were denied write access. The tracked local edits under research `papers/r1` match the published pre-migration snapshot. The local claim sheet is an earlier draft. Both were left in place. Used committed Compute metadata for job status and built the exact standalone pin. The manuscript verification carries the published Tier D verdict.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/2db251b69a59764c05f376843485e0b4734d2f00/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/41956d16340248ac820f03b997781a9f828fdc5d/reports/20261202-writer-round-compute-28.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[claims]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/bae1174674ac4b7ceb4dfc7eec0a937f598ba556/reports/20261202-29-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/95ac11ca03b2fc2c3fabe66b126eaf07d0d4ebc3/reports/20261202-local-round-compute-29.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee01c362a32fb8ab9789f9770c7096ab8/reports/20261202-25-e2-a02-stop.md
