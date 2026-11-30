# Independent review — Paper C measurement (a) STOP record

Deliverable-Tip: cc8e8f2b70cece2e57f78b15a4aafa01af577486
Review-Branch: compute-20261130-11-paperc-a-stop-review
Task: `compute/20261130-11` — verify the seal and scene, check that the
coordinator's SIGTERM did not affect them, record the STOP, diagnose thread
oversubscription versus the 600 s worker limit, and propose the minimal fix and
whether the signed note must be re-rendered/re-signed. No relaunch.
Reviewer: independent subagent (did not write the record), 30 Nov 2026.

Scope: read-only. No job, audit, relaunch, push or remote write. I inspected the
record, its captures and `commands.sh`; the signed note, PLAN rows and the pinned
code; the launch record; the seal, live `out`, scratch and the signed venv on
`deepthought`; and `deepthought2`. I re-hashed the sealed files and the documented
tree digests independently of the record's own captures.

## Verified independently

| Check | Evidence | Result |
|---|---|---|
| Deliverable tip / base | `git rev-parse HEAD`, `git diff --stat 1746c12a61e9e03b82af3473646bcfd5290830c3..HEAD` | tip `cc8e8f2b70cece2e57f78b15a4aafa01af577486`; the diff is only the 10 report files (RECORD, commands, 8 captures) |
| Signed note | `sha256sum docs/r1/authorizations/paperc_measure_a_20261127.md`; note key block; PLAN row `R1-PAPERC-MEASURE-A-LAUNCH` | `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694` (match); the PLAN row contains that exact sha; key block binds `paper_commit 9f8edcc1…`, plan `3638543c…`, runtime `fdf2fbf3…`, `workers: 16` |
| Joint binding review | `sha256sum docs/r1/reviews/PAPERC_MEASURE_JOINT_BINDING_REVIEW_20261130.md` | `7acd61c221eb77c54e798963e2ac301bf92eeee82c680961f5fe974354606bd0` (match); contains `Code-Commit: 9f8edcc12a313fba89b58c31ead4b6b34982ff72` and `Verdict: ACCEPTED` |
| Code pin | `git cat-file -t 9f8edcc12a313fba89b58c31ead4b6b34982ff72`; `git show 9f8edcc1:r1/c3/audit.py` | commit exists; `audit.py:313` is `worker = worker_type(..., timeout_seconds=600)`; the `run()` guard at `paperC/src/paperc/incumbent_audits.py:216-218` checks hostname `deepthought` and `len(sched_getaffinity) >= workers + 10` |
| 600 s rule | `canon/PAPER_B_PLAN.md` §5 lines 120-121 | T0 600 s is a run budget, not a wall-clock limit; it decides only on an attempt that had its card to itself |
| 9.486 s reference | `docs/r1/authorizations/c3_t1_labels_20261128.md` S14; `docs/r1/proposals/T1_G5_AUTHORIZATION_DRAFT_20261120.md` | 9.486 s is the G.5 TASL-2 houseprice CPU-set check budget (census × 1.25 × 1.5), not this Paper C run |
| Launch record / review | commits `4211152e1d4f782a04036f3dc36faed671a07e43`, `6cca459ac6f4c77cb71bb9a6c6fc9f931ce95052`; `REVIEW.md` | `REVIEW.md` sha256 `e83699a6b116dba9c8e65da2511c5fc1df48698d8998c3469677418c86ad70ed` (match), verdict ACCEPTED; the launch record is the one bound by the note |
| Plan / runtime | `out/plan.json`, `out/runtime.json`; SHA256SUMS | plan `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db`, runtime `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` (match the note and the record) |
| Seal hashes | `cd SEAL && sha256sum -c SHA256SUMS.txt` | 28/28 OK, exit 0; independent `sha256sum` of `SEAL_STATUS.json` `11647d82…`, `run.status` `78a26aaa…`, `run.log` `60a27f05…`, `out/STOP.json` `3a1a6e58…`, `SHA256SUMS.txt` `f42e63af…` all match |
| Seal inventory | 30 files; 28 hashed entries + `SHA256SUMS.txt` + `SEAL_STATUS.json`; `comm` of hashed names vs tree | no hashed entry missing; no unhashed evidence file except the two meta files; `SEAL_STATUS.json` says `files: 28`, `sealed_utc 2026-11-30T09:40:15Z`, `stop_present true`, `summary_present false` |
| Journals | 16 `out/workers/*.jsonl` | 133 complete JSONL rows, 0 parse errors; 130 `success:true` + 3 `success:false`; failures are seeds `10900000` (`600.271`), `10900010` (`600.2773`), `10900010` (`600.3067`), all `run_command timed out after 600s`, `metric:null`, `changed_files:false` |
| Live vs sealed `out` | tree digest over both trees | both `4aa5cc8c2475c624f27ca30669ee1ccfc90e597eac7c4324bc6bebc05efce258`; 19 files each |
| mtimes / SIGTERM | `find … -printf` on the seal; master `/ceph/dwong/paperc_measure_a_20261130/run.log` | last journal `09:40:14.351Z`, STOP `09:40:14.455Z`, run.log `09:40:14.653Z`, run.status `09:40:14.759Z`, SHA256SUMS/SEAL_STATUS `09:40:15.166Z`; no later sealed mtime; the master log (36 bytes longer) has the final `=== SEALED 2026-11-30T09:40:15Z ===` line, so the wrapper reached its last statement |
| No survivor | `ps -u dwong`, `tmux ls` | no `paperc_measure`/`incumbent_audits`/`train.py` process; no tmux server |
| Wrapper | live `/ceph/dwong/paperc_measure_a_20261130/run_measure_a.sh` | sha256 `141ec7d5fe641a98d57cd6f6adaeae0a8a10b94fd85bcc58af923fc999adde83` (match); exports only `PATH`, `AR_HARNESS_ROOT`, `PYTHONDONTWRITEBYTECODE`, `PYTHONPATH`; no `OMP/MKL/OPENBLAS/NUMEXPR` cap, no `taskset`/affinity, no `trap` |
| Thread pools | signed venv `/ceph/dwong/r1_prepare_20261025/venv`, `threadpoolctl` | default NumPy OpenBLAS 40, SciPy OpenBLAS 40, scikit-learn OpenMP 40; with the proposed caps each is 1; `nproc 40` |
| Scratch / preservation | `/tmp/paperc_measure_a_20261130T0925Z-a01`; `/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/scratch-preserved` | source and copy both tree sha256 `423c8141178c295c64048efc28df5b8d5daf61ca75f47d13d8552c0f1fd07f01`; 16 node dirs, 133 trial dirs, 165 files, 66,052 file bytes each; source mtime unchanged |
| deepthought2 | `ssh deepthought2 'hostname; nproc'` | `deepthought2`, 128 logical CPUs |
| Record's hash claims | all nine full sha256 values in RECORD.md; `captures/hashes.txt`; `captures/seal_inventory.txt`; scratch manifest sample | all match the live/sealed files; the manifest's sampled hashes (`6f50a9…`, `d7f2ae24…`, `2941c072…`, `6c935fc9…`) match the preserved copy |

## Findings

**F1 — medium: the preservation copy is at a different path than the record states.**
RECORD.md §2 and §6 say the scratch tree was copied to
`/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01/scratch-preserved`.
That path does not exist: the seal contains 30 files and no `scratch-preserved`
directory. The copy does exist at
`/ceph/dwong/paperc_measure_a/20261130T0925Z-a01/scratch-preserved` (a sibling of
the live `out`), with 16 node dirs, 133 trial dirs, 165 files, 66,052 file bytes and
tree sha256 `423c8141178c295c64048efc28df5b8d5daf61ca75f47d13d8552c0f1fd07f01`,
identical to the untouched `/tmp` source (same digest, source mtime 09:03Z).
The copy itself is acceptable: it is outside the sealed tree, it did not alter the
source or the live/sealed `out` digest, and it is a preservation copy, not a seal
member. The record's path is wrong and must be corrected; as written, a reader
following the record cannot find the copy at the stated path.

**F2 — medium: the contention attribution is direct only for the 1024-hidden-unit config.**
The `560.4 → 4.45 s` series is `16381fb97f80fbd5bf65` (HIDDEN_UNITS=1024) on root
`digits_mlp__s114` (seeds 10900010–10900019); the failed same-config seed is root
`digits_mlp__s104`, seed 10900000. The other two failures are different configs:
`7ba638eec5f3a6a157df` (HIDDEN_UNITS=2048) and `a3a35a8d16eae08ffbe1`
(HIDDEN_UNITS=4096), one row each and no successful replay; their preserved trial
logs only say `Command 'python3 train.py' timed out after 600 seconds`. The
host-load evidence (load 133 on 40 CPUs, 650–900 % CPU per `train.py`, 40-thread
default pools) makes contention the likely systemic cause and the retry with caps
the right next step, but the record's unqualified “the failed replays are therefore
infrastructure/contention failures” is stronger than the sealed timing evidence for
the 2048/4096 configs. Qualify it, and let the `compute/20261130-12` single-thread
attestation measure those two configs rather than assuming it.

**F3 — medium: the proposed CPU set is 64 cores, while R1-PAPERC-A-DT2 says “fewer than 64”.**
RECORD.md §5 proposes `0-63` (64 of 128 CPUs) and §9 repeats “≤64-CPU set”. The
same PLAN row also says “a CPU set of at most 64 cores”, so the row is internally
inconsistent, but the explicit phrase is “uses **fewer than 64** of its 128 cores”,
and the author's words were “less than half cores”. `0-63` satisfies “at most 64”
but not “fewer than 64”. Use ≤63 (for example `0-62`) or obtain a clarification of
the row before the retry. The thread caps, the deepthought2 host change, the
16-worker count and the unchanged 600 s budget are otherwise compliant with
R1-PAPERC-A-DT2.

**F4 — low: the SIGTERM table mislabels the last journal as “the third timeout”.**
RECORD.md §3 gives the 09:40:14.351Z last worker-journal write as
`digits_mlp-10900010-16381fb97f80fbd5bf65.jsonl`, “the third timeout”. That journal
holds the 10 successful 1024-config rows (last wall 4.4495 s); it is not a timeout.
The third timeout journal is
`digits_mlp-10900010-a3a35a8d16eae08ffbe1.jsonl`, written 09:13:38.786Z. The last
write is correctly the 16381 success journal; only the parenthetical is wrong. The
SIGTERM conclusion (no alteration of the sealed scene) is unaffected.

**F5 — low: “No label, test or evaluation partition was read” is overbroad.**
The frozen `digits_mlp/benchmark.py` builds train/val/test splits and computes
`test_score` from the digits test split, so the benchmark reads the test labels;
`train.py` prints only `val_score` and `train_loss`, and the journals carry only the
validation `metric`. The note's sealed-partition clause is about the Paper B B.2
label/evaluation partitions, which were not read. Reword to “no Paper B B.2
label/test partition was read; the digits benchmark computes its internal test
score but emits only validation metrics”.

**F6 — low: “the runner with the host/affinity/thread checks” is imprecise for the current pin.**
At `9f8edcc1`, `run()` has the hostname and affinity checks
(`incumbent_audits.py:216-218`) but no thread check; the thread check is part of
the proposed change. The conclusion — the code pin changes and the note must be
re-rendered and re-signed — is still correct.

## Limits of this review

- The load 133 / 650–900 % CPU per `train.py` figures are the coordinator's
  observations (task card and the 10:45 STOP record), not sealed evidence. The
  sealed timings, the 40-thread default probe and the wrapper's missing caps
  corroborate them, but I could not reconstruct the instantaneous load.
- The 2048/4096 single-thread timings do not exist yet; the record itself says the
  `compute/20261130-12` attestation will record them.
- “No other user's process was touched / no other user's file was read or written”
  and the “co-tenants slowed for about 20 minutes” statement are coordinator
  assertions. The sealed scene and the user-scoped SIGTERM are consistent with
  them, but they are not independently reconstructible from the seal.
- The exact SIGTERM delivery time is not in the seal; the chronology is inferred
  from the sealed mtimes and the master `run.log`'s final `=== SEALED` line.
- The seal's `captures/seal_inventory.txt` lists the 28 hashed entries plus
  `SEAL_STATUS.json` but not `SHA256SUMS.txt` (the checksum file cannot hash
  itself); the record's “30 files” count is correct, but the inventory alone does
  not display all 30 entries.

## Conclusion

The seal and scene are complete and unaffected by the SIGTERM: 28/28 hashes verify,
the live and sealed `out` trees are byte-identical, all 16 journals parse (133 rows,
3 failures), `out/summary.json` is correctly absent on STOP, no run process or tmux
session survives, and the master log shows the wrapper reached its final `SEALED`
statement. The 600 s limit is the pinned T0 worker budget (`audit.py:313`), not an
operator wall-clock cap; the 9.486 s reference is the G.5 S14 houseprice CPU-set
check, not this run. The thread-pool defaults (40/40/40), the wrapper's missing
caps, the load evidence and the 1024-config 560.4 → 4.45 s series support thread
oversubscription as the overall cause, subject to F2's qualification for the
2048/4096 configs. The proposed fix (thread caps, deepthought2, a CPU set of the
required size, the host/affinity/thread guard change and a re-attested runtime) is
the right shape, and the record correctly says the host/code-pin/runtime bindings
require a re-rendered and re-signed note; nothing is a relaxation of the STOP or an
unauthorized change, except the 64-vs-<64 CPU-set detail in F3. The defects above
are correctable and do not invalidate the STOP or the sealed evidence.

Verdict: ACCEPTED WITH MINORS
