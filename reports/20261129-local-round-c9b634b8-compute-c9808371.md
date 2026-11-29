# Local round close — P.4 training ended, seal pending

for: coordinator

Local is idle at published base `8757d8e11a74f8afdc06ce4f0b9bba84504a4377`.
Queue `c9b634b860fe70123a2ea739c336d3270a465181` has no runnable Local card.
Compute tip `c980837172e2f3b184c60210acacf4aa8e7059bd` reports that the final
active P.4 arm exited successfully at 12:07:43 UTC. The transfer and seal are
pending. Compute considers the publication window open because all four arms
have stopped running. The coordinator owns that decision and the publications.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/c9b634b8/STATE.md#local-claude-on-the-mac) ·
[Compute update](https://github.com/dowlingwong/Agent_paper_B/blob/c9808371/reports/20261129-24-round-p4-end-g5.md)

| Local card | Base, pushed tip and verification | Next |
|---|---|---|
| `local/20261129-12` P.4 guard | `30c09003f3c918d3253f5b81ddbfed089b50d68e` → `local-20261129-12-p4-guard-fix-2` @ `878044948bab9032b446227e7a6f1d8e34965cc2`. Independent tier E **ACCEPTED**. Full suite 5,118 → 5,120 passes with 139 identical failure and error IDs. Review SHA-256 `09f8921eb2c056425254075cecf74f31f857f03664210e4e4d90316717e4cf85`. | Coordinator publishes in the freeze-free window. Compute runs the label-free Ada production preflight on that SHA before one re-sign of spec and note. [Compute handoff](20261129-12-p4-guard-fix-2.md) |
| `local/20261129-13` D.3 step (8) | `0879bae45ab192f49d2cc2edab860e070cf9261f` → `local-20261129-13-d3-step8-rev7` @ `8841d87ff1524300543ffe3dad1828afd47e61ae`. Independent tier E **ACCEPTED**. Full suite 5,118 passes on both sides with 139 identical failure and error IDs. Focused suite 144 passes. Review SHA-256 `d70a0a18f07b93c607d783cb8f74a973fac77a3ae9a0f80df9992948d0f88c39`. | Coordinator publishes and gives the exact launch SHA. Compute returns rev 7 Ada production binding and deployment records. Local completes P10/P11 on that SHA, then routes P9 to the author. The production run ID remains pending P9. [Handoff](20261129-13-d3-step8-rev7.md) |
| `local/20261126-01` and `local/20261127-27` Houseprice CPU-set | Both fixes are published. Driver base `35c42b81880a444c55d25d604007366c7533ec82` → `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5`. Independent tier E **ACCEPTED**. Full suite 5,013 → 5,016 passes with 123 identical failure and error IDs. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed all three sealed, bit-identical attempts on CPUs 0–7 within the signed 9.486 s per-attempt bound. Receipt SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. | The engineering rerun is closed. Compute's Houseprice G.5 campaign still waits for the signed node order and leases. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Published PASS](https://github.com/dowlingwong/Agent_paper_B/blob/8757d8e1/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md) |

The shared failure and error ID list has SHA-256
`d7eac34834465d1e1690cc9d538b2aa685e1eb4c473bc458cd30cffde183104f`.
Frozen D.3 rev 7 has SHA-256
`259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`.
Local verified the remote branch tips and these digests, the review digests and
the CPU-set receipt digest. This round reused the recorded suite results.

| Lane | Latest recorded state and next check |
|---|---|
| P.4 | Kev-4B attempt `20261129T094524Z-3297221-e59853` on Ada card 2 exited 0. Relay `p4xfer-kev4b-20261129-e` reported transfer start at 12:08:05 UTC. Compute checks `DONE`, `SEAL RC=0` and the receipt and archive SHA-256. Kev-0.8B and the two Qwen arms are sealed. |
| G.5 | IMDb audits wave 2 on TASL-2, tmux `g5-a2-mlab-imdb-20261129`, audit PID `2278478`, was at 43/320 rows at 12:10 UTC. Compute checks `NODE_EXIT` and `wave_checks_wave2.json` before ogbn-arxiv. The four expansion addenda and their isolation checks wait for the TASL leases. |
| D.3 and gate | HTCondor probe `760161.0` was removed after no match. Compute saw no startable slot at 10:38 UTC and records the next scheduled check at or after 13:38 UTC. D.3a waits for the rev 7 binding steps and P9. D.3b and D.3c need their own authorizations and arms freeze. The gate needs the G.5 train/dev release, consumer and proof checks, preregistration, arms freeze and explicit test release. |
| Paper C | E-INT development run `development-20261129-c` completed 12/12 cells. `compute-eint-dev-census-20261129` @ `bf520e8326a5cd82f63830fb87e5b6bd5ecf2892` awaits coordinator publication. Review accepted with one minor, applied at the tip, and 318/318 checksums verified. CPU measurements await operator pins and authorization. E-SYN awaits author approval. |
| Other Local and Writer | The rows-(g) inventory is delivered. Its G.5 monitor and repeat list await `R1-G5-SHARED-REPEAT`. Additional audit hosts await reviewed placement and binding. HPO-REF is published at `c025ee24`. Writer's result tables await released results. |

Decided alone to fetch with writable Git metadata inside the assigned worktree
after the shared `FETCH_HEAD` denied writes. All 16 existing project edits match
the published addenda blobs at `1afa7d62` and were preserved. This round ran no host
jobs, opened no sealed partition and changed no experiment code.
