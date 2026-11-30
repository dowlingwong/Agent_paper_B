# Compute round 20261130-07 — D.3a a02 17/49 (10.45 % charged failures, 10.1031 GPU-h); G.5 `audits-wave2` 196/880 runs, no STOP; HTCondor 760180 Idle

**Tasks:** the standing D.3a monitoring card `compute/20261129-22`; the standing G.5 main run
`compute/20261128-24` / `compute/20261126-06` (node sequence); the HTCondor re-check in
`compute/20261130-02`; and the rows-(g) acknowledgement `compute/20261126-03`. No new compute card
after `compute/20261130-08` was on the queue at this read.
**Base:** `origin/main` `e42e2c2c80b5598bad71527b8b073604ff35ed10` (published).
**Queue:** `origin/coord/coordinator` `bcde978bd11e8eacd0ce71628f155baf8685e1e0` (05:20:30 CET,
latest is the Paper C signing sheet; no compute card after `-08`).
**Report branch:** `coord-compute-report-20261130-07`, based on `origin/coord/compute`
`244a4ee4b1ef960a9f94eb6b66f085fd6aa2ea79`.
**Result: no STOP.** Both evidence jobs are progressing under their signed notes; nothing was
submitted or edited this round.

## `compute/20261129-22` — D.3a a02 monitoring (snapshot 04:45:29Z)

| Field | Value |
|---|---|
| Chunks | **17 / 49**; chunk 18 `A2__openml_climate__r0` running since 04:36:29Z; all 17 `chunk_rc=0` |
| Campaigns | **306 / 882** (17 × 18) |
| Charged worker runs | **6,048** (`worker_runs` sum over the 17 finalized chunk `summary.json`) |
| Charged failures | **632** = 622 `invalid_config` + 10 `runtime_error`; 10.4497 % → **10.45 %** against the 18.53 % stage STOP |
| Unadmitted runtime errors | **0**. All 10 `runtime_error` records are the pre-admitted truncated-mapping `ParserError` (`FAILURE_MESSAGE=ParserError: while parsing a flow mapping`): `openml_breast_w__s6202-trial-012`, `openml_climate__s6217-trial-007`, `openml_climate__s6210-trial-020`, `openml_climate__s6218-trial-026` (repeats across arms). Both new instances added by chunk 17 were checked in their own `art/trial-*/run.log` |
| Not charged | 75 `proposal_precondition_failed` precheck rejections; 397 controller-skip records (`execution_status: failed`, `decision: skipped`, action `skip`, 0–1 s wall) are not worker runs and are excluded by the same rule |
| GPU-hours | **10.1031** of the 33.8 projection (29.89 %) and the 140 threshold (7.22 %) |
| Infrastructure retries | none; every finalized chunk's `retry_ledger.json` is `a01` / `current` |
| deepthought audit | not started; host CPU idle (load 0.25), no `dwong` audit process |
| Driver / server | driver pid 2016823, `llama-server` pid 2017115, Ada card 7; run id `d3a-prod-20261128-a`, attempt a02 |

Basis: `worker_runs` and `accounting.elapsed_ns` per finalized `campaigns_detail` entry in each
chunk `summary.json`; `failure_category` over each campaign's `runs.jsonl`, deduplicated within a
campaign. The 16-chunk recomputation of the same script gives exactly the previous report's 5,688
runs / 568 charged failures, so the basis is unchanged. The failure labels keep
`runtime_error` in the production record; the analysis applies the §10/P7 reclassification, and the
total is unchanged. No STOP rule fired.

## G.5 `mlgym_cifar10` — `audits-wave2` running (snapshot 04:45Z)

| Field | Value |
|---|---|
| Attempt | `…/mlgym_cifar10/audits-wave2/chunk-0/attempt-1` |
| Plan | `plan_index.json`: 89 groups / 88 units / 880 runs; `plan_tar_sha256` `48adc75ceec336bc1e35f7eba404c300cfcba7faf3ff4a27f100369ed359ba63`; `plan_json_sha256` `2535aa15557a39a66918baeee66ff2c0e779748030e115b18d30b9709c0f39f7` |
| Progress | **196 / 880** audit runs recorded; unit `u019` in progress; **0 divergent**, no STOP marker |
| Chunk binding | `chunk.json` sha256 `778e4b1fef0b940902fe542c0cd1a127631ad6bf5a2193cf2413de41a752da07`; campaign `out.tar` `6c050062c26142392ec04a8e30992456f2be555777fa5a97f161a1d1921ecd1b` |
| Host / card | TASL-2, CPUs 0–7, `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; only our audit process (pid 2849020, 934 MiB) on the card, 68 % util; no foreign process |
| tmux / pids | `g5-a2-mlgym-cifar10-audits2-20261130`; wrapper 2820867, run 2820879, `audit_g5` 2821199 |
| G.5 GPU charge so far | campaigns wave 1 `2,231.6` GPU-s; campaigns wave 2 `3,738.5` GPU-s; audits wave 1 `10,453.1` GPU-s; all four node trees `103,111` GPU-s = **28.64 GPU-h** (6.74 % of the 425 GPU-h reporting threshold), plus ≈0.6 GPU-h of the running audit, not yet sealed |

The TASL-7 proposer is up for the campaign waves: `g5_tasl.py serve` pid 3096384, `llama-server`
pid 3096456, `GPU-ab72fb4a…` 21,538 MiB. The old tmux session is gone but the server process is
detached (parent 1) and still holds the GPU; the wave-2 campaign already used it and the
`server_record.json` is in place. **Next on `NODE_EXIT=0`:** `wave-checks --node mlgym_cifar10 --wave 2`, then `seal-node`,
then the next node `mlgym_fmnist` `campaigns-wave1` (one GPU lease at a time; the audit must finish
first). No action is taken before `NODE_EXIT`.

## HTCondor — `760180`

`760180` is still **Idle** (`JobStatus = 1`; `-allusers` line `760180 dwong 1`). Requirements are
unchanged: one A100 `c03-001-167`, `RequestCpus = 4`, `RequestMemory = 32000`,
`RequestDisk = 20000000`, pinned v2.2 image. `-167` has no free CPU/GPU slot at this read. Not
edited and not resubmitted; the container and in-container input hashes remain unverified until it
matches.

## Rows (g) — acknowledgement (`compute/20261126-03`)

R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER are acknowledged. The two running jobs are on cards
to themselves (G.5 audit: only our process; D.3a: card 7 held by our driver); no foreign process was
touched, no timeout or calendar cutoff is applied, and no request was widened or relaxed. A lost
attempt would be sealed and repeated, not relabelled. No separate deliverable.

## Queue, idle, running, blocked

- **Queue:** no compute card after `-08` at the 05:20 CET queue read. `-01`…`-08` are delivered.
- **Running elsewhere:** G.5 `audits-wave2` on TASL-2 (IDs above, `NODE_EXIT` pending); D.3a a02 on
  Ada card 7 (driver 2016823, server 2017115, chunk 18); TASL-7 proposer server (ids above).
- **Idle:** deepthought CPU (no audit process); Ada cards 2/4/5/6; TASL-2 CPUs outside 0–7.
- **Blocked / pending:** Paper C (a)/(b) waits on the author's joint signature and, for (b), the
  route choice (R1 Mac two-hop / R2 restricted key / R3 defer); D.3b real smoke/launch waits on the
  arms-frozen record and the §13 item 16 route decision; A3 fitting waits on the T1 train/dev
  release and stage authority; `760180` waits for a free `-167` slot; the next G.5 node waits on
  `audits-wave2` `NODE_EXIT=0`.

## Journal / submission state

No new submission this round, so no new intent or `submitted` record was written. Standing recorded
IDs: `d3a-prod-ada-20261129-a02` (driver 2016823, server 2017115, chunk 18 running);
`g5-a2-mlgym-cifar10-audits2-20261130` (pane 2820865, wrapper 2820867, run 2820879, audit 2821199);
HTCondor `760180.0` (Idle); TASL-7 `g5_tasl.py serve` 3096384 / `llama-server` 3096456.

## Tests and review

Read-only monitoring; no repository code changed, so no `r1/tests` suite applies and there is no
reviewed deliverable this round. Numbers are recomputable from the cited chunk `summary.json` /
`runs.jsonl` and `rows.jsonl`; the 16-chunk recomputation reproduces the prior report exactly. The
independent reviews of the running units' launch/route records stand
(`compute/20261130-05` review ACCEPTED WITH MINORS / re-check PASS WITH NOTES).

## Decided alone

Kept the round read-only while both evidence jobs run; took the D.3a snapshot from finalized chunks
only (17), not from the in-flight chunk 18; did not start, stop, resubmit or edit any job; did not
read a label, test or evaluation value; touched no other user's process or file. No signed
condition, cap, lease, request or spec byte was changed.
