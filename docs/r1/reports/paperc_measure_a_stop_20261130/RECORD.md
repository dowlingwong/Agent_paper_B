# Paper C measurement (a) STOP — seal verification, cause and fix proposal — `compute/20261130-11`

**Task:** `compute/20261130-11` (seal check, STOP record, diagnosis, minimal fix; **no relaunch**).
**Base:** `origin/main` `1746c12a61e9e03b82af3473646bcfd5290830c3` (published).
**Deliverable branch:** `compute-20261130-11-paperc-a-stop`.
**Priority:** first (the card is marked "Priority: first").

**Result: the STOP is verified and the seal is complete.** The three failed `digits_mlp` seed replays exhausted the
fixed **600 s T0 worker budget** under **BLAS/OpenMP thread oversubscription**: 16 worker processes, each with the
default 40-thread OpenBLAS/OpenMP pools, on a 40-CPU host. One failed config (1024 hidden units) ran its final three
seeds in **4.45–4.47 s** once the other workers had drained; the other two failed configs take **1.94 s and 2.96 s**
single-threaded on deepthought2. The 600 s budget is the T0 protocol budget, not an
operator wall-clock limit; the STOP is therefore correct under the signed note, and the failed replays are a
resource-contention failure, not an outcome of the task. **No relaunch, no assertion relaxed, no request widened,
no seed or pin changed.**

## 1. Bound run and scene

| Item | Value |
|---|---|
| Signed note | `docs/r1/authorizations/paperc_measure_a_20261127.md` sha256 `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694`; PLAN row `R1-PAPERC-MEASURE-A-LAUNCH` contains that exact sha |
| Launch record | `compute-20261130-10-paperc-a-launch` @ `4211152e1d4f782a04036f3dc36faed671a07e43`; independent review r2 `6cca459ac6f4c77cb71bb9a6c6fc9f931ce95052` (`REVIEW.md` sha256 `e83699a6b116dba9c8e65da2511c5fc1df48698d8998c3469677418c86ad70ed`, ACCEPTED) |
| Code pin | `9f8edcc12a313fba89b58c31ead4b6b34982ff72` |
| Plan / runtime | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` / `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |
| Published checkout | `cf4ed93bd8f88d50734a1b7564c22ec45c8a9e47` |
| Host | deepthought, 40 logical CPUs; dispatch load `0.75` (host record) |
| Workers | 16 (`workers: 16` in the note) |
| Attempt | `20261130T0925Z-a01`; run `09:03:30Z` → `09:40:14Z` (36 m 44 s) |
| Seal | `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01` |

The signed STOP rule is: *"A missing input, failed replay, mismatched pin, invalid seed result or incomplete audit
requires STOP and preservation of the scene."* The runner raised on a failed replay and wrote `out/STOP.json`; the
wrapper copied and hashed the scene. That treatment is correct.

## 2. Seal verification (complete)

`SEAL_STATUS.json` (sha256 `11647d8269e66a31a8ba50dc18f1065b213caaf0689b229e520f8c1f0477c863`):

```json
{"attempt": "20261130T0925Z-a01", "exit_code": 1, "files": 28, "sealed_utc": "2026-11-30T09:40:15Z",
 "stop_present": true, "stop_sha256": "3a1a6e5819ccc4dc9283a4d9ae35ce95d06f4eb7de914d3f366680f2038f325f",
 "summary_present": false, "summary_sha256": null}
```

| Check | Result |
|---|---|
| `sha256sum -c SHA256SUMS.txt` | **28 / 28 OK**, exit 0 (`captures/seal_verify.txt`) |
| Files in seal | 30: 28 hashed entries + `SHA256SUMS.txt` + `SEAL_STATUS.json`; no hashed entry missing on disk and no unhashed evidence file except those two meta files (`captures/seal_inventory.txt`) |
| Seal copy vs live `out` | tree sha256 **`4aa5cc8c2475c624f27ca30669ee1ccfc90e597eac7c4324bc6bebc05efce258`** in both (`captures/journal_analysis.txt`) |
| `out/STOP.json` | present, sha256 `3a1a6e5819ccc4dc9283a4d9ae35ce95d06f4eb7de914d3f366680f2038f325f` |
| `out/summary.json` | **absent by design** on STOP (`summary_present: false`); no summary can exist before a complete audit |
| Per-worker journals | 16 files, **133 complete JSONL rows**, 0 JSON parse errors; 130 success + 3 failure (`captures/journal_analysis.txt`) |
| `run.log` | sha256 `60a27f057e2d4f5479c838d3d88d96c8687627717ae899d2ed9d1b2079e08ff7`; ends with the runner traceback and `=== RUN END rc=1 2026-11-30T09:40:14Z ===` |
| `run.status` | `rc=1 end_utc=2026-11-30T09:40:14Z` |
| `preflight/` | `host_record.txt`, `input_sha256.txt`, `launch.txt`, `plan_counts.txt`, `worker_runtime.txt`; all hashed and OK |

**What the seal covers:** the plan and runtime attestation (`plan.json`, `runtime.json` and their copies under
`out/`), `out/STOP.json`, all 16 per-worker journals, `run.log`, `run.status`, the five preflight captures, and
`SEAL_STATUS.json`/`SHA256SUMS.txt`. **Nothing the note asks for is missing.** The only absent item is
`out/summary.json`, which is correctly absent on a STOP.

**Outside the seal, and preserved separately.** The wrapper's scratch tree (`/tmp/paperc_measure_a_20261130T0925Z-a01`)
is not copied into the seal by the wrapper. It survives with 16 node directories, 133 preserved trial directories and
165 files (66,052 bytes; tree sha256 `423c8141178c295c64048efc28df5b8d5daf61ca75f47d13d8552c0f1fd07f01`). I copied it
read-only to the stable path `/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/scratch-preserved` (the live-output
sibling, **not** under the sealed tree `/ceph/srv/dwong/paperb/...`) and verified the tree sha256 is identical; the source `/tmp` tree is untouched. This is a preservation copy, not part of the seal;
the manifest is `captures/scratch_manifest.txt`. **Recommendation for the retry:** include the scratch tree in the
wrapper's seal so the volatile `/tmp` scene is not the only copy.

## 3. Effect of the coordinator's SIGTERM (none on the sealed scene)

The coordinator's 10:45 STOP record says it sent SIGTERM to the run's remaining processes at about 09:40Z, after the
runner had already raised. The three timeout records were written at 09:13:38, about 26 minutes before the STOP and the SIGTERM; the runner kept
the already-started batch running (the runbook's one-batch allowance) and then completed its own STOP path. The sealed
evidence is consistent with that and shows no truncation:

| Time (UTC) | Event |
|---|---|
| 09:13:38.739–.786 | the three timeout failure rows were written: `7ba6…` 09:13:38.739, `10900000-16381…` 09:13:38.750, `a3a3…` 09:13:38.786 |
| 09:40:14.351 | last worker journal write (`digits_mlp-10900010-16381fb9…jsonl`; its 10 successful 1024-config rows, not a timeout) |
| 09:40:14.455 | `out/STOP.json` written |
| 09:40:14.653 | `run.log` last write (normal traceback + `RUN END`) |
| 09:40:14.759 | `run.status` written |
| 09:40:15.166 | `SHA256SUMS.txt` and `SEAL_STATUS.json` written; **no sealed file has a later mtime** |

- The wrapper has no SIGTERM trap; if it had been killed before the seal, `run.status`/`SEAL_STATUS.json`/
  `SHA256SUMS.txt` or the copied `out/` would be missing or short. They are all present and 28/28 hashes verify.
- The journal rows are complete JSON objects, including the three failure records with `wall_seconds` 600.2710,
  600.2773 and 600.3067; no line is truncated.
- The live `out` tree and the sealed `out` tree are byte-identical (tree sha256 above).
- No `paperc_measure`/`incumbent_audits`/`train.py` process survives, and the tmux session is gone.

The only processes the SIGTERM could have reached were the in-flight worker children of the already-failed batch;
their results are not needed: the parent had already recorded the three timeouts and written `STOP.json`. **The
SIGTERM did not alter the sealed scene.**

## 4. Diagnosis

### 4.1 The 600 s budget is the T0 protocol budget

The timeout text comes from the pinned audit code, not from the operator:

```
r1/c3/audit.py:313 (9f8edcc1):
    worker = worker_type(node_root=node_dir, artifact_dir=work / "art", timeout_seconds=600)
```

`PAPER_B_PLAN.md` §5 states the rule: *"The run budget of a proposal (T1: 3 × the slowest census record; T0: 600 s)
stays part of the task, and it decides only on an attempt that had its card to itself."* This is a T0 run budget, not
a wall-clock limit on the check. The **9.486 s** figure the card mentions is the T1/G.5 houseprice audit-chunk budget
(S14 of the G.5 note), not this run. The note's 4,960-seed / ~24-minute sizing is a total projection, not a per-run
limit. The 600 s cap itself is not defective.

### 4.2 The cause is thread oversubscription, not the task

- The launch wrapper sets `PATH`, `AR_HARNESS_ROOT`, `PYTHONDONTWRITEBYTECODE` and `PYTHONPATH` only. It sets **no**
  `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `OPENBLAS_NUM_THREADS` or `NUMEXPR_NUM_THREADS` (`captures/journal_analysis.txt`).
- In the exact signed venv, the default pools are **40 threads each**: NumPy OpenBLAS 40, SciPy OpenBLAS 40,
  scikit-learn OpenMP 40 (`captures/threadpool_default_and_capped.txt`). With 16 workers that is up to 640 thread
  requests on 40 logical CPUs. With the proposed caps, all three pools report **1** thread.
- The coordinator observed load **133 on 40 CPUs** and 650–900 % CPU per `train.py` (10:45 STOP record). That is
  consistent with 16 processes each using several BLAS/OpenMP threads.
- The sealed timings prove contention directly for the 1024-unit config `16381fb97f80fbd5bf65`: on one root it
  produced, in seed order, **560.4, 411.5, 333.2, 372.5, 194.1, 205.5, 99.9, 4.47, 4.45, 4.46 s** as the other
  workers drained. The speed-up from 560.4 s to 4.45 s is **126×**; against the 600 s cap it is **135×**. A task that
  needs 4.45 s on an available core did not need more than 600 s of work; it did not get a core.
- The other two failures, `7ba638eec5f3a6a157df` (2048 units) and `a3a35a8d16eae08ffbe1` (4096 units), have one row
  each and no same-config replay in the sealed journals. The `compute/20261130-12` extra timing measured those exact
  configurations single-threaded on deepthought2 at **1.9362 s** and **2.9560 s** (same plan `train.py`, seed
  10900010, one thread, `taskset`, outside the attempt tree). Their 600 s walls therefore cannot be task time either;
  they are the same contention mechanism, and the retry's thread caps are the right correction.
- Successful walls: n = 130, min 4.4495 s, median 13.0369 s, p75 141.77 s, max 560.395 s. The distribution is
  bimodal under the load, not a property of the workload.

The failed replays are therefore **infrastructure/contention failures**, not a failed proposal and not a
determinism or evidence-validity STOP. The STOP itself is still correct: the note says a failed replay requires STOP,
and the runner did that. The retry conditions are the author's R1-PAPERC-A-DT2 decision, not a relaxation of the
note.

**Co-tenant impact.** The run held 16 worker processes for 36 m 44 s and drove the host load far above its 40 CPUs;
the coordinator recorded co-tenants slowed for about 20 minutes. No other user's process was touched, and no other
user's file was read or written. The 15-minute load average still read 25.83 at 10:02Z, 22 minutes after the run.

## 5. Minimal fix and what it changes

**The minimal necessary fix is a thread cap per worker, not fewer workers alone.** Reducing the worker count while
leaving each worker with 40-thread BLAS/OpenMP pools still oversubscribes 40 CPUs (for example 8 workers × several
effective threads). The compliant retry under R1-PAPERC-A-DT2 is:

1. Set `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1` and `NUMEXPR_NUM_THREADS=1` in the worker
   environment (runner or wrapper), so each `train.py` uses one thread.
2. Run on deepthought2, pinned to an explicit CPU set of **63 logical CPUs** (the 64-CPU least-busy selection minus
   CPU 86, which the later sample found at 81.7 %). This satisfies both readings of R1-PAPERC-A-DT2: 63 is fewer than
   64 and at most 64. With 16 workers, 16 + 10 = 26 ≤ 63, so the 10-CPU reserve is inside the set.
3. Keep the 600 s T0 protocol budget unchanged; on a dedicated core the measured runs are far inside it. The
   `compute/20261130-12` attestation recorded six single-thread runs with max **33.5363 s**, and the two other failed
   configs at **1.9362 s** and **2.9560 s**.
4. Update the run guard, which currently requires `socket.gethostname().split(".")[0] == "deepthought"` and
   `len(os.sched_getaffinity(0)) >= workers + 10` (`paperC/src/paperc/incumbent_audits.py`, `run`), and re-attest
   the runtime on deepthought2.

**What this changes in the signed note:** the note binds the **host** ("Run on deepthought CPUs"), the code pin
(`paper_commit`; the current pin has the host and affinity checks but **not** a thread check, and the reviewed retry
adds the thread check), and the **`runtime_sha256`**/worker count. Moving
to deepthought2 and adding the host/affinity/thread checks changes the code pin, and the deepthought2 runtime
attestation changes or at least re-certifies `runtime_sha256`; therefore the note must be **re-rendered and
re-signed** under R1-PAPERC-A-DT2. The **plan** (roots, edges, seeds, 16 workers) need not change, and no seed,
input, cache or assertion changes. If the worker count is kept at 16, that binding is unchanged; if the reviewed unit
chooses a different count, the note changes with it.

**Not proposed:** raising or removing the 600 s budget (it is the T0 task budget, not the cause), changing the
audit code's validation, re-running into the same attempt tree, or editing the sealed scene.

## 6. What was not done

- No relaunch, no new attempt, no resume.
- No change to the signed note, plan, runtime, seeds, request, worker count, code, or assertions.
- No file in the sealed tree was modified; the only write outside it is the preservation copy of the scratch tree.
- No Paper B B.2 label, test or evaluation partition was read. The node's own `digits_mlp` benchmark builds an
  internal digits train/val/test split and computes a test score; the worker prints and journals only the validation
  `val_score`, and no such value is used here as evidence. The failed records carry no metric; the successful records
  are validation metrics only from the already-authorized run.

## 7. Checks

- `sha256sum -c SHA256SUMS.txt`: 28/28 OK.
- All 16 journals parse as JSONL; 133 rows; 3 failures as recorded.
- Live `out` and sealed `out` tree digests equal.
- Scratch tree digest equal before/after the preservation copy.
- Threadpool probe: default 40 / capped 1 for NumPy, SciPy and scikit-learn pools.
- No repository code changed, so no `r1/tests` suite applies. The review checks the bindings, seal, remote state,
  diagnosis and fix proposal.

## 8. Review

**ACCEPTED.** Independent review branch `compute-20261130-11-paperc-a-stop-review` @
`99614a15ad80aef57621d1e52c38f26d1308c8ac`. The first review at `cc8e8f2b7` was ACCEPTED WITH MINORS
(F1–F6); the re-check at `7db55ea7` is ACCEPTED, with F1–F6 closed. `REVIEW.md` sha256
`dac5a4398ed4bc471cbe29353cfe0899e116b6f293717f09bdbffa2fb009550b`; re-check
`PAPERC_MEASURE_A_STOP_REVIEW_RECHECK_20261130.md` sha256
`bec108ada5be2f8cfe63afca22ac189b7c5b916f33cc30526a75b2ca39663ac0`. This §8 is a docs-only addition after the
re-check; the evidence content reviewed is `7db55ea7`.

## 9. What happens next

1. The coordinator routes R1-PAPERC-A-DT2 to `local/20261130-15` (runner host/worker/affinity/thread checks and the
   re-rendered note) and `compute/20261130-12` (deepthought2 runtime attestation and timing).
2. After the coordinator publishes the re-rendered note and `R1-PAPERC-MEASURE-A-RELAUNCH`, Compute relaunches (a)
   on deepthought2 with a fresh `…-a02` attempt, the 63-CPU set and the thread caps, watching load and Paper B
   priority.
3. Paper C (b) is unaffected and still waits on its registry extension (R1-PAPERC-MEASURE-B-LAUNCH). Its single-root
   workers on deepthought need the **same four thread caps**: one `train.py` at a time still opens the default
   multi-thread BLAS/OpenMP pools, so an uncapped (b) would repeat the contention at a smaller scale. The (b) launch
   note's worker environment must set the caps; no (b) job was launched here.
4. G.5 and D.3a continue; this STOP does not touch them.
