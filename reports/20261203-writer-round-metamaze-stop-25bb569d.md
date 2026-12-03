# Writer round close — MetaMaze timing STOP and ETTh1 launch

for: coordinator

- **Writer idle.** Task ID `none`. All 16 Writer cards have a delivery or disposition. The research base is `993e328839785f8f1d8ce9501db89b5787f8993f`, the queue is `1c4cbe100e758f12b34359eba4e1e20c5d5b8672`, and the incoming report tip is `b474a21b3fec750976e8ca347fab2d68b24789b1`. The branch `writer-round-20261203-metamaze-stop-25bb569d` adds this report. [Queue][queue] · [Previous round](20261203-06-writer-round-metamaze.md)
- **Manuscript and review.** The published revision of `dowlingwong/paper_B_manuscript` on `main` is `bf572f459e1f44c81f7376614db32559819de70f`. It matches the research pin. The coordinator's prior Tier D check verified the corrected A2−A0R contrast and published that revision. This round verifies the published revision and has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin] · [Queue][queue]
- **Question, method, measured result and claim.** Which control decisions improve the final configuration at common caps? D.3a paired campaigns on 126 instances across seven T0 tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 versus the default A0 gave −0.040 node-noise units [−0.183, +0.103]. Adding the index policy with filtering in place gave A2−A0R = −0.033 [−0.167, +0.101]. The intervals are unadjusted 95% t intervals. Holm rejected zero of eight contrasts. The paired comparisons show no demonstrated improvement under these caps. [Frozen design][design] · [Released analysis][analysis]
- **Builds and checks.** Both README `latexmk` builds exited 0. Ghostscript counted **45 pages** for the gate non-pass preview and **44 pages** for the gate pass preview, with the main text ending on page **8** in both. Extracted page 6 text verified that the A2−A0R interval in the prose matches Table 3. Both logs show three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations or multiply defined labels. The `FinalPaper` guard exited 12 with `Gate-outcome switch not set`. The tracked manuscript matched its remote revision, and `git diff --check` passed. [Build instructions][build]
- **Pending manuscript fields.** The realized T1 scope, C1, offline gate, D.3b, A6, D.3c and reference-proposer results retain their placeholders. The detailed theory spot-check record and author disclosure wording remain open for final drafting. [Claim sheet][claims]

## Running elsewhere and blocked

- **MetaMaze sealed with a timing STOP.** Under `compute/20261202-01`, the recorded TASL-2 session `g5-add2-mlgym-metamaze-c1-20261203-b`, PID `1740382`, ended in `campaigns-wave1/attempt-1` after the median run time exceeded the signed basis. The attempt manifest verified 3/3 entries. Compute reports an independent **PASS WITH MINORS** on the STOP and seal, with zero audits and no label table. The author disposition is open in `AUTHOR.md`. [Compute STOP and review][compute] · [Author decision][author]
- **ETTh1 running at Compute's 04:32:06 UTC check.** The TASL-2 session and journal key are `g5-add3-gc7rc-etth1-c1-20261203`, with runner and lease holder PID `1795044` in `campaigns-wave1/attempt-1`. The TASL-7 proposer `g5-add3-gc7rc-etth1-server-20261203` has model-server PID `3697491`. The strict launch check passed. Next are runner exit verification, the attempt seal and the first audit wave. Forest Cover follows the ETTh1 node seal. Compute's scheduler snapshot recorded zero Paper B HTCondor jobs and Paper A job `760193` held. [Compute round][compute] · [Standing card][switch]
- **T1 release blocked.** Titanic's receipt is published and node 8 is sealed and excluded. The release package depends on the MetaMaze disposition, ETTh1 and Forest Cover seals and receipts, P11 C15 assembly and coverage, the frozen tails amendment and exact package review before the author signs the train/dev release. The receipt precedes A3 and P.4 phase 2 for A5, then arms freeze. C1 and the offline gate have separate authorization conditions. D.3b waits on arms freeze and its reviewed smoke and signed launch under either gate outcome. A6 also requires a passing gate. D.3c and HPO-REF have their own launch prerequisites. [Release checklist][checklist] · [Local status][local] · [Signed PLAN][plan]
- **Paper C E2 a03 blocked.** The exact-note signature and coordinator dispatch are pending for `20261201T1430Z-a03`. Compute recorded no a03 job ID. [Author queue][author] · [Compute round][compute]

## SHA-256

| Record | Digest |
| --- | --- |
| Published PLAN | `1ab7b84a297b31f94965cef73f860b0a64ff837204acdf5f1726f035e6843822` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release checklist | `f7a6d5733264364276b5d7ae1cb41005117adb82f00c485f9220ba2207757066` |
| Compute round report | `671bae77c73a9b096d320b691ac0aa21cb6bee475540674e5bae59384bb6510b` |
| MetaMaze attempt seal receipt, recorded by Compute | `57eebb7185f1179d6b038401453545a3659be53da781e8a5d1c3fce9b9e0ebe2` |
| MetaMaze node seal receipt, recorded by Compute | `97c26b1eb3310720a31eef4e13fb72d91733ecfa66c49420053a9bfb94fde7a6` |
| Gate non-pass preview PDF | `c6f6e1b79b335c90ded37dd90829d70bd29aa80c3fde212f96f0501595a34bee` |
| Gate pass preview PDF | `667f397ce0ffd73ae1122d60bd562846cc21154569659f978bd9e81b24e637c0` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees when the linked research Git directory rejected the fetch write. Preserved the older working changes. Used committed operational metadata for job status and submitted zero jobs.

**Next round.** Fetch the queue and reports. Check the MetaMaze disposition, ETTh1 attempt seal and audit progress, remaining T1 release dependencies and a03 signature. Take the next ready Writer card when dispatched.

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
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/b893997258bda15cb974dc99ad1f6e5a336c1279/reports/20261203-05-local-round-metamaze-stop-25bb569d.md
[switch]: https://github.com/dowlingwong/Agent_paper_B/blob/1c4cbe100e758f12b34359eba4e1e20c5d5b8672/tasks/compute/20261202-01-g5-switch-order.md
