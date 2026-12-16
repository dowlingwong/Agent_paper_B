# compute/20261216-04 — P0 · §4A matched intervention: cost and capacity for independent starts (tier 2, desk + read-only)

for: coordinator / science

## Stated before the work

- **Task ID.** `compute/20261216-04` (P0; includes the 16 Dec addendum).
- **Pause and holder.** Checked first: no `PAUSED`; `ENABLED`; holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING under owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`; `origin/coord/compute` `616a5c15ead240b74671f5830f2483d683057f5f`.
- **Next action stated before the work.** Build the measured per-campaign cost model from released D.3a/D.3b/D.3c operational records only, price the accepted §4A design (variance pilot and confirmation N = 112/168/210/252/427, A = 3/4 plus optional T), check the DEV_PROJECTION copy by recorded path and SHA-256, and propose disjoint fresh seed blocks — no campaign, smoke, service, model call or reservation.

## Result (five lines)

- **Deliverable:** one citable table file `reports/20261216-04-4a-cost-and-capacity/COST_AND_CAPACITY_TABLE_20261216.md`, 26,133 bytes (< 40 kB), sha256 `db3fdb36e1225e7eb22c5f53aa01388fb76d7bedb9833365ae67eeccc3328ae7`; metric build data `evidence/cost_metrics.json` sha256 `617a78ebf0de6fa8bac3146c5a436e99739be2421c63f7680ce39839ac385062`.
- **Measured sources (published/ operational metadata only):** D.3a 882 campaigns (15,177 calls; 99,610.8 proposer GPU-s = 27.67 GPU-h; 4.86 worker CPU-h; audit wall 3,798 s on 16 workers; 9.29871 % charged worker failures); D.3b 252 campaigns (6,611 calls; held device-hours 16.340926 h; 1.663 worker CPU-h; 36/252 rows with an infra attempt 2; 13.4278 % charged worker failures; sidecar service 324.7906 s, sidecar GPU-s unmeasured); D.3c attempt 8 (8 campaigns, 604.7 s mean wall, 263 calls, 474,019 tokens, 3.42328 GPU-h attempt-8 held, 0 worker failures, one monitor retry). Per-item unmeasured fields are named in the table (§2, §7).
- **Cost table priced** for N = 56/126/252/420 and A = 2/3/4 at W = 20 and ≤80 manager calls: central held GPU 7.26 GPU-h (N=56,A=2) to 108.94 GPU-h (N=420,A=4), or 21.70–325.49 GPU-h at the 80-call cap, plus a separate 25 % retry/setup allowance; audit CPU 4.27–64.00 CPU-h; worker CPU 0.78–11.63 CPU-h; Kev service ≤0.22–1.68 GPU-h. Accepted-design addendum priced the N=56×A=2 variance pilot (112 campaigns, ≤2,240 runs, ≤8,960 calls, 2,240 audit fits: 7.26 GPU-h central / 21.70 cap / 9.08–27.12 with 25 %) and confirmation N = 112–427 with A = 3/4 (e.g. N=427,A=4: 1,708 campaigns, 110.8 GPU-h central, 330.9 cap, 138.4–413.6 with 25 %).
- **Capacity:** with TASL-2/Ada down, no §4A GPU start launches unless a shared deepthought2 L40S measured fit clears (~31.9–32.4 GiB free vs 31.8 GiB proposer+sidecar peak — 0 guaranteed lanes; optimistic 1-lane figures are labelled); TASL-7 alone (24 GB) fits one of proposer or sidecar, not both; with Ada/4 lanes back, the largest N=427/A=4 confirmation takes 1.44–4.31 days at 4 lanes (central–cap80), well before 22 Jan. CPU audits fit deepthought/deepthought2 and (qualification pending card 01) dual-v100.
- **DEV_PROJECTION and seeds:** no verified reachable copy of calibrated A5 dev parent `114ed39e…14a10f` found on deepthought or searched roots (the reachable `paperb_arms_frozen_20261208/artefacts` attempt-02 lacks `calibrated/predictions.json`; only A3 `predictions.json` found); forbidden test file `662991fa…` was never touched, hashed, decoded or opened. Proposed disjoint unreserved blocks: pilot starts `3,000,001–3,000,056`, confirmation starts `3,100,001–3,100,427`, audit seeds `3,200,001–3,204,830` (outside all published ranges). Nothing reserved.

## Job IDs, tests, state

- Tier 2 desk/read-only: no remote job, campaign, smoke, service, model call, protected read or reservation started; no scheduler submission; no tests needed for prose/data extraction; `build_cost_table.py` (kept in task slot) read only published JSON records and regenerated `cost_metrics.json` deterministically.
- **Dependency for Coordinator/Science:** the development projection remains unverified until Ada is reachable or an authorized verified copy is provided; do not substitute `662991fa…`. L40S co-residence margin decision and final seed-block binding belong to the stage record.
- **Slot state:** task slot `/private/tmp/pb-compute-02-suite-r8` detached at `bb4ab18d3` (preserved untracked reports in use); no local branch; no inherited temporary local name.
