# compute/20261207-03 — Gemma context pilot attempt 2 STOP at corrected/33210104

**for: coordinator**

**Task ID.** `compute/20261207-03` — Gemma 4 31B original-vs-corrected diff-interface
paired CIFAR-10 development pilot, **PROTOCOL attempt 2 only** (the single permitted
infrastructure retry; re-admitted at `main` `5766d5a09`).
**Base.** `origin/main` `5766d5a092d496942997fb497d95d43d95ac63ba`; queue
`origin/coord/coordinator` `ca0844cd1a598e7b7ffde38b499507f1db878c35`.
**Report parent.** `origin/coord/compute` `0c2bd90fb4d98d80ab97c7fea362bb3da8ec54b3`
(report 82).
**Delivery branch.** `compute-20261207-03-gemma-attempt2-stop`; the tip is the commit that
adds this record and its captures.
**STOP — no retry.** Per the card, attempt 2 is the single PROTOCOL retry; this STOP ends
the pilot line. No same-directory retry, no `--attempt 3`, no substitution of starts.

## Result (five lines)

- **The six complete cells are preserved; the campaign stopped at the 7th cell.** At
  `2026-12-08T01:30:33Z` the driver wrote `EXIT=1 STEP=corrected/33210104`. The stopped
  cell is `gemma4_31b-33210104-corrected-r1`: 10 calls, 9 executed, 1 refused, 5 kept,
  **0 audits**, 292.6 s. It stopped at the run-boundary record gate after `s010`
  (`s010` itself returned 0), with
  `_InfrastructureLoss: worker card was shared at a run boundary`.
- **The 2446 MiB co-tenant is the D.3b rehearsal's unpinned `llama-server`.** The worker
  lease (`gpu6`) end event at `01:30:32Z` records
  `other_processes: {"count": 1, "memory_mib": 2446}` on
  `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77`; every earlier end event in the same
  campaign records `count: 0`. The rehearsal's `vram-pids.csv` maps PID **2906385**
  (`llama-server`, started without `CUDA_VISIBLE_DEVICES`) to **all eight cards**,
  including this worker card: 424 MiB before the lease-end sample and 2446 MiB at it
  (`captures/rehearsal-vram-pids.csv`, SHA-256
  `58218b2db4192a9610aaad373fdb7bdc4986edd704be1768cf92287d6430643c`; device samples in
  `captures/rehearsal-vram-gpu.csv`). This is the coordinator's attribution, and the
  evidence supports it.
- **Coverage: 6/16 cells, 3/8 paired starts.** Complete pairs: starts `33210101`,
  `33210102`, `33210103` (60 audit runs total, 10 per cell, all rc 0); the 7th cell
  stopped; the original arm of `33210104` and starts `33210105`–`33210108` never ran.
  `readout/` is empty and `readout/paired.json` does not exist, so there is **no paired
  readout and no verdict**.
- **Cost so far: 1.8418 worker GPU-s (sum of attempt `seconds`) + proposer residency
  1.858 h; ≈ 3.70 held GPU-h of the 47.5 planning ceiling.** 171 proposer calls,
  224,153 prompt + 87,336 completion tokens, 129 executed search runs, 34 refused
  proposals, 21 worker crashes, 8 duplicates, 62 keeps, 60 audits.
- **Cause: our D.3b rehearsal, not a self-attribution race.** The rehearsal
  (`compute/20261208-01`) started its `llama-server` as PID 2906385 without
  `CUDA_VISIBLE_DEVICES`; with `-ngl 999` it created a CUDA context on every Ada card.
  The rehearsal capture shows that PID on `GPU-3b36edea…` at 424 MiB and then the exact
  2446 MiB of the lease-end sample. The earlier self-race reading in this record is
  withdrawn. The gate code (`foreign_compute_processes` excludes only the campaign
  parent PID) did not cause this event; it correctly saw the rehearsal. A separate
  reviewed gate fix is still possible for future self-children, but it is not needed for
  this attribution. No code or gate is changed here.

## Timeline (UTC)

| Time | Event |
|---|---|
| `2026-12-07T23:38:34Z` | attempt-2 driver starts on Ada; preflight 17/17, smokes PASS |
| `23:39:54Z` | `original/33210101` starts (attempt 2, prior attempt-1 STOP bound) |
| `23:56:56Z` | `original/33210101` rc 0 |
| `23:56:56Z` | `corrected/33210101` starts; `00:13:54Z` rc 0 |
| `00:13:54Z` | `corrected/33210102` starts; `00:33:19Z` rc 0 |
| `00:33:19Z` | `original/33210102` starts; `00:52:40Z` rc 0 |
| `00:52:40Z` | `original/33210103` starts; `01:10:14Z` rc 0 |
| `01:10:14Z` | `corrected/33210103` starts; `01:25:39Z` rc 0 |
| `01:25:40Z` | `corrected/33210104` starts (even start, corrected first) |
| `01:30:32Z` | worker-card lease end sample: 1 other compute process, 2446 MiB |
| `01:30:33Z` | `EXIT=1 STEP=corrected/33210104`; attempt sealed with 0 audits |

## Attempts and hashes

| Attempt | `attempt.json` sha256 | Calls | Executed | Refused | Kept | Audits | Stop |
|---|---|---|---|---|---|---|---|
| `33210101-original-r2` | `da714b9aa3a5765369b9968469c687e55437012dc73f7b06a42d132c0f11bc3c` | 23 | 20 | 0 | 7 | 10 | — |
| `33210101-corrected-r1` | `5e8e4cb2ef23adbcdd9bcbb295f4fbec1a50183ba565fccac4200a08720105bf` | 23 | 20 | 0 | 7 | 10 | — |
| `33210102-corrected-r1` | `04dde3d4ce0a62be59203e6541b4def3ac6b1a9e07b059813beeb6e1cd3c5eb6` | 34 | 20 | 13 | 12 | 10 | — |
| `33210102-original-r1` | `07b3ddbb363046a9e5e8e8ab92f64a40feda66200e99f88b17d1c17b9a4eb2f6` | 34 | 20 | 13 | 12 | 10 | — |
| `33210103-original-r1` | `4635fe1c76a43d69f3041e5a3bba4b49f1045ddc1d4e514793178fc9ea828bba` | 26 | 20 | 6 | 10 | 10 | — |
| `33210103-corrected-r1` | `52ec70f016fb64b9b9b59fa940ed6c9eba795b6f72d5b00ba90c35cf2d22025d` | 21 | 20 | 1 | 9 | 10 | — |
| `33210104-corrected-r1` | `f3c90b3e9636076088eedde9356d2750f2ea61c5423e2414be9d3c0436a09e02` | 10 | 9 | 1 | 5 | 0 | **InfrastructureLoss at `s010` gate** |

Other stopped/preserved roots: `launch-20261208a`, `launch-20261208b` (0 campaign calls
each, report 80). No `*r3*` attempt directory exists.

Scene hashes: `launch.status` `20a611454c8c02ae46f6ae221b93bb87d64129895a55206d0636940e7fb32eb5`;
`launch.log` `9a3e2f05ab5b5215c4ffa063578d772e0d94da2216d54e960df63a74ab8bec16`;
`lease.jsonl` `bc18726f778995b600a8077d0662c589ee370973ce90239a83daf5461e2ed7a7`;
stopped `attempt.json` `f3c90b3e…` (above). The pilot code, spec, patch, data,
predecessor and server pins are unchanged from report 80 (`SPEC_ORIGINAL b354fd34…`,
`SPEC_CORRECTED 5c7b0579…`, `validation_only a3bbecfe…`, `context_only 86c9fb50…`,
data `ac954e82…`, predecessor STOP `c3b11d12…`, server receipt `b488d9ed…`).

## Cause evidence (attribution)

- The D.3b same-job rehearsal (task `compute/20261208-01`) ran
  `run_dryrun_20261208a.sh` on Ada at `01:28:47Z`–`01:30:48Z`. Its `llama-server`
  (PID 2906385) was started at `01:30:27Z` **without** `CUDA_VISIBLE_DEVICES`; the
  command used `-ngl 999`.
- The rehearsal's per-second `vram-pids.csv` maps PID 2906385 to every card. On the
  Gemma worker card `GPU-3b36edea-1a09-a37e-aa42-8277c7319e77` it records 424 MiB
  before the lease-end sample, then **2446 MiB** at the same second as the lease-end
  sample (`01:30:32Z`). That is the exact memory value the campaign recorded as
  `other_processes`. The `01:30:35Z` capture also shows PID 2906385 on the worker card
  and on card 7.
- The rehearsal report's earlier sentence that "no rehearsal process is mapped to card
  6" was wrong: it relied on the `01:30:35Z` process-ownership capture and missed the
  per-second all-card `vram-pids.csv`. That report carries a separate erratum and the
  fixed script.
- The last worker run `s010` returned 0 (`outcome 0.7582`, returncode 0) and the gate
  fired next. The gate correctly observed a foreign compute process on the leased
  worker card; the process was ours.
- This is an infrastructure interruption caused by our own rehearsal, not a campaign
  outcome. The STOP stands; no audit value or partial result is read. The two zero-call
  Gemma roots and all attempt directories remain preserved.

## Correction record

This record was committed before the coordinator's 03:10 finding. The correction is
dated 8 Dec 03:10 and changes only the attribution: the self-race hypothesis is
withdrawn, the rehearsal PID and memory evidence are named, and the no-retry disposition
is unchanged. The six complete cells, the stopped cell, the hashes, the counts and the
0.001/47.5 ceiling accounting are unchanged.

## What compute did not do

No retry, no same-directory reuse, no `--attempt 3`, no arm/start substitution, no
spec/patch/pin/seed/budget edit. The two zero-call launch roots and every attempt stay
preserved on Ada. No label, test label or evaluation value was read. The 60 completed
audit values stay in the sealed attempts; this record reports counts only.

## What happens next

1. Coordinator routes one independent review of this corrected STOP record and its
   captures.
2. No retry. Attempt 2 used the PROTOCOL's single retry; any further Gemma attempt is the
   author's decision (AUTHOR.md, closed 8 Dec: attempt 3 after D.3b results).
3. D.3b work continues; the rehearsal is corrected separately (`compute/20261208-01`),
   and all GPU processes now carry a `CUDA_VISIBLE_DEVICES=<leased UUID>` pin with a
   PID-on-leased-card check.

## Decided alone

Preserved the scene, stopped all further GPU work, made no retry, and corrected the
attribution when the coordinator supplied the rehearsal capture. No signed file, spec,
gate or result was changed.
