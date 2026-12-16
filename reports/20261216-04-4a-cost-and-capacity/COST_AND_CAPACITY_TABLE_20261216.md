# Paper B §4A · measured cost, capacity and seed table (16 December 2026)

**Task.** `compute/20261216-04` (P0; tier 2 desk + read-only; includes the 16 Dec addendum).
**Base.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`; `origin/coord/compute` `616a5c15ead240b74671f5830f2483d683057f5f`.
**Scope.** Released aggregates and operational metadata only; no campaign, smoke, service, model call, protected read or reservation was started by this card. The accepted §4A design is `reports/20261216-4a-design-ruling.md` (Science digest `862ba7c2…`).

All numeric values below are derived from the named published records. Items not recorded there are marked **unmeasured**.

## 1. Source files and hashes

| Source | Path | SHA-256 |
|---|---|---|
| d3a_analysis | `docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json` | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| d3a_rows | `docs/r1/reports/d3a_g7_20261201/r1_d3_outcome_v2.json` | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| d3b_results | `docs/r1/reports/d3b_final_20261210/results.json` | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| d3b_rows | `docs/r1/reports/d3b_final_20261210/r1_d3_outcome_v2.json` | `81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5` |
| d3b_signed | `docs/r1/reports/d3b_final_20261210/signed_d3b_note.md` | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| d3c_lease | `docs/r1/reports/d3c_smoke_20261215/lease-accounting.json` | `66b31558c43eeb3599a84c69dc07f3ac6d332d107f71db53291ba17defab5218` |
| d3c_projection | `docs/r1/reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md` | `f5051ff18471f2a8147751f343c6967455c3d9e42dceb8d31704c838f0a73955` |
| d3c_stats | `docs/r1/reports/d3c_smoke_20261215/stats.json` | `2fcc848b9f3f79e83b094f5703ff7b9a500bd04511e12952a209e2de3087c007` |
| d3c_summary | `docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` | `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16` |
| D3a admission report | `reports/20261201-01-recovery-admission.md` (`origin/coord/compute`) | `05d69dbe9f9d40c8829698265803efee970a1573aba15d91c0af58fb6cce8009` |
| D3b completion report | `reports/20261209-155-d3b-14-seals-completion-admission.md` (`origin/coord/compute`) | `c7167fc5a46d8d3b643b819898d7960ae2aea45acdd81cf816a775aeba7b8ca9` |
| D3b audit-seal report | `reports/20261210-158-d3b-audit-seal.md` (`origin/coord/compute`) | `4c02a4b30433312b4e0aa069b0394dd5571c52ebbedfb856124b2c577943e68c` |
| D3c audit-inclusive projection | `reports/20261215-10-r3-compute-items/evidence/AUDIT_INCLUSIVE_PROJECTION_20261215.md` (`origin/coord/compute`) | `0a881c20e358cdc2c691d860926667eee1603246038faf6596abba90ec0ece9c` |

## 2. Historical measured costs (released/operational metadata)

### 2.1 D.3a — T0 closed loop, 7 rule arms × 126 instances = 882 campaigns

Proposer and workers ran on Ada RTX 6000 Ada cards; terminal audit ran on deepthought CPUs. Downloaded rows are the published G7 outcome table; only operational columns (`wall_seconds`, `proposer_gpu_seconds`, `worker_seconds`, calls, tokens, runs, retries) are used, no outcome column is used here.

| Arm | Campaigns | Wall/proposer s mean (median [min,max]) | Worker CPU s mean | Calls mean | Tokens/call mean | Worker runs mean | Infra retries >1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A0 | 126 | 128.9 (128.9; 128.9) | 19.45 | 20.28 | 1327 | 20.00 | 0 |
| A0R | 126 | 139.6 (139.6; 139.6) | 19.83 | 22.07 | 1382 | 20.00 | 0 |
| A1 | 126 | 134.2 (134.2; 134.2) | 19.74 | 21.21 | 1352 | 20.00 | 0 |
| A2 | 126 | 175.7 (175.7; 175.7) | 19.21 | 26.67 | 1595 | 19.84 | 0 |
| EGATE | 126 | 31.4 (31.4; 31.4) | 17.56 | 3.00 | 0 | 20.00 | 0 |
| FIXR3 | 126 | 47.8 (47.8; 47.8) | 15.89 | 7.00 | 0 | 18.00 | 0 |
| LADDER | 126 | 133.0 (133.0; 133.0) | 27.04 | 20.23 | 1332 | 20.00 | 0 |

**D.3a totals:** 15,177 manager calls; 17,668,014 prompt + 1,932,590 completion tokens; 17,368 charged worker runs; 17,478.6 worker-CPU-s (4.86 CPU-h in `worker_seconds`); 99,610.8 proposer-GPU-s (27.67 GPU-h recorded by proposer field); `infra_attempts` = 1 for all rows (0 retried rows recorded). Admission report records **1,615/17,368 charged worker failures = 9.29871 %** (1,593 `invalid_config` + 22 admitted runtime errors). Worker CPU-hours include failed run time? No — only recorded `worker_seconds` on completed campaign rows; failures/skips not charged as worker seconds if absent. Sidecar: n/a. Terminal audit: 882 campaigns audited on deepthought 16 workers in 3,798 s (1 h 03 m 18 s; GO 02:52:38Z → finish 03:55:56Z, report `20261201-02b`); worker-CPU-seconds were not recorded separately (pool ceiling ≈16 × 1.055 h = 16.9 worker-CPU-h if all 16 busy).

**D.3a per-task medians [min, max] across all arms (operational rows):**

| Task | Campaigns | Wall s | Worker CPU s | Calls | Tokens/campaign (prompt+completion) |
|---|---:|---:|---:|---:|---:|
| digits_mlp | 126 | 126.6 [30.7, 274.3] | 21.20 [16.63, 174.37] | 20.0 [3.0, 22.0] | 25978 [0, 30062] |
| openml_breast_w | 126 | 129.3 [28.9, 303.9] | 17.29 [14.89, 18.68] | 21.0 [3.0, 47.0] | 26941 [0, 89641] |
| openml_climate | 126 | 130.8 [29.3, 513.5] | 17.25 [14.05, 20.85] | 20.0 [3.0, 80.0] | 26670 [0, 197230] |
| openml_credit_approval | 126 | 122.8 [36.6, 468.3] | 17.90 [15.08, 20.50] | 20.0 [3.0, 56.0] | 26408 [0, 117136] |
| openml_ionosphere | 126 | 125.3 [29.3, 156.1] | 17.58 [14.99, 19.76] | 20.0 [3.0, 26.0] | 26254 [0, 37067] |
| openml_sonar | 126 | 125.8 [29.2, 257.3] | 17.79 [15.27, 20.41] | 20.0 [3.0, 42.0] | 26222 [0, 76255] |
| tabular_mlp | 126 | 124.5 [30.7, 541.5] | 19.87 [13.10, 63.11] | 20.0 [3.0, 80.0] | 27567 [0, 220864] |

### 2.2 D.3b — T0 closed loop, A3+A5 × 126 paired instances = 252 campaigns

Same Ada RTX 6000 Ada environment; A5 additionally ran the frozen Kev-4B sidecar on the same card. The 252 production rows and results table are published on main.

| Arm | Campaigns | Wall/proposer s mean | Worker CPU s mean | Calls mean | Tokens/call mean | Worker runs mean | Infra retries >1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A3 | 126 | 212.33 | 22.59 | 26.32 | 1555 | 19.87 | 18 |
| A5 | 126 | 228.00 | 24.93 | 26.15 | 1539 | 19.90 | 18 |

**D.3b totals:** 6,611 manager calls; 9,310,940 prompt + 917,420 completion tokens (10,228,360 total); 5,012 charged worker runs; 5,987.3 worker-CPU-s (1.663 CPU-h in `worker_seconds`); 55,480.4 proposer-GPU-s (15.411 GPU-h in the proposer field); **held device-hours reported by the production completion = 16.340926 h** (includes chunk startup/other card residence; the difference from the proposer field is unmeasured overhead); **36/252 rows record `infra_attempts = 2`** (18 A3, 18 A5; max 2; all others 1); completion report records **673/5,012 charged worker failures = 13.4278 %** (667 invalid_config + 6 runtime errors). A5 sidecar: `kev_sidecar_service_seconds = 324.7906 s` over 126 campaigns = 2.578 s/campaign; **sidecar GPU seconds = unmeasured**; production signed note estimates ≈0.11 GPU-h per 252 campaigns at warm/cold smoke costs; smoke synthetic campaign wall 5.2286 s; synthetic worker time 0.000231 s; whole-job held 0.05130 h; peak co-resident 31,768 of 49,140 MiB. Terminal audit: signed note planning basis **≈18 min, ≤4.8 worker-CPU-hours for 252 campaigns** with up to 16 workers (2,520 primary seed executions; exact CPU-seconds unmeasured); report `20261210-158` records 16 workers and minimum 32.2 of 40 CPUs free.

**D.3b per-task medians [min, max] across both arms:**

| Task | Campaigns | Wall s | Worker CPU s | Calls | Tokens/campaign |
|---|---:|---:|---:|---:|---:|
| digits_mlp | 36 | 165.5 [130.8, 578.0] | 32.84 [20.51, 88.64] | 21.0 [20.0, 80.0] | 27906 [25693, 207372] |
| openml_breast_w | 36 | 152.9 [122.3, 309.2] | 19.53 [17.49, 47.33] | 22.0 [20.0, 47.0] | 28910 [25216, 89641] |
| openml_climate | 36 | 190.7 [148.0, 545.8] | 19.32 [8.71, 36.62] | 30.0 [22.0, 80.0] | 45410 [30044, 205324] |
| openml_credit_approval | 36 | 206.7 [123.0, 562.1] | 20.44 [17.62, 27.30] | 22.0 [20.0, 56.0] | 29868 [25953, 117136] |
| openml_ionosphere | 36 | 216.5 [129.9, 497.9] | 19.96 [17.83, 30.54] | 21.0 [20.0, 67.0] | 28439 [25367, 149574] |
| openml_sonar | 36 | 224.2 [194.7, 422.6] | 20.51 [18.52, 29.56] | 21.0 [20.0, 42.0] | 28393 [25298, 76255] |
| tabular_mlp | 36 | 227.1 [137.5, 848.7] | 23.56 [17.10, 36.45] | 22.5 [21.0, 80.0] | 32238 [28952, 218485] |

### 2.3 D.3c engineering smoke attempt 8 (T1 FMNIST, 8 campaigns; operational metadata only)

- Campaigns: 8 = 2 seeds × 4 arms on `mlgym_fmnist` (TASL-2 RTX 4090 worker, TASL-7 RTX 4090 proposer).
- Per-campaign wall: mean 604.7 s, median 592.8 s, range 452.0–814.7 s. Worker seconds: mean 264.0 s, median 259.1 s, range 255.6–293.6 s. Calls: mean 32.9, median 30.0, range 19–61; worker runs: 20 each.
- Totals: campaign wall sum 4837.6 s; sealed worker seconds 2112.0 s; worker interval sum 2125.5 s (median 13.2 s, range 9.7–17.3 s); proposer transport intervals 2554.4 s (mean 9.71 s/call, median 8.91 s, range 6.60–20.52 s); sidecar campaign inference 4.232 s (mean 0.09005 s/call, 47 calls; fixture warm-up 6.472 s); manager calls 263, worker runs 160, tokens 474,019 (386,832 prompt + 87,187 completion); sidecar peak 9,338 MiB; zero worker failures in attempt 8; one bounded co-tenancy monitor retry; four shared-card samples in three campaigns (`card_to_itself=false`).
- Held GPU-hours: attempt 8 two-card total **3.42328 GPU-h** = TASL-7 proposer 11.29494 + TASL-2 worker 2.26975 over all attempts (attempt-8 split from report: proposer lease 2.0718 h, worker lease 1.3515 h); all recorded leases including staging/failed attempts **13.56469 GPU-h**; prior attempts/staging **10.14141 GPU-h** over 7 failed attempts + staging. Per-campaign attempt-8 two-card held rate = 0.42791 GPU-h/campaign.
- Terminal audit for T1 (10 paired seeds): engineering projection `AUDIT_INCLUSIVE_PROJECTION_20261215.md` adds **16.9321 worker GPU-h** for 144 campaigns if all start/final trees are distinct (2,880 runs; FMNIST 3.542427 GPU-h / 48 campaigns = 0.07380 GPU-h/campaign for 20 fits), or half (8.4660 GPU-h; 0.03690 GPU-h/campaign) when start=final and 10 fits are reused; serial audit wall is projected on TASL-2 only and excludes additional infrastructure retries. These are projections, not audit measurements.

## 3. Cost table for independent starts on the seven T0 tasks

**Basis (explicit).** Central rates use the published D.3b A5 rows (closest available A5-like arm for F/M/X/T) and the D.3b production held-time total: calls/campaign = 26.15, wall/proposer = 228.00 s/campaign, held device-hours = 0.06484 GPU-h/campaign, worker CPU = 0.0069 CPU-h/campaign, controller CPU = 0.0007 CPU-h/campaign, tokens/call = 1547.2, sidecar service = 2.58 s/campaign (A5), warm forecast service = 0.09005 s/forecast. Cap column uses the design maximum **80 manager calls/campaign** at the measured 8.718 s/call proposer rate = **0.19374 GPU-h/campaign**; worker-run cap is 20/campaign; audit column uses 20 fits/campaign (10 start + 10 final, no reuse) at the D.3b audit note rate (4.8 worker-CPU-h/252 campaigns per 10 fits, doubled). Kev forecasts are capped by design at 160N including shadows; their service GPU-h is shown separately and is already inside the co-resident campaign GPU held time when the sidecar stays loaded. A 25% retry/setup allowance is shown separately (measured retries: D.3a 0, D.3b 36/252 rows, D.3c one monitor retry; setup includes chunk startup/validation).

| N starts | Arms A | Campaigns NA | Worker runs ≤20NA | Calls ≤80NA | Tokens at cap (80NA×1547) | Tokens central (A5 calls) | Worker CPU-h central | GPU held-h central | GPU held-h at 80-call cap | Audit CPU-h (20 fits/campaign) | Kev forecasts ≤160N | Kev service GPU-h ≤160N | GPU held-h central +25% | GPU held-h cap +25% |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 56 | 2 | 112 | 2,240 | 8,960 | 13.9 M | 4.5 M | 0.78 | 7.26 | 21.70 | 4.27 | 8,960 | 0.22 | 9.08 | 27.12 |
| 56 | 3 | 168 | 3,360 | 13,440 | 20.8 M | 6.8 M | 1.16 | 10.89 | 32.55 | 6.40 | 8,960 | 0.22 | 13.62 | 40.69 |
| 56 | 4 | 224 | 4,480 | 17,920 | 27.7 M | 9.1 M | 1.55 | 14.53 | 43.40 | 8.53 | 8,960 | 0.22 | 18.16 | 54.25 |
| 126 | 2 | 252 | 5,040 | 20,160 | 31.2 M | 10.2 M | 1.74 | 16.34 | 48.82 | 9.60 | 20,160 | 0.50 | 20.43 | 61.03 |
| 126 | 3 | 378 | 7,560 | 30,240 | 46.8 M | 15.3 M | 2.62 | 24.51 | 73.24 | 14.40 | 20,160 | 0.50 | 30.64 | 91.54 |
| 126 | 4 | 504 | 10,080 | 40,320 | 62.4 M | 20.4 M | 3.49 | 32.68 | 97.65 | 19.20 | 20,160 | 0.50 | 40.85 | 122.06 |
| 252 | 2 | 504 | 10,080 | 40,320 | 62.4 M | 20.4 M | 3.49 | 32.68 | 97.65 | 19.20 | 40,320 | 1.01 | 40.85 | 122.06 |
| 252 | 3 | 756 | 15,120 | 60,480 | 93.6 M | 30.6 M | 5.23 | 49.02 | 146.47 | 28.80 | 40,320 | 1.01 | 61.28 | 183.09 |
| 252 | 4 | 1008 | 20,160 | 80,640 | 124.8 M | 40.8 M | 6.98 | 65.36 | 195.29 | 38.40 | 40,320 | 1.01 | 81.70 | 244.12 |
| 420 | 2 | 840 | 16,800 | 67,200 | 104.0 M | 34.0 M | 5.82 | 54.47 | 162.74 | 32.00 | 67,200 | 1.68 | 68.09 | 203.43 |
| 420 | 3 | 1260 | 25,200 | 100,800 | 156.0 M | 51.0 M | 8.72 | 81.70 | 244.12 | 48.00 | 67,200 | 1.68 | 102.13 | 305.15 |
| 420 | 4 | 1680 | 33,600 | 134,400 | 207.9 M | 68.0 M | 11.63 | 108.94 | 325.49 | 64.00 | 67,200 | 1.68 | 136.17 | 406.86 |

**Reading.** For the largest base table cell (N=420, A=4, 1,680 campaigns), central search is ≈109 GPU-h and 0.55 GPU-h Kev service at the 160N cap; at the 80-call cap it is ≈325 GPU-h. Retry/setup +25% gives ≈136–407 GPU-h. These are planning estimates, not reservations.

## 4. Capacity for §4A on the seven T0 tasks

**Memory facts (measured).** Proposer Gemma 4 31B-it Q4_K_M co-resident with the frozen Kev-4B sidecar peaked at 31,768 MiB of 49,140 MiB on an Ada RTX 6000 Ada in the D.3b smoke (proposer PID 21,682 MiB; sidecar 9,360 MiB); the sidecar alone peaks 9,338–9,748 MiB. A 24,564 MiB RTX 4090 cannot hold the proposer and sidecar together (22,084 + 9,360 MiB > 24,564 MiB).

| Host | Current status (16 Dec 03:50–04:00Z, task 01) | §4A role / fit |
|---|---|---|
| Ada (`ucrtasl`) | **Unreachable** from TASL-2 route (SSH timeout); last known 8 × RTX 6000 Ada 48 GB | Best fit when back: one start per empty 48 GB card (31.8 GB co-residence), up to realistic 4 lanes (max 8 if empty). No capacity counted now. |
| TASL-2 | **Unreachable** (SSH timeout; Tailscale offline) | No capacity now. When back: one RTX 4090 24 GB, cannot co-reside proposer+sidecar; useful with TASL-7 for separate worker/sidecar/proposer lanes only if the frozen queue model supports that split. |
| TASL-7 | Reachable; RTX 4090 24,564 MiB, 48 MiB used, 0 foreign apps; 24 CPUs; 333 GiB free | Empty now. Fits **one** of proposer alone (21.7 GiB; tight) or Kev sidecar (9.4 GiB), not both together. Can run CPU audits and CPU worker runs. For a contiguous co-resident §4A lane, cannot host a start by itself without a second 4090 (TASL-2 down) or serialised time-sharing review. |
| deepthought | Reachable; 40 CPUs, 503 GiB RAM, 632 GiB `/work`, 330 TiB `/ceph`; 4× TITAN X 12 GB empty (sm_52, not qualified for M1/31B) | CPU worker runs and terminal audits (up to 16 audit workers while keeping 10 cores free). GPU not suitable for 21.7 GiB proposer or large M1 models. |
| deepthought2 | Reachable; 128 CPUs, 1.0 TiB RAM, 632 GiB `/work`; 2× L40S 46 GB, both shared (~13.0/13.6 GiB used by foreign jobs; ~32.4/31.9 GiB free), 3 foreign compute apps; other project processes present | Possible single co-resident §4A lane on an L40S **only if R1-CARD-SHARE fit is rechecked at launch**: 31.8 GiB peak vs ~31.9–32.4 GiB free is tight with no 2 GiB margin; treat as **0 qualified lanes until a measured fit check on the actual card**, with a conservative **1 lane** scenario if it fits. CPU worker runs/audits easily fit. |
| dual-v100 | Reachable; 40 CPUs, 121 GiB RAM, 2× V100 16 GB; CPU venv/check passed (pending final packet); GPU torch/exact sm_70 check running at report time | **CPU audits: yes** once the CPU qualification packet is accepted (40 CPUs, large RAM, `/data` 351 GiB free; keep desktop cores). **GPU: not yet qualified and not counted**; 16 GB per card cannot hold the 21.7 GiB proposer whole. |

**Calendar days** (planning; from a realistic start to last audit, against 22 Jan 2027 23:59 AoE ≈ 38 calendar days from 16 Dec; 25% retry/setup allowance included; audit wall with 16 CPU workers is <0.1% of these days and omitted):

| Confirmation N | A | Campaigns | Days central, TASL-2/Ada down (1 lane) | Days cap80, down (1 lane) | Days central, TASL-2/Ada back (4 lanes) | Days cap80, back (4 lanes) |
|---:|---:|---:|---:|---:|---:|---:|
| 112 | 3 | 336 | 1.1 | 3.4 | 0.28 | 0.85 |
| 112 | 4 | 448 | 1.5 | 4.5 | 0.38 | 1.13 |
| 168 | 3 | 504 | 1.7 | 5.1 | 0.43 | 1.27 |
| 168 | 4 | 672 | 2.3 | 6.8 | 0.57 | 1.70 |
| 210 | 3 | 630 | 2.1 | 6.4 | 0.53 | 1.59 |
| 210 | 4 | 840 | 2.8 | 8.5 | 0.71 | 2.12 |
| 252 | 3 | 756 | 2.6 | 7.6 | 0.64 | 1.91 |
| 252 | 4 | 1,008 | 3.4 | 10.2 | 0.85 | 2.54 |
| 427 | 3 | 1,281 | 4.3 | 12.9 | 1.08 | 3.23 |
| 427 | 4 | 1,708 | 5.8 | 17.2 | 1.44 | 4.31 |

With TASL-2/Ada down and **no** L40S co-residence admission (0 lanes), no §4A GPU start can launch; the table’s “down” column is the optimistic 1-lane case (one shared L40S card if measured fit passes). With TASL-2/Ada back, 4 realistic Ada lanes suffice for both the largest N=427 confirmation and pilot well before 22 Jan; the main schedule risk is GPU access/quality, not arithmetic campaign time. CPU audits fit on deepthought, deepthought2 and (pending packet) dual-v100 even in the down case; T0 worker CPU runs are ≈0.8–1.7 CPU-h per 112–252 campaigns in the central model.

## 5. Fresh start seeds (metadata only; nothing reserved)

**Existing/ranges already used or reserved (published registries/records):**
- T0 sweep train/dev/test instance seeds: `e1b_collect._instance_seed(node,k)=100+10k+(sum(ord(c) for c in node) mod 7)`, k=0..17; per node values in 100–275 (P3 split: first 9 test, next 3 dev, last 6 train; 8 T0 nodes include openml_wdbc); global registry reserves 100–997, 1001–4001, 5001–6001, 7001–7011, 8001–8011, 9001–9300, 30000–40000, 50000–62012, 100000–800000, 1,000,000–3,000,000, 10,000,000–11,000,000 and rng-key points 11,42,77,78,777,999,1000,1234,9000,9100,20000,20261012,20261019,20261026,20261029,20261107 (registry v1 `e1f57ddd…` + extension `de958af7…`).
- D.3a/D.3b/HPO-REF: instance seeds 6201–6218 per node (D.3a 882 campaigns; D.3b 252; HPO-REF 252), smoke 6301–6302, replicate 6311–6329, replicate instances 6501–6679, audit seeds 6701–6880 per instance formula `6700+10*i+k`; D.3c T1: instances 71001–71036, audits 72001–72360, verify 73001–78760, smoke instances 79001–79002, smoke verify 79201–79520; screening measurement 3301–3420; G.4 4001–4003; G.5 5101–5112; M1 dev roster is the 181-edit / 21-start Sweep 2 dev population already inside the 100–276 P3 split, not new start seeds.
- Budget pilot (R1-B-BUDGET-PILOT-COSTING): no published seed block; design is not on main and no seeds are reserved; treat any future pilot block as unassigned.
- Paper C: instances 50000–60000 (E2 pilot roots 54000–54060; guarded-first 62000–62012; later dev 54100–56000; prospective roots 58000–59000); rng keys 60000–61000 (60111–60114); training seeds 61000–62000; audits 10,000,000–11,000,000 (E2 audits 10,500,000–10,560,000; prospective 10,600,000–10,610,000; measure A/B 10,900,000–10,901,120 approx); extension records these real reservations.

**Proposed disjoint blocks (proposal only; no reservation/write):**
- Pilot start seeds: **3,000,001–3,000,056** (56 unique starts; assign 8 per T0 task; 56 = 8×7).
- Confirmation start seeds: **3,100,001–3,100,427** (427 unique starts maximum; assign equal numbers per task; smallest N 112–427 fit; pilot roots excluded).
- Audit seeds: **3,200,001–3,204,830** (10 fresh paired audit seeds per start for pilot 56×10=560 plus confirmation max 427×10=4,270 = 4,830; assign contiguously per start; do not reuse D.3a/b 6701–6880 or D3c 72001–72360).
These three blocks are outside all ranges above (gap 3,000,000–10,000,000), are mutually disjoint, and reserve nothing; Science/Coordinator should bind them only in the stage record with the final N and task order.

## 6. Addendum (16 Dec): accepted design pricing, DEV_PROJECTION and seed blocks

### 6.1 Variance pilot and confirmation (Science design §9)

- **Variance pilot (priced separately):** N=56 starts × A=2 arms (F + already-selected primary comparator) = **112 campaigns**, ≤**2,240** worker runs, ≤**8,960** manager calls, **2,240** audit fits (20 per campaign), ≤**8,960** Kev forecasts (160N incl. shadows). Central held GPU = **7.26 GPU-h**; 80-call cap = **21.70 GPU-h**; with 25% retry/setup = **9.08–27.12 GPU-h**. Worker CPU ≈ 0.78 CPU-h; audit CPU ≈ 4.27 CPU-h; Kev service ≤ 0.22 GPU-h. Calendar days: 0.4 central / 1.1 cap at 1 lane (down), 0.09 / 0.28 at 4 lanes (back), 25% included.

| Confirmation N | A | Campaigns | Worker runs ≤20 | Calls ≤80 | Audit fits 20/campaign | GPU-h central | GPU-h cap80 | GPU-h central +25% | GPU-h cap80 +25% |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 112 | 3 | 336 | 6,720 | 26,880 | 6,720 | 21.8 | 65.1 | 27.2 | 81.4 |
| 112 | 4 | 448 | 8,960 | 35,840 | 8,960 | 29.1 | 86.8 | 36.3 | 108.5 |
| 168 | 3 | 504 | 10,080 | 40,320 | 10,080 | 32.7 | 97.6 | 40.9 | 122.1 |
| 168 | 4 | 672 | 13,440 | 53,760 | 13,440 | 43.6 | 130.2 | 54.5 | 162.7 |
| 210 | 3 | 630 | 12,600 | 50,400 | 12,600 | 40.9 | 122.1 | 51.1 | 152.6 |
| 210 | 4 | 840 | 16,800 | 67,200 | 16,800 | 54.5 | 162.7 | 68.1 | 203.4 |
| 252 | 3 | 756 | 15,120 | 60,480 | 15,120 | 49.0 | 146.5 | 61.3 | 183.1 |
| 252 | 4 | 1,008 | 20,160 | 80,640 | 20,160 | 65.4 | 195.3 | 81.7 | 244.1 |
| 427 | 3 | 1,281 | 25,620 | 102,480 | 25,620 | 83.1 | 248.2 | 103.8 | 310.2 |
| 427 | 4 | 1,708 | 34,160 | 136,640 | 34,160 | 110.8 | 330.9 | 138.4 | 413.6 |

A=3 is the M-omitted/no-T base (F, X, L); A=4 is M included/no-T (F, M, X, L) or M-omitted+T; if both M and T are included the actual A is 5 (add one more arm row: N×5 campaigns, 100N worker runs/calls caps 400N, GPU ×5/4 of the A=4 row). The optional T arm should be omitted before freeze whenever the complete core design, audits and failure allowance do not fit. No arm, teacher or new sweep is authorized by this table; stage/Science approval and current allowances are still required.

### 6.2 DEV_PROJECTION — verified copy of calibrated A5 development parent `114ed39e…14a10f`

- Recorded source: Ada `ucrtl` path **`/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-dev-replay-20261208-pinned/...`** / phase-2 output root `/data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/calibrated/predictions.json`; Ada is unreachable (`ssh` timeout through TASL-2; no read attempted).
- Reachable candidate **deepthought** checked by recorded path and SHA-256: `/ceph/dwong/paperb_arms_frozen_20261208/artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/` contains `calibrated/temperature.json`, `stage_s/best/manifest.json`, `stage_s/best/heads.safetensors` and adapter/shard material, **but no `calibrated/predictions.json`**. All `predictions.json` files found under `paperb_arms_frozen_20261208/artefacts` outside the forbidden `a5-predict-only` tree are A3 (`A3*`) only; no file hashed to `114ed39e…`. No directory named `p4_phase2_exports_20261207` or `a5_four_arm_pinned_dev_20261208` replay inputs exists at the searched reachable roots (`/ceph/dwong`, `/work/dwong`, maxdepth 4). The exact recorded Ada path is not verified on a reachable host; the A5 test prediction file `662991fa…` was **not touched, hashed, decoded or opened**.
- **Result:** no verified reachable copy of `114ed39ed2d9a907fc330b9e482bec3aa51cc311aa88e545611641ae14a10f` found. The development projection remains **unverified/blocked on Ada being reachable or an authorized verified copy**; do not substitute the forbidden `662991fa…` test file or regenerate predictions without a Science stage/check.

### 6.3 Fresh seed blocks for pilot, confirmation and audits

See §5: pilot starts `3,000,001–3,000,056`; confirmation starts `3,100,001–3,100,427`; audits `3,200,001–3,204,830` (`(56+427)×10 = 4,830`). All are metadata proposals; nothing was reserved or written.

## 7. Unmeasured items and next actions

- **Unmeasured:** exact sidecar GPU seconds in D.3b production (only service seconds 324.7906 s; production GPU-time column declared `unmeasured` in the signed note); D.3a/D.3b per-campaign CPU-second accounting for failed/skipped workers (only completed-row `worker_seconds`; admission failure counts are recorded separately); D.3a terminal audit CPU-seconds (wall 3,798 s on 16 workers recorded; ceiling ≈16.9 worker-CPU-h); D.3c actual 10-seed audit wall/CPU on a live campaign (published projection only: 16.9321 worker GPU-h all-distinct / 8.4660 reuse for 144 campaigns); D.3b setup/overhead details beyond total held device-hours (16.3409 h vs proposer field 15.411 h); donor/X computation isolated CPU cost (negligible lookup/context, not separately timed); dual-v100 GPU qualification (in progress under task 01, excluded).
- **Next:** Science can cite this file for the §4A design; the pilot needs its own separate stage authorization. The Coordinator/stage must resolve the verified A5 dev projection on Ada (or authorize an Ada-accessible verification), decide whether the L40S shared-card co-residence clears the 2 GiB margin (otherwise count 0 GPU lanes while TASL-2/Ada stay down), and bind seed blocks only in the stage record. Task 01 supplies the dual-v100 CPU/GPU qualification; task 02/03 are independent.

