# Local round close — reviewed T1 production handoff

The post-delivery fetch found published main
`03f9b24792d5ef7d2b42c35e9f53f2cab61cc4b4`, coordinator queue
`4daa996d3381503dde9b4b4d5d47d88111da7fff`, and Compute report channel
`2918aa2a4ecbd8db6b92d00b3c50ce0f8e6b5b6b`. The queue update added
no Local task. The coordinator snapshot predates Local's delivery of
`local/20261206-08` in report commit `e0328d908bdc75d86ab6979eb5ad7cfb876f27f6`.

| Lane | State | Next dependency or recorded job |
| --- | --- | --- |
| Local | Idle after delivery | `local/20261206-08` branch `local-20261206-08-t1-neg-inf-production-package` at `57f763ebcca681d9d0606d64a8daf3d42d5eab7f`, tier E ACCEPTED at `54fb1058c`, full-suite base and tip matched all 230 failure/error IDs. [Delivery and hashes](20261206-25-t1-neg-inf-production-package.md) |
| T1 train/dev | Coordinator publication and dedicated Compute dispatch pending | Proposed TASL-2 attempt `t1-traindev-release-20261206-neg-inf-a1`. Its publication SHA, host check and duplicate check come with the new card. Prior 5 Dec attempts are closed without a receipt. The C15 ignored-log follow-up remains on `compute/20261206-06`. A3/A5, P.4 phase 2 and arms freeze await the reviewed train/dev receipt. T1 test release requires its separate authority. |
| Qwen4 Exp 1 `compute/20261206-03` | Remote inference active as of the coordinator's read-only recovery check | deepthought2 tmux `qwen4-serve-dt2-20261206` (pane PID `2554798`, L40S 0) and `qwen4-teach-train-dt2-20261206` (pane PID `2556004`, train followed by dev). Check `/ceph/dwong/qwen4_20261206/teach.status` and `logs/teach-{train,dev}.log`. The coordinator restarted the Compute worker after its CLI timeout. Kev-4B dev completed on Ada per the same check. Scoring waits for accepted producer and prediction records. |
| Qwen4 Exp 2 `compute/20261206-04` | Waiting | Accepted Qwen4 training predictions and split checks from Exp 1. The Local package is published. |
| Qwen4 Exp 3 `compute/20261206-05` | Runtime preparation on Compute | Accepted published paired spec. Check separate matching proposer runtime, host placement and smoke before collecting paired campaigns. The refreshed queue contained no campaign job ID. |
| Paper C fork | Completed and published | deepthought2 attempt `20261205T0000Z-fork01` sealed 48/48 pairs, published at `90af5eba`. The next A/B decision needs one author choice. |
| Houseprice CPU-set | Closed | The fix `47df6f55` is published. Exact Compute rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed three sealed attempts, with accepted evidence at `d173ceb3`. |
| Other pending work | Dependencies remain | HPO-REF awaits its signed stage launcher. D.3c waits for the T1 release, frozen arms and its own authorization. Rows (g) disposition remains with the author. TASL-7 NVML and Ada root capacity remain host-owner items. |

Decided alone to preserve the assigned worktree's existing edits and run desk
verification with isolated Git metadata. This round submitted zero jobs.
