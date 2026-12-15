# Independent review — `compute/20261213-10` sealed D.3c smoke engineering summary

**Reviewer branch:** `review-20261215-10-engineering-summary`
**Reviewed deliverable:** `compute-20261215-10-engineering-summary` @ `deee36e57d2e5ce6034862500e7cc038a1bec4b5`
**Coordinator card:** `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `9c50ec6a4`,
section "15 Dec ~06:20 — launch-08 validation: VALID WITH GAPS (reviewer 4e493635); close the smoke", item 1.
**Reviewer validation source:** `D3C_COMBINED_TIER_E_REVIEW_20261213.md` at `4e4936352`, result-validation section.
**Classification:** `ENGINEERING_ONLY`; this review performed no remote/host action and no protected read.

## Verdict: ACCEPT WITH MINORS

No blocking or major finding. Every required item from the coordinator card and reviewer 4e493635 is present,
supported by the sealed evidence, and numerically accurate. The only findings are presentational/clarity minors
(M1–M3); none changes a figure, verdict, pin or accounting total.

## Files reviewed (all present on the reviewed tip; nothing modified)

- `reports/20261215-10-engineering-summary.md`
- `reports/20261215-10-engineering-summary/evidence/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md`
- `reports/20261215-10-engineering-summary/evidence/{stats.json,lease-accounting.json,root-seal-verification.txt,desk-margin-check.json,SHA256SUMS}`

## 1. Sealing, hashes and bound digests — PASS

Commands:

```text
cd reports/20261215-10-engineering-summary/evidence
shasum -a 256 -c SHA256SUMS          # exit 0
git show 756d8c7af:reports/20261215-10-launch08-final/evidence/smoke-summary.json | shasum -a 256
```

Results:

- `shasum -a 256 -c SHA256SUMS` — all 5 entries **OK**, exit 0:
  - `D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md` `5cd0148c62f4608b429c6c7895708f9de8b9858cd77aceb6be31d4ee67b61e16`
  - `desk-margin-check.json` `9560ee9a7fd8237bab7b7d07d8538b920e6ae73435de6ee34e59d58678612381`
  - `lease-accounting.json` `66b31558c43eeb3599a84c69dc07f3ac6d332d107f71db53291ba17defab5218`
  - `root-seal-verification.txt` `11201afdebec6a528ffe892c34348b3f06e9ee2e15b1f668fc8b088a13b22868`
  - `stats.json` `2fcc848b9f3f79e83b094f5703ff7b9a500bd04511e12952a209e2de3087c007`
- The sealed summary hash equals the hash in `reports/20261215-10-engineering-summary.md` (`5cd0148c…`).
- The sealed summary binds the root seal digest `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e`
  and `smoke-summary.json` `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f`. The committed
  `smoke-summary.json` at `756d8c7af` recomputes to exactly `c792f2d1…`.
- Root-seal verification at `2026-12-15T05:20:51Z` is recorded in `root-seal-verification.txt`: 21,614
  `SHA256SUMS` entries, 21,623 root files, 163,605,218 bytes, `sha256sum -c --quiet SHA256SUMS` exit 0; the
  other bound hashes (`launch.json`, `sidecar.log`, `launch-08.exit`, release log/response) match
  `reports/20261215-10-launch08-final.md`.

## 2. Reviewer 4e493635 required items and figures — PASS

Recomputed locally from the committed `smoke-summary.json` (`756d8c7af`). All figures in `stats.json` and the
sealed summary match:

| Item | Recomputed | Summary/report |
|---|---:|---:|
| Charged work | 263 manager calls / 263 proposals; 160 worker runs (8 baselines + 152 steps) | same |
| Tokens | 386,832 prompt + 87,187 completion = 474,019 | same |
| Ledger decisions | 61 kept / 91 discarded / 111 skipped / 8 baselines (+8 `campaign_summary`) | 61 / 91 / 111 / 8 |
| Worker seconds | sealed `2,112.006 s`; interval sum `2,125.451269 s`, 160 intervals, mean 13.284, median 13.224, range 9.745–17.254 | same |
| Proposal overhead | 263 intervals, total `2,554.381137 s`, mean `9.712476`, median `8.912607`, range `6.599315–20.520087` | 2,554.381 s / mean 9.712 / median 8.913 (6.599–20.520) |
| Sidecar inference | 48 intervals total `10.704766 s`, median `0.091827`; campaign-only 47 intervals `4.232387 s`, mean `0.090051`; fixture first interval `6.472378 s` | 10.705 s / median 0.0918; 47 intervals 4.232 s; fixture 6.472 s |
| Idle overlap | `forecast_worker_overlap_count = 0` | 0 |
| Sidecar peak memory | `9,338 MiB`; admission `free_mib 14300` vs `required_mib 12432` (`1024+9360+2048`) | 9,338 MiB; 14,300 vs 12,432 |
| Call/run ratios | A0 38/40 = 0.9500; A2 60/40 = 1.5000; A3 60/40 = 1.5000; A5 105/40 = 2.6250 | same |
| Per-arm totals | A0 40 runs / 38 calls / 549.192 s; A2 40/60/530.693; A3 40/60/517.870; A5 40/105/514.251 | same |
| Shared-card / retries | 4 runs in 3 campaigns `card_to_itself = false` (A2/s79002 s007, A3/s79002 s013, A5/s79001 s000_baseline and s021); admissions/end foreign count 0; 1 retry (`A0/s79002 s008`, monitor SIGKILL); no STOP | same |
| Worker cgroup | `memory.max = 8,589,934,592` B, swap max 0 | same |

Required content check against reviewer 4e493635's gap list and card item 1:

- **§4.2 line:** present verbatim: "calls 21–80 are beyond the G.5 training index range." — **PASS**.
- **§4.5 desk margin assessment:** present, including same keep interface/accounted runs, fixed-fixture check,
  prospective development-only source, comparability, added campaign cost, recommendation, no smoke-output fit,
  no performance claim, roster stays four arms — **PASS** (details in §4 below).
- **Proposal overhead ≈2,554 s / 263 calls:** present and exact (`2,554.381 s`, 263 intervals) — **PASS**.
- **Sidecar inference ≈10.7 s / 48 intervals:** present and exact (`10.704766 s`, 48 intervals) — **PASS**.
- **Idle overlap:** present (`0`) — **PASS**.
- **Active sidecar time separate from lease:** present (timed service 10.705 s / campaign-only 4.232 s; process
  residence ≈4,855 s inside the TASL-2 lease, counted once per physical card) — **PASS** (minor source note M3).
- **Held GPU-h per attempt (1–8, both cards), staging/failed attempts listed, cumulative reconciliation:**
  present and arithmetically correct — **PASS** (details in §3 below).

## 3. Lease accounting — PASS (staging inclusion is correct)

Recomputed from the seconds in `lease-accounting.json` and the underlying historical reports:

- Proposer TASL-7 sum: `2226.229329 + 14049.0 + 430.824588 + 2693.037529 + 4760.025120 + 4372.981397 +
  4671.237947 + 7458.441205 = 40,661.777115 s = 11.294938 GPU-h`.
- Worker TASL-2 sum: `0 + 0.114713739 + 25.343637692 + 25.682919555 + 975.952299417 + 1948.611790766 +
  330.041640286 + 4865.366575314 = 8,171.113577 s = 2.269754 GPU-h`.
- All recorded leases: `48,832.890692 s = 13.564692 GPU-h` → report **13.5647**.
- Excluding the staging lease (20261213a, `2,226.229329 s = 0.618397 GPU-h`): `46,606.661363 s = 12.946295
  GPU-h` → report **12.9463**. The prior rounded chain (`6.3733 + 1.7560 + 1.3892 + 3.4233 = 12.9418`) differs
  by `0.0045 GPU-h` from rounded inputs, as stated. The `4.7800` baseline came from the historical
  `4.784` both-card cumulative through launch-04c and likewise omitted staging.
- Attempt 8: `4865.366575 + 7458.441205 = 12,323.807780 s = 3.423280 GPU-h` → **3.4233**.
- Adding the separate 25 s workerpeak measurement (`0.006944 GPU-h`): `13.571636 GPU-h` → report **13.5716**.

**Is adding the staging lease consistent with note §3?** Yes. The signed note
`D3C_SMOKE_AUTHORIZATION_20261213.md` (`519ff57e…`, verified against `origin/main` `4b34b38c5`) §3 states:
"Under R1-NO-TIMEOUT (3), count all held leases under this note, including staging, failed and
infrastructure-loss attempts, and retries." The staging session on TASL-7 (`d3c_proposer_20261213a`,
`2026-12-13T18:03:59Z`–`18:41:05Z`, `2226.229329 s`, pid `3279975`) is recorded in
`reports/20261213-10-lease-release-and-pinmap/evidence/gpu-lease.final.json`, and that report explicitly says
"The 0.618397 GPU-h counts toward the note's 6.2 GPU-h reporting threshold." Prior cumulative chains omitted it;
the deliverable correctly distinguishes the exact excluding-staging sum (`12.9463`, corresponding to prior
`12.9418`), the corrected all-recorded-leases sum including staging (`13.5647`), and the optional workerpeak
figure (`13.5716`). Attempts 1–3 shared one continuous TASL-7 proposer lease (`20:44:44Z`–`00:38:53Z`,
`14,049.0 s = 3.9025 GPU-h`; `reports/20261214-10-d3c-fixture-identity.md`). Attempt 4 prep (`430.824588 s =
0.1197`), 4c, 5, 6, 7 and 8 match their committed lease records. All arithmetic in the table and
`lease-accounting.json` is consistent.

## 4. Desk margin-reference assessment — PASS

Checked against committed code/fixtures/constants:

- Fixture hashes in `desk-margin-check.json` match `r1/tests/fixtures/d3c_fixed_smoke/` on `origin/main`:
  `controlled_proposals.json` `bd51f171…`, `expected.json` `ce106d9e…`, `a0_proposals.json` `9da47750…`,
  `baseline_receipt.json` `7fd5c303…`; launch runtime pins the same fixture hashes.
- Fixture observations match committed `expected.json`: controlled decisions `[baseline, skipped, kept,
  not_run_duplicate, campaign_summary]`, `e1_actions [skip, execute, execute]`, `e2_actions
  [[verify, continue]]`, `verify_pairs [[0.8,0.6,0.2],[0.8,0.6,0.2]]`, `worker_runs 6`, `llm_calls 3`;
  A0 `worker_runs 3`, `llm_calls 3`, decisions `[baseline, kept, not_run_inert, discarded, campaign_summary]`.
- `r1/c3/d3_controllers.py` `LadderController`: rule layer off (`LADDER` not in `RULE_LAYER_ARMS`), executes
  every proposal once, no verify; keep rule `bayes_threshold/v1` with threshold-carrier `KeepPrior(mu=-eta,
  tau=1, sigma=1)` giving `t* = eta`; `eta = c * sigma_node` over the 121-point c grid. The claimed 4 runs
  (3 proposals + baseline) / 3 calls on the fixed fixture vs the scripted controlled path's 6 runs / 3 calls
  follows from that definition.
- T1 constants `a1_a2_constants.json` sha256 `6cb2199b…` matches; `sigma_node` values match
  (`mlab_cifar10 0.02126268458898224`, `mlgym_fmnist 0.004375999475774913`,
  `mlgym_breakout_minatar 8.438601792785187`), and no frozen LADDER `c`/`eta` is present for these T1 nodes.
- T0 source `docs/r1/reports/d3_g2_20261127/D3_G2_CONSTANTS_FIT_20261127.md` is the reviewed fit on released
  sweep-2 train/dev rows with the 121-point LADDER grid.
- `r1/c3/d3c_control.py` on `origin/main` accepts only A2/A3/A5, supporting the statement that a D.3c-specific
  margin arm would need its own reviewed controller/arm definition.
- No fit on smoke outputs and no performance claim: `desk-margin-check.json` records
  `fits_margin_on_smoke_outputs: false`, `performance_claim: false`; summary text states the same.

## 5. Policy compliance and cross-references — PASS

- Deliverable commit `deee36e57` is purely additive: 7 new files under
  `reports/20261215-10-engineering-summary*`; no signed file, pin, receipt, smoke result or verdict changed.
- `ENGINEERING_ONLY` / `evidence_authority = false` stated; no protected read claimed; the underlying
  `smoke-summary.json` records `protected_partition_reads = 0`.
- Report fields/routes are adequate: task, status, base SHAs, result, evidence hashes, running/idle/blocked,
  next steps, decided-alone, and a placeholder for this review; the sealed directory has `SHA256SUMS` over all
  five evidence files.
- Projection/CIFAR/Breakout preflight is delivered on a separate branch
  (`compute-20261215-10-projection-preflight`) not in this checkout; only cross-references in the report and
  sealed summary were checked, and they are internally consistent (CIFAR peak 1,110 MiB > 1,024 MiB reserve;
  Breakout `jax312`; co-residence PASS; projection 77.68 GPU-h central; reporting line
  `max(150, projection) = 150 GPU-h`). No claim beyond the cross-reference was verified here.

## Findings

### Blocking

None.

### Major

None.

### Minor

- **M1 (report hash table completeness).** `reports/20261215-10-engineering-summary.md` says "`SHA256SUMS` itself
  sha256: see table (computed after sealing)", but the table has no `SHA256SUMS` row. Its actual sha256 is
  `e8d2172583ab694bdc19b83e6c8ecaabf6fcde573dccf5e488b67c5ef9b58f8a`. No verification impact (it cannot include
  itself; all 5 covered files verify). Suggest adding the row in the follow-up review-record commit.
- **M2 (attempt 1–3 table presentation).** In the per-attempt table, attempts 1–3 show "two-card total"
  `0 / 0.0000 / 0.0070` while the TASL-7 column says "shared continuous lease below"; attempt 1's note says
  "STOP before any lease/model load". The shared TASL-7 lease actually started at `2026-12-13T20:44:44Z`
  and launch-01 ran at `21:28:29Z`, so the proposer lease was held during attempt 1; the `0` totals are the
  TASL-2 worker lane only and the shared `3.9025 GPU-h` is accounted once in the dedicated row below. All
  cumulative totals are correct. Suggest rewording attempt 1's note to "worker lease/model load" and marking
  the attempts 1–3 totals as worker-only.
- **M3 (approximate sidecar residence source).** The sidecar process residence `≈4,855 s` uses
  `sidecar.log` creation `02:42:00Z`, which is not preserved as a git timestamp. It is consistent with the
  committed driver log (start `02:41:37Z`, admission `02:42:13Z`, final check `04:02:53Z`, driver rc=0
  `04:02:56Z`) and is clearly labelled approximate; recording the driver-log basis alongside the mtime would
  make it independently reproducible.

## Commands and key results (summary)

```text
shasum -a 256 -c SHA256SUMS                         # 5/5 OK, exit 0
git show 756d8c7af:.../smoke-summary.json | shasum  # c792f2d1...
python3 recomputation from smoke-summary.json       # proposal 2554.381137 s/263; forecast 10.704766 s/48;
                                                     # worker intervals 2125.451269 s/160; tokens 474019;
                                                     # decisions 61/91/111/8; ratios .95/1.5/1.5/2.625
python3 lease arithmetic from lease-accounting.json  # 13.564692 all / 12.946295 excl staging / 3.423280 att8
code/fixture/constants inspection on origin/main     # fixture hashes, LadderController, sigma_node match
git diff --name-status deee36e57^ deee36e57          # 7 added report files only
```

**Final verdict: ACCEPT WITH MINORS.**
