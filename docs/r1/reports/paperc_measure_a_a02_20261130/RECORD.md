# Paper C measurement (a) attempt a02 on deepthought2 — launch record — `compute/20261130-14`

**Task:** `compute/20261130-14` — launch Paper C (a) attempt `a02` under the published retry note
`docs/r1/authorizations/paperc_measure_a_20261130.md` (sha256 `ea4a6456…`) and row
`R1-PAPERC-MEASURE-A-RELAUNCH`.
**Base:** `origin/main` `4f33f5f819b49c542454199cd8474594cfd12fab` (published 13:00 CET).
**Deliverable branch:** `compute-20261130-14-paperc-a02` (based on `4f33f5f8`).
**Status: RUNNING** — this record is the launch record; the seal and final result are appended when the
run exits. No Paper B job needs deepthought2.

## 1. Bindings verified on the host

| Object | Value |
|---|---|
| Host | **deepthought2**, `nproc` 128, load `10.73` at dispatch |
| Executable commit (`$PAPER`) | `c388646f6f5099690dfd634121c6a5acaf0e6a19`, detached, tracked-clean; ancestor of `origin/main` |
| Published (`$PUB`) | `4f33f5f819b49c542454199cd8474594cfd12fab` = freshly fetched `origin/main`; tracked-clean |
| Signed note | `docs/r1/authorizations/paperc_measure_a_20261130.md` sha256 `ea4a64564c756507417e2a21cf1f080ad7ce045fd6b2857f71b1c25ec0119e73` |
| Review | `docs/r1/reviews/PAPERC_MEASURE_A_DT2_CAP_CHECK_REVIEW_20261130.md` sha256 `fae1e6d9cc1e17eb0694a91c2a249309a033232dc9d91dec0acafc2fb7afb2d5`; `Code-Commit: c388646f…`, `Verdict: ACCEPTED` |
| Plan (`plan_a02.json`) | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db`; `prepare` reproduced it from the pinned code and published inputs and it is **byte-identical to the a01 sealed plan** |
| Runtime (`runtime_a02.json`) | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`; rebuilt on the host with the signed venv, byte-identical to the signed runtime; `free_cpu_floor: 10` |
| Worker | `/ceph/dwong/r1_prepare_20261025/venv/bin/python3` → CPython 3.13.15; `package_list_sha256 a089bbf1…` |
| Harness | `6adf3859de66c4814fcf376eed59880fbd8eeaf7`, tracked-clean |
| Inputs | index `812468e2…`, classification sidecar `bb6d891c…`, C1 `3d12ce05…`, registry `e1f57ddd…` (all match the note) |

## 2. Preflight checks (`captures/preflight.txt`)

- Fresh attempt paths verified absent before dispatch: `/tmp/paperc_measure_a_20261130T1200Z-a02`,
  `/ceph/dwong/paperc_measure_a/20261130T1200Z-a02`, `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T1200Z-a02`.
- Paper and harness tracked-clean; `merge-base --is-ancestor` on the executable commit PASS.
- `/tmp` 446,012,512 KiB free / 491,494,237 inodes free; `/ceph` 355,593,347,072 KiB free.
- Note/review/PLAN binding and `prepare`/`build_runtime` reproduced on the host (`captures/preflight.txt`).
- Earlier failed wrapper `20261130T1145Z-a02` created only empty directories and started no process; those
  empty directories are left in place (nothing deleted) and are **not** this attempt.

## 3. Dispatch CPU mask

The wrapper re-sampled `/proc/stat` for 5 s at dispatch, took the 64 least-busy logical CPUs, and dropped the
highest-numbered to make the 63-CPU mask (attestation §3), 16 workers inside it, 47 spare CPUs:

```text
1,4,5,6,7,8,10,11,12,13,14,15,17,18,20,22,31,33,34,38,40,43,44,53,54,55,57,61,63,68,73,74,75,76,78,
79,80,82,83,84,87,88,91,92,93,94,96,99,103,104,106,108,109,111,112,115,117,118,119,121,122,123,125
```

`dropped_cpu 127`, mean chosen-CPU busy **0.044 %**, max **0.2 %**, no chosen CPU above 20 %; reserve inside
the mask 47. Raw: `captures/dispatch_cpu_selection.json`, `captures/dispatch_cpuset.txt`.

## 4. Launch

| Item | Value |
|---|---|
| tmux session | `paperc-measure-a-20261130-a02`, created `2026-11-30T12:00:29Z` (13:00:29 CET) |
| Wrapper | pane pid **1570399**, `bash /ceph/dwong/paperc_measure_a_20261130/run_measure_a_a02.sh` |
| Runner | python driver pid **1570561** (16 process-pool workers) |
| Attempt | `20261130T1200Z-a02` |
| Scratch | `/tmp/paperc_measure_a_20261130T1200Z-a02` |
| Out | `/ceph/dwong/paperc_measure_a/20261130T1200Z-a02/out` |
| Seal | `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T1200Z-a02` |
| Log | `/ceph/dwong/paperc_measure_a_20261130/run_20261130T1200Z-a02.log` |

The runner was started with `taskset -c <63-CPU mask>` and
`OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=NUMEXPR_NUM_THREADS=1`; its own
`_check_retry_cpu_layout` accepted the host, 16 workers, 63-CPU affinity and `free_cpu_floor: 10`.

**Live check at `2026-11-30T12:01:28Z`:** host load `15.63`; 19 `incumbent_audits` processes (driver + workers);
16 worker journals open; first `digits_mlp` seeds finished `success=True` in about 2 s. This run's own load is
16 single-thread workers on 63 CPUs, far below the 64-CPU stop condition.

## 5. Paper B reconciliation before dispatch

- **D.3a** production `a02` runs on **Ada card 7** (tmux `d3a-prod-ada-20261129-a02`); its terminal audit is a
  later deepthought CPU job (`compute/20261130-13`, window reserved from the chunk-49 seal).
- **G.5** `mlgym_fmnist campaigns-wave2` runs on **TASL-2**.
- **Paper C (b)** is STOPped (worker-runtime preflight `11:16Z`, scene sealed, server/forwards stopped); it needs
  a coordinator decision on the retry path and does not hold deepthought.
- No `dwong` Paper B process and no Paper B Condor job on deepthought2 at dispatch. R1-PAPERC-30NOV-DECISIONS (3)
  priority respected.

## 6. Tests

No repository code changed, so no `r1/tests` suite applies. The checks are the note/review/PLAN binding,
`prepare` reproduction (byte-identical), runtime rebuild (byte-identical), the four input digests, the
paper/harness clean checks and `sha256sum -c` at the seal (appended). No label, test or evaluation value is read;
the worker prints and journals the node validation metric only.

## 7. Monitoring and stop conditions

- Stop and report if this run's load exceeds 64 or a Paper B job needs the CPUs.
- Stop and preserve the scene on any missing input, failed replay, mismatched pin, invalid seed result,
  worker-runtime failure or incomplete audit; the wrapper seals `out/`, `plan.json`, `runtime.json`, `run.log`,
  `run.status` and the dispatch captures, then writes `SEAL_STATUS.json` and `SHA256SUMS.txt`.
- Next round: read the tmux session and the log; after exit verify `SEAL_STATUS.json` and `sha256sum -c`,
  append the seal hashes and the summary to this record, obtain an independent review, then report on
  `coord/compute`.
