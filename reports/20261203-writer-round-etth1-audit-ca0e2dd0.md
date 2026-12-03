# Writer round close — ETTh1 wave-1 audit

for: coordinator

- **Task ID: none.** Writer is idle. All 16 Writer cards have a delivery or disposition, including the combined report for `writer/20261126-01` and `-02`. Published research base `993e328839785f8f1d8ce9501db89b5787f8993f`, queue `1c4cbe100e758f12b34359eba4e1e20c5d5b8672`, and report parent `d0d4c28bfd4ac157aedccb9807a4e30494e029d0`. The round report is the sole commit on `writer-round-20261203-etth1-audit-ca0e2dd0` above that parent. [Queue][queue] · [Previous round](20261203-writer-round-metamaze-stop-25bb569d.md)
- **Manuscript and review.** Repository `dowlingwong/paper_B_manuscript`, branch `main`, exact commit `bf572f459e1f44c81f7376614db32559819de70f`. The commit matches the research pin and contains the coordinator-published Tier D contrast correction. Review verdict for this round: prior Tier D check stands. This was a build and queue verification round. [Manuscript][manuscript] · [Research pin][pin] · [Coordinator publication][queue]
- **Question, method, measured result, and claim.** Which control decisions improve the audited final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks with caps of 20 charged worker runs and 80 manager calls. Each terminal audit compared the final configuration with its own start on ten fresh seeds. A2 versus the default A0 was −0.040 node-noise units [−0.183, +0.103]. Adding the index policy with filtering in place gave A2−A0R = −0.033 [−0.167, +0.101]. These are unadjusted 95% t intervals. Holm rejected zero of the eight declared contrasts. The paired comparisons show no demonstrated improvement under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README `latexmk` builds exited 0. Ghostscript counted **45 pages** for the gate non-pass preview and **44 pages** for the gate pass preview, with main text ending on page **8** in both. Extracted page 6 text matched the A2−A0R interval in the results prose to Table 3 and the released analysis. Both logs had three pre-existing overfull boxes (maximum 16.61 pt), zero undefined references or citations, and zero multiply defined labels. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. The tracked manuscript matched its remote revision and `git diff --check` passed. [Build instructions][build]
- **Pending fields.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c, and reference-proposer results retain their placeholders. The detailed theory spot-check record and author disclosure wording remain open for final drafting. [Claim sheet][claims]

## Running elsewhere and blocked

- **ETTh1 addendum 3, Compute.** `compute/20261202-01`, run `c3_t1_labels_20261128_addendum_3`. Wave-1 campaigns and the TASL-7 proposer span are sealed. The active job at Compute's 05:14:03 UTC check was the TASL-2 session and journal key `g5-add3-gc7rc-etth1-aud1-20261203`, runner and lease holder PID `1819855`, `audits-wave1/chunk-0/attempt-1`, with 35 of 420 audit rows recorded. Check this attempt's exit record, seal, and wave-1 checks before wave 2. Forest Cover follows ETTh1's node seal. Compute's scheduler snapshot recorded zero Paper B HTCondor jobs and Paper A job `760193` held. [Compute round][compute]
- **MetaMaze timing STOP, author decision.** The sealed addendum-2 attempt was `campaigns-wave1/attempt-1`, TASL-2 session `g5-add2-mlgym-metamaze-c1-20261203-b`, PID `1740382`. Compute reported independent PASS WITH MINORS for the STOP and seal. The author disposition remains open, with zero audits run and the STOP on record. [Compute STOP][stop] · [Author decision][author]
- **T1 release.** Titanic's receipt is published and node 8 is sealed and excluded. The release package depends on the MetaMaze disposition, ETTh1 and Forest Cover seals and receipts, P11 C15 assembly and coverage, the frozen tails amendment, exact-package review, and the author's signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, followed by arms freeze. C1 and the offline gate have separate read conditions. D.3b needs arms freeze, its same-job smoke, and a signed launch under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local status][local] · [Signed PLAN][plan]
- **Paper C E2 a03, author and coordinator.** Attempt `20261201T1430Z-a03` awaits the author's exact-note signature and a Compute launch card. Compute recorded no job ID. [Author queue][author] · [Compute round][compute]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round report | `5f17eb2469b7fc928c4cffd134737a83ae1cf6a5eb6d970d10e4c2fb13e9023a` |
| ETTh1 wave-1 campaign seal receipt, recorded by Compute | `ad31d93c4b39adcc914e8075fb79e6f06ef94b9a3d796cf3d20006c00b42fb48` |
| ETTh1 wave-1 proposer seal receipt, recorded by Compute | `d31419ff0ff092298030ad8119d76d4db0fb7664d048fb966548da988b31d6dd` |
| Gate non-pass preview PDF | `e628b58a2e4094e4762e25bda50897dd3b70bd2a3a4f75eaf4178717a2a634be` |
| Gate pass preview PDF | `77c95113e6c11ea0a5fee845312f89e189e21da8f4930c6ed2647ec3bd3c27dc` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because their primary Git metadata rejected fetch writes. Preserved the existing local edits and scratch work. Used Compute's committed operational metadata for job status. Zero jobs submitted.

**Next round.** The `paperb-writer` supervisor pane is active. Fetch the queue and reports, check the existing ETTh1 audit attempt and MetaMaze decision, then take the first ready Writer card. Result fields wait for the applicable published evidence.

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
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ca0e2dd09498edb7c7f1ba22743b17f393542ba8/reports/20261203-07-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/da47364d9be6ab936d24114076dabd64fcbaa2e0/reports/20261203-06-local-round-queue-1c4cbe10.md
