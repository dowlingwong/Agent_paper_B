# T1 release inputs — sealed G.5 addendum 1 `mlgym_titanic` (Compute record)

Task `compute/20261202-03` (T1 release inputs), addendum continuation under the standing G.5 card
`compute/20261202-01`; read-only, between G.5 job checks. From
`docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` on `main` `ef34c2e6`
(the row "Compute supplies the addendum seals and any registered remote-chunk metadata as the runs
finish"). Base `ef34c2e6a00559f0caa30416714025afc7ac2ea7`. This record supplies the node receipt
digest, the attempt ledger and the seal verification for the sealed addendum-1 node. It launches no
job, moves no file and re-seals nothing.

## Method

- Host TASL-2, read-only. Sealed root:
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_1/mlgym_titanic/`.
- For every sealed attempt under the node, `SHA256SUMS` was verified in place with
  `sha256sum -c SHA256SUMS`; all 7 records returned rc 0. The attempt's `SEAL_RECEIPT.json` was
  hashed; `job_record.json` supplied `engine_rc`, `stop`, `stop_class`, `K`, `gpu_seconds`,
  `out_tar_sha256`, `lease`, `cpu_leases` and `affinity`; `diagnostics.json` supplied the independent
  `stop`/`K` fields and the wave-5 seed counts where present.
- No sealed payload (`out.tar`, campaign ledger, audit rows) was opened; this record carries counts,
  digests, process/lease metadata and verdicts only. No label value was read.
- The collector and its full JSON output accompany this record as `collect_seals.py` and
  `seals_addendum_1.json`.

## Verdict

**PASS — the sealed addendum-1 `mlgym_titanic` node is internally consistent and fully sealed.**
7 sealed attempts; every one has `engine_rc 0`, `stop: null`, `stop_class: null`, `diag_stop: null`,
`K = 10` in its job record (the five audit `diagnostics.json` files also carry `K = 10`; the two campaign diagnostics have no `K` field), and a passing `sha256sum -c`. The node receipt ends
`wave 2 checked`. Total measured time across the 7 attempts is **96,929.7 GPU-s = 26.9249 GPU-h**
(6.335 % of the signed 425 GPU-h reporting threshold). All 7 attempts record `worker_host: TASL-2`
and `addendum_note_sha256 c30dc657…`; no TASL-7 audit chunk is registered for this node in the sealed
tree.

## Node receipt

| Item | Value |
|---|---|
| `_node/SEAL_RECEIPT.json` sha256 | `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080` |
| Sealed (UTC) | `2026-12-03T02:48:11Z` |
| Ended | `wave 2 checked` |
| Kind / run id | `node` / `c3_t1_labels_20261128_addendum_1` |
| Seal mode | `procedural` |
| Addendum note sha256 | `c30dc6573427863855ba1bce180cbdbab37fec1fb1ca30df13899e72823441e7` |
| Spec sha256 | `2b68a4f40212acbc30a84867486e07ae6485efd4134a4cb778392f2e9f50ad5b` |
| Sealed attempts | 7 |

Node-level copied files (sha256 from the node receipt):

| File | sha256 |
|---|---|
| `wave1_plan.tar` | `228f5b67663b4b6d8b95465a8f360868bfbc084a3a76c80acde1caa91b62f064` |
| `wave1_plan_index.json` | `016b3ebe9d41c6cf5ab7ba32eca18ac06ea00541c200c533f9cdc4b3a3d8b069` |
| `wave2_plan.tar` | `9ae235b1f484c3359b72ef4e478956c634402f4774ea95430bba74f4b9914b69` |
| `wave2_plan_index.json` | `52f340863b57bcf8267186499e93ed3aec0f4cd49757738f193050459d29748f` |
| `wave_checks_wave1.json` | `369c8be44bf19bcf9ba0c394fc41dc55c73dec9eb34410b54dcfba681d532830` |
| `wave_checks_wave2.json` | `242d5f66580220f4e638bb9cc106208e138adad3314cb3afce6a06c1f010e468` |

## Attempt ledger

| Attempt (node-receipt order) | Seal receipt sha256 | `engine_rc` | `stop` | K | GPU-s | `sha256sum -c` |
|---|---|---|---|---|---|---|
| `campaigns-wave1/attempt-1` | `4b3bd583cf3aeb4c6ceed44c901a5a0be7754e81001f3e6395dddb33c3dc9e4a` | 0 | `None` | 10 | 4,184.0 | PASS |
| `audits-wave1/chunk-0/attempt-1` | `792025adafc877c65b31ae542f404e2ff5086f6f783fd695044fc84b602c10c4` | 0 | `None` | 10 | 22,555.9 | PASS |
| `audits-wave1/chunk-1/attempt-1` | `0ec910b93f14ed4033727f310e1c5d9b1cdc3e451d0815d7aec84c3298a45666` | 0 | `None` | 10 | 5,249.3 | PASS |
| `campaigns-wave2/attempt-1` | `c73e4bd2d6ebbaf2fa6fcfa85f9e97957d3fe140766af0baf40415e8b4d5d08b` | 0 | `None` | 10 | 8,940.8 | PASS |
| `audits-wave2/chunk-0/attempt-1` | `f6982c882219577017a59f859b803eff753e2d9aa8995a79b67203ab16c3c0c8` | 0 | `None` | 10 | 21,551.9 | PASS |
| `audits-wave2/chunk-1/attempt-1` | `749980f351991d2344a26bb44d44741cad9bac228ddbe2030ca2d1d4bea45256` | 0 | `None` | 10 | 21,692.3 | PASS |
| `audits-wave2/chunk-2/attempt-1` | `6e0c40c8a92a36020d9adec7891a1f83793fffcda018a1ddd64ed2f0685c68c5` | 0 | `None` | 10 | 12,755.5 | PASS |

Per-chunk plans: wave-1 chunk 0 and wave-2 chunks 0 and 1 each plan 160 label + 159 evaluation seed
runs; wave-1 chunk 1 plans 35 + 36; wave-2 chunk 2 plans 90 + 92. Chunk 2 is the final chunk of wave 2
(`chunks: 3`), so the node's wave-2 plan is complete: `160 + 160 + 90 = 410` label seed runs and
`159 + 159 + 92 = 410` evaluation seed runs, i.e. the plan index's 82 units × K = 10 = 820 runs. No divergence is
recorded: wave-1 chunk 1 has `wave_e5.audited 42`, `divergent_label 0`, `baseline_label_divergent_other 0`,
`baseline_label_timeouts 0`; wave-2 chunk 2 has `audited 90`, `divergent_label 0`,
`baseline_label_divergent_other 0`, `baseline_label_timeouts 0`.

## Wave checks

| File | sha256 | `stops` | `warnings` |
|---|---|---|---|
| `_node/wave_checks_wave1.json` | `369c8be44bf19bcf9ba0c394fc41dc55c73dec9eb34410b54dcfba681d532830` | `[]` | `[]` |
| `_node/wave_checks_wave2.json` | `242d5f66580220f4e638bb9cc106208e138adad3314cb3afce6a06c1f010e468` | `[]` | `[]` |

## S13 CPU-set leases

Every attempt's `job_record.json` names the job process as holder of `gpu0.lock`, `cpus-0-3.lock`,
`cpus-4-7.lock` and `cpus-12-15.lock`, i.e. the two worker sets required by the addendum card plus
the node's own census set. No attempt records a missing lease. `affinity` is `[12, 13, 14, 15]` in
all 7 records.

| Attempt | Lease holder pid | `gpu0` | `cpus-0-3` | `cpus-4-7` | `cpus-12-15` |
|---|---|---|---|---|---|
| `campaigns-wave1/attempt-1` | 255281 | held | held | held | held |
| `audits-wave1/chunk-0/attempt-1` | 291389 | held | held | held | held |
| `audits-wave1/chunk-1/attempt-1` | 1129436 | held | held | held | held |
| `campaigns-wave2/attempt-1` | 1183550 | held | held | held | held |
| `audits-wave2/chunk-0/attempt-1` | 1262993 | held | held | held | held |
| `audits-wave2/chunk-1/attempt-1` | 1443191 | held | held | held | held |
| `audits-wave2/chunk-2/attempt-1` | 1624310 | held | held | held | held |

## Totals

| Item | Value |
|---|---|
| Sealed addendum-1 nodes | 1 (`mlgym_titanic`) |
| Sealed attempts | 7 |
| Attempt seal verification | 7 / 7 `sha256sum -c` PASS |
| `engine_rc` / `stop` | 7 / 7 rc 0, no STOP, no `stop_class` |
| K | 10 in every job record; 10 in the five audit diagnostics (the two campaign diagnostics carry no `K` field) |
| GPU time, addendum 1 | 96,929.7 GPU-s = 26.9249 GPU-h |
| GPU time, main run sealed after node 8 + addendum 1 | 229,966.6 + 96,929.7 = 326,896.3 GPU-s = 90.8045 GPU-h (21.37 % of 425) |
| Wave checks | 2 / 2 files `stops: []`, `warnings: []` |
| TASL-7 audit chunks | none registered for this node |
| Proposer records (hashes only) | `records/c3_t1_labels_20261128_addendum_1/server_record.json` `2d20b23315b8e9f7bb8df6d8d8019a8091e4cf2c828e37d5183aa3f336f5f3cd`; `server_record_server-2.json` `6bd01bafc9ea22e219c6490580e3775d9f0c3bbea04d00490db516c282a4b53a` |

**Meter correction.** The `233,429.3` GPU-s figure carried in round `20261203-04` double-counted node-8
`campaigns-wave1` (`3,462.7` GPU-s). The sealed components are `213,265.9` (main nodes 1–7) + `3,462.7`
(`campaigns-wave1`) + `13,238.0` (`audits-wave1` chunk 0) = `229,966.6` GPU-s for the main run including
node 8; the addendum-1 total above is added once. The below-threshold conclusion is unchanged.

## What follows the four addenda

The run-level rows of the checklist still need all four addenda: the four addendum run receipt
digests, evidence of K = 10 and the closed server spans per applicable run, settled remote claims, and
the final run seal. Addendum 2 `mlgym_metamaze` is running (signed note
`093780b66438e44c8aa73883fb6c93779b65d01f599e84e55fc207d9a5497824`, launch base `4ee43037`); addenda
3 and 4 follow it serially. This record does not supply those run-level digests.

At `03:05Z` the only `llama-server` on TASL-7 was the addendum-2 proposer (pid 3687147, model
`gemma4_31b`, `/health` ok); the addendum-1 server was no longer running. The two addendum-1 server
records above are the metadata for the closed-span check; their stop times must be taken from the
server/job records at the run-receipt step, not inferred here.

## What this does not establish

It does not seal, evaluate or admit addenda 2–4, and it does not change the node-8 STOP or the T1
candidate roster. It does not evaluate any label, open any test or evaluation partition, or compute any
Y value. It does not establish the run-level addendum receipt digests, closed server spans, remote
claims or the final K = 10 lock; those belong to the run-final receipt after the fourth addendum seals.
The GPU-time totals are measured sealed seconds, not a result.

## Decided alone

- Collected the ledger read-only from the sealed tree and did not re-seal, move or open any payload.
- Used the node receipt's own attempt order in the table, and kept the collector's JSON for
  reproduction.
- Treated this as a continuation of the T1 release-inputs card (`compute/20261202-03`) because the
  checklist names Compute as the supplier of addendum seals; no new card exists for it.
