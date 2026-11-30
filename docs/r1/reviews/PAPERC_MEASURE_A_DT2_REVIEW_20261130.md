# Independent review — Paper C (a) deepthought2 runtime/timing (`compute/20261130-12`, items 1–2)

**Deliverable-Tip:** `82a607f3648027107215b3b1adf2f5f3cec38511` (`compute-20261130-12-paperc-a-dt2-runtime`)
**Base:** `origin/main` `1746c12a61e9e03b82af3473646bcfd5290830c3` (the tip's parent; base is an ancestor)
**Task:** `compute/20261130-12` items 1–2 — attest the runtime on deepthought2 with one-thread caps,
time three single-thread `digits_mlp` and three `tabular_mlp` plan jobs, hand the values to
`local/20261130-15`. Item 3 (relaunch after `R1-PAPERC-MEASURE-A-RELAUNCH`) is explicitly not done.
**Reviewer:** independent subagent `review-dt2-12`; I did not write the record or any capture. I
worked read-only on deepthought2 (`ls`, `cat`, `sha256sum`, `diff -q`, `find`, `stat`, `git status`,
`git rev-parse`, `sha256sum -c`, `lscpu`) and modified only this review branch by adding this file.

**Assessment:** the substantive attestation is correct — the runtime bytes are the signed runtime,
the six timings reproduce the record, and the sealed scene is untouched — but the deliverable is
materially incomplete: the record's primary timing capture, `captures/timing.out`, is not in the
commit (it is ignored by `.gitignore` line 4, `*.out`). The live file exists and matches the record
exactly; this is a packaging defect, not a wrong result.

## What I inspected

- The deliverable diff (`git diff --name-status 1746c12a6 82a607f36`): exactly ten added files under
  `docs/r1/reports/paperc_measure_a_dt2_20261130/`, nothing else.
- `RECORD.md`, `commands.sh`, `captures/{RUNTIME.json,attest_timing.py,build_runtime.py,
  build.stderr,runtime_identity.txt,timing.err,worker_runtime_check.json,worker_runtime_check.err}`,
  and their hashes; `git check-ignore` for the cited raw timing file.
- The live attestation directory
  `/ceph/dwong/paperc_measure_a_20261130/dt2_attest_20261130/` on deepthought2, including
  `RUNTIME.json`, `build.stderr`, `worker_runtime_check.json`, `attest_timing.py`, `timing.out`,
  `runtime_identity.txt`, and the sealed attempt.
- The sealed plan `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01/plan.json` (read-only):
  roots, first roots, start configurations, first three audit seeds, and the plan `train.py` bytes.
- The paper checkout `9f8edcc1…`, the Sweep 1 harness `6adf3859…`, the signed note, the PLAN rows
  `R1-PAPERC-MEASURE-A-LAUNCH` and `R1-PAPERC-A-DT2`, and the runner's current host guard.
- The sealed scene (`SEAL_STATUS.json`, `SHA256SUMS.txt`, `out/STOP.json`) against the hashes in
  `compute/20261130-11`'s published stop record, plus `sha256sum -c` and an mtime scan.
- `/tmp/paperc_dt2_timing_20261130T1110Z` and the NUMA/CPU topology.

## Bindings and hash accuracy (spot-checked every sha256 claim)

| Claim in `RECORD.md` | Independently checked | Result |
|---|---|---|
| Base `1746c12a61e9e03b82af3473646bcfd5290830c3` | `git rev-parse origin/main`; ancestor of the tip | match |
| Signed note sha256 `f812aa611e67f6e4200fbaabf1375706235dffc34501bd7b9794d9d1e09a1694` | `sha256sum docs/r1/authorizations/paperc_measure_a_20261127.md`; PLAN row `R1-PAPERC-MEASURE-A-LAUNCH` contains it | match |
| Plan sha256 `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` | `sha256sum` of the sealed `plan.json` | match |
| Signed runtime sha256 `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` | `sha256sum` of committed `captures/RUNTIME.json` and of the live `RUNTIME.json`; `diff -q` vs sealed `runtime.json` | match; byte-identical |
| Builder `build_runtime.py` `b7232abde4c8a8b8c2424a4dad1e1f235a6901c912ea602944119004a68ee5be` | committed capture = live file = `origin/main`'s published builder | match |
| `package_list_sha256 a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3` | `RUNTIME.json` and `worker_runtime_check.json` | match |
| Cache tree digests `05cf63a2…` (credit), `1079cb09…` (ionosphere) | `build_runtime.py` constants match the e1/B.2 record; builder enforces them | match |
| Paper checkout `9f8edcc12a313fba89b58c31ead4b6b34982ff72`, clean | live `git rev-parse HEAD`, `git status --porcelain` (empty) | match |
| Harness `6adf3859de66c4814fcf376eed59880fbd8eeaf7` | live `git rev-parse HEAD`; tracked status (`--untracked-files=no`) empty | match; tracked-clean only (see F7) |
| `RUNTIME.json` byte-identical to `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01/runtime.json` | `diff -q` = identical; both sha256 `fdf2fbf3…` | match |
| Pinned `r1.c3.audit.worker_runtime` PASS, exit 0, expected fields | `worker_runtime_check.json` has `worker_python`/realpath/prefix/`base_prefix`/four versions/`a089bbf1…`; `.err` empty | result fields match the function's checks |

The deliverable's committed capture hashes equal the live files (I re-hashed both sides):
`attest_timing.py 41dd890e…`, `build_runtime.py b7232abd…`, `build.stderr a241837c…`,
`runtime_identity.txt ebb5c97b…`, `RUNTIME.json fdf2fbf3…`,
`worker_runtime_check.json 4aaf2b87…`, `timing.err`/`worker_runtime_check.err` empty
(`e3b0c442…`). `RECORD.md` is `830fcce1…` in the commit.

## Runtime attestation

- The builder ran on deepthought2 with the signed venv first on `PATH`; `build.stderr` records
  `worker_command_python=/ceph/dwong/r1_prepare_20261025/venv/bin/python3` and realpath
  `…/cpython-3.13.15-linux-x86_64-gnu/bin/python3.13`. The builder refuses a non-venv/unexpected
  interpreter and refuses a cache-tree digest mismatch; its constants are the e1/B.2 digests.
- `RUNTIME.json`'s `expected_worker` is the pinned worker (version set sklearn 1.8.0 / numpy 2.4.4 /
  scipy 1.17.1 / pandas 3.0.3; prefix and package-list hash `a089bbf1…`); `free_cpu_floor` is 10;
  the two cache entries carry the complete per-file sha256 map.
- `worker_runtime_check.json` is exactly the output of `r1.c3.audit.worker_runtime(expected,
  "python3 -m paperc.incumbent_audits", env)`; the function raises on any mismatch, so the committed
  JSON plus the empty stderr is a PASS.
- The runtime bytes are unchanged from the note, so the note's `runtime_sha256` can stay
  `fdf2fbf3…`; the host move and the runner host/affinity/thread changes still force a new
  `paper_commit` and therefore a re-rendered, re-signed note under `R1-PAPERC-A-DT2`. `RECORD.md`
  §§2, 5, 7 state this correctly, and PLAN's `R1-PAPERC-A-DT2` (3) requires exactly that.

## Host record and the proposed 64-CPU set

- `nproc` 128, affinity 128; load `10.72 10.90 10.58` at `2026-11-30T10:09:53Z`; memory 1,006 GiB
  total / 929 GiB available; `/tmp` 446,100,024 KiB free, 491,494,385 inodes free (56 % inode use);
  `/ceph` 355,632,910,336 KiB free (~331 TiB) with no inode total (the `df -i` total is `-`).
  These match `runtime_identity.txt`.
- Co-tenants at that read (runtime_identity): `lbogner` PSR 121 99.4 %, `bmaier` PSR 9/24
  99.2/97.9 %, `fherdtw+` PSR 8/109/102 72.8/72.6/69.0 %, plus smaller processes.
- The selection sample is a separate 5-second `/proc/stat` read (`timing.out` `host_record`,
  `generated_utc` `2026-11-30T10:08:25Z`): chosen mean 1.391 % / max 1.804 % busy; CPUs over 20 %
  were 9 (28.7 %), 23 (99.8 %), 56 (100 %), 64 (99.8 %). The proposed list is 64 unique sorted CPUs
  and excludes those four; it is genuinely 64. In that selection snapshot `lbogner` was on PSR 56
  (not 121), so PSR 121 being in the set is not a contradiction — but the record must label the two
  snapshots (F3).
- A re-sample at dispatch is the right control for moving co-tenants; the record says to move any
  chosen CPU then above 20 % busy. The earlier record's post-timing sample found one chosen CPU at
  81.7 % (mean 2.083 %), which is correctly disclosed. Item 3's live load watch remains the control
  for co-tenants that arrive after dispatch.

## Timing method and results

I checked the plan and the script, not just the table:

- `attest_timing.py` takes the first root per node (`digits_mlp__s104`, `tabular_mlp__s102`), the
  root's `start` configuration (`12b200a3031bf6bfb072`, `a5c28357164deabfc3e0`) and the first three
  `audit_seeds` (`10900000/1/2`, `10900540/1/2`). All match the sealed `plan.json`.
- It copies the harness node to `/tmp/paperc_dt2_timing_20261130T1110Z` (outside the attempt tree),
  writes the plan's `train.py` (byte-identical to the harness node's file; sha256 prefixes
  `4c0692ba…`/`1da87d1b…`), sets all four caps (`OMP_NUM_THREADS`, `MKL_NUM_THREADS`,
  `OPENBLAS_NUM_THREADS`, `NUMEXPR_NUM_THREADS` = 1), sets `AR_TRAIN_SEED=AR_SPLIT_SEED=<seed>`,
  pins with `taskset -c <64-set>`, and uses `subprocess.run(..., timeout=600)`.
- The `/tmp` work dirs contain only `benchmark.py` and `train.py`; `PYTHONDONTWRITEBYTECODE=1` is set.
- The live `timing.out` (4,148 bytes, sha256
  `4de7c10993accf6f2c8beea092bc68b1e55f919d2b08bc5e79f53373a40a2ef0`) has six `timing` rows,
  `host_record`, `post_timing` and `summary`. Every value in `RECORD.md` §4 matches: walls
  33.5363/0.7730/0.7672/0.7310/0.7347/0.7222 s, rc 0, `timed_out` false, `changed_files` false,
  finite metrics 0.955432/0.969359/0.966574/0.946075/0.906300/0.906300; summary max 33.5363 s,
  min 0.7222 s, six results, zero timeouts, zero changed files. 33.5363/600 = 5.59 %, so "5.6 % of
  the 600 s T0 budget" is right.
- `digits_mlp`/`tabular_mlp` are the plan's first jobs; the 33.5363 s first run is the conservative
  maximum. With 16 one-thread workers on 64 CPUs, the 600 s budget has a large margin, so "no fewer
  workers needed" is supported. The six runs were sequential, not 16-way concurrent; the margin
  makes the extrapolation safe, but the concurrency assumption should be stated (F5).

## Scope and the sealed scene

- The deliverable changes nothing outside the report directory; there is no relaunch, no attempt
  tree, no output/seal write, and no audit run.
- The sealed attempt `/ceph/srv/dwong/paperb/paperc_measure_a/20261130T0925Z-a01` is unchanged:
  `SEAL_STATUS.json` `11647d8269e66a31a8ba50dc18f1065b213caaf0689b229e520f8c1f0477c863`,
  `SHA256SUMS.txt` `f42e63afa4ac8b1088e47145a41aa2ecdd6b9ba23675fa3443046918e4da3b76`,
  `out/STOP.json` `3a1a6e5819ccc4dc9283a4d9ae35ce95d06f4eb7de914d3f366680f2038f325f` — exactly the
  values in `compute/20261130-11`'s published stop record; `sha256sum -c SHA256SUMS.txt` is OK.
  A `find -newer` against the attestation start returns 0 files; the newest seal writes are the
  STOP seal at `2026-11-30T09:40:15Z`, before the timing.
- The timing reads the sealed `plan.json` (read-only) to get the first jobs; it copies from the
  harness, not from the attempt tree. The `/tmp` copy and the `timing.err`/`worker_runtime_check.err`
  are as recorded.

## Handoff and re-render

`RECORD.md` §5 is a complete handoff to `local/20261130-15`: host/runtime, 64-CPU list with dispatch
re-sample, all four caps, 16 workers, `/tmp` scratch, the `taskset`/`sched_setaffinity` pin, the
`workers + 10` reserve, and the current runner guard
(`paperC/src/paperc/incumbent_audits.py:216` requires `socket.gethostname().split(".")[0] ==
"deepthought"` and `len(sched_getaffinity(0)) >= workers + 10`; on deepthought2 the affinity is
host-wide 128, so the guard must be changed to check the approved deepthought2 host/pinned-set
checks). The code change forces a new `paper_commit`, hence the re-rendered note and signature; the
runtime bytes can stay. This reasoning is correct and not overclaimed.

The task card also asks to fold into `compute/20261130-11`'s report whether (b)'s single-root
workers on deepthought need the same thread cap. `RECORD.md` §7.3 only says (b) waits; it does not
answer that question (F6).

## Findings

**F1 — material (packaging/completeness): the cited raw timing capture is missing from the commit.**
`RECORD.md` §4 says "The raw records are `captures/timing.out`", but `git show
82a607f36:docs/r1/reports/paperc_measure_a_dt2_20261130/captures/timing.out` fails (path absent;
`git ls-tree -r` shows no `timing.out`). `.gitignore` line 4 is `*.out`, and
`git check-ignore -v` confirms the file is ignored; it was not force-added. The live file is
`/ceph/dwong/paperc_measure_a_20261130/dt2_attest_20261130/timing.out`, 4,148 bytes, sha256
`4de7c10993accf6f2c8beea092bc68b1e55f919d2b08bc5e79f53373a40a2ef0`; its six rows match the
record exactly (see above). The timing result is therefore substantively correct, but the record's
primary evidence cannot be checked from the deliverable. Fix: `git add -f` the live `timing.out`
(and, if the record-root checksum convention is kept, add a `SHA256SUMS`); no re-run is needed.
This is the same `.out` ignore that `compute/20261130-03` had to force-add.

**F2 — minor (factual): the NUMA split is wrong, and the reserve arithmetic is muddled.**
`RECORD.md` §3 calls the set "40 node-0 and 24 node-1 CPUs". On deepthought2, `lscpu`/sysfs give
node 0 = `0-31,64-95` and node 1 = `32-63,96-127`; the listed 64 CPUs contain **36 node-0 and 28
node-1**. The set is still 64, unique and mostly idle, so there is no engineering consequence. Also
"leaving 48 plus the 10-CPU reserve" double-counts: 64 − 16 = 48 free, of which 10 is the reserve,
leaving 38 genuinely spare. Correct the split and say "16 workers + 10 reserve = 26 of 64; 38 spare".

**F3 — minor (timestamp/snapshot labelling): the selection time is mislabelled and the two host
snapshots are not distinguished.** `RECORD.md` §3 says the `/proc/stat` sample was "at 11:10Z"; the
selection record's `generated_utc` is `2026-11-30T10:08:25Z` (the `T1110Z` in the directory name is
local CET). The §1 load/co-tenant read is a separate `2026-11-30T10:09:53Z` snapshot; in it
`lbogner` is on PSR 121, which is in the proposed set, whereas in the selection snapshot `lbogner`
is on PSR 56 (excluded) and PSR 121 is idle. The record's "avoids the measured busy CPUs at
selection time" is true, but a reader can mistake §1's co-tenants for the selection snapshot. State
both times and say which snapshot the set was chosen from.

**F4 — minor (scope wording): "No label or test partition was read" is too broad.**
The timing runs the node's own `benchmark.py`, which loads the labels (`load_digits` /
`make_classification`), splits train/val/test and computes an internal `test_score` on the held-out
split; `train.py` prints only `val_score`/`train_loss`, so no test metric is emitted. The accurate
claim is: no sealed-scene/attempt label or test partition was read, and the node's internal test
score is computed but discarded. The record's unqualified sentence (also §6) should be corrected.
Similarly, "zero changed files" is the `attest_timing.py` comparison of the `train.py` config hash
before/after each run, not a scan of the whole work tree; the `/tmp` dirs contain only
`benchmark.py`/`train.py`, so the result is materially true, but the check's scope should be stated.

**F5 — informational: first-run outlier and sequential timing.**
The 33.5363 s first `digits_mlp` run is 43× the 0.7730/0.7672 s repeats for the same config. The
record juxtaposes it with the post-timing 81.7 % chosen-CPU sample, but that sample was taken after
all six runs, so it does not explain the first run, and the script records neither the busy CPU nor
a PID. The conservative maximum is used, so the conclusion is unaffected; state that the first-run
cause is not established (likely cold import/warm-up) rather than implying contention. The six runs
are also sequential, not 16-way concurrent; "at the proposed worker count" is an extrapolation from
one-at-a-time runs, supported here by the 18× margin but worth stating.

**F6 — minor (task-card completeness): the (b) thread-cap question is not folded in.**
The card's trailing instruction is to fold into `compute/20261130-11`'s report whether (b)'s
single-root workers on deepthought need the same thread cap (one `train.py` at a time).
`RECORD.md` §7.3 only says (b) waits on its registry extension; it neither answers the question nor
changes the `compute/20261130-11` record (the deliverable diff touches only the DT2 report). If
this is in scope for this unit, it is missing; if the review brief's items 1–2 scope excludes it,
the record should say that explicitly.

**F7 — informational: the harness is tracked-clean, not untracked-clean.**
`RECORD.md` §1 says the harness is "clean". `git -C <harness> status --porcelain` currently shows
pre-existing untracked `nodes/openml_{breast_w,credit_approval,ionosphere,wdbc}/data_cache/`
(October 25) and `paper/tables/artifact_completeness_report.txt` (October 27). The audit's own clean
check uses `--untracked-files=no`, and those caches are the expected e1/B.2 untracked trees, so the
attestation is not compromised; the wording should be "tracked-clean at `6adf3859`; pre-existing
untracked caches/artifact".

## What I could not verify

- Which chosen CPU/co-tenant produced the post-timing 81.7 % sample; it is not recorded.
- The builder's and `worker_runtime_check`'s shell exit codes; only their JSON output and empty
  stderr are captured. Both are consistent with exit 0, and `r1.c3.audit.worker_runtime` raises on
  any mismatch, but the exit status itself is not in the capture.
- The exact `/ceph` inode total (none is reported by the filesystem).
- I did not re-run the six timings (read-only review; a re-run would write `/tmp` and consume CPUs).
  I verified the live `timing.out` and the committed script instead.
- 16-way concurrent behavior; the timing is sequential, as discussed in F5.

## Assessment

The runtime attestation is the strongest part of the record: the bytes are the signed runtime, the
worker fingerprint is the approved venv/package list, and the pinned `worker_runtime` check passes.
The 64-CPU set is real (64 unique, excluded the four CPUs over 20 % in the selection sample), the
six timing values and the `max 33.5363 s` are exactly the live `timing.out`, the sealed scene is
byte-unchanged against `compute/20261130-11`'s published seal hashes, no relaunch occurred, and the
runtime-bytes-vs-code-pin/re-render reasoning is correct. The only material defect is F1: the
record cites `captures/timing.out` as its raw record but did not commit it, so the deliverable is
incomplete as an evidence artifact. F2–F4 and F6 are corrections/completeness items; F5 and F7 are
informational. Fixing F1 (force-add the live file) and the minor wording items requires no re-run
and no new remote work; the substantive result can then be accepted.

Verdict: NOT ACCEPTED
