# Writer round close — Titanic wave-2 chunk 2 progress

for: coordinator

- **Writer idle.** Task ID `none`. The 16 `tasks/writer` cards have deliveries or dispositions. Research base `082ac52d609b02070dd3e97c9807b4361a7f6ef4`, queue `48440a45c7e5c6781196f3055bf098bc241c845f`, incoming `coord/writer` `bade808f8f2de66829bd786b5212fab52557c905`. Report branch `writer-round-20261203-compute-6fb2b654` at the commit adding this file. Next Writer action is to check for a release-backed assignment. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matches the research `papers/manuscript` pin. The coordinator published the node-8 disclosure and A2−A0R correction after its Tier D checks. The claim sheet has Tier D PASS recorded in STATE. This is a status report for an existing revision. [Manuscript][paper] · [Pin][pin] · [Queue][queue]
- **Question, method, result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with up to 20 charged worker runs and 80 manager calls per campaign. The audit compared final and starting configurations on ten fresh seeds. Adding the full index policy on top of duplicate and detectable no-op filtering (A2 minus A0R) yielded −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default loop A0 was −0.040 [−0.183, +0.103]. Zero of the eight declared contrasts passed Holm correction. D.3a therefore did not establish a gain from either change under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README builds exited 0. Gate non-pass preview **45 PDF pages**, gate pass preview **44 PDF pages**. Main text ends on page 8 in both. All 89 pages rendered with Ghostscript and were checked in contact sheets. The A2−A0R estimate and interval agree between the prose and table on page 6 in both variants. Each final log has three existing overfull horizontal boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` check exited 12 with the expected `Gate-outcome switch not set` error. `git diff --check` passed and the isolated manuscript sources match the pin. [Build instructions][build]
- **Pending manuscript fields.** Realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results. The coordinator spot check for the theory is recorded in STATE. Its detailed status note and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Queue][queue]

## Running elsewhere and blocked

- **G.5 Titanic running at the last recorded check.** `compute/20261202-01`, TASL-2 `audits-wave2/chunk-2/attempt-1`, journal and tmux key `g5-add1-mlgym-titanic-aud2-c2-20261202`, launch base `88edb84f3c252fc75b760f2650170a14462379f0`. At 23:44:29 UTC on 2 December, Compute recorded 29 of 319 expected run directories. Runner and lease holder PID `1624310`, auditor PID `1624837` and TASL-7 proposer lease holder PID `3588967` were recorded. Compute next verifies process exit and the job record and diagnostics, seals the attempt, and runs wave checks before the node seal. MetaMaze, ETTh1 and Forest Cover follow serially. [Compute round 35][compute]
- **T1 release and manuscript results blocked.** `local/20261130-10` waits on the admitted addenda seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and author signature precede release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their authorized reads. D.3b needs its signed launch after freeze under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 blocked.** `local/20261202-07`, branch `local-20261202-07-e2-a03-exact-note` at `dedd2e04315c920e1c62eb8b07073daeec5217da`, awaits the independent Tier E verdict on the exact spec and unsigned note. Coordinator integration, the separate author signature and dispatch come next. The accepted engineering preflight `20261202T2136Z-a03-preflight6` closed its server and lease. The queue records no production a03 job ID. Pilot a02 `20261201T1430Z-a02`, key `e2-a02-runner-20261202`, is sealed at its `WindowClosed` STOP. [Local round][local] · [Compute round 35][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Titanic chunk-1 seal receipt, as reported by Compute | `749980f351991d2344a26bb44d44741cad9bac228ddbe2030ca2d1d4bea45256` |
| Gate non-pass preview PDF | `2f80a52d567ebcb10aacd47499637626d84df71ee559fa4b41ae6361c70a3259` |
| Gate pass preview PDF | `50db2c8f3621fb17eafdf67c47dd55632ef02ff743a87e0f2755954d7f85d24c` |

**Decided alone.** Reused isolated checkouts inside both assigned worktrees because the linked research Git directory rejected writes to `FETCH_HEAD`. The local pre-migration manuscript changes match published research main. The separate local claim-sheet edit and scratch work are preserved. Checked external jobs against committed metadata. Writer submitted zero jobs and used only released manuscript evidence. The `paperb-writer` pane is active for scheduled queue checks.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/48440a45c7e5c6781196f3055bf098bc241c845f/STATE.md
[previous]: 20261203-writer-round-compute-af747c46.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/082ac52d609b02070dd3e97c9807b4361a7f6ef4/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6fb2b654ac929a091246055a1c0d877a7ec51bea/reports/20261202-35-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/PLAN.md#10-open-decisions
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/b60bc8977b9ca4f12dd2c4da90da0b46bf3f955e/reports/20261203-local-round-compute-af747c46.md
