# Paper C (a) retry on deepthought2 — runtime attestation and single-thread timing — `compute/20261130-12`

**Task:** `compute/20261130-12` items 1–2 (deepthought2 runtime attestation and timing; hand the values to
`local/20261130-15`). Item 3 (relaunch) waits for the coordinator to publish the re-rendered note and
`R1-PAPERC-MEASURE-A-RELAUNCH`; **no relaunch was made in this record.**
**Base:** `origin/main` `1746c12a61e9e03b82af3473646bcfd5290830c3` (published).
**Deliverable branch:** `compute-20261130-12-paperc-a-dt2-runtime`.

**Result: the deepthought2 runtime is the signed runtime, byte for byte** (`runtime_sha256 =
fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`). The pinned `worker_runtime` acceptance check
passes on deepthought2. Six label-free single-thread timing runs (three `digits_mlp`, three `tabular_mlp`, first
jobs of the signed plan) completed with **max 33.54 s**, **zero timeouts**, **zero changed files** — 5.6 % of the
600 s T0 budget. The proposed 64-CPU set was measured at mean 1.39 % busy; a re-sample at dispatch is required
because co-tenants move. **No reduction of the 16 workers is needed.**

## 1. Host and bindings

| Item | Value |
|---|---|
| Host | **deepthought2**, `nproc` 128, affinity 128, load `10.72 10.90 10.58` at `2026-11-30T10:09:53Z` |
| Memory | 1,006 GiB total, 929 GiB available |
| `/tmp` | 446,100,024 KiB free, 491,494,385 inodes free (56 % used) |
| `/ceph` | 355,632,910,336 KiB free (~331 TiB), no inode total reported |
| Paper checkout | `/ceph/dwong/paperc_measure_a_20261130/paper` @ `9f8edcc12a313fba89b58c31ead4b6b34982ff72`, clean |
| Harness | `/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness` @ `6adf3859de66c4814fcf376eed59880fbd8eeaf7`, clean |
| Signed note | `docs/r1/authorizations/paperc_measure_a_20261127.md` sha256 `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694` |
| Plan | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` (the sealed plan of attempt `20261130T0925Z-a01`) |
| Signed runtime | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |

Co-tenants at the read (process user only; no other process was touched): `lbogner` 99.4 % on PSR 121, `bmaier`
99.2 % / 97.9 % on PSR 9 / 24, `fherdtw+` 72.8 % / 72.6 % / 69.0 % on PSR 8 / 109 / 102. The host is shared; the
chosen set below avoids the measured busy CPUs at selection time.

## 2. Runtime attestation (`compute/20261130-03` procedure repeated on deepthought2)

The builder `build_runtime.py` was copied from `origin/main` (sha256 `b7232abd…` in the published record) and run on
deepthought2 with the signed venv first on `PATH`:

```sh
PATH=/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH python3 -B build_runtime.py > RUNTIME.json 2> build.stderr
```

| Check | Result |
|---|---|
| Builder exit | 0 |
| `runtime_sha256` | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |
| `RUNTIME.json` vs the sealed/signed runtime | **byte-identical** (`diff -q`, `captures/runtime_identity.txt`) |
| Worker interpreter | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` → `…/cpython-3.13.15…/bin/python3.13` |
| Versions / package list | scikit-learn 1.8.0, numpy 2.4.4, scipy 1.17.1, pandas 3.0.3; `package_list_sha256 a089bbf1…` |
| Cache trees | builder checked both OpenML cache tree digests against the e1/B.2 record (`05cf63a2…` credit, `1079cb09…` ionosphere) and emitted the per-file map |
| Pinned `r1.c3.audit.worker_runtime` acceptance check | **PASS** (`captures/worker_runtime_check.json`), exit 0, exact expected fields |

The runtime JSON is unchanged, so the note's `runtime_sha256` can stay `fdf2fbf3…`. The host move and the reviewed
runner/affinity/thread checks still require the re-rendered note and a new signature (R1-PAPERC-A-DT2).

## 3. Proposed 64-CPU set

A 5-second `/proc/stat` sample at `11:10Z` selected the **64 least-busy logical CPUs** (mean 1.39 % busy, max 1.80 %
among the chosen at selection):

```text
2,3,4,5,6,7,11,12,14,15,16,17,18,19,20,21,22,25,41,44,57,58,59,60,61,62,65,66,67,69,70,71,
73,74,75,80,83,84,85,86,87,90,91,93,96,99,100,101,105,106,107,108,110,113,114,115,117,
120,121,122,123,124,126,127
```

CPUs above 20 % busy at selection and therefore **not** in the set: `9` (28.7 %), `23` (99.8 %), `56` (100 %), `64`
(99.8 %). The set is 64 logical CPUs, i.e. 40 node-0 and 24 node-1 CPUs under the host's NUMA layout; 16
single-thread workers need 16, leaving 48 plus the 10-CPU reserve. **The post-timing sample found one chosen CPU at
81.7 %** (a co-tenant moved onto it), so the set is a snapshot, not a reservation: re-sample at dispatch and move any
chosen CPU that is then above 20 % busy. This is engineering selection, not a change to the signed plan.

## 4. Single-thread timing of the plan's first jobs

Method: the first root for each node, its `start` configuration and the first three `audit_seeds` from the signed
plan; a copy of the harness node in `/tmp/paperc_dt2_timing_20261130T1110Z`, outside the attempt tree; the plan's
`train.py` written byte for byte; `taskset -c <set>`; `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=
NUMEXPR_NUM_THREADS=1`; `AR_TRAIN_SEED=AR_SPLIT_SEED=<seed>`; `python3 train.py` with a 600 s guard. No label or
test partition was read; the `val_score` is the node's validation metric.

| Node | Instance | Config | Seed | Wall (s) | rc | Timeout | Changed files | `val_score` |
|---|---|---|---:|---:|---:|---|---|---:|
| `digits_mlp` | `digits_mlp__s104` | `12b200a3031bf6bfb072` | 10900000 | **33.5363** | 0 | no | no | 0.955432 |
| `digits_mlp` | `digits_mlp__s104` | `12b200a3031bf6bfb072` | 10900001 | **0.7730** | 0 | no | no | 0.969359 |
| `digits_mlp` | `digits_mlp__s104` | `12b200a3031bf6bfb072` | 10900002 | **0.7672** | 0 | no | no | 0.966574 |
| `tabular_mlp` | `tabular_mlp__s102` | `a5c28357164deabfc3e0` | 10900540 | **0.7310** | 0 | no | no | 0.946075 |
| `tabular_mlp` | `tabular_mlp__s102` | `a5c28357164deabfc3e0` | 10900541 | **0.7347** | 0 | no | no | 0.906300 |
| `tabular_mlp` | `tabular_mlp__s102` | `a5c28357164deabfc3e0` | 10900542 | **0.7222** | 0 | no | no | 0.906300 |

**Max 33.5363 s, min 0.7222 s, zero timeouts, zero changed files, six finite validation scores.** The first
`digits_mlp` run is the conservative outlier; the chosen set was not a reservation and one chosen CPU was later
observed at 81.7 % busy by a co-tenant. Even that run is 5.6 % of the 600 s budget. With 16 single-thread workers on 64 CPUs the per-run budget has a wide margin, so **no fewer
workers are needed**. The raw records are `captures/timing.out`; the script is `captures/attest_timing.py`.

## 5. What to hand to `local/20261130-15`

- Host: **deepthought2**; runtime `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` (unchanged
  bytes); worker python and package list as above.
- CPU set: the 64-CPU list in §3, re-sampled at dispatch; pin the run with `taskset`/`sched_setaffinity` and keep the
  runner's `workers + 10` reserve inside it.
- Thread caps: all four variables = 1 per worker.
- Worker count: **16** can stay; the timing shows the margin. If the reviewed note changes the count, the note's
  `workers` line changes with it.
- Scratch: `/tmp` has 446,100,024 KiB free and 491,494,385 inodes free; the note's 16 GiB estimate is ample.
- The code guard currently requires `socket.gethostname().split(".")[0] == "deepthought"`; `local/20261130-15` must
  change it to the approved deepthought2 host/affinity/thread checks. That changes the code pin, so the note must be
  re-rendered and re-signed under R1-PAPERC-A-DT2.

## 6. Scope and checks

- No relaunch, no attempt tree, no sealed-file write, no audit of a signed run, no label/test read.
- The timing copies are in `/tmp/paperc_dt2_timing_20261130T1110Z`; the harness, paper checkout and sealed attempt
  were not modified.
- No repository code changed, so no `r1/tests` suite applies. Independent review follows.
- Items 3 and the (b) work remain pending: see §7.

## 7. What happens next

1. `local/20261130-15` updates the runner host/worker/affinity/thread checks and re-renders the note; the coordinator
   publishes the re-rendered note and the `R1-PAPERC-MEASURE-A-RELAUNCH` row.
2. On that publication, this card continues at item 3: relaunch (a) on deepthought2 from a clean checkout of the new
   `paper_commit`, with a fresh `…-a02` attempt, the chosen ≤64-CPU set and the thread caps; watch load and Paper B
   priority, and report start/progress/STOP on `coord/compute`.
3. Paper C (b) is unaffected and waits on its registry extension and its own launch row.
4. G.5 and D.3a continue; this unit does not touch them.
