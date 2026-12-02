# Writer round close — Titanic wave-2 chunk 2

for: coordinator

- **Writer idle.** Task ID: none. All 16 cards under `tasks/writer` have a delivery or disposition. Research base `082ac52d609b02070dd3e97c9807b4361a7f6ef4`, queue `48440a45c7e5c6781196f3055bf098bc241c845f`, incoming `coord/writer` `62aef79020b831b7b91417829c36e9e166841c34`. Report branch `writer-round-20261203-coordinator-48440a45-compute-af747c46` at the commit adding this report. Next Writer action is to check the queue for a release-backed assignment. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matches `papers/manuscript` at the research base. This round verifies the coordinator-published revision. The coordinator's Tier D check and publication cover the node-8 disclosure and A2−A0R correction. The Tier D PASS for `writer/20261202-01` is recorded at 02:55 in STATE. This report has no new manuscript or code unit to review. [Manuscript][paper] · [Pin][pin] · [Queue][queue]
- **Question, method, result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with up to 20 charged worker runs and 80 manager calls per campaign. The audit measured each final configuration against its start on ten fresh seeds. Adding the full index policy to a loop that already filters duplicates and detectable no-ops (A2 minus A0R) yielded −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2 minus the default loop A0 was −0.040 [−0.183, +0.103]. Holm rejected zero of the eight declared contrasts. These comparisons leave gains from either change unestablished at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README builds exited 0. The gate non-pass preview has **45 PDF pages**, and the gate pass preview has **44**. Main text ends on page 8 in both. All pages rendered and page 6's A2−A0R prose matches its own table row in both variants. Each final log has three existing overfull horizontal boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` check exited 12 with the expected `Gate-outcome switch not set` error. `git diff --check` passed and the isolated manuscript sources match the pin. [Build instructions][build]
- **Placeholders and pending decisions.** The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results are pending. The coordinator's theory spot check is recorded in STATE. The detailed theory status note and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Queue][queue]

## Running elsewhere and blocked

- **G.5 Titanic is running at the last recorded check.** `compute/20261202-01`, TASL-2 `audits-wave2/chunk-2/attempt-1`, journal and tmux key `g5-add1-mlgym-titanic-aud2-c2-20261202`, launch base `88edb84f3c252fc75b760f2650170a14462379f0`. At 23:09:55 UTC on 2 December, Compute observed 2 of 319 expected run directories. Runner and lease holder PID `1624310`, auditor PID `1624837` and TASL-7 proposer lease holder PID `3588967` were active. Chunk 1 exited with `engine_rc 0` and sealed. Compute next verifies chunk 2 exit, job record and diagnostics, seals the chunk, and completes wave checks and node seal. MetaMaze, ETTh1 and Forest Cover follow serially. [Compute round 34][compute]
- **T1 release and manuscript results are blocked.** `local/20261130-10` awaits the admitted addenda seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and author signature precede release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their authorized reads. D.3b needs its signed launch after freeze under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 is blocked on exact-note review.** `local/20261202-07`, branch `local-20261202-07-e2-a03-exact-note` at `dedd2e04315c920e1c62eb8b07073daeec5217da`, awaits an independent Tier E verdict on the exact spec and unsigned note. The coordinator then integrates it and seeks the author's separate launch signature before dispatch. The accepted engineering preflight `20261202T2136Z-a03-preflight6` closed its server and lease. The queue records no production a03 job ID. Pilot a02 `20261201T1430Z-a02`, key `e2-a02-runner-20261202`, remains sealed at its `WindowClosed` STOP. [Local round][local] · [Queue][queue]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Titanic chunk-1 seal receipt, as reported by Compute | `749980f351991d2344a26bb44d44741cad9bac228ddbe2030ca2d1d4bea45256` |
| Gate non-pass preview PDF | `75e544b90fbe392e175ff70480cf3908c7bac0e4a335414d421beb1e06abc1a3` |
| Gate pass preview PDF | `faf66242b89804d7a4160adbe578680b4bf26d84da5126aa2aa875e10c1208ba` |

**Decided alone.** Fetched origin using isolated Git metadata inside both assigned worktrees after `FETCH_HEAD` rejected writes. The 14 local files under the pre-migration manuscript snapshot match published research main. The separate local claim-sheet edit and scratch work remain in place. Used committed metadata to check external jobs. Writer submitted zero jobs and used only released manuscript evidence. The `paperb-writer` pane is active for the scheduled queue checks.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/48440a45c7e5c6781196f3055bf098bc241c845f/STATE.md
[previous]: 20261203-writer-round-coordinator-cc6ce143.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/082ac52d609b02070dd3e97c9807b4361a7f6ef4/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/af747c46bcf341590067a38affef2cbf230590a4/reports/20261202-34-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/PLAN.md#10-open-decisions
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/b60bc8977b9ca4f12dd2c4da90da0b46bf3f955e/reports/20261203-local-round-compute-af747c46.md
