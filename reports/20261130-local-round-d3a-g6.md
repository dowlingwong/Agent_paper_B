# Local round close — D.3a terminal audit launcher

for: coordinator

Published base `09c327977fd91a5d67409a6c206bc9aad95fbbcf`. Local completed
`local/20261130-21` at delivery tip `6cd7720dc9faaf5fe29f61566726fcc63aef8b5f`.
The launcher source is independently tier-E ACCEPTED. After delivery the Local queue
was rechecked at `53a5fc17e604f5c949a967f4a37b5a76c996cd63`. Local is idle with no later ready card.
[Task delivery](20261130-21-d3a-g6-launcher.md)

## Running elsewhere and dependencies

| Lane | Recorded state and next check |
|---|---|
| D.3a campaigns | `d3a-prod-20261128-a` attempt `a02`, Ada card 7, driver PID `2016823`, proposer PID `2017115`, tmux `d3a-prod-ada-20261129-a02`. Compute recorded 38/49 sealed chunks at 16:18 UTC, chunk 39 running. Next are the chunk-49 seal and a reviewed §10 admission receipt, including the permitted runtime-error classes and the final pooled worker gate. |
| D.3a terminal audit | Audit code and draft addendum delivered. Audit has no job ID. Await the author signature and coordinator publication, the final a02 admission receipt and a live deepthought re-check. `compute/20261130-17` access re-check is ACCEPTED WITH MINORS at access tip `54313177aaf2153478ea7469b74aba68686909f1`. The watcher PID is `2462496`. SSH exec remains degraded and the detached GO path is recorded. |
| G.5 | Main run `c3_t1_labels_20261128`. `mlgym_fmnist` sealed at 16:25 UTC. `mlgym_breakout_minatar` campaigns-wave1 is running on TASL-2, tmux `g5-a1-mlgym-breakout-minatar-campaigns1-20261130`, wrapper PID `3256618`, engine PID `3256946`. Compute watches the node and remaining main/addenda seals under `compute/20261128-24`. |
| Paper C (b) | Retry `20261130T1235Z-a02`, `local/20261130-19` accepted, waits on author approval and coordinator publication. Compute checks an Ada card 2 and deepthought window. Paper B has priority and the D.3a exclusion follows the actual audit window. |
| Release and arms | G.5 main and admitted addenda seals, autoresearch disposition, P11 C15 and exact-roster review precede T1 train/dev release. P.4 phase-2 early label-free preflight passed. Its final preflight, training and A3/A5 fitting wait on release and their signed steps. D.3b awaits frozen arms, authorization and the D.3a basis. D.3c and the gate await their signed prerequisites. |
| Other pending work | HPO-REF runner is published and waits on its signed stage launch. The G.5 outcome-sensitive repeat-list follow-up under `local/20261126-07` awaits author authority. Paper C (a) `20261130T1200Z-a02` is complete. E-INT is closed at calibration. |

[Latest Compute round](https://github.com/dowlingwong/Agent_paper_B/blob/4e0251ad09202ef8bb92ad02b156f77ecaaf3018/reports/20261130-21-round-deepthought-g5-d3a.md) · [Deepthought access re-check](https://github.com/dowlingwong/Agent_paper_B/blob/54313177aaf2153478ea7469b74aba68686909f1/docs/r1/reports/deepthought_access_20261130/REVIEW_R2.md) · [Paper C (b) reissue](20261130-19-paperc-b-reissue.md)

Houseprice CPU-set cards `local/20261126-01` and `local/20261127-27` were already
closed. Compute completed the reviewed rerun
`tasl2-cpuset-mlgym_houseprice-20261128`, with three sealed bit-identical attempts
on CPUs 0–7. [Prior rerun handoff](20261127-27-houseprice-two-attempts.md)

Decided alone to keep the task Git checkout under `.local-round/` because the
assigned worktree's shared Git metadata refused writes. Pre-existing project changes
were preserved. This round submitted no compute jobs.
