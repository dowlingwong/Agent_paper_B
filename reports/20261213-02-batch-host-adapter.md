# Compute 20261213-02 — production batch host adapter, monitor and recovery (engineering, non-evidence)

**for: coordinator / local** (schema handshake: see §1 and §11)

## Stated before the work

- **Task ID.** `compute/20261213-02` (P1 engineering; card
  `tasks/compute/20261213-02-batch-host-adapter.md`, planning revision
  `codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, now published as
  `origin/main` `66cd5088c`). Scope: `docs/r1/runbooks/BATCH_EXECUTION.md` §§2–5 (Compute row of §5)
  and runbook §7 "Bounded multi-root execution". Non-evidence fixtures only; total ≤ 2 GPU-h.
- **Base SHA.** Deliverable branch base `origin/main` `70ba7fcee49eb864c6e2a22463c60bade2f50821`,
  merged the published planning revision through `66cd5088c6a48c4cbc97874e597ecd0d9f673671`.
  Current published `origin/main` is `9e44891ca0d98675095dc4ad465e47160c8616fe`; the one later commit
  is a `papers/manuscript` pin and touches no tested code (not merged into this branch; the
  coordinator merges).
- **Queue and reports base.** Queue `origin/coord/coordinator` `d66ec4311` (05:07 inspection, where
  Compute is on this card); reports base `origin/coord/compute` `6ee936076` (report 90).
  `compute/20261213-01` (report 274) and `compute/20261213-90` (report 90) were delivered earlier
  this round; this is the next ready card in order.
- **Deliverable branch.** `compute-20261213-02-batch-host-adapter`, resumed from the previous
  round's tip `14be335b3`; reviewed code tip `46c97477575ef70b6bb601b8c9cb04d6136a9e07`; final
  branch tip `21a47d9e57a950e120a118b487a4549dbbe65db3` adds only the round-10 review record. Work was done in the
  clean checkout `/private/tmp/pb-compute-274-code`; the report is written in the separate clean
  checkout `/private/tmp/pb-compute-02-report` on `origin/coord/compute`. The assigned worktree
  `agent_paper_B-workers/compute` (320 staged entries, tracked bytes = HEAD) was **not** modified or
  committed.
- **Next action stated before the work.** Resume the in-progress delivery: verify the tip, obtain a
  fresh independent review of the round-9 C1–C6 closure, complete the final-tip `r1/tests` capture (a
  detached process the previous round started), re-fetch the queue, and report. Nothing is
  submitted to any scheduler or host in this round.

No report for this task existed on `origin/coord/compute`; the branch existed locally and on
`origin`. This delivery resumes and completes it rather than rebuilding it.

## Result (five lines)

- **Delivered on branch `compute-20261213-02-batch-host-adapter` at
  `21a47d9e57a950e120a118b487a4549dbbe65db3` (code tip `46c974775`, plus one docs-only review-record
  commit).** Ten new `r1/batch/` modules plus six new
  `r1/tests/test_batch_*.py` files implement the Compute row of BATCH_EXECUTION §5: intent-before-
  submit, stable-name idempotency, restart-by-key, orphan and lost-acknowledgement handling, verified
  charge reconciliation, disk/cap admission, freeze-on-exception with read-only reconciliation, the
  one-retry and two-distinct-root streak rules, token-scoped cancellation, a stage-local-script
  allowlist that refuses release/gate/C1/scoring/sealed paths, and a two-unit demo path. The branch
  touches **only** `r1/batch/*`, `r1/tests/test_batch_*` and its own report directory (no existing
  module and no pinned file).
- **100 batch tests pass at the tip** (`100 passed in 5.66s`; Python 3.11.5, pytest 7.4.0, six files
  11 + 19 + 6 + 24 + 39 + 1). The matched full `r1/tests` comparison at `23075b56f` is **0 new and
  0 missing failure IDs** (180 each side: 155 failed + 25 errors); `r1/batch` is imported only by the
  batch tests. The final-tip capture is recorded in §3 (state at report time).
- **Ten fresh independent review rounds, all by agents that did not write the code.** Rounds 1–8
  returned blocking findings and each was closed with regression tests; the ninth review
  (`reviewer-batch-i`, reviewed tip `a9a693e06`) returned **ACCEPTED WITH CONDITIONS** with
  **zero blocking** findings and six non-blocking conditions (C1–C6). Round 9 closes C1–C5 and the
  two safety-relevant C6 assertions at the final code tip; the confirmation review `j` returned
  **ACCEPTED WITH CONDITIONS** with **zero blocking** and one residual non-blocking test-hardening
  condition (C6, §5).
- **Real non-evidence use stayed far below the card's 2 GPU-h:** two deepthought CPU records
  (`demo-b`: simulated monitor crash/restart; `demo-c`: SIGKILL of monitor and adapter mid-batch,
  restart from a *different* checkout against the same ledger) with 2 submissions / 2 verifications
  / 0 duplicates each, and one TASL-2 RTX 4090 allocation probe (**0.0011 GPU-h**). Total device use
  ≈ 0.0011 GPU-h and ≈ 4.6 × 10⁻⁵ CPU-h.
- **Nothing is enabled for production and nothing was submitted this round.** No evidence input, test
  seed, signed-note campaign, sealed partition, gate/C1/scoring path or release was touched. Enabling
  a production stage remains a separate coordinator step; the Local schema handshake
  (`local/20261213-02`) is still open.

## 1. What was delivered

| Path | Purpose | sha256 |
|---|---|---|
| `r1/batch/manifest.py` | `r1.batch.stage/v1` validation, executable/script allowlist, stage-local confinement, exclusion scan, canonical body digest, non-negative charges/reservations | `ef34f2f97723bcbf9cb7dfbbd9a30abeaa19dc1ba602a46003cfcd261851f892` |
| `r1/batch/ledger.py` | append-only durable ledger, `flock`-guarded fenced writer, snapshot + tail replay, unit state machine, durable infrastructure streak, per-attempt absence checks | `f1a07630df85a33b44d9df488bb586960378923de195a7ad20bd1be70d0a1746` |
| `r1/batch/adapter.py` | `SyntheticAdapter`, `SubprocessAdapter`, `TmuxAdapter`; stable-name idempotency; process-group cancellation; ambiguous dead-wrapper detection | `11b9bed6767569df776f3900c9b66da0e15c24e340945f7ef3369716b73130b0` |
| `r1/batch/wrapper.py` | one unit runner: duplicate-start refusal, `status.json`, charge, pins, artefact hashes, signal-safe cancellation, execution-time re-check of roots/script index/digests | `335dab0e5c5981a6fe01dcd41245ae74d95c930a5429e23e3749b0ad58d3aa58` |
| `r1/batch/monitor.py` | independent 60-second tick loop: reconcile → collect → verify → freeze → refill; stage binding; in-flight reservation admission; GPU admission | `df866d1c62eaac0eb8d3d9b2940970b6144b15b6f142c53733f5815875cb06d1` |
| `r1/batch/receipts.py` | receipt checks, charge reconciliation, disk/cap admission, retry rules | `a89383a00a6b39c86edcfba5992ab588707ec7e38c9f039fdf165d5f2bd642e4` |
| `r1/batch/gpu.py` | `nvidia-smi` visibility/occupancy snapshots; foreign-memory and foreign-app detection; torch or ctypes allocation | `bce57535fc51f3af8b527480cb1f9c6c20858914697692c999125dd9305b912c` |
| `r1/batch/demo.py` | `ENGINEERING_ONLY` two-unit demonstration with stage-local scripts and simulated-crash restart | `84fef75744d9f0fdcd06b12baf0ac103d01a5b4f54ac96097a12cc3587597f31` |
| `r1/tests/test_batch_*.py` | 100 tests over the card's matrix (admission, ledger, monitor, isolation, demo, review regressions) | six-file set; `test_batch_review_fixes.py` = `dad4270fbc5a0efd56b606e34564d2cff041bd7132428fe645d3ed244a9de449` |
| `docs/r1/reports/batch_adapter_20261213/` | README (safety properties, test matrix, demos, limits), `SCHEMA.md`, raw evidence, all ten review records | README `1f1631071e8fe4cd7f33a23ec42100862e83200ec4265b2b85b81e9ec960c64f`; SCHEMA `3b736c742a65fc58df6dad1c265fc77cababeed6060f4e05186b6328a73a085d` |

The interchange contract (manifest, events, status, receipt) is `SCHEMA.md`. It addresses Local's
manifest/ledger/validator pair (`for: local`) and has not yet been accepted or amended by Local.
Round 9 makes the three new `Root` fields (`script_index`, `script_sha256`, and a non-empty
`executable_sha256` for a path-valued `command[0]`) explicitly required for any equivalent-object
replacement.

## 2. Test matrix

The card's checks map to tests that all pass on the final tip (the full table with test names is
README §3):

| Card requirement | Covering tests |
|---|---|
| Intent synced before submission; durable job ID | `test_batch_ledger.py` intent-before-submit; ledger replay/tail tests |
| Serial and two-lane overlapping isolation; distinct tokens, keys, run dirs, sentinel | `test_batch_monitor.py` serial/two-lane; `test_batch_isolation.py` lane isolation and sentinel |
| GPU visibility before spawn, occupancy after, sibling-spill refusal | `test_batch_*` GPU probe/parse/sibling and `test_review_h4_missing_gpu_refuses_admission` |
| A/A restore of the same expected state (explicitly not a full pre-action restore) | `test_a_a_restore_repeats_the_same_expected_state`; A/A pins test |
| Orphan detection (running and completed), lost-ack recovery, no duplicate | `test_orphan_remote_freezes_new_submissions`, `test_completed_orphan_is_detected_and_freezes`, `test_lost_acknowledgement_is_reconciled_in_place_without_a_duplicate`, `test_local_lost_acknowledgement_is_not_an_orphan_and_is_not_duplicated` |
| Charge reconciliation; unverified never presented as reconciled | `test_charge_mismatch_freezes_before_acceptance`, `test_charge_buckets_separate_verified_and_unverified` |
| Disk admission `free ≥ in-flight + reserved + peak + 5 GiB` | `test_disk_shortfall_blocks_without_freezing_or_submitting`, `test_review_b2_*`, `test_review_c_f3_*` |
| One allowlisted retry; two-distinct-root streak; outcome failures retained | `test_intent_without_submission_is_proved_absent_twice_then_retried`, `test_infra_streak_survives_a_successful_retry`, `test_second_failure_on_one_unit_stops`, `test_review_c_f4_*` |
| Interruption: kill monitor/adapter mid-batch, restart from a different checkout, zero duplicates | `test_restart_from_a_new_process_does_not_resubmit` plus `demo-c` (§4) |
| Freeze still reconciles running siblings read-only | `test_freeze_still_collects_a_running_sibling_read_only` |
| No scheduler reachability to release/gate/C1/scoring/sealed paths, normalised probes | `test_manifest_refuses_release_gate_c1_scoring_and_sealed_paths`, `test_manifest_refuses_normalised_exclusion_probes`, `test_manifest_refuses_excluded_task_host_and_alias_fields`, `test_review_c_f1_*`, `test_review_h1_executable_hardlink_or_replace_after_validation_is_refused` |
| Demo builds a stage-local manifest that validates and runs at the tip | `test_batch_demo.py::test_demo_builds_a_stage_local_manifest_that_runs_two_units` |

Command (run at `46c974775` from `/private/tmp/pb-compute-274-code`):

```
PYTHONPATH=$PWD /Users/wongdowling/anaconda3/bin/python3.11 -m pytest -q -p no:cacheprovider \
  r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
  r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
  r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
```

Result: **100 passed in 5.66s** (11 + 19 + 6 + 24 + 39 + 1), repeated without a failure.

## 3. Matched full suite

The matched base and tip runs and the failure-ID comparison are in README §5 and
`docs/r1/reports/batch_adapter_20261213/evidence/`:

- Base `70ba7fce`: `155 failed, 5564 passed, 183 skipped, 25 errors, 2 warnings` in 1990.80 s.
- Tip `23075b56f`, part A (everything except `test_c3_a4_freeze.py`): `155 failed, 5605 passed,
  183 skipped, 25 errors` in 1700.91 s.
- Tip `23075b56f`, part B (`test_c3_a4_freeze.py` alone): `32 passed` in 90.49 s.
- Union: `155 failed, 5637 passed, 183 skipped, 25 errors`. Comparison: **0 new, 0 missing** (the
  same 180 failure/error IDs).

The split is a capture choice for the worker invocation limit, not a reduced selection. The later
commits touch only `r1/batch/*` and `r1/tests/test_batch_*`; grep confirms no other test imports
`r1.batch`, so the non-batch outcome cannot change. A redundant final-tip capture at `46c974775`
(`/private/tmp/pb-compute-02-suite-r9`, PID 88615, part A only) was started by the previous round and
was **still running at report seal** (16% at 04:13Z, I/O-bound; its log is at
`/private/tmp/pb-compute-02-suite-r9/evidence/suite-tip-final.txt`). It is not a condition of this
delivery: the later commits touch only `r1/batch/*` and `r1/tests/test_batch_*`, and the matched
captures above already establish 0 new/0 missing IDs.

## 4. Real non-evidence demonstration

### 4.1 deepthought CPU units (`demo-b`: simulated monitor crash and restart)

Sessions `batch-adapter-demo-20261213c` (one tick, two submissions, `os._exit(9)` without releasing
the writer lock) and takeover session `batch-adapter-demo-20261213d` (stale-fence takeover,
no resubmission) on `/work/dwong/batch_adapter_20261213/demo-b`, from a code copy at `f78af7237`.
Ledger events: `writer_acquired, stage_init, reserve, submitted, reserve, submitted,
writer_acquired, writer_takeover, terminal, charge, receipt, terminal, charge, receipt` — **two
submissions, two verifications, zero duplicate submits**. Stage body digest
`beab34c58aaa8f6895bc3256af8d384d8843e05a6a1579307402734a4788f3b3`. Each unit wrote `artifact.txt`,
exited 0 with 5.0 s wall; total 2.3 × 10⁻⁵ CPU-h recorded **unverified** (the local backend has no
independent scheduler). This is a nominal-path record only: eight `r1/batch` modules changed after
`f78af7237`, and its `python -c` manifest does not load under the tip validator.

### 4.1b deepthought SIGKILL mid-batch, restart from a different checkout (`demo-c`, tip)

Two separate copies of the tip code, `code-c` and `code-d`, ran against one durable ledger at
`/work/dwong/batch_adapter_20261213/demo-c`. Session `batch-adapter-demo-20261213e` started from
`code-c`, submitted jobs 3059036/3059037, and was killed with `SIGKILL` (monitor pid 3059032) while
both units were running; the wrappers kept running. Session `...-f` then started from the different
checkout `code-d`, took over the stale writer (`writer_takeover`, epoch 2), adopted the same two job
ids without a second submission, and verified both receipts. Summary: `submitted=2, verified=2,
failed=0, retried=0, orphans=0, frozen=null`; both units exit 0; 2.3 × 10⁻⁵ unverified CPU-h.
Raw evidence: `evidence/demo-c/` and its `driver-a.log`/`driver-b.log`.

### 4.2 TASL-2 RTX 4090 allocation probe

Session `batch-gpu-probe-20261213b` on `GPU-4d623e76-7587-ee15-a633-46f60d220d94`: before 394 MiB
at `2026-12-13T02:01:14Z`, peak 852 MiB with a 458 MiB rise, compute PID 142638 at 450 MiB on the
expected UUID. `verdict.ok = true`. The probe requested a 64 MiB allocation held about 4 s; the JSON
records the before/peak snapshots, not the requested size or hold duration. The local copy of
`gpu-probe-b.json` is byte-identical to
`tasl2:/home/dowling/batch_adapter_20261213/gpu-probe-b.json` (sha256
`47fa422f64d1a622fba1ebc338056cc0881024008e8dbc23b2fa4001ff2b5205`). Actual use: an estimated
**0.0011 GPU-h** (derived from the 4 s hold) and ≈ 2.3 × 10⁻⁵ CPU-h, far below the 2 GPU-h
allowance. Both demonstration sessions are gone; their directories are preserved and were not
resumed.

## 5. Fresh independent review

All rounds were performed by fresh agents (`reviewer-batch-a` … `reviewer-batch-j`) that did not
write the code; each reviewer ran its own probes and tests. Rounds 1–8 ended CHANGES REQUIRED and
each blocking finding is closed with a regression test; the closure tables are README §§7–7f. The
ninth review is the decisive one:

- **`reviewer-batch-i`, reviewed tip `a9a693e06db90c11c6cca1c483dac6b144a8fef6`: ACCEPTED WITH
  CONDITIONS, zero blocking findings.** H1 (executable content), H2 (as scoped to calls with
  approved roots) and H3 (options after the script) are closed with reproducible probes through the
  real monitor; the earlier symlink/hardlink/`code_root` probes stay closed; a legitimate absolute
  stage-script case still verifies. Its six conditions C1–C6 are documentation, interchange-
  compatibility and test-hardening items, explicitly **not** a production-path bypass. Record:
  `REVIEW-20261213-i-FINAL.md`, `REVIEW-VERDICT-i.json`.
- **Round 9 at `46c974775` closes C1–C5:** the no-root wrapper fallback is documented as
  compatibility-only; the extra-path wording and the misnamed test are corrected; `SCHEMA.md` states
  the three required `Root` fields; PATH-trusted bare executables are documented; `--` and `-I` are
  accepted pre-script flags. **100 tests pass.**
- **Confirmation review `j` (`reviewer-batch-j`, reviewed tip `46c974775`, recorded at
  `21a47d9e5`): ACCEPTED WITH CONDITIONS, zero blocking findings.** It reproduced all six C1–C6
  behaviours and re-ran the 100 tests (`100 passed in 5.30s`). C1–C5 are closed and the two
  safety-relevant C6 halves are closed (the executable hardlink/rename regressions assert
  `starts == 1`; the `TmuxAdapter` incomplete-approval case is added). One residual non-blocking
  condition remains: the missing-script-digest, missing-executable-digest and wrapper
  `--allowed-root`-without-index regressions are not yet pinned as tests, although the code refuses
  all three (probed: `AdapterError`, `AdapterError`, wrapper `rc=74`). No production-path bypass was
  found; every required foreign-code probe stayed refused with the sentinel absent and freeze
  read-only, and legitimate absolute stage-script runs verified. Record:
  `REVIEW-20261213-j-FINAL.md` (sha256 `c9a74659…`),
  `REVIEW-VERDICT-j.json` (sha256 `87ab06b4…`).

## 6. Hashes

| Item | sha256 |
|---|---|
| Deliverable branch tip | `21a47d9e57a950e120a118b487a4549dbbe65db3` |
| Reviewed code tip (`reviewer-batch-j`, round 10) | `46c97477575ef70b6bb601b8c9cb04d6136a9e07` |
| `REVIEW-20261213-j-FINAL.md` | `c9a746592457b25ff2bcabf0dfa699de369c44d13ba8dcaeea6cd1dffce242a1` |
| `REVIEW-VERDICT-j.json` | `87ab06b4618b1f83def35e39df7b61b713c40ce357d252e4223ca07317a94f55` |
| Reviewed code tip (`reviewer-batch-i`) | `a9a693e06db90c11c6cca1c483dac6b144a8fef6` |
| `r1/batch/manifest.py` | `ef34f2f97723bcbf9cb7dfbbd9a30abeaa19dc1ba602a46003cfcd261851f892` |
| `r1/batch/ledger.py` | `f1a07630df85a33b44d9df488bb586960378923de195a7ad20bd1be70d0a1746` |
| `r1/batch/adapter.py` | `11b9bed6767569df776f3900c9b66da0e15c24e340945f7ef3369716b73130b0` |
| `r1/batch/monitor.py` | `df866d1c62eaac0eb8d3d9b2940970b6144b15b6f142c53733f5815875cb06d1` |
| `r1/batch/wrapper.py` | `335dab0e5c5981a6fe01dcd41245ae74d95c930a5429e23e3749b0ad58d3aa58` |
| `r1/batch/receipts.py` | `a89383a00a6b39c86edcfba5992ab588707ec7e38c9f039fdf165d5f2bd642e4` |
| `r1/batch/gpu.py` | `bce57535fc51f3af8b527480cb1f9c6c20858914697692c999125dd9305b912c` |
| `r1/batch/demo.py` | `84fef75744d9f0fdcd06b12baf0ac103d01a5b4f54ac96097a12cc3587597f31` |
| `r1/tests/test_batch_review_fixes.py` | `dad4270fbc5a0efd56b606e34564d2cff041bd7132428fe645d3ed244a9de449` |
| TASL-2 GPU probe (`evidence/gpu-probe-b.json`) | `47fa422f64d1a622fba1ebc338056cc0881024008e8dbc23b2fa4001ff2b5205` |
| demo-b summary (`evidence/demo-b/summary.json`) | `253726258ba668c21e32f600dd90815dc34d8917b846bb672f87fce861cca622` |
| demo-b ledger state (`evidence/demo-b/ledger/state.json`) | `4f8afd9d5f065ff6c756029c5f891015f2bdfb6eb99c287a532379897ef8857b` |
| demo-b manifest (`evidence/demo-b/manifest.json`) | `501fa5be11bef62cd46b3d9196f272dbe91b1c9de28bfb9c135621d43c90cfa1` |
| demo-c summary (`evidence/demo-c/summary.json`) | `c0bfc615e8259d44e455dfd65f6696fc5319d274016b052033fe2149d6c8fe81` |
| demo-c ledger (`evidence/demo-c/ledger/ledger.jsonl`) | `7d3df55f7b0974d688ce0b87966eff092cba227dc01e91e97156f5692e310ca0` |
| demo-c manifest (`evidence/demo-c/manifest.json`) | `11e7d6aa649942d780ebcb3a300d54e5885ce9a7cf12075b1ee9ee3888060eeb` |
| matched base suite (`evidence/suite-base.txt`) | `378b7721d86f5ed74e5b9925b53cb7220f82f8a46582216b4051155d30484dca` |
| tip suite part A (`evidence/suite-tip.txt`) | `34f7c3beb0cd95b23b03fd350501a614f07a4e22f669287848fb0e9566f7edff` |
| tip suite part B (`evidence/suite-tip-a4.txt`) | `fad27907597fd26041f449df08c68644da83c1ba129445bef6300c984e41dbee` |
| failure-ID comparison (`evidence/suite-compare.txt`) | `75ccaca6deee8c330445bf1b7e65a250e169b918c21a720b96c2df230d7ed09f` |
| suite environment (`evidence/suite-env.txt`) | `aa17b22bce670ffc84a87b2a1253949bad824ae73940b91e17d9fc02ac2389a0` |

## 7. Resource use and placement

- deepthought: two CPU fixture demonstrations, ≈ 4.6 × 10⁻⁵ CPU-h total; no scheduler job, no lease.
- TASL-2: one 4090 allocation probe, 0.0011 GPU-h; the card showed 394 MiB used before, no foreign
  compute app (pre-F5 probe evidence, retained as historical; the tightened check would now refuse
  it).
- No HTCondor submission; no Ada job; no TASL-7 job; no foreign process touched. A read-only
  check at 04:12Z found no `batch-adapter` tmux session or process on deepthought or TASL-2.
- All work was non-evidence: no sealed input, no test seed, no signed-note campaign, no proposer
  call.

## 8. Standing pool watch (`cluster/20261126-03`), 13 Dec ~02:17–02:45Z

Read-only `condor_status` from deepthought. **A NEMO2 GPU was back at that observation:**
`g4402.nemo.privat` advertises NVIDIA H200, 143,169 MiB, driver 620.70.10 / CUDA 13.5, ECC on; free
slots moved during the watch. NEMO2 also advertised L40S on `g3606` (Drained) and `g3609` (one
Unclaimed, one Drained). ETP total at 02:17Z: 270 slots, 1 Owner, 248 Claimed, 20 Unclaimed,
1 Drain. TOpAS advertised V100S-32GB on `c03-001-159` (7 × 8) and A100-40GB on
`c03-001-167/175/179`. Job `760065` was JobStatus 3 (removed), not a completed run; no Paper B queue
entry was ours (the only running entry at 02:17Z was another user's `760341`, left alone). The
dedicated reconciliation (report 274) verified all 85 tmux intents terminal and only the foreign
Paper A HTCondor job `760362` in the `dwong` queue. **No request was edited or submitted** and no
P.4/T1 relaunch is authorized by this observation.

## 9. Limits and explicit non-claims

- The tmux/SSH backend is unit-tested but was not run against a remote host; the live demonstration
  used the local-subprocess backend on the authorized deepthought host.
- No HTCondor backend; a scheduler port needs its own reviewed unit and job-ID evidence.
- One GPU allocation probe, not two live GPU lanes; sibling-spill refusal is synthetic.
- The local backend has no independent charge source, so its charge is recorded as unverified; a
  production manifest keeps `accounting.require_independent_charge: true` and freezes without one.
- No production stage is enabled; `authorization.authorized` is a coordinator claim, and no manifest
  here authorizes a study.
- No live request-ID/port/cache/service-context pair; the A/A test is not a full pre-action restore.
  These are explicit non-claims for the first authorized stage, not silent omissions.
- A direct `python -m r1.batch.wrapper` call without `--allowed-root` uses a compatibility/test
  fallback and is not covered by the execution-time check; the monitor always supplies the approved
  roots and digests, and production code must come through the monitor.
- A bare allowlisted `command[0]` (`python3`) resolves from the inherited trusted PATH; only a
  path-valued executable is content-bound.
- The monitor can over-freeze a just-submitted unit if a tick reads status before the wrapper writes
  it (60 s production cadence makes the window negligible), and a corrupt status/state file can
  traceback rather than freeze. Neither duplicates nor submits.
- The pre-script flag allowlist is narrow by design: `--` and `-I` are accepted; `-c`, `-m`, `-W`
  and other inline-code flags are refused. A stage needing a second executable must extend the
  reviewed validator.
- The check-then-`Popen` race in a same-user writable root remains a documented limit; production
  roots stay writable only to the stage's own units.

## 10. Decisions alone

Resumed the previous round's branch instead of rebuilding it; kept the round-1 evidence `demo-a/` as
a superseded record; re-used the existing `demo-b` and GPU-probe scenes without rerunning them; kept
`demo-c` as the card's different-checkout interruption evidence; used the harness interpreter and
`AR_HARNESS_ROOT` for the matched suite; did not merge the later docs-only main commit into the
reviewed tip so the reviewed hash stays the delivered hash; made no evidence submission and touched
no sealed content.

## 11. What happens next

- Coordinator: review and merge the branch; production enablement of any stage is a separate
  coordinator step and this delivery authorizes none. The branch is based on `66cd5088`; current
  main `9e44891c` adds one manuscript-pin line and can be merged without touching tested code.
  The round-10 review record is a docs-only commit after the reviewed code tip.
- Local: accept or amend `SCHEMA.md` in `local/20261213-02` (the `Root.script_index` /
  `script_sha256` / `executable_sha256` fields are required by the adapter).
- Compute: return to the queue. Test-release attempt 2 has nothing to run and waits on the
  coordinator's single gate read; D.3c waits on the combined tier-E review and the author's smoke
  signature; the standing pool watch continues.
