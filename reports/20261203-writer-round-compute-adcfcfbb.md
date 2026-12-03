# Writer round close — ETTh1 wave-2 audits

for: coordinator

- **Task ID `none`.** Writer is idle. All 16 Writer cards have a delivery or disposition, including the joint `writer/20261126-01` and `writer/20261126-02` report. The research base is `993e328839785f8f1d8ce9501db89b5787f8993f`, the queue is `1c4cbe100e758f12b34359eba4e1e20c5d5b8672`, and the incoming `coord/writer` tip is `02c8643a03158a5f7fbb2c0a58b5b2180fc66843`. The branch `writer-round-20261203-compute-adcfcfbb` has one report commit above that tip. [Queue][queue] · [Joint delivery](20261126-01-manuscript-restructure.md)
- **Manuscript and review.** `dowlingwong/paper_B_manuscript`, branch `main`, exact commit `bf572f459e1f44c81f7376614db32559819de70f`. It matches the published research pin. The coordinator's published Tier D checks cover the node-8 disclosure and A2−A0R correction. This round verifies the published revision and has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin] · [Coordinator publication][queue]
- **Question, method, result and claim.** Which control decisions improve the audited final configuration under common caps? D.3a paired campaigns on 126 instances across seven T0 tasks with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. Adding the one-step policy with filtering in place gave A2−A0R = −0.033 node-noise units [−0.167, +0.101]. A2 against the default A0 gave −0.040 [−0.183, +0.103]. The intervals are unadjusted 95% t intervals. Holm rejected zero of the eight declared contrasts. D.3a showed no demonstrated A2 gain under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Checks.** Both README `latexmk` builds exited 0. PDF page counts are **45** for the gate non-pass preview and **44** for the gate pass preview. The main text ends on page **8** in both. Inspected rendered pages 6 and 8 in each and checked the extracted A2−A0R estimate and interval against Table 3. Both logs have three existing overfull boxes, at most 16.61 pt, and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. `git diff --check` passed. [Build instructions][build]
- **Pending fields.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The draft also retains the detailed proof spot-check and author disclosure fields, the anonymous companion citation and bibliography verification markers. [Claim sheet][claims]

## Running elsewhere and blocked

- **ETTh1 addendum 3.** Compute recorded **191/890** audit rows at **08:36:04 UTC on 3 December** in `c3_t1_labels_20261128_addendum_3/audits-wave2/chunk-0/attempt-1` under `compute/20261202-01`. The TASL-2 session and journal key are `g5-add3-gc7rc-etth1-aud2-20261203`, runner and lease holder PID `1920604`. Check the recorded job exit, attempt seal and wave checks before the node seal and independent receipt review. The TASL-7 proposer span is sealed. Forest Cover follows ETTh1's node seal from base `f96069d0df2633a35402dd5dc85abf1f8885a6b3` and has no job ID. Compute recorded zero Paper B HTCondor jobs and Paper A job `760193` held. [Compute round][compute]
- **MetaMaze addendum 2.** The sealed `campaigns-wave1/attempt-1` timing STOP, TASL-2 session `g5-add2-mlgym-metamaze-c1-20261203-b`, PID `1740382`, awaits the author's disposition. The STOP and seal review was PASS WITH MINORS and zero audits ran. [Compute STOP][stop] · [Author decision][author]
- **T1 release.** Titanic's receipt is published and node 8 is sealed and excluded. Local's `local/20261130-10` awaits the MetaMaze disposition, ETTh1 and Forest Cover seals and receipts, P11 C15 assembly and release coverage, the frozen tails amendment and exact package review before the author's release signature. The train/dev receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate have separate read conditions. D.3b awaits arms freeze, the reviewed same-job smoke and its own signed launch under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local status][local] · [Signed PLAN][plan]
- **Paper C E2 a03.** Attempt `20261201T1430Z-a03` awaits the author's signature and a Compute launch card. Compute recorded no job ID. [Author queue][author] · [Compute round][compute]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round report | `f5bc3d42cef8a5b4618bdc09f9d3d01339e3e08f6e7371e5b8887921d41a0433` |
| Gate non-pass preview PDF | `1920b44b522fc298f89b4b83e3c18c916d1a539ab6546c571eb21c3139012858` |
| Gate pass preview PDF | `aada9f85e67db43c7b4a93e520860f234dd8c2f2b43db9ab40c43b74bca425c7` |

**Decided alone.** Used isolated Git metadata inside both assigned worktrees because the linked research Git directory rejected the fetch write. The local legacy LaTeX and PDFs match the published pre-migration snapshot. The older divergent claim-sheet edit and scratch work are preserved. Checked jobs through committed operational metadata and used released evidence for the manuscript checks. Submitted zero jobs. No new Writer STOP.

**Next round.** Fetch the queue and reports. Check ETTh1's recorded audit job, the MetaMaze disposition, the remaining T1 release checks and the a03 signature. Take the next ready Writer card when dispatched.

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
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/5caacf15453c488377c19ccd3add686766aab7ad/reports/20261203-10-local-round-etth1-aud2.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/adcfcfbbdcbf2b1025d5ceab5401e5c9689bb615/reports/20261203-11-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md
