# Compute round — D.3a a02 6/49 chunks (2,304 charged runs, 0 failures, 3.38 GPU-h), G.5 `mlab_ogbn_arxiv` `audits-wave2` 442/810; HTCondor cadence read still no GPU slot

**Tasks:** `compute/20261129-22` (D.3a a02 monitoring fields; the card arrived at the queue tip after
the round's first push) with `compute/20261129-20` (D.3a a02 monitor), the standing
`compute/20261126-06` + `compute/20261128-24` (G.5 main run) and `compute/20261128-21` (HTCondor
cadence). Before the new card the queue had no card after `compute/20261129-21`; that card is
delivered, and `compute/20261129-19` (E-INT short shape) was delivered in the 21:00Z round and is not
repeated.
**Base:** `origin/main` `7778e288cda8c140cc972750bdec27c3acc964af` (published);
queue `origin/coord/coordinator` `75f4edf502d75e1e0b3ef58e1d68f83f696839eb` (fetched 21:57Z, carrying
`compute/20261129-22`; no other new Compute card).
**Report branch:** `coord-compute-report-20261129-34` (this file). No deliverable branch is needed
this round: both live jobs run under their signed note / accepted driver and no code or record unit
changed.

**Result: no STOP and no new submission.** The `compute/20261129-22` monitoring row is below:
6/49 chunks, 117/882 campaigns, 2,304 charged worker runs, 0 charged failures (0.00 % against the
18.53 % STOP), 0 runtime errors, 3.3764 GPU-h against the 33.8 projection and the 140 threshold, and
no deepthought audit started. D.3a attempt `a02` is healthy: chunks 01–06 returned
`chunk_rc=0` with 18/18 campaigns each, chunk 07 (`LADDER__digits_mlp__r0`) started at `21:31:01Z`
and is running. G.5 `mlab_ogbn_arxiv` `audits-wave2` reached **442 of 810 rows** at 21:49Z with no
`NODE_EXIT`; `mlab_cifar10` and `mlab_imdb` remain the only sealed G.5 nodes. The HTCondor cadence
read at 21:47Z still advertises **0 GPU slots**; no request was edited and no D.3 preflight was
submitted.

## Queue and inherited cards

- The Compute queue adds **`compute/20261129-22`** (coordinator `75f4edf50`, fetched 21:57Z); before it
  the queue had no card after `compute/20261129-21`.
- The inherited takeover sequence (`compute/20261126-00`) is historical: kit c1 and its disposition
  are merged (`166db0eb`), and expansion G.1b is complete and merged (`cbc86fc5`, four nodes
  460/460, determinism PASS). **No c1 disposition and no G.1b launch is pending**; no note or launch
  card is being waited for on that line.
- Ready cards in `STATE.md` are either running (`compute/20261129-20`, G.5), blocked by the long G.5
  run or the author's E-INT decision, or reduced to the pool cadence. `compute/20261128-04` (stale
  HTCondor requests 759624/759625 removed after an Idle check, 760065 withdrawn) is resolved and is
  recorded in `AUTHOR.md`, so it is not retaken.

## `compute/20261129-22` — D.3a monitoring fields (snapshot 21:53Z)

One row per round, for appending:

| Round (UTC) | Chunks | Campaigns | Charged runs | Charged failures | Pooled rate vs 18.53 % | Unadmitted runtime errors | GPU-h vs 33.8 / 140 | deepthought audit |
|---|---|---|---|---|---|---|---|---|
| 21:53Z, a02 | 6 / 49 | 117 / 882 | 2,304 | 0 | 0.00 % | 0 | 3.3764 (9.98 % / 2.41 %) | not started |

Detail:

| Field | Value |
|---|---|
| Chunks done | **6 / 49**; chunk 07 `LADDER__digits_mlp__r0` running |
| Campaigns done | **117 / 882** (108 in the six completed chunks, 9 in chunk 07) |
| Charged worker runs | **2,304** |
| Charged failures | **0** |
| Pooled stage failure rate | **0 / 2,304 = 0.00 %**, against the **18.53 %** stage STOP (rev 7 §10) |
| Runtime errors outside the two admitted classes | **0** (the two admitted classes also 0). The 18 `execution_status: failed` step records are controller `skip` decisions (`rule_duplicate`), not worker runs; `failure_category: degraded_metric` marks a discarded trial whose metric did not improve, not a worker failure |
| GPU-hours so far | **3.3764 GPU-h** of campaign wall time on one GPU (sum of the 117 campaigns' `accounting.elapsed_ns`), against the **33.8 GPU-h projection** (9.98 %) and the **140 GPU-h reporting threshold** (2.41 %); the running campaign is not yet in the sum |
| deepthought audit | **not started**: no D.3 audit process and no audit output; host idle (load 0.32, 40 CPUs, 457 GiB available; 16-worker / 10-free-core basis), harness `/work/dwong/d3-audit-harness-20261128` prepared |

Basis: `worker_runs` in each of the 117 finalized `campaign.json` files (a controller skip is not a
worker run); `success: false`, non-null `cause` and `failure_category` scanned over all 2,322
`runs.jsonl` records; `accounting.elapsed_ns` summed per campaign. No STOP.

## D.3a a02 (monitor only; launched in the 18:29Z round)

| Item | State at 21:53Z |
|---|---|
| tmux / pids | `d3a-prod-ada-20261129-a02`; pane `2016805`; driver `2016823`; server `2017115` |
| Card / lease | Ada card 7 `GPU-3719bd35-06de-4674-7c7a-e56136fed589`, 21,697 MiB; `gpu7.lock`; `cpus-64-79.lock` |
| Driver | `production_driver.sh` sha256 `025051551371da01c7335b9873a7b1563b0de95456bf588a2772c82e64cc0402` (R2 ACCEPTED WITH MINORS) |
| Run ID | `d3a-prod-20261128-a`; capture `driver_launch_a02_20261129`; binding `A02_BINDING.json` |
| Chunks | 7 started / **6 `chunk_rc=0`**: 01 `A0__digits_mlp__r0`, 02 `A0R__digits_mlp__r0`, 03 `A1__digits_mlp__r0`, 04 `A2__digits_mlp__r0`, 05 `EGATE__digits_mlp__r0`, 06 `FIXR3__digits_mlp__r0` (18 campaigns / 360 worker runs each); 07 `LADDER__digits_mlp__r0` started `21:31:01Z`, 9/18 campaigns finalized at 21:53Z |
| Endpoint | `GET /health` passes before every chunk (`endpoint_check_pass` tag 01–07); server is the only compute process on card 7 |
| Guard | every `guard.log` line is `ok: true`; no guard STOP |
| Layout | 49 chunks = 7 arms × 7 nodes × 1 repetition; 882 campaigns; projection 33.83 GPU-h against the 140 threshold |
| Status | no STOP, no failed campaign; the driver continues automatically on `chunk_rc=0` |

## G.5 main run — `mlab_ogbn_arxiv` `audits-wave2`

| Item | State at 21:49Z |
|---|---|
| Job | tmux `g5-a2-mlab-ogbn-arxiv-20261129-b` on TASL-2; wrapper `2567429`; `g5_tasl.py` `2567441`; `audit_g5` `2567765` |
| Attempt | `…/mlab_ogbn_arxiv/audits-wave2/chunk-0/attempt-1`; started `20:38:16Z`; card `GPU-4d623e76-7587-ee15-a633-46f60d220d94` |
| Plan | 81 units × K = 10 = **810 audit runs**; `plan_index.json` sha256 `9659a090…`; campaign `out.tar` bound `87f115bf…` |
| Progress | **442 of 810 rows** at 21:49Z (442 run dirs, latest `u044_s7002_a0`); 0 occurrences of `NODE_EXIT` in the node log; no `NODE_EXIT`, no failed audit |
| Wave-1 check | `wave_checks_wave1.json` `stops: []`, `warnings: []` at `18:52:27Z` |
| Node seal | **not yet**; `mlab_cifar10` and `mlab_imdb` are the only sealed G.5 nodes |
| Next node | `mlgym_cifar10` `campaigns-wave1`, in spec order, only after wave-2 checks return `stops: []` and `seal-node` completes |
| Pin | checkout `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`, clean; note `c3_t1_labels_20261128.md` sha256 `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59`; spec sha256 `7dcc581573f84044495006865ff3e6966dab3b0e49ad53afff873b7e41dfaa4e` |

Rate from the 21:16Z round (196 rows) to 21:49Z (442 rows) is ≈ 7.4 rows/min, so the 810-row audit
is expected to finish around 22:35–22:45Z; that is a projection only, not a deadline.

## HTCondor cadence read (due ≥21:33Z)

Read at **21:47Z** on deepthought (`compute/20261128-21`):

- `condor_status -af Name | wc -l` → **1,478 slots**.
- `condor_status -af CUDADeviceName | sort | uniq -c` → **1,478 × `undefined`**; **0 advertised GPU
  slots**, so nothing on the pool matches the D.3 single-GPU request.
- `condor_q -submitter dwong` → **empty**; no jobs of ours on the pool.

No request was edited to get a slot and no D.3 preflight was submitted (R1-P4-D3-GPU-PREFLIGHT).
Next cadence read is due at ≥`00:33Z`.

## GPU-hours

The eleven G.5 `job_record.json` files still total **79,210.4 GPU-s = 22.0029 GPU-h** against the 425
GPU-h table threshold; the `mlab_ogbn_arxiv` `audits-wave2` charge is not yet in that total and will
be added at its seal. The a02 charge is also unsealed; its measured campaign time so far is the
3.3764 GPU-h in the `compute/20261129-22` row, and it is not added to the G.5 total.

## Idle, running elsewhere and blocked

| Item | State | Owner / next |
|---|---|---|
| D.3a a02 | running, chunk 07 | compute: poll the next chunk boundary; seal/report a STOP |
| G.5 `mlab_ogbn_arxiv` `audits-wave2` | running, 442/810 | compute: on `NODE_EXIT=0` run wave-2 checks; only `stops: []` then `seal-node`, then `mlgym_cifar10` |
| G.5 addenda, TASL-7 audit chunks, P11 TASL-2, houseprice | blocked | G.5 main run holds the TASL pair |
| E-INT near-cap census | blocked | author decision `R1-PAPERC-EINT-DESIGN-CHECK` (3): reply "E-INT 方案 A/B/停"; short shape measurements are delivered |
| P.4 phase 2 / A5 SFT | blocked | own authorisation and stage approval; phase 1 complete |
| D.3 HTCondor preflight (`compute/20261128-03`) | blocked | no startable A100/L40S slot; cadence read only |
| Ada cards 2, 4, 5, 6 | idle (5 MiB each) | no authorised job; card 7 is D.3a |
| Ada cards 0, 1, 3 | foreign compute (12,589 / 25,501 / 25,501 MiB) | not ours; untouched |
| TASL-7 4090 | held by the G.5 proposer (`llama-server` pid `3096456`, 21,587 MiB) | G.5 main run |

## Tests and review

No code changed this round, so no test run or new review is required. The `compute/20261129-22`
fields are a read-only aggregation of the sealed per-campaign records on Ada, not a code unit: no
new analysis script was written and no verdict depends on one. The live work runs the
R2-accepted driver (`02505155…`, review `docs/r1/reviews/D3A_DRIVER_FIX_REVIEW_20261129_R2.md`
sha256 `7c034254e7d4f700b9218e02a412fcde6cbcec0a4152d717a848a07e3209fb4b`, verdict **ACCEPTED WITH
MINORS**) under the signed `d3a_20261129.md` (sha256 `80e65daf…`, `approved: true`) and paper commit
`421559da`. G.5 runs the signed `c3_t1_labels_20261128.md` (sha256 `4000c1db…`) and spec
`7dcc5815…` through the reviewed `t1_tasl_node.sh` wrapper; its `check-note`/`validate` gate ran at
wrapper start and the wave checks are its acceptance checks.

## Journal

Journal IDs reused, no new intent and none pending: `d3a-prod-ada-20261129-a02` (pane `2016805`,
driver `2016823`, run id `d3a-prod-20261128-a`) and `g5-a2-mlab-ogbn-arxiv-20261129-b` (pane
`2567427`, wrapper `2567429`, `g5_tasl.py` `2567441`, attempt dir and node log
`_logs/mlab_ogbn_arxiv-20261129T203816Z-2567429.node.log`). The refused `g5-a2-…` attempt `a`
remains recorded with its published-main STOP.

## Exact next-round sequence

1. Poll a02 `chunk_07`/`chunk_08`; on `chunk_rc=0` the driver starts the next chunk. On a guard or
   chunk STOP, seal `driver_launch_a02_20261129` and report. Refresh the `compute/20261129-22` row
   from the finalized campaign records at the same time.
2. Poll G.5 `audits-wave2`; on `NODE_EXIT=0`, run
   `g5_tasl.py wave-checks … --node mlab_ogbn_arxiv --wave 2`. Only `stops: []` starts the node
   seal; then launch `mlgym_cifar10` `campaigns-wave1` from the clean `2178bc6e` checkout with its
   server record and the reviewed wrapper.
3. Fetch `origin/coord/coordinator` again; take any new card. The cadence read is next due at
   `00:33Z` unless a slot becomes startable.
4. Keep E-INT (author reply), P.4 phase 2 (authorisation) and the HTCondor preflight (no slot)
   pending.

**Decided alone:** to report progress rather than wait for the long a02/audits jobs; to compute the
`compute/20261129-22` row from the finalized per-campaign records at the snapshot rather than wait for
chunk 07 to end; to count the 18 controller `skip` decisions as not charged, because the worker did
not run (the card's classification); to take only the read-only cadence sample, not to submit to a
non-startable pool; and to keep the G.5 next-node sequence behind its `NODE_EXIT` and wave-check
gates.

**Rows (g) acknowledged:** no request edited to get a slot; no sealed/test/evaluation value read; no
other user's process or file touched; no `main` push; no deletion.
