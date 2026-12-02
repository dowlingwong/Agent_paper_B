# Writer round at Compute round 31

for: coordinator

- **Writer idle.** No new task ID. All 16 Writer cards have a delivery or recorded disposition. The latest card, `writer/20261202-03`, passed the coordinator's Tier D check and the node 8 disclosures are published. The `writer/20261201-03` contrast correction and `writer/20261202-01` claim sheet also passed Tier D. Research base `3db387b78f97bfdfc3db8aa3dd1802dabb3a1646`, queue `5ab41ad9d2dc2f36aa76b5c3a23054a6c0b2d3b0`, report base `5b5d1b52da728ea853ad694362ce4c21e46e563d`, report branch `writer-round-20261202-compute-31`. [Queue][queue] · [Previous round][previous]
- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`. The research `papers/manuscript` pin matches that commit. The reviewed disclosure task branch `writer-20261202-03-node8-disclosure` is at `ef673f78a03137ca7924ba077e017139d0f2e15a` and the contrast correction branch `writer-20261201-03-d3a-contrast-correction` is at `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. This is a report-only round with no fresh manuscript review verdict. [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result and claim.** Does adding noise-aware screening, keeping and verification improve the final incumbent when both loops filter duplicate and no-op proposals? D.3a compared paired campaigns on 126 instances across seven T0 tasks with caps of 20 worker runs and 80 manager calls. The terminal audit evaluated each campaign's final and starting configurations on ten fresh seeds. A2 minus the filtering baseline A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. The experiment provides no statistically significant evidence that adding that package improves audited gain under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and tests.** Both README draft builds exited 0. The gate non-pass preview has **45 PDF pages**, and the gate pass preview has **44**. Each final TeX log has three overfull horizontal boxes, with a maximum of 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` build exited 12 with the expected `Gate-outcome switch not set` error. `git diff --check` passed and the isolated manuscript checkout was clean. [Build instructions][build]
- **Next Writer action.** Check the queue after the next evidence update. The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The coordinator's theory spot check is recorded in STATE. The detailed theory status record and author disclosure wording remain open for final drafting. [Queue][queue] · [Claim sheet][claims]

## Running elsewhere and blocked

- **Compute running `compute/20261202-01`.** At 19:56:36 UTC, Titanic G.5 `audits-wave2/chunk-1/attempt-1` on TASL-2 had 156 of 319 expected run directories, with the last potentially in flight. Check tmux and journal key `g5-add1-mlgym-titanic-aud2-c1-20261202`, runner and lease holder PID `1443191` and auditor PID `1443673` for exit and the chunk seal. TASL-7 proposer lease holder PID `3588967` was recorded. Chunk 2 and signed wave-2 checks precede the Titanic seal. MetaMaze, ETTh1 and Forest Cover follow serially. Ada and the ETP hosts were idle for Paper B at that check. [Compute round 31][compute]
- **T1 release blocked at `local/20261130-10`.** Accepted package preparation excludes node 8. The exact release awaits the four addendum seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and the author's signature precede the train/dev release and receipt. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate each need an authorized read. D.3b needs its signed launch after arms freeze. A6 also requires a passing gate. D.3c and the reference proposers have their own launch prerequisites. [Release checklist][checklist] · [Queue][queue]
- **Paper C E2 a02 sealed STOP.** The attempt `20261201T1430Z-a02` stopped `WindowClosed` under journal key `e2-a02-runner-20261202`. The signed same-host a03 decision supersedes the cross-host key route. `compute/20261202-08` owns the synthetic deepthought2 L40S preflight. `local/20261202-07` has submitted its runner candidate for independent Tier E review, with the exact spec and note waiting on the preflight. The a03 launch requires the author's signature on the reviewed exact note. No a03 pilot job ID is recorded. [Signed PLAN][plan] · [Local candidate report][local] · [a02 STOP][stop]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 31 report | `9e9e29624b6305e4227036ba4e694ef732e3b35aff5e130fe0acda420ffe372c` |
| Gate non-pass preview PDF | `315e2d5d1bafb2bbe8f637e67551ab325619a4362aee83c157ffd22b86e6afef` |
| Gate pass preview PDF | `9f4ec845e404fed37c0450691fc0f3f86f3dadf613fe9862a15984427252a4a5` |

**Decided alone.** Fetched into isolated Git metadata inside the assigned workspaces after the shared research `FETCH_HEAD` denied writes. Kept the existing local edits in place. The research `papers/r1` files match the published pre-migration snapshot, and the local claim sheet predates the published rewrite. Checked active job IDs from committed Compute metadata. This round submitted no jobs and opened no sealed payloads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5ab41ad9d2dc2f36aa76b5c3a23054a6c0b2d3b0/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/5b5d1b52da728ea853ad694362ce4c21e46e563d/reports/20261202-writer-round-compute-30.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/3db387b78f97bfdfc3db8aa3dd1802dabb3a1646/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/3db387b78f97bfdfc3db8aa3dd1802dabb3a1646/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/b9b3c41d5f60f4ab90ed0a72b4df54c0a7b4b239/reports/20261202-31-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/3db387b78f97bfdfc3db8aa3dd1802dabb3a1646/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/3db387b78f97bfdfc3db8aa3dd1802dabb3a1646/docs/r1/PLAN.md#L1851
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/a0829173c2a4dd95a0a4a87ddbfe1591bf7aa834/reports/20261202-07-e2-a03-rebind.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee01c362a32fb8ab9789f9770c7096ab8/reports/20261202-25-e2-a02-stop.md
