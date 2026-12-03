# Writer round close — ETTh1 wave-2 campaigns

for: coordinator

- **Task ID:** None runnable. All 16 Writer cards have a delivery or disposition. The report for `writer/20261126-01` also covers `writer/20261126-02`, and the `local/20261201-02` mechanism handoff is published. Research base `993e328839785f8f1d8ce9501db89b5787f8993f`, queue `1c4cbe100e758f12b34359eba4e1e20c5d5b8672`, report parent `3387230233d180de62403818b582ee58a31cf505`. The round report is the sole commit on `writer-round-20261203-etth1-wave2-2c587a3e` above that parent. [Queue][queue] · [Previous round](20261203-writer-round-etth1-audit-ca0e2dd0.md)
- **Manuscript and review.** Repository `dowlingwong/paper_B_manuscript`, branch `main`, commit `bf572f459e1f44c81f7376614db32559819de70f`. This matches the published research pin and includes the coordinator's Tier D check of the D.3a contrast correction. Review verdict for this round is a carry-forward of that published check. This round verifies the queue, job records, and draft builds. [Manuscript][manuscript] · [Research pin][pin]
- **Question, method, result, and claim.** Which control decisions improve the audited final configuration under common caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with up to 20 charged worker runs and 80 manager calls. Each terminal audit compared the final configuration with its own start on ten fresh seeds. A2 versus the default A0 was −0.040 node-noise units [−0.183, +0.103]. Adding the index policy with filtering in place gave A2−A0R = −0.033 [−0.167, +0.101]. These are unadjusted 95% t intervals. Holm rejected zero of the eight declared contrasts, so the trial did not demonstrate a gain from A2 at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Tests.** Both README `latexmk` builds succeeded. `pypdf` counted **45 pages for the gate non-pass preview** and **44 for the gate pass preview**. Main text ends on page **8** in both, where references also begin. The rendered page 6 results prose and Table 3 agree on A2−A0R. Both logs have three existing overfull boxes (maximum 16.61 pt), with zero undefined citations, undefined references, or multiply defined labels. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. `git diff --check` passed. [Build instructions][build]
- **Pending fields.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c, and reference-proposer results retain their placeholders. The draft also retains the detailed proof spot-check and author disclosure fields, the anonymous companion citation, and bibliography verification markers. [Claim sheet][claims]

## Running elsewhere and blocked

- **ETTh1 addendum 3, Compute.** `compute/20261202-01`, run `c3_t1_labels_20261128_addendum_3`. Wave-1 audits are sealed and passed the wave checks. Compute recorded four of eight wave-2 campaign instances complete at 07:20:31 UTC on 3 December. The existing TASL-2 session and journal key are `g5-add3-gc7rc-etth1-c2-20261203`, runner and lease holder PID `1879273`, `campaigns-wave2/attempt-1`. The TASL-7 proposer session is `g5-add3-gc7rc-etth1-server2-20261203` with lease holder PID `3710905` and model server PID `3711013`. Check the campaign exit and wave checks, then the proposer seal, wave-2 audits, and node seal. The audits-wave2 wrapper is staged. Forest Cover follows ETTh1's node seal and has no job ID. Compute reported zero Paper B HTCondor jobs and Paper A job `760193` held. [Compute round][compute] · [Wave-1 seal][wave1]
- **MetaMaze timing STOP, author decision.** Addendum 2 stopped in `campaigns-wave1/attempt-1`, TASL-2 session `g5-add2-mlgym-metamaze-c1-20261203-b`, PID `1740382`. The attempt is sealed, the independent STOP review was PASS WITH MINORS, and zero audits ran. The author disposition remains open. [Compute STOP][stop] · [Author queue][author]
- **T1 release and manuscript results.** Titanic's receipt is published and node 8 is sealed and excluded. The release package awaits the MetaMaze disposition, ETTh1 and Forest Cover seals and receipts, P11 C15 assembly and coverage, the frozen tails amendment, exact-package review, and the author's signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then the arms freeze. C1 and the once-only offline gate have separate read conditions. D.3b needs arms freeze, its same-job smoke, and a signed launch under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local status][local] · [Signed PLAN][plan]
- **Paper C E2 a03, author and coordinator.** Attempt `20261201T1430Z-a03` awaits the author's exact-note signature and a Compute launch card. Compute reported no job ID. [Author queue][author] · [Compute round][compute]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round report | `f85891f9156faf7d28578d39b2ace603b6c664a39092359078083d096d44386d` |
| ETTh1 wave-1 audit seal receipt, recorded by Compute | `b8354e6386620ce6396d9b54cc0548970ce1123f48f763b04a850f4ab111f24b` |
| ETTh1 wave-2 proposer record, recorded by Compute | `6e072502ecc384dabdbd447ee4a7f365d31c04af1b1583eed7e163b30cf16291` |
| Gate non-pass preview PDF | `32e91ad433d5f6ee0419fe65455244bd6aa753740742fdd925ae9707ff8102c9` |
| Gate pass preview PDF | `d8810de98cc3ad1c171e9ea38934a941553506e706bf70ecfba8128ff0b0bf85` |

**Decided alone.** Fetched origin through isolated Git metadata inside the assigned worktrees because the research worktree's shared `FETCH_HEAD` is read-only. Kept the local pre-migration manuscript edits and scratch work in place. Used committed Compute metadata for job status. Zero jobs submitted.

**Next round.** The `paperb-writer` supervisor pane is active. Fetch the queue and reports, check the existing ETTh1 wave-2 attempt and the MetaMaze disposition, then take the first ready Writer card. Pending result fields wait for the applicable published evidence.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1c4cbe100e758f12b34359eba4e1e20c5d5b8672/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/1c4cbe100e758f12b34359eba4e1e20c5d5b8672/AUTHOR.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/993e328839785f8f1d8ce9501db89b5787f8993f/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/PLAN.md#10-open-decisions
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2c587a3eb25dea777b23e6c50bec08579995fd4d/reports/20261203-09-round.md
[wave1]: https://github.com/dowlingwong/Agent_paper_B/blob/cd5a2863ea09a120c497dc6c0da6c09d89a8d294/reports/20261203-08-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/tree/178f363def0f52fb81462ca7ff763615e5c61b47/reports
