# Compute round 20261130-01 — E-INT cap check `cap-sensitive unreplicated`; GridKa A100/V100S flocking PASS, D.3 preflight Idle; D.3a 10/49, G.5 `mlgym_cifar10` audits running

**Tasks:** `compute/20261130-01` (E-INT bounded cap check), `compute/20261130-02` (GridKa GPU route:
probe, D.3 preflight, pool-read rewrite), the standing `compute/20261129-22` D.3a monitoring and the
`compute/20261126-06` + `compute/20261128-24` G.5 main run.
**Base:** `origin/main` `7bfa1c902d9a6054e45117faa1e98e24a88551ed` (published).
**Queue:** `origin/coord/coordinator` `be147623e` (fetched 01:05Z; latest cards are
`compute/20261130-01`, `-02` and the new `-03`).
**Report branch:** `coord-compute-report-20261130-01`.
**Result: no STOP.**

## `compute/20261130-01` — E-INT bounded cap check: `cap-sensitive unreplicated`

**Deliverable branch:** `compute-20261130-01-eint-cap-check` @
`53e426d723cc445e32cdc8244cf557db6c81db86` (record + review; pushed).
**Independent review:** **ACCEPTED WITH MINORS** by a fresh reviewer that recomputed from the 16
sealed receipts; all minors applied; `REVIEW.md` committed. No material defect.

| Item | Result |
|---|---|
| 2176 MiB (`2,281,701,376` B), seed 61005 | B OOM ×2, A+B complete ×2 → **qualifies** |
| 2208 MiB (`2,315,255,808` B), seed 61005 | B complete ×2 at the cap → **does not qualify** |
| Highest qualifying cap | **2176 MiB** |
| Confirmation 61006 | baseline/A complete, B OOM, A+B complete → split holds |
| Confirmation 61007 | baseline/A complete, B OOM, **A+B OOM** → not replicated |
| Verdict | **`cap-sensitive unreplicated`** |
| Attempts / charge | 16 sealed attempts; **0.030833 Ada GPU-h** by lease (0.019344 by attempt wall); within the 0.02–0.04 estimate |
| Pins | paper `18cd4105…`, driver `40404fb5…`, binding receipt `8979a730…`, sources `f244f690…`/`621fe4c3…`, GPU `GPU-f439cca8…` |

The split is cap-dependent (2176 qualifies, 2208 does not) and seed-sensitive (A+B fits at 61006 and
OOMs at 61007), so no replicated four-cell boundary was established. Under
R1-PAPERC-EINT-CAP-CHECK this configuration does not proceed to a census proposal; the coordinator
and author decide the stop. The record discloses a phase-1 launcher tag collision: the four 2176 MiB
attempts were kept and the 2208 MiB cases were run in a fresh `phase1b` directory, with no 2176
attempt repeated. D.3a's card 7 was untouched; the check used empty card 2 under `gpu2.lock`.

## `compute/20261130-02` — GridKa GPU route

**Deliverable branch:** `compute-20261130-02-gridka-route` @
`b767a7a6b34a731938e29a7474d86f54ebe37589` (pushed; record + `REVIEW.md` + minors).
**Independent review:** **ACCEPTED WITH MINORS** by a fresh read-only reviewer at
`fbca5749f33642c919667fcc4f1f6af01a4794a7`; no material defect. M1/M2/M4–M9 are prose/time
corrections applied in `b767a7a6b`; M3 is a cosmetic unescaped-backtick line in the pool-read script
(evaluated table correct) left for the next 3-hourly run; M10 records that earlier review rounds are
prose-only provenance (no prior `REVIEW.md` was committed). The three PASS jobs and the Idle
`760180` are unchanged.

| Job | Target | Outcome |
|---|---|---|
| `760178` | A100 `c03-001-167` | **PASS**: `slot1_6@c03-001-167`, `AssignedGPUs GPU-2bf0c296`, A100 8.0, driver 610.57.04, `torch 2.5.1+cu121` sees exactly one A100, exit 0 (6 s execute, 10 s slot busy) |
| `760177` | V100S `c03-001-159`, machine-restricted | **PASS**: `slot5_1@c03-001-159`, `GPU-d253f763`, V100S 7.0, driver 580.173.02, exit 0; Idle from submission (00:29Z) to 00:55:37Z, a queue wait, not a drain |
| `760179` | any V100S | **PASS**: same `slot5_1@c03-001-159`, `GPU-d253f763`, exit 0; terminated 00:55:43Z |
| `760180` | D.3 preflight, pinned v2.2 image, `c03-001-167` | **Idle**: `-167` had 0 free CPUs/GPUs at 00:58:15Z (0 willing / 1 drained); container and in-container input hashes **unverified** |

A100 **and** V100S flocking from the deepthought schedd (`-pool c03-001-140.gridka.de`) is
confirmed; the coordinator's correction is confirmed. The earlier "V100S drained" reading was a queue
wait: the jobs completed at 00:55Z with the expected assigned UUID. The inherited 8 CPU /
131,072 MB / 150,000,000 KB D.3 shape has no matching unclaimed slot at this read. The queued
engineering preflight uses the proven P4 shape (4 CPU / 32,000 MB / 20,000,000 KB) and still cannot
match while `-167` is full. Next round: re-check `760180`; if it matches, collect `handback/` and
verify `PREFLIGHT_INPUTS.sha256` and `/opt/r1/VERSIONS.txt` inside the container. The request was not
edited or resubmitted.

The 3-hourly pool read was rewritten (`pool_read_20261130.sh`): per **machine** (unique
`DetectedGPUs`, not the pslot-sum or `TotalGPUs / pslot_count` view), per slot raw
`Start`/`Requirements`, and per job the observed state plus the **pool-aware**
`condor_q <job> -better-analyze -pool c03-001-140.gridka.de` (drained/willing split).
`condor_status -af Start = undefined` is job-dependent and is **not** false; the observed match and
the pool analysis are the evidence. Capture: `pool_read_20261130.txt` (261 lines, 00:58:15Z).
Inputs are the 27 Nov non-sealed preflight copies whose `PREFLIGHT_INPUTS.sha256` verifies.

## `compute/20261129-22` — D.3a a02 monitoring (snapshot 01:18Z)

| Round (UTC) | Chunks | Campaigns | Charged runs | Charged failures | Pooled rate vs 18.53 % | Unadmitted runtime errors | GPU-h vs 33.8 / 140 | deepthought audit |
|---|---|---|---|---|---|---|---|---|
| 01:18Z, a02 | 10 / 49 | 180 / 882 | 3,564 | 284 | **7.97 %** | 0 (3 admitted `runtime_error`, below) | 6.0571 (17.9 % / 4.33 %) | not started |

Detail:

| Field | Value |
|---|---|
| Chunks done | **10 / 49**, all `chunk_rc=0`; chunk 11 `A2__openml_breast_w__r0` running since 00:33:31Z |
| Campaigns done | **180 / 882** (exactly the ten completed chunks × 18) |
| Charged worker runs | **3,564** (`worker_runs` sum of the ten chunk `summary.json`) |
| Charged failures | **284** = 281 `invalid_config` + 3 `runtime_error`; the 3 runtime errors are all `openml_breast_w__s6202-trial-012` with the pre-admitted truncated-mapping `ParserError` (arms A0R, A0, A1) |
| Pooled stage failure rate | **284 / 3,564 = 7.97 %** against the **18.53 %** stage STOP |
| Unadmitted runtime errors | **0** |
| GPU-hours | **6.0571** against the 33.8 GPU-h projection (17.9 %) and the 140 reporting threshold (4.33 %) |
| deepthought audit | **not started**; no D.3 audit process or output |

The 48 `proposal_precondition_failed` and 1,901 `degraded_metric` records are not charged worker
failures. No STOP.

## G.5 `mlgym_cifar10` — `audits-wave1` running

tmux `g5-a1-mlgym-cifar10-audits1-20261129` (pane `2672294`, audit process `2672308`) is still inside
its sealed `audits-wave1/chunk-0/attempt-1`: **357 audit rows** at 01:17Z, no `out.tar`, no
`NODE_EXIT`, no STOP. The wave-1 checks and `campaigns-wave2` wait on `NODE_EXIT=0` and the sealed
attempt. TASL-7's G.5 server is idle. No new node was launched this round.

## Idle, running elsewhere, blocked — what the next round checks

- **Running:** D.3a a02 chunk 11 on Ada card 7 (run `d3a-prod-ada-20261129-a02`, driver `2016823`,
  server `2017115`); G.5 `mlgym_cifar10` audits-wave1 on TASL-2 (tmux
  `g5-a1-mlgym-cifar10-audits1-20261129`).
- **Queued:** HTCondor `760180` (D.3 A100 preflight) is **Idle** at 01:08Z. Next round: re-check
  this exact ID before any resubmission; if it matches, collect `handback/` and verify
  `PREFLIGHT_INPUTS.sha256` and `/opt/r1/VERSIONS.txt` inside the container.
- **Ready next:** `compute/20261130-03` (Paper C measurement (a) operator runtime/cache attestation
  and worker count, CPU only). Taken after this report; a separate branch and report follow.
- **Blocked/pending:** the D.3 preflight container verification (waiting for a free A100 slot); the
  E-INT census decision (the cap check supports no proposal, so the coordinator/author decide).
- **Historical:** kit c1 and its disposition are merged (`166db0eb`); expansion G.1b is complete and
  merged (`cbc86fc5`). `compute/20261126-00` is historical.

**Decided alone:** the E-INT card-2 lease and phase split; the GridKa probe image and the 4/32/20 GB
engineering preflight shape; leaving `760180` queued unchanged. No signed condition, evidence
request, cap or input was changed. No sealed/test value was read; no other user's process was touched.

**Journal:** `compute/20261130-01` `eint-capcheck-20261130-a` / `-p1b` / `-p2` (Ada tmux);
`compute/20261130-02` `gridka-v100s-probe-20261130` `760177`, `gridka-a100-probe-20261130`
`760178`, `gridka-v100s-probe-20261130-b` `760179`, `d3-preflight-a100-20261130` `760180`
(deepthought HTCondor). IDs reused, no duplicate submission.
