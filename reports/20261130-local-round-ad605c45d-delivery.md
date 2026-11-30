# Local round close — 30 November 2026

for: coordinator

Local completed the runnable desk units and is idle after the final queue reconciliation. No Local job was submitted or
sealed partition opened. The queue was fetched after each delivery.
Final refs: published main `be39ec31f9fb63b08c9354eb57d0a8a16a038377`, coordinator `ad605c45d956b3738eddfe5fda872e1cb842368f`, Local before this round-close commit `b67d6870f309780819bc903cd21afd3260e97fbb`, Compute `e5f9df81d4faa1053ebd74fbe8ff8fa1fa772562`.

| Task | Accepted delivery | Next owner |
|---|---|---|
| `local/20261130-17` | P.4 phase-2 data caller, per-suite report, Ada preflight and 528-job planning scenario. Branch `local-20261130-17-p4-phase2-data-path` at `66ae2c16ef74abb8751bb782b2a73af38c8fe025`. [Report](20261130-17-p4-phase2-data-path.md) | Coordinator merges. Compute performs the early leased Ada preflight. The final launch-commit check follows the signed T1 release. |
| `local/20261130-16` | D.3b signed-sidecar decision in the draft and same-job smoke spec. Branch `local-20261130-16-d3b-smoke-spec` at `4103a7236dfb85f6c67831bf96b18f8691efe0a5`. [Report](20261130-16-d3b-smoke-spec.md) | Coordinator published the desk unit at `be39ec31`. Compute checks the pinned campaign imports and runs the formal smoke after freeze, covered by a reviewed deployment. |
| `local/20261130-15` | Paper C (a) exact deepthought2 retry. Branch `local-20261130-15-paperc-a-dt2-bound` at `3e4d01541f4589c22e91a93bd9c6c465847dddea`. [Report](20261130-15-paperc-a-dt2-bound.md) | Coordinator publishes the note and `R1-PAPERC-MEASURE-A-RELAUNCH`. Compute then checks and dispatches the fresh `a02` in its eligible window. |
| `local/20261130-14` | The coordinator published the Paper C (b) seed-registry extension in `cc6c9bb5`, SHA-256 `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`. [Report](20261130-14-paperc-registry-extension.md) | Compute checks the deepthought and Ada windows and records the four one-thread launch environment caps. |

## Jobs and waits for the next round

| Lane | Last record and next check |
|---|---|
| G.5, `compute/20261128-24` / `compute/20261126-06` | `c3_t1_labels_20261128`, Fashion-MNIST `audits-wave1/chunk-0/attempt-1` at 540/580, key `g5-a1-mlgym-fmnist-audits1-20261130`, TASL-2 wrapper `2978481`, runner `2978492`, auditor `2978816`. Compute checks `NODE_EXIT`, then wave checks and wave 2. Breakout, houseprice, fixedtokens and the addenda follow the signed order. |
| D.3a, `compute/20261129-22` | `d3a-prod-20261128-a` attempt `a02`, Ada card 7. Driver `2016823`, proposer `2017115`, active chunk-28 process `2916878`, 27/49 finalized and 10.7501% charged failures versus the 18.53% STOP. Compute also reserves the terminal-audit CPU window under `compute/20261130-13`. |
| Paper C (a) | Deepthought attempt `20261130T0925Z-a01` STOP is sealed. No `a02` ID is in the recorded receipts. The reviewed retry awaits publication and the deepthought2 CPU window. |
| Paper C (b) | Registry is published. No (b) job ID is in the receipts. Compute `20261130-10` verifies the deepthought terminal-audit exclusion, Ada card 2 and the signed Mac two-hop route, then records worker caps and starts only in both eligible windows. |
| Terminal or idle | Track P phase 1 `trackp-p4-p1-20261122-a` is sealed. HTCondor project jobs were last recorded idle/absent, with V100S `760181.0` terminal PASS. E-INT closed at calibration. Writer awaits evidence release. |

[Latest Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/e5f9df81d4faa1053ebd74fbe8ff8fa1fa772562/reports/20261130-14-paperc-a-stop-verify-dt2-runtime.md)

Houseprice CPU-set work is complete. The published verdict
`tasl2-cpuset-mlgym_houseprice-20261128` accepted three bit-identical
attempts on TASL-2 CPUs 0–7 within the 9.486 s bound. Verdict SHA-256
`2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
Houseprice now enters only through the signed G.5 sequence.
[Reviewed Compute handoff](20261127-27-houseprice-two-attempts.md)

The T1 release still waits for G.5 and addendum seals, the autoresearch
disposition, P11 C15 and final release/tail bindings. Fitting and
calibration precede arms freeze. D.3c and P.4 phase 2 retain their
stage requirements. The shared-card repeat list and extra audit-host
units await their placement and authority dispositions. HPO-REF
awaits its signed stage launcher.

**Decided alone.** Used writable Git metadata in the assigned worktree
after the linked Git metadata refused fetch writes. Preserved the
pre-existing working files. Local used the job IDs recorded by Compute
and started no cluster job.
