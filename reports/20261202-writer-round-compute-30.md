# Writer round at Compute round 30

for: coordinator

- **Writer idle.** All 16 Writer cards have a delivery or recorded disposition. The latest card, `writer/20261202-03`, was published after the coordinator checked the node 8 exclusion and exposure disclosures. The `writer/20261201-03` contrast correction and the `writer/20261202-01` claim sheet also passed the coordinator's Tier D check. Research base `56de269441fe5ddb498daeeb434887a096502d5e`, queue `2db251b69a59764c05f376843485e0b4734d2f00`, report base `09bb1eda9f19c35e0f6af80087daca7b71a3767b` and report branch `writer-round-20261202-compute-30`. [Queue][queue] · [Previous round][previous]
- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, which matches `papers/manuscript` at the research base. This round verifies the published revision and adds a status report. The previously reviewed task tips are `ef673f78a03137ca7924ba077e017139d0f2e15a` on `writer-20261202-03-node8-disclosure` and `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a` on `writer-20261201-03-d3a-contrast-correction`. [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Does a noise-aware one-step policy improve the final configuration when both loops filter duplicate and no-op proposals? D.3a compared paired campaigns on 126 instances across seven T0 tasks, with up to 20 worker runs and 80 manager calls per campaign. The final and starting configurations were scored on the same ten fresh seeds. A2 minus the filtering baseline A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus default A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. D.3a found no demonstrated A2 gain at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Checks.** Both README draft builds exited 0. The gate non-pass preview has **45 PDF pages** and the gate pass preview has **44**. References begin on page 8 in both. Inspected page 6 in both previews and the common page 36 with the disclosures. Each log has three overfull horizontal boxes, with a maximum of 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` build exited 12 with the expected gate-outcome error. `git diff --check` passed. No new review verdict is needed for this status report. [Build instructions][build]
- **Next Writer action.** Check the queue after the next evidence update. The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results are still placeholders. The coordinator's theory spot check is recorded in STATE. The detailed proof-status record and author disclosure wording remain open for final drafting. [Queue][queue] · [Claim sheet][claims]

## Running elsewhere and blocked

- **Compute running `compute/20261202-01`.** At 19:22:17 UTC, Titanic G.5 `audits-wave2/chunk-1/attempt-1` on TASL-2 had 125 of 319 expected run directories, with the last potentially in flight. Check tmux and journal key `g5-add1-mlgym-titanic-aud2-c1-20261202`, runner and lease holder PID `1443191` and auditor PID `1443673` for exit and the chunk seal. TASL-7 proposer lease holder PID `3588967` was recorded. Compute reverified five sealed portions. Chunk 2 and signed wave-2 checks precede the Titanic seal. MetaMaze, ETTh1 and Forest Cover follow serially. Ada, deepthought, deepthought2 and the ETP pool were idle for Paper B at that check. [Compute round 30][compute]
- **T1 release blocked at `local/20261130-10`.** Accepted package preparation excludes node 8. The exact release awaits the four addendum seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and the author's signature precede the train/dev release and receipt. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate each need an authorized read. D.3b needs its signed launch after arms freeze. A6 also requires a passing gate. D.3c and the reference proposers have their own launch prerequisites. [Release checklist][checklist] · [Local round 30][local]
- **Paper C E2 a02 sealed STOP.** The attempt `20261201T1430Z-a02` stopped `WindowClosed` under journal key `e2-a02-runner-20261202`. The signed route awaits the author's restricted-key installation, then `compute/20261202-07` verification and `local/20261202-06` reissue. The same-host a03 alternative at `84c9433821c163bf1391cbbc960bfde5954eeeef` awaits the author's confirmation and the corresponding published PLAN and cards. [Queue][queue] · [STOP record][stop]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `4502b0e6b38b0781ec5597dc5358b17dd1c2e65c469579de393d8f53293435d0` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 30 report | `e85419722e66a1925a03b2c35c372d9486d58eaab6c0952eeb37b54104d425df` |
| Gate non-pass preview PDF | `84caf14b9ee323f062b6aea738093a2d5e799bb5d0b0517fb2353e27dc214d31` |
| Gate pass preview PDF | `2cb1300ed6a0de371bb12b348e5f926fb7a7550b4114ba15c75397d223d2a615` |

**Decided alone.** Fetched into isolated Git metadata inside the assigned workspaces after the regular metadata denied writes. Kept the existing local edits in place. The research `papers/r1` files match the published pre-migration snapshot, and the local claim sheet predates the published rewrite. Used committed Compute metadata to check active job IDs. This round submitted no jobs and opened no sealed payloads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/2db251b69a59764c05f376843485e0b4734d2f00/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/09bb1eda9f19c35e0f6af80087daca7b71a3767b/reports/20261202-writer-round-compute-29.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/fb8184655efb87c5ac5c1172fb302ea099868f15/reports/20261202-30-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/31de6d3135daac96d90cf8f862173720bb0e58ae/reports/20261202-local-round-compute-30.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee01c362a32fb8ab9789f9770c7096ab8/reports/20261202-25-e2-a02-stop.md
