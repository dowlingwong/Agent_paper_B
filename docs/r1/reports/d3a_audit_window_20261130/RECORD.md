# D.3a terminal audit — deepthought CPU window (compute/20261130-13)

**Task.** `compute/20261130-13` — state what remains to audit and when, confirm that deepthought's CPU
window will be free (load, co-tenants, Paper C use), and record the reserved window so the coordinator can
publish it as C(b)'s exclusion.
**Base.** `origin/main` `cc6c9bb52c3190ed58d35a4cf8d821cb481eb98b` (published 30 Nov 2026 12:40 CET).
**Card.** `origin/coord/coordinator` `ad605c45d`; card created at 12:00, card base `449cbb15`.
**Snapshot.** `2026-11-30T11:04:45Z`.
**Result: no STOP. The D.3a audit has not started; no per-chunk audit exists. The terminal audit is one
stage after chunk 49, projected centrally at `2026-11-30T22:46Z`; reserve **10 h** from the chunk-49 seal.
Deepthought is free now and no Paper B audit or Paper C process uses it.**

## 1. What remains to audit

D.3a production is **28 / 49** chunks finalized (all `chunk_rc=0`), **chunk 29**
(`A0__openml_ionosphere__r0`) running since `10:39:34Z`. Chunks 30–49 are pending: the rest of
`openml_ionosphere` (30–35), `openml_sonar` (36–42) and `tabular_mlp` (43–49).

| Item | Value |
|---|---|
| Per-chunk D.3a audits already done | **0**. The a02 driver writes campaign artifacts only; the reviewed chunk `summary.json` schema is `schema, arm, campaigns, campaigns_detail, ended_on, llm_calls, node, repetition, stage, worker_runs` and has no audit field or audit stage. No D.3a audit output or audit process exists on deepthought or in the Ada run tree. |
| Chunks awaiting the terminal audit | **49 / 49** (the 28 finalized chunks are unaudited too; the audit is not incremental) |
| Instances / campaigns in the design | 126 instances / **882 campaigns** (49 chunks × 18) |
| Primary Y audit | 126 × (10 start + 7 arms × 10 final) = **10,080 seed runs**; start configs are shared across arms |
| Secondary Y(w) audits | up to four snapshots (w = 5, 10, 15, 20) per campaign × 10 seeds; absolute upper bound **35,280 runs** (3.5× the primary; the note's §11 cache-aware estimate is 3.6–7× the primary, used in the envelope) |
| Kept-incumbent audits (`last_improving_run`) | 10 seeds per kept incumbent; **1,603 kept** in the 504 finalized campaigns (3.18 per campaign), projecting **2,805 kept** over 882 campaigns = **28,050 runs** |
| Audit operator conditions | deepthought CPUs, **16 workers**, at least **10 of 40 cores free**, `cotenancy.log`, the four R1-SWEEP2-B2-GO conditions (rev 7 §7.2); a failed or non-finite seed run is a STOP |

The G.5 audits on TASL-2 (`mlgym_fmnist` etc.) are a different campaign and do not supply any D.3a audit
row. No sealed label, test or evaluation value was read for this record; the kept count reads only the
`decision_made.payload.decision` field, not metric values.

## 2. Projected start and duration

The projection uses the a02 driver log (`captures/d3a_a02_driver.log`, sha256 `cce56cab…`), 28 completed
chunk durations, and the trigger "chunk 49 seals". It is a planning estimate, not a wall-clock rule
(R1-NO-TIMEOUT): the audit starts when the design is complete, whenever that is.

| Chunk-minute statistic | Value |
|---|---|
| n | 28 |
| mean | 34.63 min |
| median | 39.04 min |
| p90 | 51.88 min |
| min / max | 8.85 / 62.42 min |

| Projection | Finish of chunk 49 |
|---|---|
| Central (mean) | **2026-11-30T22:46Z** |
| Median | 2026-12-01T00:19Z |
| Slow tail (p90) | 2026-12-01T04:49Z |

| Audit part | Seed runs | Wall at 16 workers |
|---|---|---|
| Primary Y | 10,080 | **49.1 min** (13.10 worker-h) |
| Y(w) snapshots, absolute upper bound | ≤35,280 (3.5× primary) | **2.87 h** at 16 workers; the note's cache-aware 3.6–7× estimate is **2.95–5.73 h** and is used in the envelope below |
| Kept incumbents (projected 2,805 × 10) | ≤28,050 | **2.28 h** |
| Total planning envelope | | **6.0–8.8 h** |

The signed note's §11 gives the same primary basis (4.68 worker-seconds per seed run, 16 workers, ≈49 min)
and says the G6 unit reports its CPU projection before launch. The 10 h reservation covers the high end
plus environment checks and sealing; **the completion record releases the window earlier**.

## 3. Is the deepthought window free now?

Snapshot `2026-11-30T11:04:45Z` (`captures/deepthought_snapshot_20261130T110445Z.txt`):

| Field | Value |
|---|---|
| Host | `deepthought`, 40 logical CPUs, 503 GiB RAM |
| Load | **0.44 / 0.56 / 2.23** (1 / 5 / 15 min); 315 GiB free, 457 GiB available |
| Users / co-tenants | 5 sessions (`sweber` ×4, `friemer` ×1); heaviest process 8.0 % CPU (`htop`), then `cvmfs` 2.6 %/1.5 %; no foreign compute job of ours |
| Our D.3 audit processes | **none** (`pgrep -u dwong` for `d3\|paperc\|audit_g\|r1.c3` returns only the query itself) |
| HTCondor | **0 `dwong` jobs** (0 running/idle/held); 1 job of another user |
| Filesystems | `/work` 862 G free, `/ceph` 332 T free |
| Audit runtime | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` is **Python 3.13.15** with scikit-learn 1.8.0, NumPy 2.4.4, pandas 3.0.3, SciPy 1.17.1 (the rev 7 §7.2 basis); harness checkout `/work/dwong/d3-audit-harness-20261128` is at **`9bb416805175149eb87b71f28d77530572aa4bce`**, the signed verify-seed pin. P8 host preparation was ACCEPTED at `b70cfa01`. |

**Paper C.** C(a) was moved to deepthought2 (`R1-PAPERC-A-DT2`) and has **no process on deepthought**;
its a01 attempt is sealed and a02 is not launched (waits on `local/20261130-15`). C(b) is not launched;
its workers would run on deepthought and are the reason for the reservation. On deepthought2 at
`11:07:05Z`: load 8.34, 529 GiB free, **no `paperc`/`v22` process**. The failed v2.2 SIF pull
(`compute/20261130-05`) left no process.

The window is a reservation, not a guarantee against other users. The signed operator protocol is
re-checked at audit start: 16 workers, ≥10 of 40 cores free, `cotenancy.log`; if a co-tenant prevents
that, the audit waits.

## 4. Reserved window (the C(b) exclusion)

**Reserved:** deepthought CPUs, from the seal of D.3a chunk 49 until the audit's completion record,
**planned 10 h maximum**; central trigger `2026-11-30T22:46Z` (median `2026-12-01T00:19Z`, slow tail
`2026-12-01T04:49Z`). The trigger is the chunk-49 seal, not a date or clock.

**C(b) exclusion:** C(b) may use deepthought **before** the audit starts, but no C(b) worker may run
during the audit. Because the start is a trigger, a C(b) root still in flight when chunk 49 seals must stop for the
audit under Paper B priority (R1-PAPERC-30NOV-DECISIONS (3)); the C(b) note does not by itself declare
that loss an infrastructure failure, so its disposition is a coordinator decision. C(b) should therefore
not start a deepthought root that cannot finish before the earliest reproducible fast bound, `20:46Z`
(sum of the 21 fastest observed chunk durations; central `22:46Z`). The coordinator can publish the window as the C(b)
exclusion in these terms.

**Other Paper B work:** D.3a campaigns are on Ada card 7, G.5 is on TASL-2/TASL-7, P.4 is on Ada; none
needs deepthought. The only future deepthought user is C(b), plus the audit itself.

## 5. Standing work advanced this round

| Item | State |
|---|---|
| G.5 `mlgym_fmnist` `audits-wave1` | **complete** `NODE_EXIT=0` at `10:32:20Z`; `engine_rc=0`, `wave_checks_wave1.json` has no stops/warnings; attempt seal `SHA256SUMS` verifies 3/3 (`out.tar`, `job_record.json`, `diagnostics.json`) |
| G.5 `mlgym_fmnist` `campaigns-wave2` | **launched** `11:04:43Z` on TASL-2 through the reviewed wrapper with `G5_TASL_ENABLE_REAL=1`; tmux `g5-a2-mlgym-fmnist-campaigns2-20261130`, pane `3069277`, wrapper `3069279`, `g5_tasl.py run` `3069291`, `audit_g5` `3069615`; attempt `…/mlgym_fmnist/campaigns-wave2/attempt-1` started `11:04:45Z`; node log `…/mlgym_fmnist-20261130T110443Z-3069279.node.log`; TASL-7 proposer `3096384` / `llama-server` `3096456` |
| D.3a a02 | **28 / 49** chunks; 504 campaigns; 9,932 charged runs; 1,087 charged failures (1,070 `invalid_config`, 17 `runtime_error`) = **10.9444 %** against the 18.53 % stage STOP; all three 49/49 projections are **10.14–10.94 %**, below the STOP; GPU-hours **16.1486** (11.53 % of the 140 reporting threshold); chunk 29 running |

The D.3a numbers reuse the reviewed analysis script from `compute/20261130-09` verbatim
(`captures/d3a_analysis.py`, sha256 `426d7fc0…`) over the finalized `summary.json` and `runs.jsonl`; the
output is `captures/d3a_failure_analysis_28chunks.json` (sha256 `4d30f778…`). Input hashes:
`chunks.tsv` `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4`, `driver.log`
`cce56cabe2c6124181701624193c47b21a7b58061fd506910a0cf70c9eaf6179`.

## 6. Hashes and captures

All files under `docs/r1/reports/d3a_audit_window_20261130/`:

| File | sha256 |
|---|---|
| `projection.json` | see `captures/projection_sha256.txt` |
| `captures/d3a_a02_driver.log` | `cce56cabe2c6124181701624193c47b21a7b58061fd506910a0cf70c9eaf6179` |
| `captures/d3a_a02_chunks.tsv` | `2114b8817cc5757e7ad5acedfd58adb9646b93e34f0a56bebb3601c8f0d1b2f4` |
| `captures/d3a_failure_analysis_28chunks.json` | `4d30f7787bcfd180e06549f912d91c8a56cc406c611eb30a32cd14940672c900` |
| `captures/d3a_analysis.py` | `426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f` |
| `captures/deepthought_snapshot_20261130T110445Z.txt` | in `SHA256SUMS.txt` |
| `captures/ada_d3a_snapshot_20261130T110445Z.txt` | in `SHA256SUMS.txt` |
| `captures/tasl2_g5_20261130T110445Z.txt` | in `SHA256SUMS.txt` |
| `captures/tasl7_proposer_20261130T110445Z.txt` | in `SHA256SUMS.txt` |
| `captures/deepthought2_paperc_20261130T110445Z.txt` | in `SHA256SUMS.txt` |
| `captures/kept_incumbent_count.json` | in `SHA256SUMS.txt` |

`SHA256SUMS.txt` covers every file under this report directory except itself (including `captures/projection_sha256.txt`). No repository code changed; no `r1/tests` run applies to a
read-only window record. The only live action was the G.5 continuation under the already-reviewed signed
note (`c3_t1_labels_20261128`, spec `7dcc5815…`, base `2178bc6e1`, now an ancestor of `origin/main`).

## 7. What happens next

1. Audit start is bound to chunk 49 (`2026/11/30` central `22:46Z`); re-check deepthought at that moment
   and run under the signed note's 16-worker/10-core/cotenancy conditions.
2. Coordinator publishes the window above as C(b)'s deepthought exclusion. C(b) launch receipt
   (`compute/20261130-10`, update 12:40) still needs the Ada card-2 and thread-cap items, which this
   record leaves to that launch.
3. The G.6 audit unit's CPU projection must be filed before the audit launch, as rev 7 §11 requires; the
   10 h reservation is the planning envelope until then.
4. G.5 continues: `mlgym_fmnist campaigns-wave2` → `audits-wave2` → wave checks → `seal-node`, then
   `mlgym_breakout_minatar`, `mlgym_houseprice`, `autoresearch_fixedtokens`, then addenda 1–4.

**Decided alone:** used the observed mean/median/p90 for the central/median/tail projection; counted kept
incumbents from the campaign decision field (counts only); reserved 10 h rather than the note's 49-minute
primary figure because the Y(w) and kept-incumbent audits are additional; did not start the audit (the
card asks for the window); launched the next signed G.5 job because its prerequisite `audits-wave1`
finished cleanly.

## 8. Independent review

A fresh independent reviewer first reviewed `66c29b28f` and returned **NOT ACCEPTED** (F1: the
`captures/d3a_a02_driver.log` capture was gitignored and absent; minors F2–F7). All seven were fixed at
`b42c2483f`; the re-check returned **ACCEPTED WITH MINORS** (F8: stale `captures/projection.stdout`).
F8 is fixed in this tip (stdout regenerated from the deterministic `as_of_utc = 2026-11-30T11:04:45Z`
run). The reviewer's `REVIEW.md` and addendum are on
`compute-20261130-13-d3a-audit-window-review` @ `6cdd7692b9435543767f86bdd24bf7bcb97d1d55`.
