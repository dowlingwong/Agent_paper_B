# G.5 addendum 4 `gc7rc_forestcover` — `campaigns-wave1` timing STOP

**Status: STOP (timing, node-local). No audits, no wave 2, no rerun.** The signed G.5 rules make a
campaign whose run median is above the declared timeout basis a timing STOP; the author decides. The
attempt and node are sealed, the proposer is stopped and sealed, and all four TASL leases are released.
This record does not change any note, spec, pin or threshold.

Task: `compute/20261202-01` with `compute/20261201-08` (G.5 addenda 1–4, serial). Paper B priority.
Run: `c3_t1_labels_20261128_addendum_4`; node `gc7rc_forestcover`; wave 1; attempt 1.

## 1. Authority and binding

| Item | Value |
|---|---|
| Signed addendum note | `docs/r1/authorizations/c3_t1_labels_20261128_addendum_4.md` sha256 `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` |
| Spec | `sweep2/t1_tasl/g5_tasl_addendum_gc7rc_forestcover_20261128.json` sha256 `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Launch base | `f96069d0df2633a35402dd5dc85abf1f8885a6b3`, tracked-clean on TASL-2 (`f96069d0`) and TASL-7 (`paper_g5_add4_20261203`) |
| Paper commit | `f532176f` (as recorded at launch in round 20) |
| Environment | `torch312`, freeze sha256 `d2e70fe45ce8db8dcf478c28a89a4d3c40fe448edd83b834c0eb8cd63ad09a42` |
| Harness | `3f7b09febf401a83f3aa881f00eecdd032024416` |
| Worker | TASL-2, CPUs 4–7, affinity `[4,5,6,7]`, uid 1008; kernel `6.8.0-149-generic` |
| Proposer | TASL-7, RTX 4090; `server-1`; record `83383026caea5dc638fe6778287c779522d026d33f79e535280fff05eb2fc834` |

## 2. Execution and result

| Item | Value |
|---|---|
| Attempt | `campaigns-wave1/attempt-1`; started `2026-12-03T10:57:12Z` (`job_record`; `attempt.json` `10:57:18Z`) |
| Finished | `2026-12-03T16:22:40Z` (`finished_utc`; node log `NODE_EXIT=2`) |
| `engine_rc` | `0` |
| `stop_class` | `timing` |
| STOP text | `STOP: the median run time on the 4090 is above the declared timeout basis (R1-G1B-TIMEOUT; G.4's timing STOP): the author decides` |
| Diagnostics check | `run_median_over_basis = 1`; `requests_without_cache_prompt_false = 0` |
| Campaign counts | 80 manager calls, 80 proposals, 50 ran, 13 kept, 2 duplicate, 6 timed out, 6 divergent in campaign, 28 refused, 0 invalid, 0 inert, 0 prompt overflow, 0 infrastructure-final |
| Shares | `ran_of_valid 0.625`, `invalid_of_calls 0.0`, `infrastructure_final_of_proposals 0.0`, `single_seed_divergent_of_proposals 0.075` |
| Ledgers | 4 |
| `K` | 10 |
| Worker card time | `19,527.8` GPU-s = `5.4244` GPU-h |
| Co-tenancy | CPU-only node; `cpu_preflight` measured CPUs 4–7 at 0.0–0.4 % busy before the job. `foreign_checks` records CPU placeholders (`{"device":"cpu","when":…}`), not process scans. |

The campaign completed four instances and then raised its declared timing STOP. The STOP is not an
infrastructure failure and is not a determinism failure. It is a protocol result: no wave-1 audits exist,
so no wave-1 checks, no `campaigns-wave2`, no `audits-wave2` and no node label table may be derived from
this attempt. A retry would need a new author decision and, if the basis changes, a new signed amendment
and a new attempt.

## 3. Seal and release

| Item | Value |
|---|---|
| `job_record.json` | `ca67025580402b0e8b3841b6f0652f73e9e66a1d0a8f8eb2cc20f23d624be0cd` |
| `diagnostics.json` | `d79a48a33dce57c37171ccb4d16af4c664ce333f124330197a671d96f70b4c17` |
| `out.tar` | `2d16600e86d9707445fe086dcf7f9cc9f938ff4aa66fb7447f64969d7c81198c` |
| `SHA256SUMS` | `87131f5e56d3d1d4fb5226c2be7e6305458942720ddd9668f1cc3ea094802efa` |
| Node log | `2c51c8615ccd3004e6d1bdc359735a9343dca476aef2e1063f96de3226519b74` |
| Attempt seal receipt | `0a37a110797eee2831175e96875f9d5f86e9f6ea18dc32e00f5800847d00edbe` |
| Node seal receipt | `2d38e782f7a86447eabb554fc3812746dc3df102cc2ed103d7d12472e1ff118c` |
| Server record | `83383026caea5dc638fe6778287c779522d026d33f79e535280fff05eb2fc834` |
| `server_end.json` | `9a770c02dbf2aaae4bd07b6767404142830e5c7b68804e46555ef89ef6bd5521` (SIGINT 2, `server_rc 0`, stopped `16:24:56Z`) |
| Server seal receipt | `f953638eb2710e31c9e51532c48fc0f81645f61c2b85f83b5c5458e41f1d769d` |
| `server.tar` | `4cb2a69faad8d082d6813623ceaedf6e44dee88096665334342199e9c9907322` |
| Proposer span | `19,762.0` s = `5.4894` h, registered at `runs/c3_t1_labels_20261128_addendum_4/_server_spans/server-1.json` |
| Sealed attempt path | `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_4/gc7rc_forestcover/campaigns-wave1/attempt-1` |
| Sealed node path | `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128_addendum_4/gc7rc_forestcover/_node` |
| Sealed server path | `/home/dowling/r1_tracks/t1_tasl/sealed_g5_proposer/c3_t1_labels_20261128_addendum_4/server-1` |

Identity checks: `job_record.addendum_note_sha256`, `spec_sha256` and `server_record.sha256` equal the
values in §1; the attempt and node seal receipts repeat the same spec and note digests. Leases
`gpu0.lock`, `cpus-0-3.lock`, `cpus-4-7.lock` are free after the job; the TASL-7 `gpu0.lock` is free
after the proposer stopped. The server's SIGINT handler wrote `server_end.json` with `server_rc 0`.

## 4. Meter

Before this node the sealed G.5 meter stood at `351,568.2` GPU-s = `97.6578` GPU-h (round
`20261203-15`). This attempt adds `19,527.8` GPU-s = `5.4244` GPU-h:

| Portion | GPU-s | GPU-h |
|---|---:|---:|
| Sealed before addendum 4 | 351,568.2 | 97.6578 |
| Addendum 4 `gc7rc_forestcover` worker card | 19,527.8 | 5.4244 |
| **Sealed total after this STOP** | **371,096.0** | **103.0822** |

`103.0822` GPU-h is **24.25 %** of the signed 425 GPU-h threshold. No threshold reached; no cap change.
The addendum-4 proposer span (`5.4894` h) is separately metered and reported as `proposer_card_hours`;
the 425 cap is the worker card under the executed `G5-TASL-GPUH A` option, so the proposer span does not
enter it.

## 5. Capture inventory

All files under `captures/` are byte copies of the remote records; `captures/CAPTURES_SHA256SUMS` lists
them. `captures/SHA256SUMS` is the service's own checksum file for the attempt payload.

| Capture | Source |
|---|---|
| `job_record.json`, `diagnostics.json`, `SHA256SUMS` | attempt directory on TASL-2 |
| `SEAL_RECEIPT_attempt.json`, `SEAL_RECEIPT_node.json`, `node.log` | sealed tree / run log on TASL-2 |
| `server_record.json`, `server_end.json`, `SEAL_RECEIPT_server.json` | proposer `server-1` on TASL-7 |
| `server_span.json` | `_server_spans/server-1.json` on TASL-2 |

## 6. What this means and what happens next

- The node contributes **no T1 labels** unless the author decides otherwise. `R1-G5-METAMAZE-EXCLUDED`
  (2) already provides that addendum 4 enters the T1 train/dev release only "if it seals without a node
  STOP"; this timing STOP triggers that condition. The STOP is node-local and does not by itself change
  addenda 1–3 or the node-8 STOP.
- The author's decision is A exclude, B re-base and rerun with a new signed amendment, or C exclude now
  and rerun later. Compute has not retried and will not retry without a new author decision.
- T1 train/dev release still waits on the Forest Cover disposition, the P11 C15 assembly/release
  coverage, the frozen tails amendment and the exact-package review, then the author's
  `R1-T1-LABELS-UNSEAL` row.
- No new submission was made for this record. The remote state changes were the attempt/node/server
  seal commands, the proposer SIGINT, the server-span registration and the lease releases; the journal's
  running entries for this task are closed by completion.

## 7. Decided alone

Sealed the STOPped attempt and node, stopped and sealed the proposer with SIGINT, registered the
proposer span, and released the leases. Did not run audits, wave checks, wave 2, a rerun, or any
recovery attempt. Read only metadata, hashes and the declared STOP fields; no campaign ledger content,
label or audit value was read or printed.
