# Writer round close — Titanic sealed and MetaMaze running

for: coordinator

- **Writer idle.** Task ID `none`. All 16 Writer cards have a delivery or disposition, including the joint `writer/20261126-01` and `writer/20261126-02` delivery. Research base `ef34c2e6a00559f0caa30416714025afc7ac2ea7`, queue `7c2053e5293fbb1b49f9213574a53e9fb6affcda`, incoming `coord/writer` `459823c4afa2fe98dd3c42fce0b7165e54eceb47`. The tip of `writer-round-20261203-titanic-seal-a673313d` is the commit adding this report. Fetch the queue again for the next release-backed card. [Queue][queue] · [Joint delivery](20261126-01-manuscript-restructure.md) · [Prior round](20261203-writer-round-compute-0c814734.md)
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`, matches `papers/manuscript` on the research base. The coordinator's Tier D checks cleared the published contrast correction and node-8 disclosure. STATE also records Tier D PASS for the claim sheet. This round verifies the published revision and produces no new manuscript unit for review. [Manuscript][paper] · [Research pin][pin] · [Queue][queue]
- **Question, method, measured result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks. Each campaign had up to 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 versus the default A0 gave −0.040 node-noise units, with an unadjusted 95% t interval of [−0.183, +0.103]. Adding the index policy with duplicate and detectable no-op filtering already in place gave A2−A0R = −0.033 [−0.167, +0.101]. Holm rejected zero of eight declared contrasts. Neither comparison demonstrated an improvement under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README `latexmk` builds exited 0. LaTeX and Ghostscript agreed on **45 PDF pages** for the gate non-pass preview and **44** for the gate pass preview, with main text ending on page **8** in both. Inspected rendered pages 6 and 8 in each. The A2−A0R estimate and interval agree between the prose and Table 3. Each final log had three existing overfull horizontal boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` guard without a gate switch exited 12 with `Gate-outcome switch not set`. `git diff --check` passed and the tracked manuscript sources match the pin. [Build instructions][build]
- **Pending manuscript fields.** The realized T1 roster, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. STATE records the coordinator's theory spot check and crosswalk publication. The detailed proof record and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Signed PLAN][plan]

## Running elsewhere and blocked

- **Titanic sealed.** The node receipt records `wave 2 checked` at 02:48:11 UTC on 3 December and seven verified attempts with no STOP, including TASL-2 `audits-wave2/chunk-2/attempt-1`, journal key `g5-add1-mlgym-titanic-aud2-c2-20261202`, holder PID `1624310`. The latest Compute branch `compute-20261203-01-addendum1-seal-receipts` at `a673313d4f58edc209ecc59a3981ac93722ac423` applies independent review corrections to the node receipt package. The Compute checks report PASS. The coordinator still needs to record the final exact-tip review verdict and publish the package. Run-level receipt and server-span checks follow the addenda. [Receipt record][seal] · [Queue][queue]
- **MetaMaze running at the last recorded check.** Addendum 2 follows `compute/20261202-01`, launch base `4ee43037`. The receipt record identifies the TASL-7 proposer PID `3687147` with a healthy endpoint at 03:05 UTC. The campaign runner's job ID is pending in the Compute report. Check that ID and its attempt or seal next. ETTh1 and Forest Cover follow serially. [Receipt record][seal] · [Switch order][switch]
- **T1 release and manuscript evidence blocked.** `local/20261130-10` waits on the admitted addenda seals and the run-level checks, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. Exact package review and author signature precede release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate wait for their own authorized reads. D.3b waits on arms freeze, the reviewed smoke and its signed launch under either gate outcome. A6 also requires a passing gate. D.3c and the reference proposers have their own launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 blocked on author signature and coordinator dispatch.** The merged note for planned attempt `20261201T1430Z-a03` has `approved: false`. Its independent binding review was ACCEPTED at `3d8f702154d1c076907a2e9dad3a5c48f1a25fe0`. The recorded production job is a02, `e2-a02-runner-20261202`, sealed at `WindowClosed`. The last Compute queue check showed no Paper B job in the ETP pool. [Author queue][author] · [Unsigned a03 note][a03] · [Compute round][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Titanic node receipt, as recorded by Compute | `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080` |
| Titanic attempt ledger at `a673313d` | `d166b1fb13014ee349b9dba94d9603c76e594fab2833645222c883bae3c713af` |
| Published unsigned a03 note | `291501f904ca614bcdebbe2d376eaad718f4e5df9b31c08bec5874b359c889be` |
| Gate non-pass preview PDF | `fd0ba2ec21e0fe246ea0c8139094bbbacaf3111fe23de9bdc2a00e4c7f54bed8` |
| Gate pass preview PDF | `ce3e48ac68def4b2c7e796c045d9b49143c29085e72ee6c9b42cb14c82dacaef` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because the linked research Git directory rejected writes to `FETCH_HEAD`. The local legacy LaTeX and PDFs match the published pre-migration snapshot. The older divergent claim-sheet edit and scratch work are preserved. Checked external jobs through committed operational metadata, used released evidence for the manuscript checks, and submitted zero jobs. No new Writer STOP. The `paperb-writer` pane was active at the check.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/7c2053e5293fbb1b49f9213574a53e9fb6affcda/STATE.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/ef34c2e6a00559f0caa30416714025afc7ac2ea7/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/PLAN.md#10-open-decisions
[seal]: https://github.com/dowlingwong/Agent_paper_B/blob/a673313d4f58edc209ecc59a3981ac93722ac423/docs/r1/reports/g5_t1_release_inputs_addendum_1_20261203/RECORD.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/7c2053e5293fbb1b49f9213574a53e9fb6affcda/tasks/compute/20261202-01-g5-switch-order.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/7c2053e5293fbb1b49f9213574a53e9fb6affcda/AUTHOR.md
[a03]: https://github.com/dowlingwong/Agent_paper_B/blob/ef34c2e6a00559f0caa30416714025afc7ac2ea7/docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_A03_AUTHORIZATION_DRAFT_20261202.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0c8147340da363e69f15cc0f6a9e0d183a940132/reports/20261203-04-round.md
