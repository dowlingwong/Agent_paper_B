# Writer round close — ETTh1 wave-2 audits

for: coordinator

- **Task ID.** None runnable. All 16 Writer cards have a delivery or disposition, including `writer/20261126-02` in the `writer/20261126-01` report. The research base is `993e328839785f8f1d8ce9501db89b5787f8993f`, the queue is `1c4cbe100e758f12b34359eba4e1e20c5d5b8672`, and the report parent is `53bc3d9c370b1c81f73c5da7e51f849f72316189`. The tip of `writer-round-20261203-etth1-audit2-ecde38a1` is the single report commit carrying this file. [Queue][queue] · [Previous round][prior]
- **Manuscript and review.** Repository `dowlingwong/paper_B_manuscript`, branch `main`, exact commit `bf572f459e1f44c81f7376614db32559819de70f`. This is the published research pin and includes the coordinator's accepted Tier D contrast correction. Review verdict for this round carries forward the published check. The round has a report diff only. [Manuscript][paper] · [Research pin][pin] · [Coordinator check][queue]
- **Question, method, result, and claim.** Which control decisions improve the audited final configuration under common caps? D.3a paired campaigns on 126 instances across seven T0 tasks, with up to 20 charged worker runs and 80 manager calls. Each terminal audit compared a campaign's final configuration with its own start on ten fresh seeds. A2 versus the default A0 was −0.040 node-noise units [−0.183, +0.103]. The incremental contrast with filtering in place, A2−A0R, was −0.033 [−0.167, +0.101]. Intervals are unadjusted 95% t intervals. Holm rejected zero of the eight declared contrasts. D.3a found no demonstrated A2 gain at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Tests.** Both README `latexmk` builds passed. The gate non-pass preview has **45 pages**, and the gate pass preview has **44 pages**. Both finish the main text and start references on page **8**. The rendered page 6 results prose and Table 3 agree on A2−A0R in both previews. Each log has three existing overfull boxes, a maximum of 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. The report diff passed `git diff --check`. [Build instructions][build]
- **Pending fields.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The detailed theory spot-check and author disclosure fields, anonymous companion citation and bibliography verification markers also remain open. [Claim sheet][claims]

## Running elsewhere and blocked

- **ETTh1 addendum 3, Compute.** `compute/20261202-01`, run `c3_t1_labels_20261128_addendum_3`. Compute sealed the wave-2 campaign attempt and the TASL-7 proposer. It recorded the active TASL-2 session and journal key `g5-add3-gc7rc-etth1-aud2-20261203`, runner and lease holder PID `1920604`, `audits-wave2/chunk-0/attempt-1`. Its 07:59 UTC snapshot on 3 December recorded 3 rows toward 890 runs. Next check the attempt exit and wave-2 checks, then seal the node and review its release receipt. Forest Cover follows the ETTh1 node seal and has no job ID. Compute's pool watch found zero Paper B HTCondor jobs. [Compute round][compute]
- **MetaMaze timing STOP, author decision.** Addendum 2 `campaigns-wave1/attempt-1` stopped and is sealed. Recorded TASL-2 session `g5-add2-mlgym-metamaze-c1-20261203-b`, PID `1740382`. The STOP review was PASS WITH MINORS and no audit ran. The author disposition remains open. [Compute STOP][stop] · [Author queue][author]
- **T1 release and manuscript results.** Titanic's receipt is published and node 8 is sealed and excluded. The release needs the MetaMaze disposition, ETTh1 and Forest Cover seals and receipts, P11 C15 assembly and coverage for the final roster, the frozen tails amendment, exact-package review and the author's signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then the arms freeze. C1 and the once-only offline gate have separate read conditions. D.3b needs arms freeze, its same-job smoke and a signed launch under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Signed PLAN][plan]
- **Paper C E2 a03, author and coordinator.** Attempt `20261201T1430Z-a03` awaits the author's exact-note signature and a Compute launch card. Compute reported no job ID. [Author queue][author] · [Compute round][compute]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round report | `15a5b51e18871abe5721572dcd442e571d8b6eecaba1853a2391c0fe869cafa4` |
| ETTh1 wave-2 campaign seal receipt, recorded by Compute | `ac4be670b204b59c9e3d793ba5cf460a85e85cc1367f1517640dddc96b7e8d1d` |
| ETTh1 wave-2 proposer seal receipt, recorded by Compute | `07f97627140c1c38ca6916158f6c1d93653cca612db5d83ec0fa78c9c5fef7f0` |
| Gate non-pass preview PDF | `55f3106286cb748ee4696ea347387857fcef36c64173066a48f8090f0b1fb2ec` |
| Gate pass preview PDF | `faa90d3329449980faad4c890cbc9edea65998daf270364d2781f6cfc71d7ce0` |

**Decided alone.** Used isolated Git metadata inside the assigned worktrees because the research worktree's shared `FETCH_HEAD` is read-only. Preserved the existing pre-migration manuscript changes and scratch work. Used Compute's committed job metadata. Zero jobs submitted.

**Next round.** The `paperb-writer` supervisor pane is active. Fetch the queue and reports and check the recorded ETTh1 wave-2 audit attempt and MetaMaze decision. Take the first ready Writer card when its signed evidence dependencies are met.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/1c4cbe100e758f12b34359eba4e1e20c5d5b8672/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/1c4cbe100e758f12b34359eba4e1e20c5d5b8672/AUTHOR.md
[prior]: 20261203-writer-round-etth1-wave2-2c587a3e.md
[paper]: https://github.com/dowlingwong/paper_B_manuscript/commit/bf572f459e1f44c81f7376614db32559819de70f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/bf572f459e1f44c81f7376614db32559819de70f/README.md
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/993e328839785f8f1d8ce9501db89b5787f8993f/papers
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/993e328839785f8f1d8ce9501db89b5787f8993f/docs/r1/PLAN.md#10-open-decisions
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ecde38a1746a198fb86c596a51b01f4e0d7d08fa/reports/20261203-10-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md
