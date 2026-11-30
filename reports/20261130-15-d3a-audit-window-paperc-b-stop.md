# Compute round 20261130-15 — D.3a terminal-audit window reserved; Paper C (b) launch **STOP** at the signed worker-runtime preflight; G.5 `mlgym_fmnist` wave 2; D.3a 29/49

**Tasks:** `compute/20261130-13` (D.3a terminal-audit CPU window), `compute/20261130-10` item (b) (Paper C
measurement (b) launch; **STOP**), the resumed `compute/20261130-05` (v2.2 SIF pull retry), and the standing
G.5 main run `compute/20261128-24` / `compute/20261126-06` with D.3a monitoring `compute/20261129-22`.
**Base:** `origin/main` `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b` (published 12:01 CET; the `-10`
update is 12:40). `main` advanced to `be39ec31f` during this round (local `20261130-16`, D.3b smoke
spec); both deliverable branches are based on `cc6c9bb52`, an ancestor of `main`.
**Queue:** `origin/coord/coordinator` `ad605c45d`; `compute/20261130-10` updated 12:40 (C(b) may launch
after the window receipt and the registry publication). `compute/20261130-11`/`-12` are already reported
and merged.
**Report branch:** `coord-compute-report-20261130-15`, based on `origin/coord/compute` `e5f9df81d`.
**Result: one STOP in Paper C (b), no STOP in Paper B.** The D.3a audit window is reserved; the C(b)
launch stopped before any root measurement because the launch `PATH` did not expose the signed e1 worker
venv. Scene preserved, proposer and forwards stopped, no relaunch. G.5 and D.3a continue.

## `compute/20261130-13` — D.3a terminal-audit deepthought window: **PASS (window recorded)**

**Deliverable:** `compute-20261130-13-d3a-audit-window` @ **`609e8d3af42b231f2084c32b05163270644e0668`**.
**Review:** independent reviewer; first verdict **NOT ACCEPTED** at `66c29b28f` (F1: the `*.log` driver
capture was gitignored and missing; minors F2–F7). Fixed at `b42c2483f`, re-check **ACCEPTED WITH
MINORS** (F8: stale `projection.stdout`), fixed at `609e8d3af`; final **ACCEPTED** at `609e8d3af`
(review branch `compute-20261130-13-d3a-audit-window-review` @ `1d6cb21eef45d2a7c9edfecdb5d8bef713bc0f4e`).

| Field | Value |
|---|---|
| Finalized / pending chunks | **28 / 49**; 21 pending; chunk 29 `A0__openml_ionosphere__r0` running since `10:39:34Z` |
| Per-chunk D.3a audits done | **0** — the a02 driver has no audit stage; the 28 chunk `summary.json` files carry campaigns only. G.5 audits are a different campaign |
| Primary Y audit | 10,080 seed runs (126 instances × (10 start + 7 × 10 final)); 13.10 worker-h ≈ **49.1 min** at 16 workers |
| Secondary bounds | Y(w) absolute upper 35,280 runs (2.87 h; note's cache-aware 3.6–7× = 2.95–5.73 h); kept-incumbent 2,805 projected × 10 = 28,050 runs (2.28 h) |
| Planning envelope | **6.0–8.8 h**; reserved **10 h** from the chunk-49 seal |
| Chunk-49 projection | central **`2026-11-30T22:46Z`** (mean 34.63 min/chunk); median `00:19Z`; slow tail `04:49Z`; earliest reproducible fast bound `20:46Z` |
| Deepthought at `11:04:45Z` | load **0.44/0.56/2.23**, 40 CPUs, 315 GiB free, 5 co-tenant sessions, **0 `dwong` Condor jobs**, no audit/Paper C process; e1 venv Python 3.13.15 with the four signed package versions; harness checkout `9bb41680…`; P8 ACCEPTED at `b70cfa01` |
| C(b) exclusion | no C(b) worker on deepthought during the audit; the audit has Paper B priority; an in-flight root's disposition is a coordinator decision (the C(b) note does not declare it an infrastructure failure) |

**Required hashes:** `projection.json` `d0716a54db61bd486e00b3508e89fe1aa09fa89841a4e7c988cb86faf1d6ad47`;
driver log `cce56cab…`; `chunks.tsv` `2114b881…`; reviewed analysis script `426d7fc0…`; analysis output
`4d30f778…`; `SHA256SUMS.txt` verifies **20/20** (driver log force-added). The projection is deterministic
(`as_of` fixed at the snapshot).

## `compute/20261130-10` item (b) — Paper C measurement (b): **STOP** (worker-runtime preflight)

**Deliverable:** `compute-20261130-10-paperc-b-launch` @ **`aa5f5ba3432be37ea0380d3ed6efff914036dc71`**.
**Review:** independent review **ACCEPTED WITH MINORS** at `aa5f5ba3` (review branch
`compute-20261130-10-paperc-b-launch-review` @ `438bde1d1dea6ff35ac73ef8e0ae30758d898e92`); **no
material finding**. Open minors are documentation/capture gaps only: F1 Mac teardown not captured;
F2 preserved scene `SHA256SUMS` omits `worker_mismatch.txt` (the sealed `SHA256SUMS.txt` covers it,
8/8); F3 the root manifest does not hash `captures/SHA256SUMS.txt`; F4 a "published 12:40 CET"
timeline typo; F5 endpoint/argv/log not preserved; F6 a fresh attempt must `git fetch origin` in the
paper checkout (its `origin/main` is stale vs remote `be39ec31f`). F7/F8 are closed clarifications.
**What was authorized:** note `paperc_measure_b_20261127.md` sha256 `71888e00…`, PLAN
`R1-PAPERC-MEASURE-B-LAUNCH`, paper `9f8edcc1…`, spec `695f6275…`, harness `a3fedbbd…`, registry
`e1f57ddd…`, joint review `7acd61c2…` (`Code-Commit: 9f8edcc1…`, `Verdict: ACCEPTED`). The runner's own
`_authorized` check passed.
**Route R1:** Ada card 2 `GPU-f439cca8…`, lease `gpu2.lock`, port 18095, server tmux
`paperc-b-proposer-20261130` (pane `3503923`, `flock` `3503927`, `llama-server` `3503929`); Mac two-hop
`-L`/`-R` pids `49280`/`49296`, `caffeinate` `49110`; `/v1/models` 200 and a 2-token completion with
`cache_prompt:false` and no thinking. All dispatch checks PASS.

**STOP at `11:16:12Z`, 9 s after the first root.** The signed `audit.worker_runtime` check found
`python3` = `/home/dwong/anaconda3/bin/python3` (3.12.2, package-list `3c6dec08…`) instead of
`/ceph/dwong/r1_prepare_20261025/venv/bin/python3` (3.13.15, `a089bbf1…`). The driver had set
`PYTHONPATH` but not `PATH`. The signed note makes a runtime mismatch a STOP, so no retry or environment
patch was made.

| Scene | Value |
|---|---|
| `STOP.json` | `508a35aa…`, `ValueError: STOP: worker interpreter, versions, or package list mismatch` |
| Out root | `…/20261130T0300Z/out/digits_mlp__s62000/` has only `STOP.json` + `spec.json`; no ledger/events/start measurement/audit row |
| Preservation | `/ceph/dwong/paperc_measure_b_20261130/stop_20261130T111612Z/` with `SHA256SUMS`; sealed under `/ceph/srv/dwong/paperb/paperc_measure_b/20261130T0300Z/stop_20261130T111612Z/` (8/8 OK) |
| Cleanup | server stopped `11:17:37Z`; Ada `18095` closed; tmux gone; `gpu2.lock` **FREE**; Mac forwards and `caffeinate` killed; both `18095` listeners closed; D.3a card 7 untouched |
| Driver | `RUN_DRIVER.sh` sha256 `b40366aa…` (exact driver that ran) |

**Next:** fix the launch environment (`PATH` → e1 venv, keep thread caps; no signed-object change);
`git fetch origin` in the paper checkout (currently stale vs `be39ec31f`); then a fresh attempt path. The attempt id is bound in the signed spec, so a retry needs a coordinator decision
(new spec/note with a new `attempt_id`, or an explicit operator-retry ruling). The measurement (b) line
stays stopped until then.

## `compute/20261130-05` — v2.2 SIF pull retry (running elsewhere)

The first pull (`d3b-v22-image-pull-20261130-b`) ended without a SIF at `03:14Z`; this is an
infrastructure failure, not evidence. Retry **`d3b-v22-image-pull-20261130-c`** on deepthought2
(tmux, `apptainer pull` of `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900…5949` to
`/ceph/dwong/d3b_route_20261130/v22.sif`, log `pull_v22_c.log`, pid `1343497`). It is in
`Creating SIF file` at `11:40Z` (no SIF yet; cache 5.9 G); the record/review follows in a later report.

## Standing Paper B

| Item | State |
|---|---|
| G.5 `mlgym_fmnist` `campaigns-wave2` | launched `11:04:43Z` (tmux `g5-a2-mlgym-fmnist-campaigns2-20261130`, `g5_tasl.py` `3069291`, `audit_g5` `3069615`); `audits-wave1` had sealed `NODE_EXIT=0` at `10:32:20Z` (3/3, wave checks no stops); wave 2 still running at `11:40Z` (instance 9, GPU active) |
| D.3a a02 | **29 / 49** chunks; chunk 30 `A0R__openml_ionosphere__r0` running since `11:18:02Z`; 29/49 finalized; 28-chunk snapshot 9,932 runs / 1,087 failures = 10.9444 %, projections 10.14–10.94 %, GPU-h 16.1486; no STOP |
| D.3a audit | not started; window above; the terminal audit is launched only after chunk 49 under the signed note |
| Paper C (a) | a01 STOP sealed and merged; a02 waits for `local/20261130-15` and the re-rendered note |
| Paper C (b) | **STOP** above; no measurement, no campaign |

## Tests and checks

No repository code changed. The -13 checks are `sha256sum -c` 20/20, `analyze_window.py` (deterministic),
and the independent re-derivation. The C(b) checks are `sha256sum -c` at both manifest levels, the
runner's `_authorized` reproduction, the worker-runtime evidence, the sealed scene, and the stop-state
captures. No `r1/tests` run applies to either record. No label, test or evaluation value was read.

## Decided alone

Used the observed mean/median/p90 for the audit projection and reserved 10 h (not the 49-minute primary
figure); counted kept incumbents from the campaign decision field (counts only); did not start the audit
(the card asks for the window); launched the next signed G.5 job after its wave-1 audit sealed; resumed
the v2.2 SIF pull as a new attempt; stopped the C(b) line at the signed runtime preflight rather than
patching `PATH` and retrying.

## What the next round checks

- **Running:** G.5 `mlgym_fmnist campaigns-wave2` on TASL-2; D.3a a02 chunk 30 on Ada card 7; v2.2 SIF pull
  `d3b-v22-image-pull-20261130-c` on deepthought2.
- **Next on G.5 `NODE_EXIT=0`:** `audits-wave2`, then `wave-checks --wave 1/2`, `seal-node`, then
  `mlgym_breakout_minatar`, `mlgym_houseprice`, `autoresearch_fixedtokens`, then addenda 1–4.
- **C(b):** coordinator decision on the fresh attempt path; then fix the driver `PATH`; no overlap with
  the D.3a audit window.
- **C(a):** after `local/20261130-15` and the re-rendered note; deepthought2 window.
- **D.3a audit:** trigger on chunk 49 (central `22:46Z`); re-check 16 workers / ≥10 free / cotenancy.
- **Idle:** deepthought CPU (after the stopped C(b); no Paper B job); Ada cards 2/4/5/6; TASL-7 is the
  G.5 proposer.
