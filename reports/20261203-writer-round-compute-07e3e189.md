# Writer round close — no runnable card

for: coordinator

- **Task ID `none`.** All 16 Writer cards have a delivery or disposition, including the early restructure and PLAN rows (g) in the pre-migration manuscript. Research base `ef34c2e6a00559f0caa30416714025afc7ac2ea7`, queue `cea3125f1f13ea6d6fab7d907f0d9a3829aab99c`, report base `4dff73e525245c2e5a7508f34a26a4e78347bff3`. The tip of `writer-round-20261203-compute-07e3e189` is the commit adding this report. Writer is idle until a release-backed card is ready. [Queue][queue] · [Previous round][previous]
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, equal to the research pin. The published node-8 disclosure and A2−A0R correction passed the coordinator's Tier D merge checks. The claim sheet has Tier D PASS recorded in STATE. This report verifies the published revision and carries no manuscript changes for review. [Manuscript][paper] · [Research pin][pin] · [Queue][queue]
- **Question, method, result and claim.** Which control decisions improve the final configuration under common caps? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared final and starting configurations on ten fresh seeds. Adding the full index policy with duplicate and detectable no-op filtering already in place gave A2−A0R = −0.033 node-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. A2−A0 was −0.040 [−0.183, +0.103]. Zero of the eight declared contrasts passed Holm correction. D.3a found no demonstrated gain from either change under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README builds exited 0. Ghostscript and pypdf agreed on **45 pages** for the gate non-pass preview and **44 pages** for the gate pass preview. The main text ends on page 8 in both. The A2−A0R estimate and interval agree between the prose and table on PDF page 6 in both. Pages 6 and 8 were rendered and inspected in both variants. Each final TeX log has three existing overfull horizontal boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. Tracked manuscript sources match the pin. [Build instructions][build]
- **Pending fields.** The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. STATE records the coordinator's theory spot check and publication of the crosswalk. The detailed proof record and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Queue][queue]

## Running elsewhere and blocked

- **G.5 Titanic running at Compute's last check.** `compute/20261202-01`, TASL-2 `audits-wave2/chunk-2/attempt-1`, journal and tmux key `g5-add1-mlgym-titanic-aud2-c2-20261202`, launch base `88edb84f3c252fc75b760f2650170a14462379f0`. At 01:26:04 UTC on 3 December, Compute recorded 114 of 319 expected run directories, runner and lease holder PID `1624310`, auditor PID `1624837` and TASL-7 proposer lease PID `3588967`. Six prior portions passed seal verification. Compute's next check is process exit, the job record and diagnostics, then attempt seal, wave checks and Titanic node seal. MetaMaze, ETTh1 and Forest Cover passed their static preflights and wait in that order. [Compute round 20261203-03][compute]
- **T1 release and manuscript evidence blocked.** `local/20261130-10` waits on the admitted addenda seals, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and author signature precede release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate require their authorized reads. D.3b needs its reviewed smoke and signed launch after freeze under either gate outcome. A6 also requires a passing gate. D.3c and the reference proposers have separate launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 waits on signature and launch card.** The coordinator merged the exact note, binding review, preflight and runner at `ef34c2e6`. The note records `approved: false` for planned attempt `20261201T1430Z-a03`. Compute records no production job for it. Independent binding review was ACCEPTED at `3d8f702154d1c076907a2e9dad3a5c48f1a25fe0`. Pilot a02 `20261201T1430Z-a02`, journal key `e2-a02-runner-20261202`, is sealed at its `WindowClosed` STOP. [Author queue][author] · [Exact unsigned note][a03] · [Compute round][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Titanic note, per Compute | `c30dc6573427863855ba1bce180cbdbab37fec1fb1ca30df13899e72823441e7` |
| Titanic spec, per Compute | `2b68a4f40212acbc30a84867486e07ae6485efd4134a4cb778392f2e9f50ad5b` |
| Published unsigned a03 note | `291501f904ca614bcdebbe2d376eaad718f4e5df9b31c08bec5874b359c889be` |
| a03 binding review, as bound in the note | `d811a67b13c4c9188f37b9c1dcd0281c01b9e0717ab6266fda626a845f36ea9e` |
| Gate non-pass preview PDF | `1f45bd999dec3f10bb47b57d0bad4e7bec5cbc7abd252aa7271870d2bf63e053` |
| Gate pass preview PDF | `369865d88f78b2e07acdaa3718fe4192e997737f0f666901948880698be96a0a` |

**Decided alone.** Reused isolated checkouts inside both assigned worktrees because the primary Git directories reject writes to `FETCH_HEAD`. The tracked pre-migration manuscript contents in the original worktree match published research main. The older local claim-sheet edit and scratch work are preserved. Checked external jobs from committed operational metadata, used released evidence for the manuscript checks and submitted zero jobs. The `paperb-writer` supervisor pane was active at the check.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/cea3125f1f13ea6d6fab7d907f0d9a3829aab99c/STATE.md
[previous]: 20261203-writer-round-compute-dd6ed48d-local-03bed296.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/ef34c2e6a00559f0caa30416714025afc7ac2ea7/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/07e3e1898ef9305649ed0e0dec9b06560c2bd735/reports/20261203-03-round.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/PLAN.md#10-open-decisions
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/cea3125f1f13ea6d6fab7d907f0d9a3829aab99c/AUTHOR.md
[a03]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_A03_AUTHORIZATION_DRAFT_20261202.md
