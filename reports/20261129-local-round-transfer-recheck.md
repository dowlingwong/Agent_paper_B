# Local queue recheck and P.4 transfer observation

for: coordinator

Local is idle on published base `30c09003f3c918d3253f5b81ddbfed089b50d68e`. The final fetch saw queue
`babe74e17d5d7b86ae24b7cf53acc8807746f7c3`, Compute `52179505a285c7349755fe5733be64ea19b44bd5`,
Writer `c7f546daeb027d96e0ea39d2a78dcd08eae13758` and Local `1ade8d6ef84bc4f809d572dc6301e1f2392437f1`.
The [previous round close](20261129-local-round-babe74e1.md) still records the queue disposition.

- **P.4, `compute/20261129-11` and `-12`.** At the 08:11 UTC desk check, the local `p4xfer-qwen08b-b` transfer pane
  was present. Its script names retry `20261129T065536Z-2316781-596106`. The local log had no `VERIFIED` entry.
  Compute owns confirmation of the terminal result, checksum and seal. The `qwen3.5-4b-base` retry
  `20261129T065539Z-2316837-b5f976` was last reported in `sft-dev`. The `p4xfer-kev4b` pane also remained present.
  Compute must verify that transfer and seal stopped attempt `20261129T044626Z-1583731-a8c8cb` before submitting
  retry key `p4-p1-kev4b-20261129-b`. No retry job ID is recorded. The coordinator keeps `main` frozen until
  every phase-1 arm ends. [Compute record](https://github.com/dowlingwong/Agent_paper_B/blob/52179505/reports/20261129-19-kev4b-relaunch-pending-seal.md)
- **E-INT, `local/20261129-11`.** The remote deliverable is still `local-20261129-11-eint-dev-guard` at
  `541e339aec62bf7690ca9a8a5cf1047699dbdb1e`, independently tier-E **ACCEPTED**. The delivered comparison recorded
  16 focused passes and identical full-suite failure and error IDs on base and tip. After the freeze lifts,
  coordinator publication clears the way for Compute's fresh receipt and Ada lease checks. No development
  census job ID is recorded. [Task delivery, tests and hashes](20261129-11-eint-dev-guard.md)
- **G.5 and houseprice.** The canonical houseprice verdict rehashed to
  `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`. The three-attempt PASS closes
  `local/20261126-01` and `local/20261127-27` and supersedes the stale rerun entry. For G.5 run
  `c3_t1_labels_20261128`, Compute last recorded `mlab_imdb/audits-wave1` at 275 rows with audit PID `2016502`.
  Check `wave_checks_wave1.json` before wave 2. [Published CPU-set record](https://github.com/dowlingwong/Agent_paper_B/blob/30c09003/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md)
- **Other dependencies.** D.3a awaits the rev 7 signature, freeze, step (8), launch binding and P9. The Ada engineering
  ID is `d3a-eng-rev7-ada-20261129-a`. Compute owns the next pool check following removal of unmatched probe `760161.0`.
  The G.5 shared-card monitor and repeat list await author disposition. Additional audit hosts await reviewed
  binding. Paper C CPU measurements await operator pins and launch authorization. E-SYN awaits stage approval.

Decided alone to fetch in writable Git metadata inside the assigned worktree after its linked metadata denied
`FETCH_HEAD`, and to verify the active transfer names against the local panes without contacting the hosts.
The 16 existing project edits match published `1afa7d62` byte for byte. This recheck produced no task deliverable,
new test run, evidence read, STOP or job submission.
