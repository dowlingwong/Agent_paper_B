# Independent review — `compute/20261213-10` projection preflight

**Reviewed deliverable:** branch `compute-20261215-10-projection-preflight`, commit
`d47ac549bf5f3f0cfc31b94050ec7e7d11bac0d4`.
**Review branch:** `review-20261215-10-projection-preflight` (this worktree).
**Authority reviewed against:** coordinator card `tasks/compute/20261213-10-d3c-launch.md` on
`origin/coord/coordinator` `9c50ec6a4`, section "15 Dec ~06:20 — launch-08 validation: VALID WITH GAPS
(reviewer 4e493635); close the smoke" item 2; signed smoke note
`docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md` (signed blob at `9ba9d52de`) §§3, 4.5, 4.6;
reviewer commit `4e4936352` (`D3C_COMBINED_TIER_E_REVIEW_20261213.md` result validation).
**Verdict:** **ACCEPT WITH MINORS**

No blocking or major findings. All substantive measurements, fit arithmetic, projection arithmetic and
policy constraints verify from the sealed evidence. Four minor documentation/traceability defects are listed
below; none changes a measured value, the fit, the projection, or the policy conclusion.

## 1. Evidence seal and raw logs

Command (from `reports/20261215-10-projection-preflight/evidence/`):

```
$ shasum -a 256 -c SHA256SUMS
... all 49 entries: OK
rc=0
```

`SHA256SUMS` has 49 entries and covers every file in the sealed directory except `SHA256SUMS` itself
(50 files total). `SHA256SUMS` sha256 = `6610e04a98fa2b30b4020bd9c55a27ff4149b8d9466cd7d6df8cc716cfea6bd4`.
Reported table hashes were checked individually:

| Reported file | Reported sha256 | Actual sha256 | Match |
|---|---|---|---|
| `D3C_144_CAMPAIGN_PROJECTION_20261215.md` | `1167cc9f…b4496acb` | `1167cc9f…b4496acb` | yes |
| `projection.json` | `ba40ef6c…6cd380c7` | `ba40ef6c…6cd380c7` | yes |
| `node-preflight-summary.json` | `cd07ffbd…b5f8feb39d6` | `cd07ffbd…b5f8feb39d6` | yes |
| `node-preflight/scripts/measure_worker_cifar_v2.py` | `812192…b6111b` (63 hex chars) | `812192cdb9a7bfd4f33c3978148ba816a3357876b737c64a75a0ea620b61131b` | **no** (see M1) |
| `node-preflight/scripts/measure_sidecar.py` | `f356a192…c9995b` | `f356a192…c9995b` | yes |

Raw evidence verification:

- **CIFAR-10 attempt 2 (`cifar2/`)**: `out/cifar2/mlab_cifar10-seed{0,1,2}.rc` = `0`,`0`,`0`;
  logs report `AR_DEVICE cuda … torch=2.6.0+cu124`, `AR_STEPS completed=1950`,
  `AR_MEM_PEAK allocated_bytes=214266880 reserved_bytes=236978176`, train seconds
  `2.739 / 2.489 / 2.634` (mean `2.6207 s`). nvidia-smi sample maxima all `1110` MiB (idle `402`,
  incremental `708`). Matches report and projection.
- **Breakout**: `out/mlgym_breakout_minatar-seed{0,1,2}.rc` = `0`,`0`,`0`; logs report
  `AR_DEVICE gpu NVIDIA GeForce RTX 4090 jax=0.4.35`, `AR_STEPS env_steps=2000064`, train seconds
  `23.759 / 22.339 / 22.381` (mean `22.8263 s`), nvidia-smi max `952` MiB (idle `402`, incremental
  `550`). The `AR_MEM_PEAK_ERROR … No module named 'torch'` line is the torch-only exit hook in
  `jax312` and is explicitly disclosed. Matches report.
- **Sidecar**: `out/sidecar.rc` = `0`; health status `ok`, digest
  `a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e`; forecast latencies
  `[6.4317, 0.078, 0.0776]` s; 12 probabilities finite, non-negative, sum `1.0`; memory sample file has
  106 samples, min `402`, max `9748` MiB (incremental `9346`). Matches report.
- **Failed CIFAR attempt 1**: `out/mlab_cifar10-seed{0,1,2}.rc` = `1`,`1`,`1`; logs preserve the
  traceback `ModuleNotFoundError: No module named 'ar_data'` at `measure_worker.py` line 31, after
  `P.start_worker()` (line 29); `AR_MEM_PEAK allocated_bytes=0 reserved_bytes=0`; nvidia-smi samples
  only `402`. Driver log records `rc=1` for all three. Attempt 1 results are not used in
  `node-preflight-summary.json` `workers.*.runs` (those are the `cifar2/` runs) and are recorded under
  `failed_attempt_1`. Corrected `measure_worker_cifar_v2.py` imports `ar_data` before `start_worker`.
- **Manifests**: recomputed sha256 of `out/node-manifest-mlab_cifar10.txt` =
  `1693274e5c77288a4c62c0a3d1338ca2bf3db32a50aba8ab2aaae81d01754e46` and of
  `out/node-manifest-mlgym_breakout_minatar.txt` =
  `36cd924f98e66b3c82664ee1b540551d766fea36044b184fce122102d667094e`, matching
  `node-manifest-sha256.txt`, the report and the node-preflight-summary. Data manifest sha
  `43fdf860…` matches `aux-pins.txt`.

## 2. Co-residence fit and findings

Recomputed:

- Available after resident sidecar: `24564 - 402 - 9360 = 14802` MiB.
- CIFAR-10: `1110 + 9360 + 2048 = 12518` MiB required; `14802 - 12518 = 2284` MiB spare → PASS.
- Breakout: `952 + 9360 + 2048 = 12360` MiB required; `14802 - 12360 = 2442` MiB spare → PASS.
- CIFAR peak `1110` MiB exceeds the smoke's `1024` MiB worker reserve by `86` MiB. Correctly disclosed
  as the production-bound finding; recommendation `≥1,110` MiB is supported by the raw samples.
- Breakout ran under `jax312` (`PY_JAX` = `jax312/bin/python`, `jax=0.4.35`), so the statement that
  Breakout requires `jax312`, not `torch312`, is supported.
- Sidecar reserve comparison: observed total `9748` MiB = idle `402` + incremental `9346` MiB. The
  incremental peak is within the `9360` MiB reserve by `14` MiB; total peak is within
  `402 + 9360 = 9762` MiB by the same `14` MiB. The fit arithmetic is therefore consistent. However the
  prose wording is imprecise (M3 below): `9748` total is not literally "within 9,360 MiB"; it exceeds it
  by `388` MiB.

## 3. 144-campaign projection

Base observations cross-check against the sealed engineering-summary evidence
(`compute-20261215-10-engineering-summary`, `evidence/stats.json`,
`evidence/lease-accounting.json`): 8 campaigns, 160 runs, 263 calls, campaign wall sum
`4837.571551` s (report `4837.572`), worker interval sum `2125.451269` s (report `2125.451`),
proposer interval sum `2554.381137` s (report `2554.381`), FMNIST mean worker run
`13.28407` s (report `13.284`), proposer mean `9.712476` s/call (report `9.7125`), calls/campaign
`263/8 = 32.875`, residual per-campaign overhead `(4837.571551 - 2554.381137 - 2125.451269)/8 =
19.7174` s (report `19.717`). Attempt-8 held lease `3.4233` GPU-h (`3.42328` exact), campaign-active
excluding the `0.7278` GPU-h pre-driver staging `2.6955` GPU-h, consistent with
`evidence/lease-accounting.json`.

Recomputed projection:

- Scale `13.2841 / 11.681 = 1.13724` (reported `1.1372`).
- Node run times: CIFAR `6.081 × 1.13724 = 6.9156` s; FMNIST `13.2841` s; Breakout
  `38.071 × 1.13724 = 43.2959` s. Match `6.916 / 13.284 / 43.296`.
- Per-campaign wall `32.875 × 9.7125 + 20 × run_s + 19.717`:
  CIFAR `477.327` s, FMNIST `604.697` s, Breakout `1204.933` s. Match
  `477.33 / 604.70 / 1204.93`.
- Conservative held rate `0.4279 × wall_s / 604.697`:
  CIFAR `0.3378`, FMNIST `0.4279`, Breakout `0.8526` GPU-h/campaign.
- 48-campaign central: `16.213 + 20.539 + 40.927 = 77.679` → `77.68` GPU-h. Match.
- Lower line (`0.3369` rate, plus one `0.7278` GPU-h staging):
  `12.765 + 16.171 + 32.223 + 0.7278 = 61.887` → `61.89` GPU-h. Match (display rounding aside, M5).
- Full-call-cap all-Breakout sensitivity: exact per-campaign wall with 80 calls
  `80 × 9.7125 + 20 × 43.2959 + 19.717 = 1662.634` s; `144 × 2 × 1662.634 / 3600 + 0.7278 =
  133.7385` → `133.74` GPU-h. Match.
- Reporting line `max(150, 77.68) = 150` GPU-h, with report-not-STOP treatment under
  R1-NO-TIMEOUT (3). Matches note §3/Q8 and coordinator item 2.

Assumptions (G1b full-run medians scaled by smoke/G1b FMNIST ratio, observed smoke call/run/overhead
decomposition, conservative two-card held rate including TASL-7 proposer lease, two-card GPU-h
accounting) are explicit and reasonable for a planning estimate. The `mlgym_fmnist` `worker_peak_mib: 990`
field in `projection.json` is not sourced within this evidence directory (not used in any arithmetic);
it is advisory only.

## 4. Policy compliance and cross-reference

- **Engineering only / no protected read**: worker scripts call only `P.call(worker, "train", …)` and stop
  before any validation/test logits, `act_logits` or metric request; CIFAR reads `train_y.npy` to form
  train/val indices but never requests a metric; sidecar receives only the fixed E1 fixture
  (`record_sha256 f9948ba0…`, `call_index 21`) and returns fixture forecasts. `protected_partition_reads = 0`
  recorded. Matches smoke note §3/§4.3 and coordinator item 2.
- **No signed file/pin/verdict changed**: deliverable diff `756d8c7af..d47ac549b` adds only
  `reports/20261215-10-projection-preflight*` files. No authorization, PLAN, pin, launch or harness file
  changed. No production launch or smoke rerun.
- **Jobs and failure preserved**: both job keys/times/panes recorded in report and
  `node-preflight-summary.json` (`d3c-node-preflight-20261215a` 05:17:27–05:19:05Z;
  `d3c-node-preflight-cifar-20261215b` 05:19:41–05:19:50Z; 107 s = 0.0297 GPU-h); attempt-1 failure
  preserved, disclosed and excluded from used results. Job intent/submission are recorded in the report
  and summary JSON (keys, timestamps, remote IDs); no separate intent file is included in the sealed
  evidence (acceptable for an engineering deliverable; noted for completeness).
- **Cross-reference to sealed engineering summary**: branch `compute-20261215-10-engineering-summary`
  exists; `D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` sha256 recomputes to
  `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16`, matching the report; the sealed
  summary file references the projection findings (CIFAR ≥1,110 MiB, Breakout `jax312`, projection
  77.7 GPU-h, reporting line 150 GPU-h). The engineering-summary seal digest
  `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e` is consistent with its report.
  Coherent.

## Findings

**Blocking:** none.
**Major:** none.

**Minor**

- **M1 — Report hash typo for `measure_worker_cifar_v2.py`.**
  `reports/20261215-10-projection-preflight.md` reports
  `812192cdb9a7bfd4f33c3978148ba816a3357876b737c64a75a0ea620b6111b` (63 hex chars); the actual file and
  the `SHA256SUMS` entry are
  `812192cdb9a7bfd4f33c3978148ba816a3357876b737c64a75a0ea620b61131b` (64 hex chars; missing a `3`).
  The sealed `SHA256SUMS` verifies, so the seal itself is intact; correct the report table in the
  follow-up commit.
- **M2 — Stale embedded `node_preflight_summary_sha256` in sealed `projection.json`.**
  `projection.json` `basis.node_preflight_summary_sha256` = `c40740e6e3e750b5f8f4357466cf08951e5a2bf5b182ed177bfa5b7427463ee1`,
  but the sealed `node-preflight-summary.json` (as listed in the report and `SHA256SUMS`) is
  `cd07ffbd797ee3f18807ecb034a3c22d2c9f9aa8d80d00b97ad24b5f8feb39d6`. No substantive figure is
  affected; fix or drop the field before binding the projection file in the production pre-declaration.
- **M3 — Sidecar reserve wording is imprecise.**
  Text in the report and `D3C_144_CAMPAIGN_PROJECTION_20261215.md` says peak `9,748` MiB total is
  "within the 9,360 MiB reserve (14 MiB margin)". Total `9,748` exceeds `9,360` by `388` MiB; the
  `14` MiB margin applies to the incremental component `9,346 ≤ 9,360`, equivalently total
  `9,748 ≤ 402 + 9,360 = 9,762`. The fit arithmetic already uses the correct decomposition, so this is
  a wording clarification, not an arithmetic error.
- **M4 — Misnamed `fit_at_old_reserve_1024` key in `node-preflight-summary.json`.**
  `workers.mlab_cifar10.fit_at_old_reserve_1024` contains `required_mib 12518` and
  `worker_peak_mib 1110` (a fit using the new ≥1,110 MiB worker reserve, not the old 1,024 MiB reserve).
  `old_reserve_1024_covers: false` conveys the actual finding, but the key name should be corrected or
  moved for readers.

**Observations / cosmetic**

- Lower-line table components rounded (`12.77 + 16.17 + 32.23 = 61.17`, `+0.73 = 61.90`) sum to `61.90`
  while the total from unrounded values is `61.887 → 61.89`; the sensitivity line shows `1,662.5` s
  (yields `133.73`) while the exact `1,662.634` s gives `133.74`. Totals are supported by the unrounded
  arithmetic.
- `out/exit` and `out/shell.exit` are `0` despite the attempt-1 CIFAR rc files being `1`; the per-run
  `*.rc` files and driver log record the failures, and the report discloses them, but a non-zero shell
  exit or explicit attempt-1 status file would have been clearer. The failed logs also show
  `AR_WORKER exit=0` alongside shell `rc=1`; shell rc is authoritative.
- `projection.json` `mlgym_fmnist.worker_peak_mib = 990` is not sourced in this evidence directory and
  is unused in the arithmetic.

## Review actions

Read-only verification of the deliverable files; no deliverable file was modified. Only this `REVIEW.md`
was created on the review branch.
