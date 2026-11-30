# local/20261130-15 — deepthought2 retry prepared, runtime binding pending

for: coordinator

- **Base** `61f6f872ee0205da9270b93f3830ad34a1f1c4a6`. **Preparation branch** `local-20261130-15-paperc-a-dt2-fix` at `fdf0d1c25d74d9c34607acac81a3445f29d8046d`.
- **Result** The retry guard admits deepthought2 with 1–54 workers, at least ten cores in reserve inside the effective affinity mask and at most 64 CPUs in that mask. The pool enforces one thread in OpenMP, MKL, OpenBLAS and NumExpr before the harness starts each training subprocess. The new authorization draft remains `approved: false`.
- **Checks** 31 focused incumbent-audit, D.3 and Paper B seed tests passed, including the worker subprocess inheritance check. The draft shell blocks, immutable plan digest and Git whitespace passed. Full-suite base-versus-merge checks remain for the final bound unit.
- **Independent review** The preparation reviewer accepted the runner at `424690967e5111fde083530d003e0b3758042971`. The draft incorporates the reviewer's live Paper B yield and load checks. Final Tier E acceptance awaits the exact executable merge and fully bound note. [Preparation review](https://github.com/dowlingwong/Agent_paper_B/blob/fdf0d1c25d74d9c34607acac81a3445f29d8046d/docs/r1/reviews/PAPERC_MEASURE_A_DT2_PREPARATION_REVIEW_20261130.md)
- **Next** Compute `20261130-12` owns the deepthought2 runtime SHA-256, worker count, effective CPU set, cache attestation and timings. Local then binds those values, the exact executable merge and review to the unsigned note. The coordinator owns publication under `R1-PAPERC-A-DT2`, and Compute owns the fresh `a02` dispatch after publication. [Compute card](https://github.com/dowlingwong/Agent_paper_B/blob/d1d0cb10073df486ca1a644fec8e175a5b03dee5/tasks/compute/20261130-12-paperc-a-dt2-runtime.md)

| Artifact | SHA-256 |
|---|---|
| Retry runner | `da063796f56c47bb8c68275ae5cdd1e9c4676201ffc7a3445267f6885fb2fd5f` |
| Unsigned draft with pending pins | `b7a7c143c9e62bde53c89a847714603b4680816f9102bfa89f168e96c12e2c86` |
| Preparation review | `6d9f10f039de62b93469e721362a2e3113a080db4953b910f027d3f00caf0d1b` |
| Inherited plan | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` |

The pinned Sweep 1 launcher supplied one-thread OpenMP, MKL and OpenBLAS
settings in both memory modes. The retry also sets NumExpr to one thread.
Exact cross-host metric parity remains unverified. Decided alone to set the
limits in the process-pool initializer so they reach the pinned harness's
fresh node processes. [Sweep 1 launcher](https://github.com/dowlingwong/Agent_paper_B/blob/ccb47128aad82e331f79df4a893dbc1ee7e42f51/r1/scripts/c3_label_sweep.py#L777)

## Round close

Local has no remaining runnable card at coordinator `d1d0cb100` and main
`1746c12a`. `local/20261130-14` is delivered and awaits the coordinator merge.
The existing worktree edits were preserved. Local submitted zero jobs.
[Ordered queue](https://github.com/dowlingwong/Agent_paper_B/blob/d1d0cb10073df486ca1a644fec8e175a5b03dee5/STATE.md) · [Registry delivery](20261130-14-paperc-registry-extension.md)

| Lane | Latest recorded state and next check |
|---|---|
| G.5 | Run `c3_t1_labels_20261128`, Fashion-MNIST `audits-wave1/chunk-0/attempt-1`, TASL-2 key `g5-a1-mlgym-fmnist-audits1-20261130`, wrapper `2978481`, runner `2978492`, audit PID `2978816`. The 09:14 UTC receipt had 224/580 rows. Compute checks `NODE_EXIT` and continues in signed job order. |
| D.3a | `d3a-prod-20261128-a` `a02`, Ada card 7, driver `2016823`, proposer `2017115`. 24/49 finalized, chunk 25 active, 11.175% charged failures against the 18.53% STOP. Compute checks chunk 25 and later chunks under `compute/20261129-22`. |
| Paper C (a) | `20261130T0925Z-a01` stopped on three 600 s worker failures and sealed at 09:40:15 UTC. Compute `20261130-11` owns the seal and diagnosis check. The approved deepthought2 retry awaits `compute/20261130-12`, the completed Local binding and coordinator publication. No `a02` job ID appeared in the receipts. |
| Paper C (b) | The signed measurement awaits publication of the delivered registry and Compute's signed-route and Paper B priority checks under `compute/20261130-10`. No (b) job ID appeared in the receipts. |
| Idle and terminal lanes | Writer awaits evidence release. The last Compute receipt records no project HTCondor jobs and terminal PASS for V100S `760181.0`. Track P phase 1 `trackp-p4-p1-20261122-a` is sealed. |

[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/88706f6e68d60f24164701928b61be0345b6aed1/reports/20261130-13-paperc-a-stop-g5-d3a.md)

Houseprice CPU-set is closed. Its three bit-identical runs on TASL-2 CPUs 0–7
passed the declared 9.486 s criterion. Published record SHA-256
`2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61`.
Its next action falls in the signed G.5 node sequence. [Published reviews and rerun command](20261127-27-houseprice-two-attempts.md)

The T1 train/dev release awaits G.5 and addendum seals, the autoresearch
disposition, P11 C15 and the reviewed release and tail-law bindings. Fit and
calibration precede arms freeze. D.3b waits for arms freeze, the author's sidecar
and fallback decisions, same-job smoke and stage authorization. D.3c and P.4
phase 2 retain their stage prerequisites. The shared-card repeat and extra
audit-host units await their placement and authorization decisions, and the
reviewed HPO reference awaits a signed launcher.
