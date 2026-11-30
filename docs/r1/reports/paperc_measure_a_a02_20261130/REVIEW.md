# Independent review — Paper C measurement (a) attempt a02, `compute/20261130-14`

Code-Commit: 282da99a80da8f4b4714ae9083c01d8901fa20f1

I am a fresh reviewer for this record. I did not write it and took no part in the run. I
checked the repository objects at the claimed commits, read every capture in the record, and
queried `deepthought2` over BatchMode SSH. I did not modify the deliverable branch.

## What I inspected and the exact evidence

**Repository and bindings (fetched `origin`, then read objects).**

```
$ git rev-parse origin/compute-20261130-14-paperc-a02
282da99a80da8f4b4714ae9083c01d8901fa20f1
$ git log --oneline -3 282da99a8
282da99a8 compute/20261130-14: a02 result — rc=0, 4,960/4,960 audits, no STOP, seal 506/506 verified; summary 3fe8cb4f
7d3c2d61a compute/20261130-14: Paper C (a) attempt a02 launched on deepthought2 — signed note ea4a6456, ...
4f33f5f81 Merge coord-paperc-a-relaunch: Paper C (a) retry note published and R1-PAPERC-MEASURE-A-RELAUNCH
$ git rev-parse 7d3c2d61a^  # = 4f33f5f8
$ git show 4f33f5f8:docs/r1/authorizations/paperc_measure_a_20261130.md | sha256sum
ea4a64564c756507417e2a21cf1f080ad7ce045fd6b2857f71b1c25ec0119e73
$ sha256sum docs/r1/reviews/PAPERC_MEASURE_A_DT2_CAP_CHECK_REVIEW_20261130.md
fae1e6d9cc1e17eb0694a91c2a249309a033232dc9d91dec0acafc2fb7afb2d5
```

- The note key block (at `4f33f5f8`) is `approved: true`, `paper_commit:
  c388646f6f5099690dfd634121c6a5acaf0e6a19`, `plan_sha256: 3638543c…`, `runtime_sha256:
  fdf2fbf3…`, `review_path: docs/r1/reviews/PAPERC_MEASURE_A_DT2_CAP_CHECK_REVIEW_20261130.md`,
  `review_sha256: fae1e6d9…`, `workers: 16`, and a non-TODO `signed_by`.
- The review file contains exactly `Code-Commit: c388646f6f5099690dfd634121c6a5acaf0e6a19`
  and `Verdict: ACCEPTED`.
- `PLAN.md` at `4f33f5f8` carries the row `R1-PAPERC-MEASURE-A-RELAUNCH` with note sha256
  `ea4a6456…`, executable `c388646f…`, review sha256 `fae1e6d9…`, 16 workers, 63-CPU set and
  the 10-CPU reserve.
- `git merge-base --is-ancestor c388646f6f5099690dfd634121c6a5acaf0e6a19 origin/main` → exit 0.
- `git diff --stat 4f33f5f8 282da99a8` changes only the 14 files under
  `docs/r1/reports/paperc_measure_a_a02_20261130/` (RECORD.md, SHA256SUMS.txt, captures/). No
  repository code changes on the deliverable branch.
- `sha256sum -c SHA256SUMS.txt` in the record directory: 13/13 `OK`, exit 0.
- The four input digests in `captures/input_sha256.txt` match the checked-out files
  (`812468e2…`, `bb6d891c…`, `3d12ce05…`, `e1f57ddd…`), and the note reads.

**Host `deepthought2` — sealed scene `20261130T1200Z-a02`.**

```
$ ssh deepthought2 'cd /ceph/srv/dwong/paperb/paperc_measure_a/20261130T1200Z-a02 && sha256sum -c SHA256SUMS.txt'
... 506 lines ...
run.log: OK
run.status: OK
runtime.json: OK
exit 0
$ sha256sum out/summary.json run.log SEAL_STATUS.json SHA256SUMS.txt
3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d  out/summary.json
21ae96c41e4f40f08129cc366b70302511f5d75e488ff81d6f555c9a69636279  run.log
f704b982b0efd0e84b5736e64ccb50e1455b76a168f6c5cbf2653bb2569794d5  SEAL_STATUS.json
1c7aa98269c235f4b6c2342bf7a23f4b901c9113d634ac709f154d3f65e84153  SHA256SUMS.txt
```

- `SEAL_STATUS.json`: `exit_code 0`, `files 506`, `summary_present true`, `stop_present false`,
  `summary_sha256 3fe8cb4f…`, `sealed_utc 2026-11-30T12:16:36Z`.
- `run.status`: `rc=0 end_utc=2026-11-30T12:16:35Z`.
- No `STOP.json` in the seal or in `out/`.
- `run.log` head begins `=== RUN START 2026-11-30T12:00:35Z cpuset=1,4,5,6,…,125 ===`; the tail
  ends `=== RUN END rc=0 2026-11-30T12:16:35Z ===`; 4,960 `success=True` lines and 0
  `success=False` lines.
- `out/workers/` has exactly 496 `*.jsonl` journals. Independent parse of all 4,960 rows:
  4,960 `success=true`, 0 non-null `failure`, 0 `changed_files=true`, 0 missing metrics,
  0 non-finite metrics; every journal has exactly 10 rows in a consecutive ten-seed block; seeds
  span 10,900,000–10,900,719 (720 distinct seeds, 72 blocks); journal name matches
  `node-seedblock-config`.
- The sealed `plan.json` and `out/plan.json` are `3638543c…`; the sealed `runtime.json` and
  `out/runtime.json` are `fdf2fbf3…`; `runtime.json` has `free_cpu_floor: 10`, exactly the two
  OpenML caches, and the expected worker fingerprint `a089bbf1…` (also the fingerprint in every
  journal).
- Recomputing the eight summary rows from the raw journals, the sealed plan and the published
  C1 noise/regret (my own stdlib implementation of `summarise`, not the record's table) gives
  `SUMMARY_REPRODUCES_EXACTLY` for all eight rows. The record's §8.1 table also matches the
  sealed summary row by row at the printed precision (`RECORD_TABLE_MATCHES_SEAL_SUMMARY`).
- The host-side paper checkout is `c388646f…`, tracked-clean; the harness checkout is
  `6adf3859…`, tracked-clean; `paperC/src/paperc/incumbent_audits.py` hashes `e6026805…` and
  contains the four one-thread caps, the per-audit cap check and the CPU-layout check.

**CPU, seed and fresh-attempt checks.**

```
$ python3 -c '...dispatch_cpu_selection.json...'
count 63 unique 63 min 1 max 125 range_ok True
dropped 127 dropped_not_in_set True
reserve 47 = 63-16
above20 [] max 0.2 mean 0.044
```

- `captures/dispatch_cpuset.txt` has the same 63 numbers as
  `captures/dispatch_cpu_selection.json`; 63 distinct CPUs, `dropped_cpu 127`, reserve 47 inside
  the mask (≥ 10 required); no chosen CPU above 20 % busy.
- `captures/dispatch_host_record.txt` records `path_scratch_existed=no`,
  `path_out_existed=no`, `path_seal_existed=no` for the `20261130T1200Z-a02` paths.
- `ls` of `/ceph/dwong/paperc_measure_a/` and
  `/ceph/srv/dwong/paperb/paperc_measure_a/` shows `20261130T1145Z-a02` as empty directories
  (preserved, mtime 12:41), a distinct `20261130T0925Z-a01` scene (mtime 10:40) and the new
  `20261130T1200Z-a02` paths. The a01 `plan.json` is also `3638543c…`, and
  `sha256sum -c` in the a01 seal still returns 0; its `STOP.json` and `SEAL_STATUS.json` are
  unchanged at 10:40. The a02 scratch is
  `/tmp/paperc_measure_a_20261130T1200Z-a02`, distinct from a01.
- The wrapper (`/ceph/dwong/paperc_measure_a_20261130/run_measure_a_a02.sh`) runs the driver
  under `taskset -c "$CPUSET"` with `OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=
  NUMEXPR_NUM_THREADS=1`; the runner's `_audit_config` refuses unless all four are `1`, and all
  4,960 audits succeeded. The record's 63-CPU and thread-cap claims are supported.

**Validity checks.**

- No STOP anywhere; no failed/invalid audit; no non-finite metric; no `changed_files`.
- The only metric is `val_score` (plus `train_loss` in the log); no test/evaluation metric is
  journaled, so there is no label/test leak in the measurement channel.
- `deepthought2` is a CPU host; this job is CPU-only. The record's Paper B reconciliation
  (D.3a on Ada card 7, G.5 on TASL-2) means no card conflict. The chosen 63 CPUs were idle at
  dispatch (max 0.2 %), and no Paper B job claimed them.

## Findings

- **F1 — MINOR (documentation).** `captures/preflight.txt` ends
  `== preflight FAIL=1 end 2026-11-30T11:59:57Z`. The preflight was run with an empty
  `ATTEMPT`, so its path loop tested `/tmp/paperc_measure_a_`, `/ceph/dwong/paperc_measure_a/`
  and `/ceph/srv/dwong/paperb/paperc_measure_a/` and marked the two existing `/ceph` parents
  `PRESENT`. That is the sole failure; the host, checkout, digest, runtime and plan checks in
  the same capture pass. The a02-specific freshness is actually proven by
  `captures/dispatch_host_record.txt` (`path_*_existed=no`) and by the runner's
  `scratch.mkdir()` gate, so the result is unaffected, but the record's §2 citation of
  `preflight.txt` for the fresh-path check is imprecise.
- **F2 — MINOR (wording).** §5 says “No `dwong` Paper B process … on deepthought2 at dispatch”,
  while the preflight snapshot itself shows `dwong_procs=16`, including two
  `scripts/jepa_guard.py` processes and two `wp5_rss_sampler` shells. These are unrelated
  co-tenants (the repository's E1 record calls JEPA “unrelated deepthought work”), not Paper B
  compute, and they were idle; the stop condition (“Paper B needs the CPUs”) was not
  triggered. The sentence should say “no Paper B compute job”.
- **F3 — MINOR (evidentiary).** §8 says “host load stayed at 14–21”, but the record has no load
  log/capture for that range; the captures contain 10.66 at dispatch and a live 15.63. This is
  a monitoring claim, not a result number, and the run's own 16 single-thread workers on 63
  CPUs cannot approach the 64-CPU stop, so it is not material.
- **F4 — MINOR (naming).** The §8 table's “Seal file” row for `SHA256SUMS.txt` records the
  seal's 506-entry manifest hash `1c7aa982…` (verified on the host). The repository's
  `docs/r1/reports/paperc_measure_a_a02_20261130/SHA256SUMS.txt` is a different 13-entry
  record manifest (sha256 `8a5d46d0…`) and is not the same file. The table is correct because
  it is labelled “Seal file”, but the duplicate name can confuse a reader.
- **F5 — CLOSED.** Signed-note, review, PLAN-row and executable bindings all verify: note
  `ea4a6456…`, review `fae1e6d9…` with `Code-Commit: c388646f…` and `Verdict: ACCEPTED`, PLAN
  row `R1-PAPERC-MEASURE-A-RELAUNCH` with those hashes, and `c388646f…` is an ancestor of
  `origin/main`.
- **F6 — CLOSED.** Seal integrity and counts verify: `sha256sum -c` 506/506 OK, exit 0;
  `SEAL_STATUS` exit 0/files 506/no STOP/summary present; 496 journals, 4,960 rows, 4,960
  successes, 0 failures, 0 invalid audits; the four seal hashes reproduce the record's
  `3fe8cb4f…`, `21ae96c4…`, `f704b982…`, `1c7aa982…`.
- **F7 — CLOSED.** The run is a fresh attempt, not a resume: `20261130T1200Z-a02` paths, a
  distinct scratch, no reuse of `20261130T1145Z-a02` (empty and preserved), and the
  `20261130T0925Z-a01` scene remains sealed and checksum-clean at its old mtimes.
- **F8 — CLOSED.** CPU and thread controls verify: 63 distinct CPUs, reserve 47, all chosen
  CPUs ≤ 0.2 % busy at dispatch; four one-thread caps set by the wrapper and enforced per
  config by the runner; all audits completed.
- **F9 — CLOSED.** The eight summary rows reproduce exactly from the raw journals, plan and
  published noise, and the record's summary table matches the sealed summary. No repository
  code changed on the deliverable (diff is only the record directory), and the journal metric
  is validation `val_score`, so there is no test/label leak. No STOP, mismatched pin, failed
  audit or Paper B card/CPU conflict was found.

## Conclusion

The record's evidence supports the claimed result. The only issues are documentation-level
(the empty-`ATTEMPT` preflight artifact, the “no Paper B process” wording, the uncaptured
load range, and the seal/record `SHA256SUMS.txt` name overlap); none changes a seal hash, a
count, a summary number or the validity of the run. The coordinator may merge the deliverable
branch.

FINAL VERDICT: ACCEPTED WITH MINORS @ 282da99a80da8f4b4714ae9083c01d8901fa20f1
