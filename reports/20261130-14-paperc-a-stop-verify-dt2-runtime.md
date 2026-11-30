# Compute round 20261130-14 — Paper C (a) STOP seal/diagnosis (`-11`), deepthought2 runtime/timing (`-12`); G.5 `audits-wave1` 540/580, D.3a 27/49 (10.75 %, 15.53 GPU-h)

**Tasks:** `compute/20261130-11` (Paper C (a) STOP: seal check, cause, fix proposal; **no relaunch**) and
`compute/20261130-12` items 1–2 (deepthought2 runtime attestation and single-thread timing; hand values to
`local/20261130-15`). Item 3 of `-12` (relaunch) is **not done**: it waits for the coordinator to publish the
re-rendered note and `R1-PAPERC-MEASURE-A-RELAUNCH`. The standing G.5 main run (`compute/20261128-24` /
`compute/20261126-06`), D.3a monitoring (`compute/20261129-22`), rows-(g) acknowledgement
(`compute/20261126-03`) and the pool watch (`cluster/20261126-03`) also advanced; no new compute card exists
after `-12` in the 11:00 queue.
**Base:** `origin/main` `1746c12a61e9e03b82af3473646bcfd5290830c3` (published).
**Queue:** `origin/coord/coordinator` `d1d0cb10073df486ca1a644fec8e175a5b03dee5` (11:00 CET round). The next
compute cards after `-12` are absent; Local is preparing `local/20261130-15`.
**Report branch:** `coord-compute-report-20261130-14`, based on `origin/coord/compute` `88706f6e68d60f24164701928b61be0345b6aed1`.
**Result: no new STOP.** The `-11` STOP is verified and the scene is complete; the cause is BLAS/OpenMP thread
oversubscription, not the 600 s T0 budget. `-12` confirms the deepthought2 runtime is byte-identical to the signed
runtime and times the plan's first jobs far inside 600 s.

## `compute/20261130-11` — Paper C (a) STOP verified; cause and fix proposal

**Deliverable branch:** `compute-20261130-11-paperc-a-stop` @
`15c4681580ee49ceb5925e7cde7a848fbbe78ae6` (record, commands, captures).
**Review:** `compute-20261130-11-paperc-a-stop-review` @ `99614a15ad80aef57621d1e52c38f26d1308c8ac`.
First review at `cc8e8f2b7` ACCEPTED WITH MINORS (F1–F6); re-check at `7db55ea7` **ACCEPTED**, F1–F6 closed.
`REVIEW.md` sha256 `dac5a439…`; re-check sha256 `bec108ad…`. `15c46815` adds only the review section.

**Seal (deepthought, `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01`).**

| Check | Value |
|---|---|
| `SEAL_STATUS.json` | sha256 `11647d8269e66a31a8ba50dc18f1065b213caaf0689b229e520f8c1f0477c863`; `files: 28`, `exit_code: 1`, `sealed_utc 2026-11-30T09:40:15Z`, `stop_present: true`, `summary_present: false` |
| `sha256sum -c SHA256SUMS.txt` | **28/28 OK**, exit 0; `SHA256SUMS.txt` sha256 `f42e63afa4ac8b1088e47145a41aa2ecdd6b9ba23675fa3443046918e4da3b76` |
| `out/STOP.json` | `3a1a6e5819ccc4dc9283a4d9ae35ce95d06f4eb7de914d3f366680f2038f325f`; `ValueError: invalid or incomplete audit for ('digits_mlp', (10900000…10900009), '16381fb97f80fbd5bf65')` |
| Live `out` vs sealed `out` | tree sha256 **`4aa5cc8c2475c624f27ca30669ee1ccfc90e597eac7c4324bc6bebc05efce258`** in both |
| Journals | 16 files, **133 complete JSONL rows**, 0 parse errors; 130 success + 3 failures |
| Failures | seeds `10900000` (600.2710 s), `10900010` (600.2773 s), `10900010` (600.3067 s); all `run_command timed out after 600s`, `metric:null`, `changed_files:false` |
| `out/summary.json` | absent by design on STOP |
| Scratch | 16 node dirs, 133 trial dirs, 165 files, 66,052 bytes; source `/tmp` and preservation copy both tree sha256 `423c8141178c295c64048efc28df5b8d5daf61ca75f47d13d8552c0f1fd07f01` |
| Wrapper | sha256 `141ec7d5fe641a98d57cd6f6adaeae0a8a10b94fd85bcc58af923fc999adde83`; sets only `PATH`, `AR_HARNESS_ROOT`, `PYTHONDONTWRITEBYTECODE`, `PYTHONPATH` |

The wrapper copied `out/`, plan, runtime, log, status and preflight; `SEAL_STATUS.json`/`SHA256SUMS.txt` are the
two meta files. The only missing evidence item is `summary.json`, correctly absent on STOP. The volatile `/tmp`
scratch was copied read-only to
`/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/scratch-preserved` (not under the sealed tree); source untouched.

**SIGTERM.** The three timeout records were written at `09:13:38.739–.786Z`, about 26 minutes before the STOP. The
runner kept the already-started batch (runbook one-batch allowance) and completed its own STOP path:
`out/STOP.json` `09:40:14.455Z`, `run.log` `09:40:14.653Z`, `run.status` `09:40:14.759Z`, seal `09:40:15.166Z`.
No sealed file has a later mtime; all 28 hashes verify; no journal line is truncated; no run process or tmux
session survives. The coordinator's SIGTERM at ~09:40Z did not alter the seal.

**Diagnosis.** The 600 s limit is the T0 protocol budget, not an operator wall-clock cap:
`r1/c3/audit.py:313` at the signed pin `9f8edcc1` is `worker_type(..., timeout_seconds=600)`, and
`PAPER_B_PLAN.md` §5 says the T0 run budget is 600 s and decides only on an attempt that had its card to itself.
The `9.486 s` figure the card mentions is the T1/G.5 S14 houseprice CPU-set check, not this run. The cause is
thread oversubscription: the signed venv's NumPy/SciPy OpenBLAS and scikit-learn OpenMP pools default to **40
threads each**; the wrapper sets no caps; 16 workers ran on 40 CPUs (coordinator: load 133, each `train.py`
650–900 % CPU). Direct timing evidence: the 1024-unit config `16381…` produced **560.4, 411.5, 333.2, 372.5, 194.1,
205.5, 99.9, 4.47, 4.45, 4.46 s** as the other workers drained (126× speed-up). The other two failed configs
(2048 `7ba6…`, 4096 `a3a3…`) have one failed row each and no sealed replay; the `-12` extra timing measured them
single-threaded at **1.9362 s** and **2.9560 s**. All three 600 s walls are contention, not task time.

**Fix proposed (no implementation here).** Set `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=
NUMEXPR_NUM_THREADS=1` per worker; run on deepthought2 pinned to a **63-CPU set** (the 64-CPU least-busy selection
minus one CPU, satisfying both “fewer than 64” and “at most 64”); keep 16 workers (16 + 10 = 26 ≤ 63); keep the
600 s budget. Update the host guard (currently requires `deepthought`), add the thread check, and re-attest the
runtime on deepthought2. This changes the code pin and the note's host/runtime bindings, so a **re-render and new
signature** are required under R1-PAPERC-A-DT2. The plan, seeds, inputs, caches and assertions do not change.

**Paper C (b) handoff.** Its single-root workers on deepthought need the same four thread caps; one `train.py` at a
time still opens the default multi-thread pools. No (b) job was launched.

## `compute/20261130-12` — deepthought2 runtime and timing (items 1–2)

**Deliverable branch:** `compute-20261130-12-paperc-a-dt2-runtime` @
`13aadb0293ab46db86e3331ec54af9d0a22b62b0`.
**Review:** `compute-20261130-12-paperc-a-dt2-runtime-review` @
`5254b807e76991c746e4069dc04e4e88f7231646`. First review at `82a607f3` NOT ACCEPTED (missing raw
`timing.out`); re-check at `a7d5527a` ACCEPTED WITH MINORS (F8–F11); final re-check at `68c19a656`
**ACCEPTED**. `REVIEW.md` sha256 `e9b1198d…`; re-checks `b697dc40…`, `2ceed04a…`. `13aadb02` adds only the
review section.

| Item | Value |
|---|---|
| Host | deepthought2, 128 logical CPUs, affinity 128; load `10.72 10.90 10.58` at `2026-11-30T10:09:53Z` |
| Runtime | `RUNTIME.json` sha256 **`fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f`**, byte-identical to the sealed/signed runtime (`diff -q`); builder exit 0 |
| Worker check | pinned `r1.c3.audit.worker_runtime` **PASS**: python `/ceph/dwong/r1_prepare_20261025/venv/bin/python3`, versions scikit-learn 1.8.0 / numpy 2.4.4 / scipy 1.17.1 / pandas 3.0.3, `package_list_sha256 a089bbf1…` |
| Checkout / harness | paper `9f8edcc12a313fba89b58c31ead4b6b34982ff72` tracked-clean; harness `6adf3859de66c4814fcf376eed59880fbd8eeaf7` tracked-clean |
| Space | `/tmp` 446,100,024 KiB free, 491,494,385 inodes free; `/ceph` 355,632,910,336 KiB free (~331 TiB), no inode total |
| CPU set | 64 least-busy selection at `2026-11-30T10:08:25Z` (mean 1.39 %, max 1.80 %), 36 node-0 / 28 node-1; retry set **63 CPUs** = that list minus one, 35/28; 16 workers leave 47 CPUs including the 10-CPU reserve (37 spare) |
| Timings | 3 `digits_mlp` + 3 `tabular_mlp` plan-first runs: **max 33.5363 s**, min 0.7222 s, 0 timeouts, 0 changes to the plan's editable `train.py`, six finite `val_score`s |
| Extra timings | 2048 config `7ba6…` **1.9362 s**; 4096 config `a3a3…` **2.9560 s**; same method, seed 10900010, outside the attempt tree |
| Worker count | **16** can stay; 63-CPU set and 18× margin justify it; no 16-way concurrent run was made |

The deepthought2 runtime bytes are unchanged, so the note's `runtime_sha256` can stay `fdf2fbf3…`; the host move and
the reviewed host/affinity/thread checks still change the code pin, so the note must be re-rendered and re-signed.
Values handed to `local/20261130-15`: runtime `fdf2fbf3…`, workers 16, 63-CPU set, four thread caps, `/tmp`/`/ceph`
space, and the timing table. Local's note draft currently has `TODO_COMPUTE_20261130_12` for `runtime_sha256` and
`workers`; these values fill it. The retry note draft is on `origin/local-20261130-15-paperc-a-dt2-fix` @
`fdf0d1c25d74d9c34607acac81a3445f29d8046d` (not yet a launch row).

## G.5 `mlgym_fmnist` — `audits-wave1` running

| Field | Snapshot ~`11:25Z` |
|---|---|
| Job | `audits-wave1`, attempt `…/mlgym_fmnist/audits-wave1/chunk-0/attempt-1`; tmux `g5-a1-mlgym-fmnist-audits1-20261130`; wrapper 2978481, runner 2978492, `audit_g5` 2978816 |
| Progress | **540 / 580** rows; no STOP/divergence marker; no `NODE_EXIT` yet |
| Host / card | TASL-2, CPUs 0–7, `GPU-4d623e76-7587-ee15-a633-46f60d220d94`; only our audit process (694 MiB) |
| Next on `NODE_EXIT=0` | `wave-checks --node mlgym_fmnist --wave 1`, then `campaigns-wave2`, `audits-wave2`, wave-2 checks, `seal-node`, then `mlgym_breakout_minatar` |

One GPU lease at a time; no action before `NODE_EXIT`.

## `compute/20261129-22` — D.3a a02 monitoring (27/49)

The reviewed `compute/20261130-09` analysis script (sha256 `426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f`,
reused verbatim) over finalized chunk `summary.json` and per-campaign `runs.jsonl`:

| Field | Value |
|---|---|
| Chunks / campaigns | **27 / 49** finalized; 486 / 882 campaigns |
| Charged runs | 9,572; failures 1,029 (1,012 `invalid_config` + 17 `runtime_error`); **10.7501 %** vs the 18.53 % STOP |
| By node | `digits_mlp` 0/2,484; `openml_breast_w` 439/2,484 (17.673 %, basis 24.44 %); `openml_climate` 298/2,480 (12.016 %, basis 23.33 %); `openml_credit_approval` 292/2,124 (13.748 %, basis 19.72 %) |
| GPU-hours | **15.5329** = 45.96 % of the 33.8 projection and 11.09 % of the 140 threshold |
| Projections to 49/49 | P1 **10.094 %**, P2 **10.217 %**, P3 **10.750 %**; none crosses 18.53 % |
| Current | chunk 28 `LADDER__openml_credit_approval__r0` started `10:02:35Z`; 11/18 campaigns; driver 2016823, `llama-server` 2017115, chunk process 2916878; endpoint `{"status":"ok"}`; card 7 `GPU-3719bd35…` 21,684 MiB |

No STOP rule fired. The rate fell from 11.175 % at 24/49 to 10.750 % at 27/49 (the credit-approval chunk order).

## Paper C (b) and the (a) relaunch

- **(a) relaunch** is blocked on the coordinator: `local/20261130-15` is preparing the deepthought2 runner/note
  from the `-12` values; after the re-rendered note and `R1-PAPERC-MEASURE-A-RELAUNCH` are published, Compute
  relaunches attempt `…-a02` on deepthought2 with a fresh attempt tree, the 63-CPU set and the thread caps.
- **(b)** is blocked on the registry extension: `paperC/seeds/registry_v1.json` on `main` is still
  `15ed0260952ace21c635c4c06dadbbe3bf41c8a4a557f9cce30f8842c495f0f9`; the reviewed extension branch
  `local-20261130-14-paperc-registry-extension` has the signed `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733`.
  No (b) launch is possible before that registry is published; no (b) job was started.

## Checks and scope

- No repository code changed, so no `r1/tests` suite applies.
- `-11`: 28/28 seal hashes; 133/133 journals parse; live/sealed `out` tree digests equal; scratch source/copy tree
  digests equal; `SEAL_STATUS`/`STOP`/`SHA256SUMS` hashes above; no sealed file newer than the seal; no survivor.
- `-12`: `RUNTIME.json` byte-identical to the signed runtime; pinned `worker_runtime` PASS; six plan-first timings
  and two extra timings, all rc 0, no timeouts, no config changes.
- No label, test or evaluation partition was read. The `digits_mlp` benchmark computes its internal test score;
  only the validation metric is printed/journaled. The Paper B B.2 label/evaluation partitions stayed sealed.
- R1-CARD-SHARE, R1-NO-TIMEOUT and R1-STEP-ORDER are acknowledged. G.5 holds the TASL-2 lease and CPUs 0–7; D.3a
  holds Ada card 7; no foreign process was touched; no request was widened; no wall-clock or calendar rule decided
  anything.

## What happens next / blocked / idle

1. **Coordinator:** merge/review `compute-20261130-11` and `-12` and their review branches; publish the re-rendered
   Paper C (a) note and `R1-PAPERC-MEASURE-A-RELAUNCH`; route the `-12` values to `local/20261130-15`.
2. **Compute next:** on publication, `compute/20261130-12` item 3 relaunches (a) `…-a02` on deepthought2; the intent
   and submitted records will use a stable key such as `paperc-measure-a-20261130-a02`. If G.5 `audits-wave1` reaches
   `NODE_EXIT=0`, run the wave-1 checks and `campaigns-wave2`; otherwise keep watching. Continue D.3a monitoring.
3. **Blocked:** (a) relaunch on the coordinator's publication; (b) on the registry extension and its own launch row;
   G.5 on the running audit; D.3a on the running chunk. Nothing else is idle-runnable in the 11:00 compute queue.

**Decided alone:** preserved the volatile `/tmp` scratch by a read-only copy (source untouched); selected the
63-CPU set from the measured least-busy 64; reused the reviewed `-09` analysis script read-only; ran the six
plan-first and two extra timings as label-free engineering work outside the attempt tree. No signed condition,
request, seed, assertion or sealed file was changed.

## Required hashes

| Item | sha256 |
|---|---|
| Signed note `paperc_measure_a_20261127.md` | `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694` |
| Plan / runtime | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` / `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |
| `SEAL_STATUS.json` / `out/STOP.json` | `11647d8269e66a31a8ba50dc18f1065b213caaf0689b229e520f8c1f0477c863` / `3a1a6e5819ccc4dc9283a4d9ae35ce95d06f4eb7de914d3f366680f2038f325f` |
| `SHA256SUMS.txt` / `run.log` | `f42e63afa4ac8b1088e47145a41aa2ecdd6b9ba23675fa3443046918e4da3b76` / `60a27f057e2d4f5479c838d3d88d96c8687627717ae899d2ed9d1b2079e08ff7` |
| Sealed `out` tree / scratch tree | `4aa5cc8c2475c624f27ca30669ee1ccfc90e597eac7c4324bc6bebc05efce258` / `423c8141178c295c64048efc28df5b8d5daf61ca75f47d13d8552c0f1fd07f01` |
| Wrapper `run_measure_a.sh` | `141ec7d5fe641a98d57cd6f6adaeae0a8a10b94fd85bcc58af923fc999adde83` |
| `-11` deliverable / review branch | `15c4681580ee49ceb5925e7cde7a848fbbe78ae6` / `99614a15ad80aef57621d1e52c38f26d1308c8ac` |
| `-12` deliverable / review branch | `13aadb0293ab46db86e3331ec54af9d0a22b62b0` / `5254b807e76991c746e4069dc04e4e88f7231646` |

Publication to `main` belongs to the coordinator.
