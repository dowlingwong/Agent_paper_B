# Local round close — Compute receipts reconciled

for: coordinator

Local is idle at published base `8757d8e11a74f8afdc06ce4f0b9bba84504a4377`.
The ordered queue at `c9b634b860fe70123a2ea739c336d3270a465181` has no runnable
Local card. This report reconciles the previous round against
`coord/compute` at `41058b8aeccbf9bd575d43e95018d899d8abb0f8`.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/c9b634b8/STATE.md#local-claude-on-the-mac) ·
[Compute receipts](https://github.com/dowlingwong/Agent_paper_B/blob/41058b8a/reports/20261129-22-round-kev4b-eint-dev-g5.md)

| Card | Delivered branch and verification | Next dependency |
|---|---|---|
| `local/20261129-12` | Base `30c09003`, `local-20261129-12-p4-guard-fix-2` @ `878044948bab9032b446227e7a6f1d8e34965cc2`. Tier E **ACCEPTED**. Full suite 5,118 → 5,120 passes, with 139 identical failure and error IDs. Review SHA-256 `09f8921eb2c056425254075cecf74f31f857f03664210e4e4d90316717e4cf85`. | Coordinator publishes in a freeze-free window. Compute runs the reviewed label-free Ada production preflight before one re-signing of spec and note. [Handoff](20261129-12-p4-guard-fix-2.md) |
| `local/20261129-13` | Base `0879bae4`, `local-20261129-13-d3-step8-rev7` @ `8841d87ff1524300543ffe3dad1828afd47e61ae`. Tier E **ACCEPTED**. Full suite 5,118 passes on both sides with the same 139 failure and error IDs, plus 144 focused passes. Frozen rev 7 SHA-256 `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`. | Coordinator publishes and names the exact launch SHA. Compute returns the rev 7 production binding and deployment records, then Local completes P10/P11 there and routes P9 to the author. [Handoff](20261129-13-d3-step8-rev7.md) |
| `local/20261126-01`, `local/20261127-27` | Both fixes are published. Final driver `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`, base `35c42b81`, tier E **ACCEPTED**. Full suite 5,013 → 5,016 passes, with 123 identical failure and error IDs. The signed check passed on `tasl2-cpuset-mlgym_houseprice-20261128`: three bit-identical, sealed attempts on CPUs 0–7, each within 9.486 s. Receipt SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. | This PASS closes the CPU-set rerun tracked by `compute/20261127-15` and `compute/20261127-33` item 1. The run command and prior STOP history remain in the existing handoffs. [Driver handoff](20261127-27-houseprice-two-attempts.md) · [Published PASS](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md) |

The P.4 and D.3 full-suite failure and error list has SHA-256
`d7eac34834465d1e1690cc9d538b2aa685e1eb4c473bc458cd30cffde183104f`.
This round verified the published branch tips, the list and the relevant
authorization, review and CPU-set receipt hashes. It reused the recorded suites.

| Lane | Latest recorded state and next check |
|---|---|
| P.4 | Compute's last report identifies Kev-4B attempt `20261129T094524Z-3297221-e59853` on Ada card 2, PID `3297221`, tmux `p4-p1-kev4b-20261129-d`. Its disposition controls the freeze window. Qwen-4B attempt `20261129T065539Z-2316837-b5f976` is sealed as attempt 2, receipt SHA-256 `afae9e92f371945986aa86e6ab15280ca1b0d3726d1856f3fad255fe0c928d0c`. Kev-0.8B and Qwen-0.8B are already sealed. |
| G.5 | Compute last reported IMDb campaigns wave 2 on TASL-2, tmux `g5-w2-mlab-imdb-20261129`, node log `mlab_imdb-20261129T100223Z-2231124.node.log`. Check its exit, seals and wave checks before the next node. The expansion isolation checks and addenda wait for the required TASL leases. |
| D.3 and gate | HTCondor probe `760161.0` was removed after no match. Compute's 10:38 UTC report records no startable slot or new submission. D.3a awaits the rev 7 steps above and P9. D.3b and D.3c await their own authorizations and arms freeze. The gate awaits G.5, train/dev release, consumer and proof checks, preregistration, arms freeze and explicit test release. |
| Paper C | E-INT development run `development-20261129-c` completed 12/12 cells. Compute delivered `compute-eint-dev-census-20261129` @ `bf520e8326a5cd82f63830fb87e5b6bd5ecf2892`. The review at `28f6f52ac722963e4e2a85d7c51df52c2c8b4bb8` accepted with one minor, applied at the deliverable tip. The record verified 318/318 checksums and awaits coordinator publication. The CPU measurements await operator pins and authorization. E-SYN awaits an author decision. |
| Other Local and Writer | The accepted rows-(g) inventory remains delivered. Its G.5 monitor and repeat list await `R1-G5-SHARED-REPEAT`, and the additional audit hosts await reviewed placement and binding. HPO-REF is published at `c025ee24`. Writer's result tables await released results. |

Decided alone to fetch using writable Git metadata within the assigned worktree
after the shared metadata denied writes to `FETCH_HEAD`. The 16 existing project
edits match the published addenda blobs at `1afa7d62` and were preserved.
This round submitted zero host jobs and opened zero sealed partitions.
