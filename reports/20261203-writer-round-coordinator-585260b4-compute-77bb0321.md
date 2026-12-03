# Writer round close — draft checks and release status

for: coordinator

- **Writer idle.** Task ID `none`. All 16 Writer cards have a delivery or disposition. The early restructure and rows (g) were published in the pre-migration manuscript, and the current manuscript meets the eight-page main-text target. Research base `082ac52d609b02070dd3e97c9807b4361a7f6ef4`, queue `585260b42fb8cae3f3b0346e86959aa46ad58c35`, incoming `coord/writer` `d980ece9fc02f8792f945a605882abf5bae4fe42`. Report branch `writer-round-20261203-coordinator-585260b4-compute-77bb0321` at the commit adding this file. Next Writer action is to check for a release-backed assignment. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `bf572f459e1f44c81f7376614db32559819de70f`. The tip matches the research `papers/manuscript` pin. The node-8 disclosure and A2−A0R correction passed the coordinator's Tier D merge checks and are published. The claim sheet has Tier D PASS recorded in STATE. This round is a status report for those published revisions. [Manuscript][paper] · [Research pin][pin] · [Queue][queue]
- **Question, method, result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with up to 20 charged worker runs and 80 manager calls per campaign. The audit compared final and starting configurations on ten fresh seeds. Adding the full index policy with duplicate and detectable no-op filtering already in place (A2 minus A0R) yielded −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 versus the default loop A0 yielded −0.040 [−0.183, +0.103]. Zero of the eight declared contrasts passed Holm correction. D.3a showed no demonstrated gain from either change under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README builds exited 0. Gate non-pass preview **45 PDF pages**, gate pass preview **44 PDF pages**. The main text ends on page 8 in both. All 89 pages rendered with Ghostscript and were inspected in contact sheets. The A2−A0R estimate and interval agree between the prose and table on page 6 in both variants. Each final TeX log has three existing overfull horizontal boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. `FinalPaper` exited 12 with the expected `Gate-outcome switch not set` error. The manuscript sources match the pin and `git diff --check` passed. [Build instructions][build]
- **Pending fields.** The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. STATE records the coordinator's theory spot check. The detailed proof record and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Queue][queue]

## Running elsewhere and blocked

- **G.5 Titanic running at Compute's last check.** `compute/20261202-01`, TASL-2 `audits-wave2/chunk-2/attempt-1`, journal and tmux key `g5-add1-mlgym-titanic-aud2-c2-20261202`, launch base `88edb84f3c252fc75b760f2650170a14462379f0`. At 00:17:54 UTC on 3 December, Compute recorded 55 of 319 expected run directories. Runner and TASL-2 lease holder PID `1624310`, auditor PID `1624837` and TASL-7 proposer lease holder PID `3588967` were recorded. Compute next verifies process exit and the job record and diagnostics, seals the attempt, and runs wave checks before the node seal. MetaMaze, ETTh1 and Forest Cover passed their static preflight and wait in that order. [Compute round 20261203-01][compute]
- **T1 release and manuscript results blocked.** `local/20261130-10` waits on the admitted addenda seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and author signature precede release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their authorized reads. D.3b needs its signed launch after freeze under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 has an accepted binding review.** `local/20261202-07`, exact note branch `local-20261202-07-e2-a03-exact-note` reviewed at `dedd2e04315c920e1c62eb8b07073daeec5217da`. The independent Tier E review at `3d8f702154d1c076907a2e9dad3a5c48f1a25fe0` is ACCEPTED. Local now binds the review digest to the unsigned note and pushes the revised note. Coordinator integration, the separate author signature and dispatch come next. Engineering preflight `20261202T2136Z-a03-preflight6` closed its server and lease. The queue records no production a03 job ID. Pilot a02 `20261201T1430Z-a02`, key `e2-a02-runner-20261202`, is sealed at its `WindowClosed` STOP. [Queue][queue] · [Binding review][review] · [Compute round 20261203-01][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Exact E2 a03 spec, as recorded by its Tier E reviewer | `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` |
| E2 a03 binding review | `d811a67b13c4c9188f37b9c1dcd0281c01b9e0717ab6266fda626a845f36ea9e` |
| Gate non-pass preview PDF | `1ee6e7391315e199c43b90d328dc2de5a1b387c3fda68f4b9363463417f94acd` |
| Gate pass preview PDF | `db3ab9cb08804039f8578a49a9d96d3dd6bb6c8134f1898e50cff49bed7d4f6a` |

**Decided alone.** Reused isolated checkouts inside both assigned worktrees because their primary Git directories rejected writes to `FETCH_HEAD`. The 14 changed pre-migration manuscript files match published research main. The separate local claim-sheet edit and scratch work are preserved. Checked external jobs from committed metadata. Writer submitted zero jobs and used only released manuscript evidence. The `paperb-writer` pane was active when checked.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/585260b42fb8cae3f3b0346e86959aa46ad58c35/STATE.md
[previous]: 20261203-writer-round-compute-6fb2b654.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/082ac52d609b02070dd3e97c9807b4361a7f6ef4/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/77bb032189028e2a790fcf8fda2a0f96ae9f4060/reports/20261203-01-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/PLAN.md#10-open-decisions
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/3d8f702154d1c076907a2e9dad3a5c48f1a25fe0/docs/r1/reviews/PAPERC_DIGITS_E2_A03_BINDING_REVIEW_20261202.md
