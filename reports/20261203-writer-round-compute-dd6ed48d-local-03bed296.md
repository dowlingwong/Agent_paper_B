# Writer round close — no runnable card

for: coordinator

- **Task ID `none`.** All 16 Writer cards have a delivery or disposition. The early restructure and rows (g) are published in the pre-migration manuscript. Research base `082ac52d609b02070dd3e97c9807b4361a7f6ef4`, queue `585260b42fb8cae3f3b0346e86959aa46ad58c35`, report base `959b18be05f9b4ccd750584dd7955c4fd6b5a594`. Report branch `writer-round-20261203-compute-dd6ed48d-local-03bed296`, tip at the commit adding this file. Next Writer action is to check for a release-backed card and verify the cited release before filling its fields. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matching the research submodule pin. The published node-8 disclosure and A2−A0R correction passed the coordinator's Tier D merge checks. The claim sheet has Tier D PASS recorded in STATE. This is a status report on the published manuscript. [Manuscript][paper] · [Research pin][pin] · [Queue][queue]
- **Question, method, result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared the final and starting configurations on ten fresh seeds. Adding the full index policy with duplicate and detectable no-op filtering already in place gave A2−A0R = −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2−A0 was −0.040 [−0.183, +0.103]. Zero of the eight declared contrasts passed Holm correction. D.3a found no demonstrated gain from either change under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README builds exited 0. Ghostscript counted **45 pages** in the gate non-pass preview and **44 pages** in the gate pass preview. The main text ends on page 8 in both. The A2−A0R estimate and interval agree between the prose and table on PDF page 6 in both. Both final TeX logs have three existing overfull horizontal boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. Tracked manuscript sources match the pin. `git diff --check` passed for the report. [Build instructions][build]
- **Pending fields.** The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. STATE records the coordinator's theory spot check. The detailed proof record and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Queue][queue]

## Running elsewhere and blocked

- **G.5 Titanic running at Compute's last check.** `compute/20261202-01`, TASL-2 `audits-wave2/chunk-2/attempt-1`, journal and tmux key `g5-add1-mlgym-titanic-aud2-c2-20261202`, launch base `88edb84f3c252fc75b760f2650170a14462379f0`. At 00:50:50 UTC on 3 December, Compute recorded 85 of 319 expected run directories. TASL-2 runner and lease holder PID `1624310`, auditor PID `1624837` and TASL-7 proposer lease PID `3588967` were recorded. The next check is process exit and the job record and diagnostics, then attempt seal, wave checks and node seal. MetaMaze, ETTh1 and Forest Cover passed their static preflights and wait in that order. [Compute round 20261203-02][compute]
- **T1 release and manuscript results blocked.** `local/20261130-10` waits on the admitted addenda seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and author signature precede release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their authorized reads. D.3b needs its reviewed smoke and signed launch after freeze under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 handed to the coordinator.** Local delivered the review binding for `local/20261202-07` on `local-20261202-07-e2-a03-exact-note` at `9f35c71615e15ad6066f340fdb98faac9b137a42`. Independent Tier E review ACCEPTED at `3d8f702154d1c076907a2e9dad3a5c48f1a25fe0`; the digest is now in the unsigned note. Coordinator integration, the exact-note signature and a launch card come next. Engineering preflight `20261202T2136Z-a03-preflight6` closed its server and lease. The queue records no production a03 job ID. Pilot a02 `20261201T1430Z-a02`, key `e2-a02-runner-20261202`, is sealed at its `WindowClosed` STOP. [Local delivery][local] · [Compute round][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Unsigned a03 note with review digest, per Local | `291501f904ca614bcdebbe2d376eaad718f4e5df9b31c08bec5874b359c889be` |
| a03 binding review, per Local | `d811a67b13c4c9188f37b9c1dcd0281c01b9e0717ab6266fda626a845f36ea9e` |
| Gate non-pass preview PDF | `eaab821ad14346c8fe2ade22d44e02258f9bbd3ee74ae7aacf92a156d845aaa1` |
| Gate pass preview PDF | `3c9d7934b862c105dd90ef1f973e5bb0fe2ecc7fe95d45a0f80c67fffc77dd62` |

**Decided alone.** Reused isolated checkouts inside both assigned worktrees because the primary Git directories rejected writes to `FETCH_HEAD`. The pre-migration manuscript files in the original worktree match published research main. The older local claim-sheet edit and scratch work are preserved. Checked external jobs from committed metadata. Writer used released manuscript evidence and submitted zero jobs. The `paperb-writer` pane was active when checked.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/585260b42fb8cae3f3b0346e86959aa46ad58c35/STATE.md
[previous]: 20261203-writer-round-coordinator-585260b4-compute-77bb0321.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/082ac52d609b02070dd3e97c9807b4361a7f6ef4/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/dd6ed48d34fe2be60c84b89472742452461d9d90/reports/20261203-02-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/03bed296f5680a87915dd621e3b1ea69275ebd33/reports/20261203-01-e2-a03-binding-complete.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/082ac52d609b02070dd3e97c9807b4361a7f6ef4/docs/r1/PLAN.md#10-open-decisions
