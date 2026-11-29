# Compute round — D.3a a02 8/49 chunks (152 campaigns, 3,004 charged runs, 4.53 % charged failures, 4.9139 GPU-h); G.5 `mlgym_cifar10` wave 1 PASS and `audits-wave1` launched

**Tasks:** `compute/20261129-22` (D.3a a02 monitoring fields), the standing `compute/20261126-06` +
`compute/20261128-24` (G.5 main run) and the node sequence inside that card. No new coordinator card
after `compute/20261129-22`.
**Base:** `origin/main` `7778e288cda8c140cc972750bdec27c3acc964af` (published); queue
`origin/coord/coordinator` `75f4edf502d75e1e0b3ef58e1d68f83f696839eb` (fetched 23:20Z; no card after
`compute/20261129-22`).
**Report branch:** `coord-compute-report-20261129-36` (this file), parent `b18d4d4ca`. No code or
record unit changed this round: the D.3a row is a read-only aggregation and the G.5 node launch is a
host receipt, so the report branch is the only deliverable branch.

**Result: no STOP.** G.5 `mlgym_cifar10` `campaigns-wave1` finished cleanly (`NODE_EXIT=0`,
`engine_rc 0`, `stop: null`, 2,231.6 GPU-s = 0.6199 GPU-h), its attempt was sealed, and
`audits-wave1` was launched on TASL-2 at 23:24:54Z (tmux `g5-a1-mlgym-cifar10-audits1-20261129`,
pane `2672294`). The wave-1 check correctly refused before the audits
(`STOP: mlgym_cifar10 wave 1: the audits are not complete`); this is the documented dependency, not a
node STOP, and no `wave_checks_wave1.json` was written. D.3a attempt `a02` is healthy: chunks 01–08
`chunk_rc=0`, chunk 09 running; 136 charged failures in 3,004 charged runs = **4.53 %** against the
18.53 % stage STOP. The one `runtime_error` is the pre-admitted truncated-mapping `ParserError` class,
not a STOP.

## `compute/20261129-22` — D.3a monitoring fields (snapshot 23:27Z)

| Round (UTC) | Chunks | Campaigns | Charged runs | Charged failures | Pooled rate vs 18.53 % | Unadmitted runtime errors | GPU-h vs 33.8 / 140 | deepthought audit |
|---|---|---|---|---|---|---|---|---|
| 23:27Z, a02 | 8 / 49 | 152 / 882 | 3,004 | 136 | 4.53 % | 0 (1 admitted `runtime_error`, below) | 4.9139 (14.54 % / 3.51 %) | not started |

Detail:

| Field | Value |
|---|---|
| Chunks done | **8 / 49**, all `chunk_rc=0`: 01 `A0__digits_mlp__r0`, 02 `A0R__digits_mlp__r0`, 03 `A1__digits_mlp__r0`, 04 `A2__digits_mlp__r0`, 05 `EGATE__digits_mlp__r0`, 06 `FIXR3__digits_mlp__r0`, 07 `LADDER__digits_mlp__r0`, 08 `A0__openml_breast_w__r0`; chunk 09 `A0R__openml_breast_w__r0` started 23:02:24Z, 8/18 campaigns finalized at the snapshot |
| Campaigns done | **152 / 882** (144 in the eight completed chunks + 8 finalized in chunk 09) |
| Charged worker runs | **3,004** (the `worker_runs` sum in the 152 finalized `campaign.json` files) |
| Charged failures | **136**: 135 `invalid_config` + 1 `runtime_error`; the 23 `proposal_precondition_failed` records are `local_worker_precheck` rejections (no worker run) and are **not** charged; the 1,550 `degraded_metric` records are discarded trials whose metric did not improve, also not worker failures |
| Pooled stage failure rate | **136 / 3,004 = 4.53 %**, against the **18.53 %** stage STOP (rev 7 §10; charged = the worker ran) |
| Unadmitted runtime errors | **0**. The single `runtime_error` is `openml_breast_w__s6202-trial-012` (exit 1): its own `art/trial-012/run.log` records `FAILURE_MESSAGE=ParserError: while parsing a flow mapping` — the **truncated-mapping YAML `ParserError`** class pre-admitted by §10, which the P7 gate's `admitted_runtime_error()` classifies as `admitted_truncated_mapping_parsererror` and counts as `invalid_config`. Two `runs.jsonl` lines carry the same trial record; the failure is counted once. The production record keeps `failure_category: runtime_error`; the D.3 analysis must apply the §10/P7 reclassification (both labels count in the failure rate, so 4.53 % is unchanged). |
| Invalid-config detail | The 135 `invalid_config` records are proposal-induced node rejections (exit 2), concentrated on `openml_breast_w`: `class_weight: none`/`None`, `model_type: svm`, `scaler: robust` and `C` out-of-range dominate. This is the normal invalid-trial path, not `runtime_error`; the rate is far below the STOP. |
| GPU-hours so far | **4.9139 GPU-h** of campaign time on Ada card 7 (sum of the 152 campaigns' `accounting.elapsed_ns`), against the **33.8 GPU-h projection** (14.54 %) and the **140 GPU-h reporting threshold** (3.51 %); the running chunk-09 campaigns are not yet in the sum |
| deepthought audit | **not started**: no D.3 audit process and no audit output; host idle (load 0.23, 40 CPUs, no `dwong` audit process; 16-worker / 10-free-core basis), harness `/work/dwong/d3-audit-harness-20261128` prepared |

Basis: `worker_runs` and `accounting.elapsed_ns` in each finalized `campaign.json`; `failure_category`,
`decision`, `worker_mode` and `extra.worker_failure_message` over all `runs.jsonl` records; `art/trial-*/run.log`
for the one `runtime_error` message. No STOP.

## G.5 `mlgym_cifar10` — `campaigns-wave1` PASS, attempt sealed

| Item | Value |
|---|---|
| Job | tmux `g5-a1-mlgym-cifar10-20261129-b`; pane `2650709`; wrapper `2650711`; `g5_tasl.py` `2650723` |
| Attempt | `…/mlgym_cifar10/campaigns-wave1/attempt-1`; start `2026-11-29T22:46:23Z`, finish `2026-11-29T23:23:35Z` |
| Result | `stop: null`, `stop_class: null`, `engine_rc 0`; `NODE_EXIT=0`; 4 wave-1 instances (spec `instances.per_node 12`, wave 1 = instances 1–4), 1 campaign chunk |
| Charge | `gpu_seconds 2231.6` = **0.6199 GPU-h**; card `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; CPU set 0–7 |
| Seal hashes | `out.tar` `fdfc87dc442dfeaf9a8dd0bd54b1f5bac43f0ab454283ba9dbabb371e2bab056`; `job_record.json` `8d515f07677a27f9002c40597ab183693a11088bf2a6193fea6323604442e60f`; `diagnostics.json` `e822fc75068724ee08072630f5fa42ade7589b2df69eb8f631e53cb30a6aa405` |
| Pins | checkout `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a` (clean); note `c3_t1_labels_20261128.md` sha256 `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`; spec sha256 `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |

The wrapper's own `check-note`/`validate` gate ran at start; the job recorded no foreign process before,
before the engine or after it, and no STOP. `wave-checks --wave 1` returned
`STOP: mlgym_cifar10 wave 1: the audits are not complete` — the expected order is campaigns-wave1 →
audits-wave1 → wave-checks 1 → campaigns-wave2, so this line is not a node STOP and the node continues.

## G.5 `mlgym_cifar10` — `audits-wave1` launched (TASL-2)

| Item | Value |
|---|---|
| Job | tmux `g5-a1-mlgym-cifar10-audits1-20261129`; pane `2672294`; wrapper `2672296`; start `2026-11-29T23:24:54Z` |
| Attempt | `…/mlgym_cifar10/audits-wave1/chunk-0/attempt-1` |
| Node log | `_logs/mlgym_cifar10-20261129T232454Z-2672296.node.log` |
| Plan | `plan_index.json` `1d8acbefb3673a8c59f7f9e6be9fe463242c84669c50b5ed7b0c78b5d7b55869`; `plan.tar` `67839c44187e2d6f41f7d04dc557c0e06d293a9181b308d1b8cb3ac9910ceda1`; 1 chunk, 57 groups, 58 units, K = 10, campaign attempt 1 |
| State at 23:27Z | running; 9 audit rows written; no STOP in the node log, attempt or plan |
| Card / CPU | `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; CPU set 0–7; lease `gpu0.lock` |

The audit runs under the same signed note and the same clean `2178bc6e` checkout as its campaign.
Its acceptance gate is `wave-checks --wave 1` after the audit attempt seals; only `stops: []` starts
`campaigns-wave2` with the existing proposer server record.

**Post-report check 23:44Z:** 63 audit rows, tmux `g5-a1-mlgym-cifar10-audits1-20261129` still
running, no STOP, and no `out.tar`/`job_record.json` yet. The audit is still inside its own sealed
attempt; the next round polls it to `NODE_EXIT=0` before the wave-1 checks.

## GPU-hours (G.5 table)

The 13 finished G.5 `job_record.json` files total **88,919.1 GPU-s = 24.6998 GPU-h** against the
**425 GPU-h** table threshold (5.81 %): the twelve files of the previous report (24.0799 GPU-h) plus
`mlgym_cifar10/campaigns-wave1` at 0.6199 GPU-h. The running `audits-wave1` job is not in that sum and
will be added at its seal. No threshold reached; nothing to report to the author.

## Queue, idle and blocked

- **Queue:** no new Compute card after `compute/20261129-22` (coordinator `75f4edf50`, fetched 23:20Z).
- **Running:** D.3a a02 (chunk 09; tmux `d3a-prod-ada-20261129-a02`, pane `2016805`, driver `2016823`,
  server `2017115`, run ID `d3a-prod-20261128-a`); G.5 `mlgym_cifar10` `audits-wave1` (tmux
  `g5-a1-mlgym-cifar10-audits1-20261129`, pane `2672294`); TASL-7 proposer pid `3096456` for the
  campaign waves.
- **Blocked / waiting:** E-INT near-cap census (author decision `R1-PAPERC-EINT-DESIGN-CHECK` (3)); P.4
  phase 2 / A5 SFT (own authorisation and stage approval); D.3 HTCondor preflight `compute/20261128-03`
  (no startable A100/L40S slot; cadence read at most every 3 h, last at 21:47Z, next due ≥`00:33Z`);
  G.5 addenda / TASL-7 audit chunks / P11 TASL-2 / houseprice (behind the main run and the TASL pair
  leases). The deepthought D.3a audit is **not started**: no audit process or output; it is not a
  separate ready card in the queue, so it stays pending until the campaign design or a card says to run it.
- **Idle:** Ada cards 2, 5 and 6 are empty (5 MiB) with no authorised job; cards 0/1/3 and card 4
  (12.5 GB, foreign pid `3546379`) carry other users' compute; card 7 is D.3a. TASL-2 is the G.5
  audit; TASL-7 holds the `gemma4_31b` proposer (pid `3096456`, 21,538 MiB on
  `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1`). deepthought is idle.
- **Historical:** kit c1 and its disposition are merged (`166db0eb`), and expansion G.1b is complete
  and merged (`cbc86fc5`, four nodes 460/460, determinism PASS). No c1 disposition or G.1b launch is
  pending; `compute/20261126-00` is historical.

## Tests and review

No code changed this round. G.5 ran under the signed `c3_t1_labels_20261128.md` (sha256 `4000c1db…`)
and spec `7dcc5815…`; the wrapper's `check-note`/`validate` gate ran at start and the campaign job
record is `stop: null` with `engine_rc 0`. The audit job runs the same reviewed code under the same
note. The `compute/20261129-22` row is a read-only aggregation of sealed per-campaign records, not a
code unit; no new review is required. The wave-1 check is deliberately deferred until the audit attempt
seals.

## Journal

`compute/20261126-06` / `g5-a1-mlgym-cifar10-audits1-20261129`: recorded `intent` and then `submitted`
with pane `2672294` and node log
`_logs/mlgym_cifar10-20261129T232454Z-2672296.node.log`. The completed
`g5-a1-mlgym-cifar10-20261129-b` job and the D.3a a02 record (`d3a-prod-ada-20261129-a02`, pane
`2016805`, driver `2016823`, run id `d3a-prod-20261128-a`) are reused. No pending intent.

## Exact next-round sequence

1. Poll D.3a a02 at the next `chunk_rc` boundary (chunk 09 → 10); on `chunk_rc=0` the driver starts
   chunk 10 automatically. On a guard/chunk STOP, seal `driver_launch_a02_20261129` and report. Refresh
   the `compute/20261129-22` row from the finalized records.
2. Poll G.5 `mlgym_cifar10` `audits-wave1`; on `NODE_EXIT=0`, run
   `g5_tasl.py wave-checks <spec> --node mlgym_cifar10 --wave 1`; only `stops: []` starts
   `campaigns-wave2` with the same server record. Then continue the node sequence
   (`mlgym_fmnist`, `mlgym_breakout_minatar`, `mlgym_houseprice`, `autoresearch_fixedtokens`).
3. Fetch `origin/coord/coordinator` again; take any new card. The HTCondor cadence read is next due at
   ≥`00:33Z` unless a named A100/L40S slot becomes startable.
4. Keep E-INT (author), P.4 phase 2 (authorisation), the deepthought D.3a audit and the HTCondor
   preflight (no slot) pending.

**Decided alone:** to launch `audits-wave1` immediately after the wave-1 campaign passed rather than
wait for the next round; to treat the `wave-checks` refusal as the documented pre-audit dependency and
not as a node STOP; to count the duplicate `runtime_error` line once (same trial record) and classify
it from its own trial log as the pre-admitted truncated-mapping `ParserError`; to report the snapshot
rather than wait for the long D.3a and audit jobs.

**Rows (g) acknowledged:** no request edited to get a slot; no sealed/test/evaluation value read; no
other user's process or file touched; no `main` push; no deletion.
