# Compute round — G.5 `mlab_ogbn_arxiv` sealed (wave-2 checks PASS) and `mlgym_cifar10` `campaigns-wave1` launched; D.3a a02 healthy (7/49 chunks, 1.96 % charged failures, 4.2834 GPU-h)

**Tasks:** `compute/20261129-22` (D.3a a02 monitoring fields), the standing `compute/20261126-06` +
`compute/20261128-24` (G.5 main run), and the node sequence inside that card. No new coordinator card
after `compute/20261129-22`.
**Base:** `origin/main` `7778e288cda8c140cc972750bdec27c3acc964af` (published); queue
`origin/coord/coordinator` `75f4edf502d75e1e0b3ef58e1d68f83f696839eb` (fetched 22:25Z and again at
22:49Z; no card after `compute/20261129-22`).
**Report branch:** `coord-compute-report-20261129-35` (this file). No code or record unit changed in
this round, so no separate deliverable branch: the G.5 node seal is a receipt on TASL-2 and the D.3
row is a read-only aggregation of the sealed per-campaign records, as the card specifies.

**Result: no STOP.** G.5 `mlab_ogbn_arxiv` ended cleanly (`NODE_EXIT=0`, `stop: null`, `engine_rc 0`,
810/810 planned audit runs), its wave-2 checks returned `stops: []`, all four attempts were sealed,
and the node was sealed. `mlgym_cifar10` `campaigns-wave1` was then launched as the next node in spec
order (one refused launch before any job: the campaign job needs the proposer server record; the
retry with the record is running). D.3a attempt `a02` is healthy: chunks 01–07 `chunk_rc=0`, chunk 08
running; 53 charged worker failures in 2,704 charged runs = **1.96 %** against the 18.53 % stage STOP.
One `runtime_error` is the pre-admitted truncated-mapping YAML `ParserError` class (recorded below),
not a STOP.

## `compute/20261129-22` — D.3a monitoring fields (snapshot 22:48:39Z)

One row per round, for appending:

| Round (UTC) | Chunks | Campaigns | Charged runs | Charged failures | Pooled rate vs 18.53 % | Unadmitted runtime errors | GPU-h vs 33.8 / 140 | deepthought audit |
|---|---|---|---|---|---|---|---|---|
| 22:48Z, a02 | 7 / 49 | 137 / 882 | 2,704 | 53 | 1.96 % | 0 (1 admitted `runtime_error`, below) | 4.2834 (12.67 % / 3.06 %) | not started |

Detail:

| Field | Value |
|---|---|
| Chunks done | **7 / 49**, all `chunk_rc=0`: 01 `A0__digits_mlp__r0`, 02 `A0R__digits_mlp__r0`, 03 `A1__digits_mlp__r0`, 04 `A2__digits_mlp__r0`, 05 `EGATE__digits_mlp__r0`, 06 `FIXR3__digits_mlp__r0`, 07 `LADDER__digits_mlp__r0`; chunk 08 `A0__openml_breast_w__r0` started 22:22:55Z and running |
| Campaigns done | **137 / 882** (126 in the seven completed digits chunks + 11 in chunk 08 at the snapshot) |
| Charged worker runs | **2,704** (the `worker_runs` sum in the 137 finalized `campaign.json` files) |
| Charged failures | **53**: 52 `invalid_config` + 1 `runtime_error`; the 10 `proposal_precondition_failed` records are `local_worker_precheck` rejections (no worker run) and are **not** charged; 18 `execution_status: failed` with `failure_category: null` are controller `skip` decisions (`control_plane`, `rule_duplicate`), also not worker runs |
| Pooled stage failure rate | **53 / 2,704 = 1.96 %**, against the **18.53 %** stage STOP (rev 7 §10; charged = the worker ran) |
| Unadmitted runtime errors | **0**. The single `runtime_error` is `openml_breast_w__s6202-trial-012` (exit 1): its own `art/trial-012/run.log` records `FAILURE_MESSAGE=ParserError: while parsing a flow mapping … class_weight: {0` — the **truncated-mapping YAML `ParserError`** class pre-admitted by §10, which the P7 gate's `admitted_runtime_error()` classifies as `admitted_truncated_mapping_parsererror` and counts as `invalid_config`. It is therefore not a STOP. The production record keeps `failure_category: runtime_error`; the D.3 analysis must apply the §10/P7 reclassification (both labels count in the failure rate, so the 1.96 % is unchanged). |
| Invalid-config detail | The 52 `invalid_config` records are proposal-induced node rejections (exit 2), concentrated on `openml_breast_w`: `class_weight: none`/`None` 28, `model_type: svm` 5, `scaler: robust` 4, `C` out-of-range 10, one each for the remaining values. This is the normal invalid-trial path, not `runtime_error`; the rate is far below the STOP. |
| GPU-hours so far | **4.2834 GPU-h** of campaign time on one Ada card (sum of the 137 campaigns' `accounting.elapsed_ns`; the running chunk-08 campaigns are not yet in the sum), against the **33.8 GPU-h projection** (12.67 %) and the **140 GPU-h reporting threshold** (3.06 %) |
| deepthought audit | **not started**: no D.3 audit process and no audit output; host idle (load 0.37, 40 CPUs, 457 GiB available; 16-worker / 10-free-core basis) |

Basis: `worker_runs` and `accounting.elapsed_ns` in each finalized `campaign.json`; `failure_category`,
`decision`, `worker_mode` and `extra.worker_failure_message` over all `runs.jsonl` records; `art/trial-*/run.log`
for the one `runtime_error` message. No STOP.

## G.5 `mlab_ogbn_arxiv` — audits-wave2 PASS, wave-2 checks PASS, node sealed

| Item | Value |
|---|---|
| Job | tmux `g5-a2-mlab-ogbn-arxiv-20261129-b`; pane ended with `NODE_EXIT=0`, `systemd_run_rc=0`, `# end=2026-11-29T22:42:55Z` |
| Attempt | `…/mlab_ogbn_arxiv/audits-wave2/chunk-0/attempt-1`; start `20:38:18Z`, finish `22:42:55Z` |
| Result | `stop: null`, `stop_class: null`, `engine_rc 0`; 810/810 planned runs (405 label + 405 evaluation); `label_seed_runs`: 330 ok, 75 divergent, 0 infrastructure; `wave_e5`: 81 audited, 66 complete_label, 15 divergent_label, 84 members |
| Charge | `gpu_seconds 7477.1` = **2.0770 GPU-h** |
| Seal hashes | `out.tar` `f07a6b1b34ea31365bf688a122ad90b7c5366676579ae055e67a8915ff90b6d5`; `job_record.json` `06ee8eb209247471d179f89c72694fa04bfcf34c9531ef87f132db555069595c`; `diagnostics.json` `9026eb51d3b27e57f2d9c37ef7ad39957bbb5b1b25065864bdd69daedb8a84bc`; `SHA256SUMS` `001a611557559bc9ef0e8689d583c61c23904e7b4a61509f7777bdd73d643bb2` |
| wave-2 checks | `wave_checks_wave2.json` `stops: []`, `warnings: []`, `utc 2026-11-29T22:42:55Z`, sha256 `338a194dede9aa78e0b250013cea51264e037c854229af58207e914b8e48600a` |
| Attempts sealed | campaigns-wave1 (`out.tar` `ddfd116e…`, job_record `1682ebc1…`), campaigns-wave2 (`87f115bf…`, `f40ca4b3…`), audits-wave1 (`6b15a8e7…`, `c9778581…`), audits-wave2 (`f07a6b1b…`, `06ee8eb2…`), each with a `SEAL_RECEIPT.json` |
| Node seal | `sealed_g5/c3_t1_labels_20261128/mlab_ogbn_arxiv/_node/SEAL_RECEIPT.json`; `ended: wave 2 checked`; `seal_mode: procedural`; sealed files `wave1_plan.tar` `2d90e543…`, `wave1_plan_index.json` `77cc4904…`, `wave_checks_wave1.json` `a982879c…`, `wave2_plan.tar` `c9e0f872…`, `wave2_plan_index.json` `cfbaea83…`, `wave_checks_wave2.json` `338a194d…`; sealed 22:44:58Z |
| Pins | checkout `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a` (clean; `origin/main` fetched to `7778e288`); note `c3_t1_labels_20261128.md` sha256 `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`; spec sha256 `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |

## G.5 `mlgym_cifar10` `campaigns-wave1` — launched (next node in spec order)

| Item | Value |
|---|---|
| Job | tmux `g5-a1-mlgym-cifar10-20261129-b`; pane `2650709`; wrapper `2650711`; `g5_tasl.py` `2650723`; start `2026-11-29T22:46:25Z` |
| Attempt | `…/mlgym_cifar10/campaigns-wave1/attempt-1` (created `22:46:25Z`); `out/campaign/instance_1_history` reached; card `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; CPU set 0–7 |
| Node log | `_logs/mlgym_cifar10-20261129T224622Z-2650711.node.log` |
| Proposer | TASL-7 `llama-server` pid `3096456` alive (21,538 MiB), `/props` answers; server record `8069cc5588e9e02246f98d370eb34c4fd0923a9014adcad4f6841019f13e7721` (pid `3096456`, host TASL-7, model `2959c1b0…`) copied at `/home/dowling/r1_tracks/t1_tasl/proposer_g5/c3_t1_labels_20261128/server-1/server_record.json` on TASL-2 |
| Refused attempt a | `g5-a1-mlgym-cifar10-20261129`: `STOP: a campaign job needs the proposer's server_record.json (copied from TASL-7)` at 22:45:36Z; no run dir; node log `_logs/mlgym_cifar10-20261129T224536Z-2649855.node.log`. Recorded, not an outcome; retry is attempt b with the server record |
| State at 22:50Z | running; 1 instance history; no STOP in the log or job record |

## GPU-hours (G.5 table)

The 12 finished G.5 `job_record.json` files total **86,687.5 GPU-s = 24.0799 GPU-h** against the
**425 GPU-h** table threshold (5.67 %): the eleven files of the previous report (22.0029 GPU-h) plus
`mlab_ogbn_arxiv/audits-wave2` at 2.0770 GPU-h. The running `mlgym_cifar10` campaign is not in that
sum and will be added at its seal. No threshold reached; nothing to report to the author.

## Queue, idle and blocked

- **Queue:** no new Compute card after `compute/20261129-22` (coordinator `75f4edf50`, fetched 22:49Z).
- **Running:** D.3a a02 (chunk 08; tmux `d3a-prod-ada-20261129-a02`, pane `2016805`, driver `2016823`,
  run ID `d3a-prod-20261128-a`); G.5 `mlgym_cifar10` `campaigns-wave1` (tmux
  `g5-a1-mlgym-cifar10-20261129-b`, pane `2650709`, wrapper `2650711`); TASL-7 proposer pid `3096456`.
- **Blocked / waiting:** E-INT near-cap census (author decision `R1-PAPERC-EINT-DESIGN-CHECK` (3)); P.4
  phase 2 / A5 SFT (own authorisation and stage approval); D.3 HTCondor preflight `compute/20261128-03`
  (no startable A100/L40S slot; cadence read next due ≥`00:33Z`); G.5 addenda / TASL-7 audit chunks /
  P11 TASL-2 / houseprice (behind the main run and the TASL pair leases).
- **Idle:** Ada cards 0/1/3 carry other users' compute; cards 2, 4, 5, 6 are empty (5 MiB) with no
  authorised job; card 7 is D.3a. TASL-2 and TASL-7 cards are held by G.5. deepthought idle; no D.3
  audit and no `dwong` HTCondor job.
- **Historical:** kit c1 and its disposition are merged (`166db0eb`), and expansion G.1b is complete
  and merged (`cbc86fc5`, four nodes 460/460, determinism PASS). No c1 disposition or G.1b launch is
  pending; `compute/20261126-00` is historical.

## Tests and review

No code changed this round. G.5 ran under the signed `c3_t1_labels_20261128.md` (sha256 `4000c1db…`)
and spec `7dcc5815…`; its own `check-note`/`validate` gate ran at every wrapper start, the wave-2
checks are its acceptance gate (`stops: []`), and `seal-attempt`/`seal-node` verified each
`SHA256SUMS` and wrote the receipts above. D.3a runs the R2-accepted driver (`02505155…`, review
`D3A_DRIVER_FIX_REVIEW_20261129_R2.md` sha256 `7c034254…`) under the signed `d3a_20261129.md`
(sha256 `80e65daf…`, `approved: true`) and paper commit `421559da`. The `compute/20261129-22` row is a
read-only aggregation of sealed per-campaign records, not a code unit. No new review is required.

## Journal

`compute/20261129-22` / `compute/20261126-06`: the refused `g5-a1-mlgym-cifar10-20261129` and the
running `g5-a1-mlgym-cifar10-20261129-b` are recorded `submitted` with their node logs; the D.3a a02
intent/`submitted` record `d3a-prod-ada-20261129-a02` (pane `2016805`, driver `2016823`, run id
`d3a-prod-20261128-a`) is reused. No pending intent. The retired `mlab_ogbn_arxiv` job remains
recorded with its pane `2567427`, wrapper `2567429`, `g5_tasl.py` `2567441` and node log.

## Exact next-round sequence

1. Poll D.3a a02 at the next `chunk_rc` boundary (chunk 08 → 09); on `chunk_rc=0` the driver starts
   the next chunk. On a guard/chunk STOP, seal `driver_launch_a02_20261129` and report. Refresh the
   `compute/20261129-22` row from the finalized records.
2. Poll G.5 `mlgym_cifar10` `campaigns-wave1`; on `NODE_EXIT=0`, run `wave-checks --wave 1`; only
   `stops: []` starts `campaigns-wave2` with the same server record. Continue the node sequence
   (`mlgym_fmnist`, `mlgym_breakout_minatar`, `mlgym_houseprice`, `autoresearch_fixedtokens`).
3. Fetch `origin/coord/coordinator` again; take any new card. The HTCondor cadence read is next due at
   ≥`00:33Z` unless a named A100/L40S slot becomes startable.
4. Keep E-INT (author), P.4 phase 2 (authorisation) and the HTCondor preflight (no slot) pending.

**Decided alone:** to seal the four ogbn attempts and the node in this round after the wave-2 checks
returned `stops: []` rather than wait for the next round; to launch the next node in spec order under
the standing `compute/20261126-06` card; to fetch `origin/main` in the unchanged `2178bc6e` checkout
before the seal/launch (the published-main guard requires it; HEAD did not move); to retry the
refused launch under a new attempt key `-b` with the existing server record rather than edit any
request; to classify the single `runtime_error` from its own trial log as the pre-admitted truncated-
mapping `ParserError` (not a STOP) and to flag the label for the D.3 analysis reclassification; and to
report progress rather than wait for the long a02/campaign jobs.

**Rows (g) acknowledged:** no request edited to get a slot; no sealed/test/evaluation value read; no
other user's process or file touched; no `main` push; no deletion.
