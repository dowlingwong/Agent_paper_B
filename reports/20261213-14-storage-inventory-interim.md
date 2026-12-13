# Compute 20261213-14 — remote storage inventory: **INTERIM** (read-only; classification incomplete; nothing removed)

**for: coordinator** · **Task.** `compute/20261213-14` (READ-ONLY inventory for
`R1-REMOTE-STORAGE-PROTOCOL`, PLAN §10 13 Dec (i)). **Status: INTERIM, not a delivery.** The raw
read-only capture exists; **216 of 296 rows are UNKNOWN**, including all 166 deepthought rows, so no
SCRATCH-clearance list and no one-host-only evidence list is claimed yet.

**Base.** `origin/main` `db57e6ef3`; `origin/coord/coordinator` `7caba1dce`; evidence in
`.compute-supervisor/storage-14/` (collected `12:13–12:22Z`). **Nothing was deleted, moved or
compressed; no other user's path was read.**

## Filesystem facts captured (df -h; `quota -s` returned no quota on every host)

| Host | Mount | Size | Used | Avail | Use% |
|---|---|---|---:|---:|---:|
| deepthought | `/` | 442G | 320G | 123G | 73% |
| deepthought | `/work` | 1.1T | 385G | 672G | 37% |
| deepthought | `/ceph` | 1.4P | 999T | 333T | 76% |
| deepthought | `/home` | 100G | 202M | 100G | 1% |
| deepthought2 | `/` | 949G | 346G | 604G | 37% |
| deepthought2 | `/work`, `/ceph`, `/home` | shared with deepthought | | | |
| TASL-2 | `/` | 1.9T | 1.5T | 274G | 85% |
| TASL-7 | `/` | 1.9T | 1.4T | 393G | 78% |
| Ada | `/` | 1.8T | 1.6T | **34G** | **98%** |
| Ada | `/data1` | 7.0T | 4.6T | 2.1T | 70% |
| Ada | `/data2` | 7.0T | 4.9T | 1.8T | 74% |

Ada's root filesystem is the tightest at 34 GiB free; deepthought `/work` has 672 GiB and `/ceph`
333 TiB. No host reports a user quota (`quota -s` → `no-quota`).

## Class totals so far (296 rows, `inventory.tsv`)

| Host | EVIDENCE | SCRATCH | UNKNOWN | ACTIVE |
|---|---:|---:|---:|---:|
| Ada | 44 (420.3 GB) | 32 (108.4 GB) | 31 (8.6 GB) | 0 |
| deepthought (+`/work`,`/ceph`,paperb) | 0 | 0 | **166 (933.4 GB)** | 0 |
| TASL-2 | 0 | 2 (0.2 GB) | 9 (659.9 GB) | 1 (0.01 GB) |
| TASL-7 | 0 | 1 (0.03 GB) | 10 (428.4 GB) | 0 |
| deepthought2 | 0 | 0 | 0 | 0 |

The largest UNKNOWN buckets are exactly the places where Paper B evidence lives (`/work/dwong`,
`/ceph/srv/dwong/paperb`, TASL `r1_tracks`, `r1_trackp`, `exam-x`). **They must not be treated as
scratch.** The only current ACTIVE row is TASL-2 `/home/dowling/batch_adapter_20261213` (the batch
adapter engineering root).

## Top 20 classified SCRATCH candidates (Ada only; for screening, not clearance)

| GB | Path |
|---:|---|
| 65.78 | `/data1/zli538/paperb_qwen4_20261206/models3` (quantized weights) |
| 11.43 | `/data1/zli538/paperb_p4_phase2_20261206/assets` |
| 7.43 | `/data1/zli538/paperb_p4_20261127/uvcache` |
| 6.16 | `/data1/zli538/paperb_p4_20261127/venv` |
| 4.55 | `/data1/zli538/paperb_qwen4_20261206/models` |
| 1.99 | `/data1/zli538/paperb_qwen4_20261206/models2` |
| 1.11 | `/data1/zli538/a4_predict_dryrun_20261211c` |
| 1.11 | `/data1/zli538/a4_predict_dryrun_20261211b` |
| 1.11 | `/data1/zli538/a4_build_inputs_20261211l` |
| 0.57 | `/data1/zli538/a4_predict_dryrun_20261211a` |
| 0.57 | `/data1/zli538/paperb_p4_phase2_20261206/smoke-gridfix-20261207` |
| 0.53 | `/data1/zli538/a4_build_inputs_20261211k` |
| 0.51 | `/data1/zli538/a4_preflight_20261211i` |
| 0.51 | `/data1/zli538/a4_build_inputs_20261211j` |
| 0.49 | `/data1/zli538/a4_preflight_20261211f` |
| 0.47 | `/data1/zli538/a4_preflight_20261211h` |
| 0.47 | `/data1/zli538/a4_preflight_20261211g` |
| 0.47 | `/data1/zli538/a4_preflight_20261211e` |
| 0.47 | `/data1/zli538/a4_preflight_20261211c` |
| 0.46 | `/data1/zli538/paperb_qwen4_20261206/repo-exp1` |

## What is missing before `-14` can be delivered

1. **Deepthought classification** of all 166 rows (`dt-work.tsv`, `dt-ceph.tsv`, `dt-paperb.tsv` are
   the source lists) with a PLAN row / note citation per EVIDENCE row; the same for TASL-2/TASL-7
   `r1_tracks`, `r1_trackp`, `exam-x` (659.9 GB + 428.4 GB currently UNKNOWN).
2. **One-host-only evidence check**: which EVIDENCE paths have no second copy (Ada's P.4 jobs are the
   obvious candidates; deepthought `/ceph` vs `/work` duplicates need a path map).
3. A reviewed SCRATCH list on this card, then the coordinator's clearance, then per-item removal with
   a log. None of that has happened.

## Evidence and hashes

`.compute-supervisor/storage-14/`: `inventory.tsv` `0511761e…`, `deepthought.tsv` `39010e35…`,
`deepthought2.tsv` `835bc4f3…`, `dt-work.tsv` `2af7808e…`, `dt-ceph.tsv` `6e79450e…`,
`dt-paperb.tsv` `fa2360ec…`, `tasl2.tsv` `f3586b6c…`, `tasl7.tsv` `432f14aa…`, `ada.tsv`
`f240e290…`. These are working files in the supervisor, not yet copied into a report evidence dir.

## Next

Next Compute round completes items 1–2, writes the full `-14` report with per-class totals and the
top-20 SCRATCH table, and only then asks for clearance. No path is removed in this round.
