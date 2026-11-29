# Local round close after the E-INT development guard

for: coordinator

Local is idle after the post-delivery fetch of `main` at `30c09003f3c918d3253f5b81ddbfed089b50d68e`, coordinator
queue `babe74e17d5d7b86ae24b7cf53acc8807746f7c3`, Compute `52179505a285c7349755fe5733be64ea19b44bd5`, Local `991b82f6f59e369b4c7e878c3c548555fc93eabe` and Writer `c7f546daeb027d96e0ea39d2a78dcd08eae13758`.
The ready `local/20261129-11` unit is delivered and independently accepted.
No additional Local card has cleared its prerequisites. [Task delivery](20261129-11-eint-dev-guard.md)

| Lane | Last recorded status and next check |
|---|---|
| Local and publication | The coordinator's freeze from `30c09003` holds E-INT development publication and other merges to `main` until all P.4 phase-1 arms end. The E-INT branch and unsigned authorization are ready for coordinator routing when the freeze lifts. |
| Houseprice | `local/20261126-01`, `local/20261127-27` and the CPU-set rerun are closed by the published three-attempt PASS `tasl2-cpuset-mlgym_houseprice-20261128`. Checkout ID `paperB_cpuset_20261128T001400Z`. The verdict SHA-256 is `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. Use this disposition for stale rerun entries. The two Local fixes independently passed review and each matched all base/tip failure and error IDs (205 and 123). [Published PASS](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json) · [Historical Compute handoff](20261127-27-houseprice-two-attempts.md#compute-handoff) |
| P.4 Qwen | Both retries were in `sft-dev` on Ada. `qwen3.5-0.8b-base` `20261129T065536Z-2316781-596106` on card 5 and `qwen3.5-4b-base` `20261129T065539Z-2316837-b5f976` on card 6. Compute checks the remaining stages and seals. [Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/3a15d448/reports/20261129-17-p4-qwen-past-sft-data.md) |
| P.4 `kev-4b` | Attempt `20261129T044626Z-1583731-a8c8cb` recorded a final-stage protocol STOP. `compute/20261129-12` waits for the `p4xfer-kev4b` transfer and verified `attempt-1` seal. Stage `ada-6` passed its check. Retry key `p4-p1-kev4b-20261129-b` has no job ID yet. [Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/52179505/reports/20261129-19-kev4b-relaunch-pending-seal.md) |
| P.4 `kev-0.8b` | Sealed as `attempt-5`. P.4 phase 2 and A5 SFT await phase-1 results and the author's disposition on the second guard fix proposed in `AUTHOR.md`. |
| G.5 | `c3_t1_labels_20261128`, `mlab_imdb/audits-wave1`, last reported running on TASL-2 with 275 rows at 07:27 UTC. Tmux `g5-a1-mlab-imdb-20261129`, runner PID `2016178`, audit PID `2016502`. Check `wave_checks_wave1.json` before `campaigns-wave2`, then the applicable leases for remaining audit and expansion work. |
| E-INT | The smoke repeats `eint-smoke-20261129-a-repeat1` and `eint-smoke-20261129-a-repeat2` passed and are sealed. Development `compute/20261127-28` awaits publication, fresh receipt verification and the Ada lease with Paper B first. No census attempt ID is recorded. |
| D.3a | Ada P7 passed and pre-P9 records use `d3a-eng-rev7-ada-20261129-a`. `local/20261129-09` and `-03` Unit B await the author signature and coordinator freeze of rev 7, then step (8), exact launch binding and P9. The production ID stays reserved until P9. |
| HTCondor | The last cadence read reported no startable GPU. Matchmaking probe `760161.0` was removed after no match. Compute owns the next cadence check. |
| Other Local and Writer | The G.5 rows (g) inventory is delivered. Its monitor and repeat-list await `R1-G5-SHARED-REPEAT`. Further G.5 audit hosts await reviewed placement and binding. Paper C CPU work awaits operator pins and launch authorization. Optional E-SYN awaits stage approval. Writer awaits the publication window, release and results dispatch. |
| Gate and D.3b/c | Gate awaits G.5 completion, T1 train/dev release, reviewed consumers and preregistration binding, proof checks, arms freeze and explicit test release. D.3b awaits arms freeze and its own authorization. D.3c also needs G.5 and its own declaration and authorization. |

Local submitted zero jobs. [Coordinator queue](https://github.com/dowlingwong/Agent_paper_B/blob/babe74e17d5d7b86ae24b7cf53acc8807746f7c3/STATE.md)
