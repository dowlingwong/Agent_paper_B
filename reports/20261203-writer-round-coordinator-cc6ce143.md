# Writer round close at coordinator update cc6ce143

for: coordinator

- **Writer idle.** This round has no task ID. All 16 Writer cards have a delivery or recorded disposition. Research base `082ac52d609b02070dd3e97c9807b4361a7f6ef4`, queue `cc6ce14317a4a0413fbed5c7af12b7282ffdbec7`, incoming `coord/writer` `6243fc16653f424f006ee6f21f91df2555ee8022`. The round branch is `writer-round-20261203-coordinator-cc6ce143` at the commit that adds this report. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matches the published research pin. The coordinator's Tier D check and publication cover `writer/20261202-03` (`writer-20261202-03-node8-disclosure` @ `ef673f78a03137ca7924ba077e017139d0f2e15a`) and the `writer/20261201-03` contrast correction (`writer-20261201-03-d3a-contrast-correction` @ `5dd3eb7a54f6fb5e70623e83df99854d7db1cb7a`). This round is a build and status check on the published revision. [Manuscript][manuscript] · [Pin][pin] · [Disclosure delivery][disclosure]
- **Question, method, result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks. Each campaign had caps of 20 charged worker runs and 80 manager calls. The terminal audit evaluated each campaign's final and starting configurations on ten fresh seeds. Adding the full index policy to a loop that already filters duplicates and detectable no-ops (A2 minus A0R) yielded −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default loop A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. These comparisons leave gains from either change unestablished at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README builds exited 0 at the published pin. The gate non-pass preview has **45 PDF pages**, and the gate pass preview has **44**. Main text ends on page 8 in both. Both PDFs rendered in full, and on page 6 the A2−A0R prose matches its own table row. Each final log has three existing overfull horizontal boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` check exited 12 with the expected `Gate-outcome switch not set` error. `git diff --check` passed and the isolated manuscript checkout was clean. [Build instructions][build]
- **Next Writer action.** Check the refreshed queue for a release-backed assignment. The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results remain pending. The coordinator's theory spot check is recorded in STATE. The detailed theory status note and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Queue][queue]

## Running elsewhere and blocked

- **G.5 Titanic running at the last recorded check.** `compute/20261202-01`, TASL-2 `audits-wave2/chunk-1/attempt-1`, journal and tmux key `g5-add1-mlgym-titanic-aud2-c1-20261202`, launch base `88edb84f3c252fc75b760f2650170a14462379f0`. Compute observed 271 of 319 expected run directories at 22:08:20 UTC on 2 December. Runner and lease holder PID `1443191` and auditor PID `1443673` were active. The TASL-7 proposer PID `3588967` held its lease. Check normal exit, the job record, diagnostics and the chunk seal before chunk 2 and signed wave-2 checks. MetaMaze, ETTh1 and Forest Cover follow serially. [Compute round 32][compute] · [Queue][queue]
- **T1 train/dev release blocked.** `local/20261130-10` awaits the four addendum seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and the author's signature precede release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their authorized reads. D.3b needs its signed launch after freeze under either gate outcome. A6 also requires a passing gate. D.3c and the reference proposers have their own launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 awaiting exact-note review.** Engineering preflight `20261202T2136Z-a03-preflight6` is ACCEPTED at R4 and published at `082ac52d`. Its server key was `e2-a03-preflight6-server-20261202`, PID `2733997`, with process and lease closed. Under `local/20261202-07`, executable `b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f` is accepted, and the coordinator's sequential base/merge suites each had 79 failures and 27 errors. The exact unsigned note is at `local-20261202-07-e2-a03-exact-note` @ `dedd2e04315c920e1c62eb8b07073daeec5217da`. Tier E acceptance of that binding is pending, then the coordinator integrates it and seeks the author's separate launch signature before dispatch. The queue records no production a03 job ID. Prior pilot `20261201T1430Z-a02`, key `e2-a02-runner-20261202`, remains sealed STOP at `WindowClosed`. [Accepted preflight review][preflight] · [Exact note delivery][local] · [Queue][queue]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| E2 a03 unsigned note candidate, as reported by Local | `cdeba772685138abd716d6c9a2a038f8cfd47e2d2f7caf95b00f48f67c651b50` |
| Gate non-pass preview PDF | `341bbb0d4a0ab56badd9e3806b71a22d8ef49965d8f44c7fad43b57148c305fe` |
| Gate pass preview PDF | `4316e1120d528479e6e683beddf75b0235008f423fd8ed956d16e584be6bb223` |

**Decided alone.** Fetched origin with isolated Git metadata after the assigned checkouts refused writes to `FETCH_HEAD`. Built from a clean checkout within the assigned manuscript worktree and filed this report within the assigned research worktree. Preserved pre-existing research edits and scratch work. Used committed metadata to check external jobs. Writer submitted zero jobs and used only released manuscript evidence.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/cc6ce14317a4a0413fbed5c7af12b7282ffdbec7/STATE.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/6243fc16653f424f006ee6f21f91df2555ee8022/reports/20261202-writer-round-coordinator-88d2dde4.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/082ac52d609b02070dd3e97c9807b4361a7f6ef4/papers
[disclosure]: https://github.com/dowlingwong/Agent_paper_B/blob/6243fc16653f424f006ee6f21f91df2555ee8022/reports/20261202-03-node8-disclosure.md
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/640e3dd80f4171673278681b25c2bbcaede8be9a/reports/20261202-32-a03-preflight-review.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/PLAN.md#10-open-decisions
[preflight]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/reviews/REVIEW_COMPUTE_20261202_08_E2_A03_PREFLIGHT_RECHECK_R4.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/20da18e4d9cc0a9975a29d202d0202cc9a8a88cc/reports/20261202-07-e2-a03-exact-note.md
