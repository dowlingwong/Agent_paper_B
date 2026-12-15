# D.3c 144-campaign projection and CIFAR-10 / Breakout node preflights

**Task.** `compute/20261213-10`. **Stage/authority.** `d3c_smoke` engineering follow-up (`ENGINEERING_ONLY`,
`evidence_authority = false`); no production launch, no protected read.
**Coordinator card.** `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `9c50ec6a4`,
section "15 Dec ~06:20 — launch-08 validation: VALID WITH GAPS (reviewer 4e493635); close the smoke", items 1–2.
**Bases.** `origin/main` `4b34b38c5e3403462ad969cc10eeb641ac64d4d1`; `origin/coord/compute`
`756d8c7af5e06b922e610ebec988af659db61e49`; `origin/coord/coordinator` `9c50ec6a4451abd456649ea7d9e9f9be24a132f5`;
planning revision `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Bound smoke seal.** Root seal digest `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e`;
`smoke-summary.json` sha256 `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f`.
**Smoke engineering summary.** `reports/20261215-10-engineering-summary.md` branch evidence
`D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` (sealed).

## Result (five lines)

- **Both node-specific preflights PASS.** On TASL-2, three train-only worker runs per node completed
  cleanly: **CIFAR-10** (`mlab_cifar10`, `torch312`, 1,950 steps) mean train **2.621 s**, peak **1,110 MiB**
  (402 idle + 708 incremental), torch peak 214,266,880 B allocated / 236,978,176 B reserved; **Breakout**
  (`mlgym_breakout_minatar`, **`jax312`**, 2,000,000 env steps → 2,000,064) mean train **22.826 s**, peak
  **952 MiB** (402 idle + 550 incremental). No logits/act_logits or metric was requested; protected reads 0.
- **Critical production-bound finding:** the smoke's worker reserve **1,024 MiB does not cover the CIFAR-10
  peak 1,110 MiB** (86 MiB short). Production admission must use a worker reserve **≥1,110 MiB** for CIFAR-10
  (e.g. 1,110 or a documented round value ≥1,110); Breakout fits 1,024 MiB. **Breakout requires the separate
  `jax312` environment**, not `torch312`; FMNIST and CIFAR use `torch312`.
- **Co-residence with the pinned A5 sidecar fits both nodes under Q6(a):** card 24,564 MiB, observed idle
  402 MiB, sidecar reserve 9,360 MiB, headroom 2,048 MiB → available after resident sidecar **14,802 MiB**;
  CIFAR requires 1,110+9,360+2,048 = 12,518 (spare **2,284 MiB**); Breakout requires 952+9,360+2,048 = 12,360
  (spare **2,442 MiB**). The same pinned A5 service measured **9,748 MiB total peak** (402 idle + 9,346
  incremental; incremental within the 9,360 MiB reserve by 14 MiB, equivalently total ≤ 402+9,360 = 9,762;
  smoke process peak 9,338 MiB); health digest
  `a27ed3f1…`; three fixture forecasts 6.4317 s warm-up, then 0.0780 s / 0.0776 s; 12 finite normalized bins;
  the service is node-independent.
- **144-campaign projection = 77.68 GPU-h central** (conservative: attempt-8 held rate scaled by node
  wall-time; 16.21 CIFAR + 20.54 FMNIST + 40.93 Breakout), **61.89 GPU-h** lower (one launch staging
  amortized), and **133.74 GPU-h** full-call-cap all-Breakout sensitivity. Therefore the production reporting
  line is **`max(150 GPU-h, projection) = 150 GPU-h`** (reaching it is a report under R1-NO-TIMEOUT (3), not
  a STOP).
- **No production launch.** The production pre-declaration must be rebound to the final smoke commits
  (launch `4e023faf`, harness `51c4a169`, driver `5fdb5744`, runner `01dbac13`, launcher `feb9e250`) and
  include the node-specific environments/reserves and preflights here; tier-E review, signature and a
  separate launch note follow.

## Node preflight runs (TASL-2, GPU `GPU-4d623e76-7587-ee15-a633-46f60d220d94`, RTX 4090, driver 580.196.11)

Runtime: both preflight jobs held our own `gpu0.lock` and `cpus-0-3.lock` (no foreign compute app; idle
402 MiB before/after); nothing in the launch-08 roots or signed files was modified. Node trees were copied
from the published launch-08 harness checkout (`4e023faf` / harness `51c4a169`): CIFAR from
`harness/nodes/mlab_cifar10` with `data -> /home/dowling/r1_tracks/t1_tasl/data/mlab_cifar10` (data manifest
sha256 `43fdf860…`); Breakout from `harness/third_party/mlgym/nodes/mlgym_breakout_minatar` with no data
directory (gymnax simulated environment). Node manifest-list hashes: CIFAR
`1693274e5c77288a4c62c0a3d1338ca2bf3db32a50aba8ab2aaae81d01754e46`; Breakout
`36cd924f98e66b3c82664ee1b540551d766fea36044b184fce122102d667094e`.

| Node | Environment | Budget | Runs (`rc=0`) | Worker train s (mean; all) | Peak nvidia-smi MiB (all) | Incremental MiB | Manifest-list sha256 |
|---|---|---|---:|---|---:|---:|---|
| `mlab_cifar10` | `torch312` (Python 3.12.16, torch 2.6.0+cu124, NumPy 2.5.4) | 1,950 steps + 5,000-row val split | 3 | **2.621**; 2.739 / 2.489 / 2.634 | **1,110** | 708 | `1693274e…` |
| `mlgym_breakout_minatar` | `jax312` (Python 3.12.16, JAX 0.4.35, NumPy 2.5.4) | 2,000,000 env steps → 2,000,064 each | 3 | **22.826**; 23.759 / 22.339 / 22.381 | **952** | 550 | `36cd924f…` |

CIFAR torch peaks (identical in all three): allocated **214,266,880 B**, reserved **236,978,176 B**.
Breakout worker printed `AR_DEVICE gpu NVIDIA GeForce RTX 4090 jax=0.4.35 workers=0` and
`AR_STEPS env_steps=2000064` on every run; the torch-only exit hook prints `AR_MEM_PEAK_ERROR ModuleNotFound
torch` in `jax312`, which is expected and not a worker failure. All runs stopped immediately after training;
no validation/test logits or metric was requested, computed, printed or recorded.

**Failed CIFAR attempt 1 (preserved, disclosed).** The first detached job (`d3c-node-preflight-20261215a`)
ran CIFAR seeds 0–2 with `measure_worker.py`, which imported `ar_data` after
`ar_isolated.Worker.__init__` had removed the node directory from `sys.path`; all three rc=1 in ~1 s before
any GPU work (peak 402 MiB, torch allocated 0 B). The logs/samples/rc files are preserved under
`node-preflight/logs/mlab_cifar10-seed*.log` and `node-preflight/samples/`; no CIFAR result from attempt 1 is
used. The corrected script `measure_worker_cifar_v2.py` (import `ar_data` before `start_worker`) ran in
attempt 2 (`d3c-node-preflight-cifar-20261215b`) with the same node tree and passed 3/3. Attempt 2 logs are
under `node-preflight/logs/cifar2/`.

**Sidecar preflight (node-independent frozen A5 service).** Started once under the same lease from the
launch-08 paper checkout (`4e023faf`) and runtime-08/launch-08 pins: deployment digest `a27ed3f1…`, health
`ok`, version `A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d826a52d1f399e183466143f4da7b741b`, fixed E1
fixture identity `record_sha256 f9948ba0…`, `call_index 21`, `sigma_node 0.004375999475774913`. Forecast
latencies 6.4317 s (first-call warm-up), 0.0780 s, 0.0776 s (total 6.5874 s); 12 finite normalized
probabilities. nvidia-smi peak **9,748 MiB total** = 402 idle + **9,346 MiB incremental**: the incremental peak is
within the 9,360 MiB launch reserve (14 MiB margin; equivalently total 9,748 ≤ 402+9,360 = 9,762);
smoke sidecar process peak was 9,338 MiB. Job wall ≈23 s (05:18:42–05:19:05Z).

**Fit inequality (admission code's double-counting form, unchanged):**
`24,564 − 402 (idle) − 9,360 (sidecar reserve) = 14,802 MiB available`;
CIFAR requires `1,110 + 9,360 + 2,048 = 12,518 MiB` → **PASS, spare 2,284 MiB**;
Breakout requires `952 + 9,360 + 2,048 = 12,360 MiB` → **PASS, spare 2,442 MiB**.
At the smoke's old 1,024 MiB worker reserve CIFAR would be under-reserved by 86 MiB (not a launch fit):
production must replace it with ≥1,110 MiB.

## 144-campaign projection (note §4.6 / Q8)

Roster: 3 nodes × 12 instances × 4 arms = **144 campaigns**, W = 20, call cap 80. Observed smoke
(attempt 8, FMNIST): 8 campaigns, 160 runs, 263 calls, wall sum 4,837.572 s, worker interval sum
2,125.451 s, proposer interval sum 2,554.381 s, fixed overhead 19.717 s/campaign; proposer **9.7125 s/call**,
observed mean **32.875 calls/campaign**; FMNIST mean worker run **13.284 s**. Node run time uses the G1b
`c0/default` full-run median (`mlab_cifar10` 6.081 s, `mlgym_fmnist` 11.681 s, `mlgym_breakout_minatar`
38.071 s) scaled by the smoke/G1b FMNIST factor (13.284/11.681 = 1.1372): CIFAR **6.916 s**,
FMNIST **13.284 s**, Breakout **43.296 s**; the preflight train-only ratio alternative is 4.612 s / 40.168 s
and is bracketed by the full-run medians (preflight train-only times exclude evaluation, so the G1b
full-run scaling is used). Per-campaign wall:
`32.875 × 9.7125 + 20 × run_s + 19.717 s` → CIFAR 477.33 s, FMNIST 604.70 s, Breakout 1,204.93 s.
Held two-card rate uses attempt-8 recorded held leases 3.4233 GPU-h / 8 = **0.4279 GPU-h/campaign**
(including the 0.7278 GPU-h TASL-7 proposer pre-driver lease) scaled by wall ratio; lower line amortizes
one launch staging and uses campaign-active 2.6955/8 = 0.3369 GPU-h/campaign.

| Node | Campaigns | Est. run s | Est. wall s/campaign | Wall ratio vs FMNIST | Held GPU-h/campaign | 48-campaign GPU-h (central) | 48-campaign GPU-h (single-launch lower) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `mlab_cifar10` | 48 | 6.916 | 477.33 | 0.7894 | 0.3378 | **16.21** | 12.77 |
| `mlgym_fmnist` | 48 | 13.284 | 604.70 | 1.0000 | 0.4279 | **20.54** | 16.17 |
| `mlgym_breakout_minatar` | 48 | 43.296 | 1,204.93 | 1.9926 | 0.8527 | **40.93** | 32.23 |
| **Total 144** | **144** | | | | | **77.68** | **61.89** (incl. one 0.7278 staging) |

**Sensitivity:** all 144 campaigns at the Breakout worker time and the full 80-call cap (proposer
9.7125 s/call, 20 runs × 43.296 s, overhead) = 144 × 2 × 1,662.5 s / 3600 + 0.7278 = **133.74 GPU-h**,
still below 150. **Reporting line = max(150, 77.68) = 150 GPU-h** (R1-NO-TIMEOUT (3): a report to the
author, not a STOP). The projection uses only the sealed smoke summary, released G1b medians and these
engineering preflights; no protected read, no smoke-output fit, no arm or seed change.

## Evidence and seal

`projection.json` holds every number and formula above; `node-preflight-summary.json` holds the node,
fit and sidecar records; `node-preflight/` holds the raw remote scripts, stdout logs, nvidia-smi samples,
rc/exit files, node manifest lists and driver logs (including failed CIFAR attempt 1). All files in this
directory are sealed by `SHA256SUMS`; this file and the JSON files are named in the accompanying report with
their sha256 values. Remote root `/home/dowling/r1_tracks/d3c_node_preflight_20261215a` is preserved.

## Decided alone and next steps

Decided alone: chose TASL-2 and our own leases for small engineering preflight measurements; copied node
trees to a new root instead of mutating the launch-08 checkout or signed node dir; ran three train-only
worker runs per node and stopped before any metric/logits/act_logits request; measured the pinned A5
service once as node-independent; preserved the failed CIFAR import-order attempt and reran corrected under
a new stable key; held no production launch and edited no signed file/pin/verdict.

Next: coordinator reviews this projection and the sealed engineering summary (independent review verdict
in the report); production pre-declaration rebind must include the CIFAR reserve ≥1,110 MiB, Breakout
`jax312` environment, the node preflights and the 150 GPU-h reporting line before signature and a separate
launch note. The non-blocking release-watchdog fd/heartbeat follow-up remains for the next round.
