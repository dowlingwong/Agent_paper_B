# T1 release inputs — sealed G.5 addendum 3 `gc7rc_etth1` (Compute record; node STOP)

Task `compute/20261202-03` (T1 release inputs), addendum continuation under the standing G.5 card
`compute/20261202-01`; read-only, after the G.5 job checks. From
`docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md` on `main` `993e3288`
(the row "Compute supplies the addendum seals and any registered remote-chunk metadata as the runs
finish"). Base `993e328839785f8f1d8ce9501db89b5787f8993f`. This record supplies the node receipt
digest, the attempt ledger and the seal verification for the sealed addendum-3 node. It launches no
job, moves no file and re-seals nothing.

## Verdict

**STOP — the sealed addendum-3 `gc7rc_etth1` node ends with a G5-DIV A node STOP and is not
admissible to the T1 release.** The four attempts are internally consistent and fully sealed
(4/4 `engine_rc 0`, no job `stop`, no `stop_class`, `K = 10`, 4/4 `sha256sum -c` PASS), but
`wave_checks_wave2.json` records:

```json
{"class": "node", "stop": 1,
 "why": "E5 divergence 39/132 on the label seeds above 0.2 (G5-DIV A)"}
```

with the early warning `wave 2: in-campaign single-seed divergent share 0.23125 > 0.2`. Under the
signed main note `divergence_stop: G5-DIV A` (0.2 of the audited label proposals, E5 on the label
seeds, from 40 audited, at the end of each wave's audits), this is a node-class STOP and a protocol
result, not an infrastructure failure. The node is sealed with the STOP on record; no rerun, no
wave-2 re-check and no value read follows from this record. Addendum 3 contributes no label to the
T1 train/dev release. The coordinator and the author carry the disclosed disposition alongside the
node-8 and MetaMaze STOPs.

The node receipt's `ended` field reads `wave 2 checked`, not `STOP on record`: `seal-node`'s
`node_finished()` tests for the wave-2 checks file before it inspects its `stops` list. The STOP is
present, in full, in the sealed `_node/wave_checks_wave2.json` copied below; the label is a helper
wording artefact and changes no verdict, hash or seal.

## Method

- Host TASL-2, read-only. Sealed root:
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_3/gc7rc_etth1/`.
- For every sealed attempt under the node, `SHA256SUMS` was verified in place with
  `sha256sum -c SHA256SUMS`; all 4 records returned rc 0. The attempt's `SEAL_RECEIPT.json` was
  hashed; `job_record.json` supplied `engine_rc`, `stop`, `stop_class`, `K`, `gpu_seconds`,
  `out_tar_sha256`, `lease`, `cpu_leases` and `affinity`; `diagnostics.json` supplied the independent
  `stop`/`K` fields and the wave-5 seed counts where present.
- No sealed payload (`out.tar`, campaign ledger, audit rows) was extracted or parsed; `out.tar` was
  read only by `sha256sum` in place. This record carries counts, digests, process/lease metadata and
  verdicts only. No label value was read.
- The collector and its full JSON output accompany this record as `collect_seals.py` and
  `seals_addendum_3.json`.

## Node receipt

| Item | Value |
|---|---|
| `_node/SEAL_RECEIPT.json` sha256 | `7bbc159e974a7177908b94b9f4f99247c9543777bea42389e71b8c5fbfacac1c` |
| Sealed (UTC) | `2026-12-03T10:54:53Z` |
| Ended (helper label; see Verdict) | `wave 2 checked` |
| Kind / run id | `node` / `c3_t1_labels_20261128_addendum_3` |
| Seal mode | `procedural` |
| Addendum note sha256 | `903eb07a42affdd6f660847388ef3b318da3b50e62d0aed4a4ce8cfe05e1093b` |
| Spec sha256 | `6c3323cae31c1f4e9433412143538dc3045323364f7b29b8d77c003464592758` |
| Sealed attempts | 4 |

Node-level copied files (sha256 from the node receipt):

| File | sha256 |
|---|---|
| `wave1_plan.tar` | `d6bdf98e7308cb08dd3811bdd76378cb18c045e34d799ef03ec2fef197f77b58` |
| `wave1_plan_index.json` | `88d7de444d9cd6bcbc7446f5d27a9086c158cc73f2be19bef48d2f7365108860` |
| `wave2_plan.tar` | `12da7a0d9af87fdf26c134d279e4728b6beda6431dbe248111b17e6491353cc2` |
| `wave2_plan_index.json` | `6a108171d3ea2d4b35c468d25dd445d59998b66380fc05151683dd0f60419288` |
| `wave_checks_wave1.json` | `3fa317508bb91d3ef0f0376e36dc9c632c85500127a9e794fb4fb81047a1668c` |
| `wave_checks_wave2.json` | `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` |

## Attempt ledger

| Attempt (node-receipt order) | Seal receipt sha256 | `engine_rc` | `stop` | K | GPU-s | `sha256sum -c` |
|---|---|---|---|---|---|---|
| `campaigns-wave1/attempt-1` | `ad31d93c4b39adcc914e8075fb79e6f06ef94b9a3d796cf3d20006c00b42fb48` | 0 | `None` | 10 | 1,873.6 | PASS |
| `audits-wave1/chunk-0/attempt-1` | `b8354e6386620ce6396d9b54cc0548970ce1123f48f763b04a850f4ab111f24b` | 0 | `None` | 10 | 4,838.6 | PASS |
| `campaigns-wave2/attempt-1` | `ac4be670b204b59c9e3d793ba5cf460a85e85cc1367f1517640dddc96b7e8d1d` | 0 | `None` | 10 | 4,367.5 | PASS |
| `audits-wave2/chunk-0/attempt-1` | `6a241d40510916ed1314f7b3fcc225cae5b3e6bb789e64062e7877af95daed78` | 0 | `None` | 10 | 10,547.8 | PASS |

Every attempt records `worker_host: TASL-2` and `addendum_note_sha256 903eb07a…`; both audit
`diagnostics.json` files carry `K = 10`, `stop: null` and `stop_class: null`. Wave-1 audits record
`wave_e5.audited 41`, `divergent_label 8`, `label_seed_runs {ok 170, divergent 40, infrastructure 0}`;
wave-2 audits record `wave_e5.audited 91`, `divergent_label 31`, `label_seed_runs {ok 290,
divergent 155, infrastructure 0}`. The wave-2 checks aggregate is the STOP quoted in the Verdict.

## Wave checks

| File | sha256 | `stops` | `warnings` |
|---|---|---|---|
| `_node/wave_checks_wave1.json` | `3fa317508bb91d3ef0f0376e36dc9c632c85500127a9e794fb4fb81047a1668c` | `[]` | `[]` |
| `_node/wave_checks_wave2.json` | `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` | **1 node STOP (G5-DIV A; 39/132 E5 divergence > 0.2)** | 1 early warning (0.23125 > 0.2) |

## S13 CPU-set leases

Every attempt's `job_record.json` names the job process as holder of `gpu0.lock`, `cpus-0-3.lock`,
`cpus-4-7.lock` and `cpus-16-31.lock`, i.e. the two worker sets required by the addendum card plus
the node's own census set. No attempt records a missing lease. `affinity` is
`[16, 17, …, 31]` in all 4 records.

| Attempt | Lease holder pid | `gpu0` | `cpus-0-3` | `cpus-4-7` | `cpus-16-31` |
|---|---|---|---|---|---|
| `campaigns-wave1/attempt-1` | 1795044 | held | held | held | held |
| `audits-wave1/chunk-0/attempt-1` | 1819855 | held | held | held | held |
| `campaigns-wave2/attempt-1` | 1879273 | held | held | held | held |
| `audits-wave2/chunk-0/attempt-1` | 1920604 | held | held | held | held |

## Totals

| Item | Value |
|---|---|
| Sealed addendum-3 nodes | 1 (`gc7rc_etth1`), sealed with a node STOP |
| Sealed attempts | 4 |
| Attempt seal verification | 4 / 4 `sha256sum -c` PASS |
| `engine_rc` / job `stop` | 4 / 4 rc 0, no job STOP, no `stop_class` |
| K | 10 in every job record; 10 in both audit diagnostics |
| Node STOP | 1 (`G5-DIV A`, E5 divergence 39/132 = 29.5 % > 20 % from 132 audited) |
| GPU time, addendum 3 | 21,627.5 GPU-s = 6.0076 GPU-h |
| GPU time, sealed running total | 329,940.7 (main 229,966.6 incl. node 8 + addendum 1 96,929.7 + addendum 2 3,044.4) + addendum 3 21,627.5 = 351,568.2 GPU-s = 97.6578 GPU-h (22.98 % of 425) |
| TASL-7 audit chunks | none registered for this node |
| Proposer records on TASL-7 (hashes only) | `proposer_g5/c3_t1_labels_20261128_addendum_3/server-1/server_record.json` `2f83b2c00d70ed66008912fbee869294e06231d0cb3229498714d5b55ac8fd1d`; `server-2/server_record.json` `6e072502ecc384dabdbd447ee4a7f365d31c04af1b1583eed7e163b30cf16291` |
| Proposer spans on TASL-7 (hashes only) | `server-1/server_end.json` `744164c83de4a283bc5a814781f793817d60525d5b6203a1b503c916453a739e`; `server-2/server_end.json` `04cb81c2fd4599ecadaee5b4527410a35c5e032dfabfdc0427b4a6ef533045ec` |

The addendum-3 proposer spans are separately metered under G5-TASL-GPUH B and are not part of the
425 worker-card figure. Addendum 3 charges on its seal, once. No GPU-hour threshold is reached
(22.98 % of 425) and no cap changes.

## What follows the four addenda

Addenda 1 and 2 are sealed (Titanic admitted; MetaMaze a timing STOP pending the author's A/B/C).
Addendum 3 is sealed with the G5-DIV A node STOP recorded here; addendum 4 `gc7rc_forestcover`
launched from clean base `f96069d0` after this node sealed. The run-level rows of the checklist still
need all four addenda: the four addendum run receipt digests, evidence of K = 10 and the closed
server spans per applicable run, settled remote claims, and the final run seal. This record does not
supply those run-level digests.

## What this does not establish

It does not admit, re-run, re-check or re-interpret addendum 3. It does not evaluate any label, open
any test or evaluation partition, or compute any Y value. It does not decide the T1 candidate roster
or the disposition of the G5-DIV A STOP; the coordinator carries that, with the author where a row
requires one. It does not establish the run-level addendum receipt digests, closed server spans,
remote claims or the final K = 10 lock; those belong to the run-final receipt after the fourth
addendum seals. The GPU-time totals are measured sealed seconds, not a result.

## Decided alone

- Collected the ledger read-only from the sealed tree and did not re-seal, move or open any payload.
- Used the node receipt's own attempt order in the table, and kept the collector's JSON for
  reproduction.
- Reported the wave-2 check as a STOP even though `seal-node` labelled the node `wave 2 checked`:
  the signed G5-DIV A rule, not the helper label, decides the node's status.
- Did not start a rerun, an audit re-check or any value read; a signed STOP is a result.
- Treated this as a continuation of the T1 release-inputs card (`compute/20261202-03`) because the
  checklist names Compute as the supplier of addendum seals; no new card exists for it.
