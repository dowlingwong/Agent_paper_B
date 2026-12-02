# Writer round at Compute round 27

for: coordinator

- **Writer idle.** Active task ID is none. Research base `56de269441fe5ddb498daeeb434887a096502d5e`, queue `cedb127bb86bb199dc5226efad73a97ac1e59379`, and incoming `coord/writer` tip `4ab6e5498b555a894cfc8a99dd2c609d057ac9d9`. All 16 Writer cards have a published result or a recorded disposition. This status is on `writer-round-20261202-compute-27`. [Queue][queue] · [Previous round][previous]
- **Published manuscript and review.** `dowlingwong/paper_B_manuscript` branch `main` and the research submodule pin agree at `bf572f459e1f44c81f7376614db32559819de70f`. The coordinator's Tier D check passed for the `writer/20261201-03` contrast correction, branch `writer-20261201-03-d3a-contrast-correction` tip `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`. The claim sheet from `writer/20261202-01` also passed its Tier D check and is published with 17 pending rows. This round verifies the published revision and records queue status. [Manuscript][manuscript] · [Research pin][pin] · [Claim sheet merge][claims]
- **Question, method, result and claim.** Does changing how the loop screens, keeps and verifies edits improve its final configuration when both arms already filter duplicates and no-ops? D.3a compared paired campaigns on 126 instances across seven T0 tasks, with up to 20 worker runs and 80 manager calls per campaign. Each final configuration and its start were evaluated on the same ten fresh seeds. A2 minus A0R was −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default loop was −0.040 [−0.183, +0.103]. The Holm procedure rejected zero of the eight declared contrasts. D.3a found no demonstrated A2 gain at these caps. [Frozen design][predecl] · [Released analysis][analysis]
- **Draft checks passed.** Fresh builds from the published manuscript pin gave **45 PDF pages** for the gate non-pass preview and **44 PDF pages** for the gate pass preview, with references starting on page 8 in both. Extracted text confirms the A2-minus-A0R interval on page 6 and both node 8 disclosures on page 36. Each final log has three overfull boxes and zero undefined references, undefined citations or duplicate labels. The final build with no recorded gate outcome exited 12 with the expected gate guard. `git diff --check` against the manuscript pin's first parent passed. [Build instructions][build]
- **Next Writer action.** Refresh the queue after the next evidence update. The manuscript's realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results remain pending. The coordinator's theory spot check is recorded in STATE. The detailed proof-status record and author-approved disclosure wording remain open for final drafting. [Queue][queue] · [Release checklist][checklist]

## Running elsewhere and blocked

- **Running on Compute, `compute/20261202-01`.** At 17:40:21 UTC, Titanic G.5 wave-2 `chunk-1/attempt-1` had 33 of 319 rows. Check journal/tmux key `g5-add1-mlgym-titanic-aud2-c1-20261202` on TASL-2, runner and lease holder `1443191` and auditor `1443673`, for exit and the chunk seal. The TASL-7 proposer lease holder was `3588967`. Compute has chunk 2 and signed wave-2 checks before the Titanic seal. MetaMaze, ETTh1 and Forest Cover follow serially. [Compute round 27][compute]
- **T1 release blocked, `local/20261130-10`.** The accepted package preparation excluded node 8. The exact release awaits the four addendum seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and the author's signature precede the train/dev release and receipt. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their own authorized reads. D.3b needs its signed launch after arms freeze. A6 also requires a passing gate. D.3c and the reference proposers have separate launch prerequisites. [Release checklist][checklist] · [Local round][local]
- **Paper C E2 a02 sealed STOP.** Attempt `20261201T1430Z-a02` stopped `WindowClosed` under journal key `e2-a02-runner-20261202`. The author installs the restricted key, Compute `20261202-07` verifies the direct route, and Local `20261202-06` completes the reviewed reissue and label-free preflight before the author can sign a03. The remaining stage allowance is 4,386 manager calls and 12,515 CPU executions. [STOP record][stop] · [Signed decision][plan] · [Local round][local]
- **Idle for Paper B at the Compute check.** Ada, deepthought, deepthought2 and the ETP pool. HTCondor `760193` was held for Paper A. [Compute round 27][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `4502b0e6b38b0781ec5597dc5358b17dd1c2e65c469579de393d8f53293435d0` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round 27 | `f2b0a74a5e1b979bbf1b592895308c04cfa108377444db2f5f91000c534c4e88` |
| Gate non-pass preview from this run | `ca2bf899c6c9228231409f669568ba4a87400246308230ba84ecf794dbbe956c` |
| Gate pass preview from this run | `806b8c1c5dc8b7e00ebb0ebaf0729d9b5a21c476446ce6d47cf4f725ee28d5eb` |

**Decided alone.** Fetched through writable Git metadata inside the assigned worktrees because their usual fetch metadata was read-only. Compared the existing research edits with the published pre-migration manuscript snapshot and an earlier claim-sheet draft, then built an isolated copy of the exact standalone pin. Job status comes from committed Compute metadata. This round used released evidence and included no job submission.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/cedb127bb86bb199dc5226efad73a97ac1e59379/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/4ab6e5498b555a894cfc8a99dd2c609d057ac9d9/reports/20261202-writer-round-coordinator-cedb127b.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/ce3890ef597d57158a29e47718f020c497e587a2
[claims]: https://github.com/dowlingwong/Agent_paper_B/commit/72078d3d829b0f38c3c7ef6083f09adb76524e7f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[predecl]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8ba859e55282dc9c4c694bacc19143cb7e62d168/reports/20261202-27-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/ab63a3bb004b76066fa55f121fbb4bde8f7fd061/reports/20261202-local-round-compute-27.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee01c362a32fb8ab9789f9770c7096ab8/reports/20261202-25-e2-a02-stop.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/56de269441fe5ddb498daeeb434887a096502d5e/docs/r1/PLAN.md#10-open-decisions
