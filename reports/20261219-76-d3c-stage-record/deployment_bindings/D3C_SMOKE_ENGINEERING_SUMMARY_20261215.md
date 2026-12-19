# D.3c engineering smoke — sealed engineering summary (attempt 8, launch-08)

**Task.** `compute/20261213-10`. **Stage.** `d3c_smoke`, `ENGINEERING_ONLY`, `evidence_authority = false`.
**Coordinator card.** `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `9c50ec6a4`
("15 Dec ~06:20 — launch-08 validation: VALID WITH GAPS (reviewer 4e493635); close the smoke").
**Signed note.** `D3C_SMOKE_AUTHORIZATION_20261213.md`, sha256
`519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
**Published addendum I.** `D3C_SMOKE_LAUNCH_ADDENDUM_20261215I.md`, sha256
`97f360d34deb403e505dbfbcae4b8cda0503be802fff7460d5e52b5923128c29`; launch commit
`4e023faf137e3ca1904e14f2b6714bc34e4a4b20`; harness
`51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`; driver
`5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5`.
**Attempt root.** `/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/d3c-smoke-20261213b/launch-08`.

## Bound smoke seal and source hashes

| Item | SHA-256 / value |
|---|---|
| Root seal `SHA256SUMS` (**root seal digest**) | `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e` |
| Root seal entries / root files / bytes | `21,614` entries / `21,623` files / `163,605,218` bytes |
| Root seal verification | `sha256sum -c --quiet SHA256SUMS` exit `0` on TASL-2 at `2026-12-15T05:20:51Z` |
| `smoke-summary.json` | `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f` |
| `launch.json` | `d9c4341761cba5aa5bb70ca8cebc5bd7a5210e2d6522d390c82626df4138f2ba` |
| `launch-08.exit` (content `0`) | `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa` |
| `sidecar.log` | `04d6ba0bb68d112b7b8d1c1de59119b7c6e3d8e848f6b5f6150bbff22d61ede4` |
| `launch-08.release.log` | `637de06348caad569eb115396fce34680eca76f5ab108f74c7439d0a3154a8fd` |
| `launch-08.release-response.json` | `653314a56e44b8bbb07d7886e9724e212e82a87ca241fc135d6517130fddccc9` |
| Prior launch-08 final report | `reports/20261215-10-launch08-final.md` at `origin/coord/compute` `756d8c7af` |

The smoke verdict is the sealed driver summary: `verdict = PASS`, 8/8 campaigns, 160/160 worker runs `ok`,
driver exit `0`, no `STOP.json` / `CAMPAIGN-STOP.json`. This summary changes no pin, result or verdict.
It records that `smoke-summary.json` and the root seal verified; supporting statistics and lease records are
in `stats.json` and `lease-accounting.json` in this sealed directory.

## 1. Acceptance-record gap closure (reviewer 4e493635)

### 1.1 Note §4.2 line on the 80-call horizon (text-only gap)

**Recorded verbatim: "calls 21–80 are beyond the G.5 training index range."** The D.3c horizon uses
`budget_frac_left = 1 − prior charged manager calls / 80` and `budget_index` is the charged call index.
The smoke's focused checks verified offline/live feature bytes at calls 20, 21, 79 and 80
(`focused_checks.feature_bytes.call_indices`), and the real-sidecar fixture is the fixed E1 record at call 21
(`real_sidecar_fixture.call_index = 21`, provenance/disclosure only). The G.5 forecaster was trained on the
20-call horizon, so calls 21–80 are an extrapolation beyond its training index range; this remains a
disclosed transfer condition of the D.3c design, not a defect of the smoke.

### 1.2 Note §4.5 desk-only margin-reference assessment

**Question.** Whether one simple node-level margin in the oriented validation metric can be expressed with the
same keep interface and accounted runs; its prospective development-only source, comparability with the
existing arms, added campaign cost, and recommendation. No margin was fit on any smoke output and no
performance claim is made; the smoke roster stays at four arms.

- **Same keep interface and accounting — yes, with an explicit controller/arm definition.** The fixed fixture
  (`r1/tests/fixtures/d3c_fixed_smoke/{controlled_proposals.json,expected.json}` at harness `51c4a169`) exercises
  the D.3c decisions through the same E1 execute/skip, E2 keep/discard and verify actions used by the smoke:
  controlled path `decisions = [baseline, skipped, kept, not_run_duplicate, campaign_summary]`,
  `e1_actions = [skip, execute, execute]`, `e2_actions = [[verify, continue]]`, `worker_runs = 6`,
  `llm_calls = 3`, `verify_pairs = [[0.8,0.6,0.2],[0.8,0.6,0.2]]`; A0 path `worker_runs = 3`, `llm_calls = 3`.
  A scalar task-margin rule keeps a candidate iff its oriented validation increment `Δ_val` exceeds a fixed
  node threshold `m_node` (the D.3a LADDER construction `η_node = c·σ_node` is the existing implementation:
  `r1/c3/d3_controllers.py` `LadderController` executes every proposal once, has the rule layer off and no
  verify, and realizes the threshold through the harness `bayes_threshold/v1` keep rule with a threshold-carrier
  `KeepPrior(mu=-η, tau=1, sigma=1)`, so `t* = η` exactly). The decision/accounting interface therefore
  already supports a node-level margin: one charged manager call per executed proposal, one worker run per
  execution plus the baseline inside W = 20, no verify and no learned forecaster. A D.3c-specific margin arm
  would still need its own reviewed controller/arm definition for the v2-diff engine
  (`r1/c3/d3c_control.py` controllers are A2/A3/A5 only); on this fixed fixture a rule-layer-off margin arm
  would execute all three proposals once (4 worker runs with the baseline, 3 calls) rather than reproduce the
  scripted controlled path's E1 skip/verify sequence (`6` runs, `3` calls). That difference is exactly the
  rule-layer/verify difference; no new accounting rule is needed.
- **Prospective frozen development-only source.** No margin is fit on smoke outputs. For T0 the existing
  source is the reviewed LADDER fit on released sweep-2 train/dev rows over the 121-point grid
  `c ∈ {-3.00, -2.95, …, +3.00}` (`docs/r1/reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md`). The
  T1 constants used by D.3c (`docs/r1/reports/arms_t1_20261206/a1_a2_constants.json`, sha256
  `6cb2199b2aee3ce6491cafcd1785269ca1e4e07b797381b00ee8cb2f6536965c`) carry A1/A2 vectors and `sigma_node`
  (`mlab_cifar10` `0.02126268458898224`, `mlgym_fmnist` `0.004375999475774913`,
  `mlgym_breakout_minatar` `8.438601792785187`) but no frozen LADDER `c`/`eta` for the three T1 pilot nodes.
  A production margin reference would therefore need a separately pre-declared, frozen development-only fit
  (e.g. on released T1 development labels, before production) and would remain descriptive; no fit was made
  here.
- **Comparability with the four existing arms.** A static node-margin rule uses the observed validation
  increment only: it has no learned forecast (unlike A3/A5), no E1 rule-layer screen and no KG verify (unlike
  A2/A3/A5), and no strict-improvement default (A0). It is closest to the D.3a LADDER comparator and to A0's
  keep interface; pairing it with the same starts and W = 20 is possible, but any difference from A2/A3/A5
  combines margin versus forecast, rule layer and verify access and is not an edit-information contrast.
- **Added campaign cost.** On the production roster (3 nodes × 12 instances × 4 arms = 144 campaigns) a fifth
  arm adds 36 campaigns (+25%). Using the smoke-backed 144-campaign projection in
  `reports/20261215-10-projection-preflight.md` (central 77.7 GPU-h; FMNIST-equivalent scale), the added cost
  would be about 19.4 GPU-h central (36 campaigns × node-scaled rates: CIFAR ≈4.1, FMNIST ≈5.1,
  Breakout ≈10.2 GPU-h). The smoke itself adds nothing because its roster stays four arms.
- **Recommendation.** Do not add a fifth margin arm to the engineering smoke or silently to D.3c. If the
  coordinator/author wants this descriptive reference in production, freeze a development-only T1 margin and
  its controller/arm spec under its own review before any production lock, or report a clearly labelled
  offline/replay proxy from existing released arms with its limits; do not fit on smoke outputs and make no
  performance claim. The four-arm smoke remains the engineering evidence.

### 1.3 Required note §3 report figures

All figures are recomputed from the sealed `smoke-summary.json` (`stats.json` in this directory).

| Item | Value | Source |
|---|---:|---|
| Charged work | 160 worker runs (8 baselines + 152 steps), 263 charged manager calls/proposals, 474,019 tokens (386,832 prompt + 87,187 completion) | `smoke-summary.json` `campaigns[].compute`, `summary` |
| Decisions | 61 kept / 91 discarded / 111 skipped / 8 baselines | `smoke-summary.json` ledger decisions |
| Worker time | sealed `worker_seconds = 2,112.006 s`; interval sum `2,125.451 s` (160 intervals, mean 13.284 s, median 13.224 s, 9.745–17.254 s) | `campaigns[].compute`, `worker_intervals` |
| Proposal overhead | 263 transport intervals, **2,554.381 s total**, mean **9.712 s**, median **8.913 s**, min 6.599 s, max 20.520 s | `proposer_intervals` |
| Sidecar inference | 48 timed intervals (1 fixture + 47 campaign), **10.705 s total**, median **0.0918 s**; campaign-only 47 intervals **4.232 s**, mean 0.0901 s; fixture warm-up 6.472 s | `forecast_intervals`, `real_sidecar_fixture.latency_s` |
| Idle overlap | `forecast_worker_overlap_count = 0` | `smoke-summary.json` |
| Active sidecar time (separate from lease) | timed forecast service **10.705 s** (campaign-only **4.232 s**); sidecar process residence ≈ **4,855 s** (1.349 h) from `sidecar.log` creation `02:42:00Z` to attempt finish `04:02:53–56Z`, with ≈4,844 s idle residence; count GPU time once per physical card inside the 4,865.37 s TASL-2 lease | `sidecar.log` mtime, `launch.json`, `smoke-summary.json` |
| Sidecar peak memory | **9,338 MiB** process peak in the smoke; TASL-2 admission observed 14,300 MiB free vs 1,024+9,360+2,048 = 12,432 MiB required | `co_tenancy[].sidecar_peak_memory_mib`, `admissions` |
| Call/run ratios | A0 **0.9500**, A2 **1.5000**, A3 **1.5000**, A5 **2.6250** | `campaigns` |
| Shared-card / retries | 4 runs (3 campaigns) `card_to_itself = false`; admissions and end checks zero foreign; 1 bounded monitor retry (`A0/s79002 s008`); no STOP | `co_tenancy`, `admissions` |
| Worker cgroup / sidecar | worker scope `memory.max = 8,589,934,592` B, swap 0; sidecar peak 9,338 MiB | `runtime_attestation`, `co_tenancy` |

Per-arm totals (all eight campaigns, arm × 2 seeds × 20 runs): A0 40 runs / 38 calls / 549.192 worker s;
A2 40 / 60 / 530.693 s; A3 40 / 60 / 517.870 s; A5 40 / 105 / 514.251 s. Per-campaign details are in
`reports/20261215-10-launch08-final.md`.

#### Held GPU-hours per attempt (both cards, held once per physical card)

TASL-7 proposer leases (`gpu-lease.json`), TASL-2 worker leases (`STOP.json` / `smoke-summary.json`
`lease_held_seconds`); exact seconds and sources are in `lease-accounting.json`.

| Lane / attempt | TASL-7 proposer | TASL-2 worker | Two-card total | Notes |
|---|---:|---:|---:|---|
| Staging session (20261213a, before attempt 1) | 2,226.229329 s = **0.6184 GPU-h** | 0 | **0.6184** | proposer pid 3279975 released `18:41:05Z`; report 20261213-10-lease-release-and-pinmap says it counts toward the note threshold |
| Attempt 1 `launch-01` | shared continuous lease below | 0 s | **0** | STOP before any lease/model load (`ModuleNotFoundError: lightgbm`) |
| Attempt 2 `launch-02` | shared continuous lease below | 0.114714 s = **0.0000** | **0.0000** | binding defect before model load; sealed |
| Attempt 3 `launch-03` | shared continuous lease below | 25.343638 s = **0.0070** | **0.0070** | fixture-mismatch STOP; sealed |
| Attempts 1–3 shared TASL-7 proposer lease (20261213b) | 14,049.0 s = **3.9025** | — | (in attempts 1–3) | one continuous proposer pid 3323523, no restart |
| Attempt-4 preparation (20261214a) | 430.824588 s = **0.1197** | 0 | **0.1197** | `launch-04` / `launch-04b` stopped before an attempt root was created |
| Attempt 4c `launch-04c` | 2,693.037529 s = **0.7481** | 25.682920 s = **0.0071** | **0.7552** | cgroup-join `EACCES` STOP; sealed |
| Attempt 5 `launch-05` | 4,760.025120 s = **1.3222** | 975.952299 s = **0.2711** | **1.5933** | escaping-symlink STOP; sealed; 6.2 GPU-h report |
| Attempt 6 `launch-06` | 4,372.981397 s = **1.2147** | 1,948.611791 s = **0.5413** | **1.7560** | co-tenancy monitor SIGKILL STOP; sealed |
| Attempt 7 `launch-07` | 4,671.237947 s = **1.2976** | 330.041640 s = **0.0917** | **1.3892** | transient foreign-process STOP; sealed |
| Attempt 8 `launch-08` | 7,458.441205 s = **2.0718** | 4,865.366575 s = **1.3515** | **3.4233** | COMPLETE PASS; 8/8 campaigns, 160/160 ok |
| **All recorded leases** | **40,661.777115 s = 11.2949** | **8,171.113577 s = 2.2698** | **13.5647** | includes the 0.6184 staging lease |
| Excluding staging 20261213a | 38,435.547786 s = 10.6765 | 8,171.113577 s = 2.2698 | **12.9463** | exact lease-record sum corresponding to the prior reports' 12.9418 (rounded inputs differ by 0.0045) |

**Reconciliation with prior reports.** The prior chain reported 6.3733 + 1.7560 + 1.3892 + 3.4233 =
12.9418 GPU-h, omitting the 0.6184 GPU-h staging lease (20261213a) despite the pinmap report stating that
staging lease counts toward the note's 6.2 GPU-h threshold. The note §3 requires counting all held leases
including staging, failed attempts and retries. The corrected exact total of recorded leases is
**13.5647 GPU-h** (and 13.5716 GPU-h if the 25 s pre-smoke FMNIST workerpeak measurement on 13 Dec
20:04:58–20:05:23Z, 0.0069 GPU-h, from its own driver log without a `gpu-lease.json`, is also counted).
Either way cumulative held time is more than twice the 6.2 GPU-h reporting threshold, which was reported
to the author during attempt 5 (`reports/20261214-10-gpuh-6.2-reached.md`); reporting it again to the author
is included in the next steps. The 6.2 GPU-h threshold is a reporting threshold under R1-NO-TIMEOUT, not a
STOP.

## 2. Sealing, review and next steps

- **Seal.** This file is the single bound engineering summary. It is in the sealed directory
  `reports/20261215-10-engineering-summary/evidence/` with `SHA256SUMS` covering this file, `stats.json`,
  `lease-accounting.json`, `root-seal-verification.txt` and `desk-margin-check.json`; `SHA256SUMS` is
  committed with the report. The summary binds the root seal digest
  `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e` and `smoke-summary.json`
  `c792f2d1…`.
- **Independent review.** A fresh reviewer that did not write this deliverable reviews this summary,
  `stats.json`, `lease-accounting.json` and the CIFAR/Breakout preflight/projection evidence; see the report
  for the review branch, tip and verdict.
- **Coordinator next.** Record the smoke result row after the reviewed engineering summary and projection
  (note §4.6 / Q8); bind this summary, the smoke summary hash and the reviewed projection in that row.
  Production pre-declaration rebind must use the final commits (launch `4e023faf`, harness `51c4a169`,
  driver `5fdb5744`, runner `01dbac13`, launcher `feb9e250`, data-link route, foreign-share rule) and the
  preflight findings: CIFAR worker reserve ≥1,110 MiB (the smoke's 1,024 MiB does not cover the measured
  1,110 MiB CIFAR peak), Breakout worker environment `jax312` (FMNIST/CIFAR use `torch312`), CIFAR/Breakout
  co-residence PASS with sidecar reserve 9,360 + headroom 2,048, and production reporting line
  `max(150 GPU-h, projection) = 150 GPU-h` because the smoke-backed projection is 77.7 GPU-h central (details
  in `reports/20261215-10-projection-preflight.md`).
- **Follow-up (non-blocking, next round).** Release watchdog: close inherited fds (the inherited
  `gpu0.lock` fd 9 observed in the release-record HTTP 500) before starting the watchdog, and add the
  heartbeat/driver-liveness check (G8-2). This is follow-up launch machinery, not part of the sealed smoke
  verdict.
- **Decided alone.** Recomputed every figure from the committed sealed summary rather than copying rounded
  report values; corrected the cumulative GPU-hour accounting to include the staging lease as the note
  requires; recorded the 25 s workerpeak measurement separately without inventing a `gpu-lease.json`;
  performed no remote run and changed no signed file, pin, receipt or smoke verdict.
