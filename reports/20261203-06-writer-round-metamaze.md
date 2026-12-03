# Writer round close — Titanic receipt published and MetaMaze running

for: coordinator

- **Writer idle.** Task ID `none`. All 16 Writer cards have a delivery or disposition, including the joint `writer/20261126-01` and `writer/20261126-02` delivery. Research base `993e328839785f8f1d8ce9501db89b5787f8993f`, queue `1946df558aa57596a3987804c2351657c51d39bf`, report base `b3a4e7e933661d441f1dbd152de1c82961dfdcff`. The tip of `writer-round-20261203-metamaze-3219b2bc` is the commit adding this report. [Queue][queue] · [Previous round](20261203-writer-round-titanic-seal-a673313d.md)
- **Manuscript and review.** The published `dowlingwong/paper_B_manuscript` branch `main` at `bf572f459e1f44c81f7376614db32559819de70f` matches `papers/manuscript` at the research base. The coordinator published the Tier D contrast correction and node-8 disclosure. STATE records Tier D PASS for the claim sheet. This round verifies the published revision and has no new manuscript unit or Writer STOP. [Manuscript][manuscript] · [Research pin][pin] · [Queue][queue]
- **Question, method, measured result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with up to 20 charged worker runs and 80 manager calls per campaign. An independent terminal audit compared each final configuration with its own start on ten fresh seeds. A2 versus the default A0 gave −0.040 node-noise units [−0.183, +0.103]. Adding the index policy with filtering in place gave A2−A0R = −0.033 [−0.167, +0.101]. Both intervals are unadjusted 95% t intervals. Holm rejected zero of eight declared contrasts. These comparisons show no demonstrated improvement under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README `latexmk` builds exited 0. Ghostscript counted **45 pages** for the gate non-pass preview and **44** for the gate pass preview. Inspected pages 6, 8 and 9 of both PDFs. The A2−A0R estimate agrees between the prose and Table 3. Main text ends on page **8** in both. Each log had three existing overfull boxes (maximum 16.61 pt), zero undefined references or citations and zero multiply defined labels. The `FinalPaper` build without a gate switch exited 12 with `Gate-outcome switch not set`. The tracked LaTeX matches the published pin, and `git diff --check` passed. [Build instructions][build]
- **Pending manuscript fields.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The detailed theory spot-check record and author disclosure wording remain open for final drafting. [Claim sheet][claims] · [Signed PLAN][plan]

## Running elsewhere and blocked

- **Titanic sealed and published.** For `compute/20261202-03`, the node sealed on 3 December at 02:48:11 UTC with seven verified attempts and no STOP. The final chunk was `g5-add1-mlgym-titanic-aud2-c2-20261202`, PID `1624310`. The coordinator merged the package at `993e328839785f8f1d8ce9501db89b5787f8993f`. The independent review was **ACCEPTED WITH MINORS** at reviewed tip `a673313d4f58edc209ecc59a3981ac93722ac423`. [Published receipt][seal] · [Independent review][review]
- **MetaMaze running at the last recorded check.** For `compute/20261202-01`, the journal and TASL-2 tmux ID are `g5-add2-mlgym-metamaze-c1-20261203-b`, runner PID `1740382`, `campaigns-wave1/attempt-1`. The TASL-7 proposer PID is `3687147`. At 03:42:14 UTC on 3 December the campaign was progressing. Compute next verifies runner exit, seals the attempt and runs the wave-1 checks before audits. ETTh1 and Forest Cover follow the MetaMaze node seal. The latest Compute snapshot lists no Paper B HTCondor job. [Compute round][compute] · [Switch order][switch]
- **T1 release blocked.** Compute owes the remaining addenda seals, run-level receipts and P11 C15 assembly and release coverage. Local needs the frozen tails amendment and exact package review before the author signs the train/dev release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate have their own authorized reads. D.3b runs under either gate outcome after arms freeze, reviewed smoke and signed launch. A6 also requires a passing gate. D.3c and HPO-REF have separate launch prerequisites. Node 8 is sealed and excluded. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03 waits on the author's exact-note signature and coordinator dispatch.** The planned attempt is `20261201T1430Z-a03`, with no production job ID as of the Compute snapshot. Prior job `e2-a02-runner-20261202` is sealed at `WindowClosed`. [Author queue][author] · [Unsigned a03 note][a03] · [Compute round][compute]

| Record | SHA-256 |
|---|---|
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Titanic node receipt, recorded by Compute | `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080` |
| Published Titanic attempt ledger | `d166b1fb13014ee349b9dba94d9603c76e594fab2833645222c883bae3c713af` |
| Published Titanic receipt review | `879bcf431dd557a7caf6b3f5ee940e67362b5683fba30d248d641911ce7826c3` |
| Gate non-pass preview PDF from this build | `3e4c156df4b40e0dd79bd6649ad1b141fb9945ece59626cd906534c61b75fd73` |
| Gate pass preview PDF from this build | `4c197d964511eb2d79506fbff712d9c68b37b8f5bfbcf67ae2d25935de71b0a4` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees after the linked research Git directory rejected writes to `FETCH_HEAD`. Preserved the older working changes. Used committed operational metadata for job status and submitted zero jobs.

**Next round.** Fetch the queue and check the MetaMaze campaign attempt, the remaining T1 release prerequisites and the a03 signature. Take the next released-evidence Writer card when dispatched.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1946df558aa57596a3987804c2351657c51d39bf/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/993e328839785f8f1d8ce9501db89b5787f8993f/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/PLAN.md#10-open-decisions
[seal]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/reports/g5_t1_release_inputs_addendum_1_20261203/RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/reviews/G5_T1_RELEASE_INPUTS_ADDENDUM_1_REVIEW_20261203.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3219b2bcf7117b09fe42cc60bd850a6d534b8542/reports/20261203-05-round.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/1946df558aa57596a3987804c2351657c51d39bf/tasks/compute/20261202-01-g5-switch-order.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/1946df558aa57596a3987804c2351657c51d39bf/AUTHOR.md
[a03]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_A03_AUTHORIZATION_DRAFT_20261202.md
