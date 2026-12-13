> **Superseding note — `compute/20261213-04` (13 Dec 2026).** The tier-E
> blockers B1–B6 from `review-20261213-batch-adapter-claude` are closed in
> `r1/batch/` with 21 new regression tests (121 batch tests pass).  This README
> and §5/§6 below describe the `compute/20261213-02` delivery and are kept for
> its history; read the `compute/20261213-04` report on `coord/compute` for the
> current state.  The tmux `new-session` residual noted below (a takeover that lands during
> the final ssh call can still start a second session; `scan_duplicates` catches it on the
> next tick) remains a documented limit.  Production enablement remains a separate
> coordinator step.

# Batch host adapter, monitor and recovery — `compute/20261213-02`

**Engineering, non-evidence. Branch started at `origin/main` `70ba7fce`; merged the published
planning revision `d24a0159` through `origin/main` `66cd5088`. 13 December 2026.** This delivery
authorizes no stage, release, read or production campaign. It is the Compute row of
`docs/r1/runbooks/BATCH_EXECUTION.md` §5 and the adapter/monitor half of the pair with Local's
manifest/ledger/validator (`local/20261213-02`; the card text names `local/20261213-03`, but that
card is the C1 rebind — see §8).

## 1. What is in it

| File | Purpose |
|---|---|
| `r1/batch/manifest.py` | `r1.batch.stage/v1` validation, normalised exclusion scan, capability refusal, canonical body digest |
| `r1/batch/ledger.py` | durable append-only ledger, fenced writer plus `flock` guard, snapshot + tail replay, unit state machine, durable infrastructure streak |
| `r1/batch/adapter.py` | `SyntheticAdapter`, `SubprocessAdapter`, `TmuxAdapter`; stable-name idempotency; process-group cancellation |
| `r1/batch/wrapper.py` | one unit runner: refuses duplicate start, writes `status.json`, charge, pins, artefact hashes; signal-safe cancellation |
| `r1/batch/monitor.py` | independent tick/loop: reconcile → collect → verify → freeze → refill; stage binding; in-flight reservation admission |
| `r1/batch/receipts.py` | receipt checks, charge reconciliation, disk/cap admission, retry rules |
| `r1/batch/gpu.py` | `nvidia-smi` visibility/occupancy probe with timestamped snapshots; torch or ctypes CUDA allocation |
| `r1/batch/demo.py` | `ENGINEERING_ONLY` two-unit demonstration and simulated-crash restart |
| `r1/tests/test_batch_ledger.py` | fencing, guarded takeover race, intent-before-submit, replay, freeze, charge buckets |
| `r1/tests/test_batch_monitor.py` | serial, two-lane, lost ack, absence, retry streak, orphan (running and completed), charge, disk, interruption in a new process, A/A |
| `r1/tests/test_batch_isolation.py` | two local lanes, sentinel, token-scoped cancellation, A/A pins, tmux idempotency |
| `r1/tests/test_batch_admission.py` | manifest/exclusion (including normalised probes), admission, receipt, retry, GPU parse |
| `r1/tests/test_batch_review_fixes.py` | round-2 through round-7 regression cases for every reviewed finding |
| `r1/tests/test_batch_demo.py` | end-to-end demo manifest validates and runs at the tip |

The interchange contract (manifest, events, status, receipt) is in [`SCHEMA.md`](SCHEMA.md).

## 2. Safety properties

- **Intent before submission.** `begin_attempt` appends and fsyncs a `reserve` event and writes
  `intent-<n>.json` before `adapter.submit` is called.
- **One writer, atomically fenced.** `writer.lock` is `O_EXCL`; a fresh lock returns `WriterBusy`. A
  stale lock is renamed to `writer.stale.<token>` and the old process's next append raises `Fenced`.
  Takeover, heartbeat and append also take an exclusive `flock` on `writer.guard`, so two processes
  cannot both move a stale lock aside and an append cannot pass its fence check just before takeover.
- **Stage binding.** The ledger stores `stage_id`, `stage_digest` **and** the canonical body digest.
  A resubmitted manifest with the same ID and digest but a changed roster, host, caps or retry block is
  refused and freezes the stage; it cannot silently inherit an old ledger.
- **Never duplicate a live attempt.** The stable remote name is queried first; an existing status
  returns the existing submission. The local backend also takes an `O_EXCL` `claim` file before
  `Popen`, so two simultaneous submits with the same stable name admit exactly one launcher; the loser
  adopts the winner's status or reports a lost acknowledgement, never a second command. A lost
  acknowledgement leaves the unit `unknown` and reconciles in place. A directory for an attempt the
  ledger has not reached is an orphan.
- **No silent re-dispatch after a vanished acknowledged job.** An acknowledged unit that disappears
  from the adapter freezes the stage.
- **Freeze preserves read-only reconciliation.** A freeze stops new submissions, not polling or charge
  collection for jobs already running; the remaining active roots are still reconciled.
- **Charge is either independently reconciled or marked unverified.** A probe or adapter scheduler
  report is compared field-by-field; a mismatch freezes. Without one, the unit estimate is recorded in
  `unverified_charges`, never presented as reconciled. A manifest with
  `accounting.require_independent_charge: true` (the default) freezes when the report is missing.
- **No scheduler path to evidence.** The exclusion scan normalises case and punctuation across the
  command, `root_id`, `task`, `arm`, `gpu_uuid`, `host.run_root` and `host.alias`, so `r1.c3` and
  `r1/c3` are refused before any ledger event is written. The executable is allowlisted to
  `python*`/`bash`/`sh`/`dash`/`zsh`; exactly one stage-local script argument must be an **absolute**
  path that exists as a regular non-symlink file under `host.run_root`/`host.code_root`; relative
  script and executable paths are refused. A path-valued executable must be an existing regular
  non-symlink file under the stage roots too. Interpreter/shell flags are restricted to reviewed
  no-value flags, so a valued flag cannot hide the script slot; the validated script index and
  sha256 are recorded and passed to the wrapper, which re-checks the executable, that exact index,
  both roots and the digest immediately before `Popen` (a symlink, hardlink or rename planted after
  validation is refused). Inline-code flags (`-c`,
  `-lc`, `-m`, `-e`, ...) and shell substitution are refused, and indirect executors (`awk`, `ssh`,
  `env`, `xargs`, `perl`, ...) are refused by the allowlist, so `chr()`, base64 and
  `python3 /tmp/x.py` indirection never reaches the scheduler.
- **Cancellation is token-scoped and signal-safe.** The wrapper installs its handlers before the first
  status write and re-checks the flag after `Popen`; the local adapter signals the wrapper's process
  group, so the child cannot inherit a blocked mask and outlive the cancel. If a wrapper is killed
  outright, its dead pid is reported. If the wrapper's child is still alive, or the wrapper died
  before `child_pid` was written (the child may be alive), the adapter reports `unknown` and the
  monitor freezes on the ambiguous state (never a retryable failure); the unit's ledger state stays
  `running` until the freeze, and only a recorded child that is gone is a terminal infrastructure
  failure.
- **Disk admission reserves in-flight writes.** Admission checks
  `free >= in_flight_reserved_bytes + reserved_bytes + peak_bytes + 5 GiB`, summing every other
  reserved/submitted/running/unknown/retry-pending unit, not only the candidate. All three terms must
  be non-negative; a negative reservation is refused by the manifest validator and by
  `disk_admission`.
- **Ledger corruption is a stop.** A snapshot ahead of the event log and a torn/corrupt event line
  both raise `LedgerCorrupt`; a missing acknowledgement is never assumed idle.

## 3. Test matrix

Command (run from the branch checkout):

```
PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
  r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
  r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py \
  r1/tests/test_batch_review_fixes.py r1/tests/test_batch_demo.py
```

| Requirement | Case | Result |
|---|---|---|
| Serial, roster order | `test_serial_concurrency_one_dispatches_in_roster_order` | PASS |
| Two-lane overlapping, distinct keys/names | `test_two_lane_concurrency_starts_both_and_keeps_keys_separate` | PASS |
| Stage binding, changed roster, same ID/digest | `test_stage_binding_refuses_a_changed_roster_with_the_same_id_and_digest` | PASS |
| In-flight GPU reservation in cap admission | `test_cap_admission_reserves_in_flight_charge` | PASS |
| Lost acknowledgement, no duplicate (synthetic) | `test_lost_acknowledgement_is_reconciled_in_place_without_a_duplicate` | PASS |
| Lost acknowledgement on the real subprocess backend | `test_local_lost_acknowledgement_is_not_an_orphan_and_is_not_duplicated` | PASS |
| Intent with no submission, two absence proofs, retry | `test_intent_without_submission_is_proved_absent_twice_then_retried` | PASS |
| Running orphan detection freezes submissions | `test_orphan_remote_freezes_new_submissions` | PASS |
| Completed orphan detection freezes submissions | `test_completed_orphan_is_detected_and_freezes` | PASS |
| Next-attempt directory is not masked as lost ack | `test_next_attempt_directory_is_not_masked_as_a_lost_acknowledgement` | PASS |
| Acknowledged-but-vanished unit freezes | `test_acknowledged_but_vanished_unit_freezes` | PASS |
| Freeze still reconciles a running sibling | `test_freeze_still_collects_a_running_sibling_read_only` | PASS |
| Charge mismatch freezes | `test_charge_mismatch_freezes_before_acceptance` | PASS |
| Disk shortfall (`reserved + peak + 5 GiB`) blocks | `test_disk_shortfall_blocks_without_freezing_or_submitting` | PASS |
| Second failure on one unit stops | `test_second_failure_on_one_unit_stops` | PASS |
| Two distinct roots streak survives a successful retry | `test_infra_streak_survives_a_successful_retry` | PASS |
| Interruption + restart from a new process, no duplicate | `test_restart_from_a_new_process_does_not_resubmit` | PASS |
| A/A restore of the same expected state | `test_a_a_restore_repeats_the_same_expected_state` | PASS |
| Writer fence, stale takeover, guarded acquisition race | `test_writer_fence_blocks_a_second_writer_and_stale_takeover_fences_the_first`, `test_writer_guard_blocks_a_second_process`, `test_acquisition_race_admits_exactly_one_writer` | PASS |
| Replay after a lost snapshot | `test_snapshot_tail_replay_after_a_crash` | PASS |
| Snapshot ahead of log is a stop | `test_snapshot_ahead_of_log_is_a_stop_not_a_guess` | PASS |
| Stage body binding and charge buckets | `test_stage_body_binding_refuses_a_changed_body`, `test_charge_buckets_separate_verified_and_unverified` | PASS |
| Excluded release/gate/C1/scoring/sealed commands, normalised | `test_manifest_refuses_release_gate_c1_scoring_and_sealed_paths`, `test_manifest_refuses_normalised_exclusion_probes`, `test_manifest_refuses_excluded_task_host_and_alias_fields` | PASS |
| Local two-lane isolation, sentinel invisible | `test_two_local_lanes_have_distinct_ownership_paths_and_sentinels` | PASS |
| Cancellation is token-scoped and cannot stop the sibling | `test_cancel_requires_the_ownership_token_and_ends_only_its_own_lane` | PASS |
| Killed wrapper is a terminal infrastructure failure, not a stuck status | `test_killed_wrapper_is_reported_as_an_infrastructure_failure` | PASS |
| tmux adapter idempotent + status parse | `test_tmux_adapter_is_idempotent_by_stable_name_and_parses_status` | PASS |
| GPU visibility/occupancy and sibling-spill refusal | `test_gpu_snapshot_parses_and_detects_sibling_spill` | PASS |
| Round-2 B1: inline code, substitution and foreign scripts refused | `test_batch_review_fixes.py::test_review_b1_exclusion_scan_refuses_inline_code_and_foreign_scripts`, `...::test_review_b1_stage_local_script_is_accepted` | PASS |
| Round-2 B2: in-flight disk reservations | `test_batch_review_fixes.py::test_review_b2_disk_admission_counts_in_flight_reservations` | PASS |
| Round-2 H1: post-launch submit exception is unknown, not retried | `...::test_review_h1_post_launch_submit_exception_is_unknown_and_not_retried` | PASS |
| Round-2 H2: wrapper-only death is ambiguous and not retried | `...::test_review_h2_wrapper_only_death_is_ambiguous_and_never_retried` | PASS |
| Round-2 H3: same-name double submit admits one launcher | `...::test_review_h3_same_name_double_submit_claims_once` | PASS |
| Round-2 H4: missing GPU refuses admission | `...::test_review_h4_missing_gpu_refuses_admission` | PASS |
| Round-2 M4: streak resets after a different root succeeds | `...::test_review_m4_streak_resets_after_a_different_root_succeeds` | PASS |
| Round-2 m1: orphan event and counter | `...::test_review_m1_orphan_is_recorded_and_counted` | PASS |
| Demo builds a stage-local manifest that validates and runs at the tip | `test_batch_demo.py::test_demo_builds_a_stage_local_manifest_that_runs_two_units` | PASS |

**100 new tests pass** (`100 passed`), and the cancellation and full 100-test file set were repeated
without a failure. The development and matched runs use the harness interpreter (Python 3.11.5,
pytest 7.4.0). The matched base-versus-tip result is in §5.

## 4. Real non-evidence demonstration

### 4.1 deepthought, two CPU units, simulated monitor crash and restart

Code copied to `/work/dwong/batch_adapter_20261213/code-b` from branch commit `f78af7237`. **Eight
`r1/batch` modules changed after that commit**, so this is a nominal-path record only, not a tip
record. Its manifest uses the old `python -c` unit command and therefore does not load under the tip
validator (the round-3 B1 hardening); the tip-time demonstration is `demo-c` in §4.1b. Run root
`/work/dwong/batch_adapter_20261213/demo-b`.

1. Session `batch-adapter-demo-20261213c` ran one tick, submitted
   `bdddddddd-3d8c1ad1b4e6-a01` and `bdddddddd-e4c85a2be391-a01`, then exited through `os._exit(9)`
   without releasing the writer lock (simulated crash). The producer journal recorded intent and
   submitted before the session started.
2. About 17.5 s later session `batch-adapter-demo-20261213d` started with `--stale-after 1`, appended
   `writer_takeover`, found both units `running` and did not resubmit them. It polled to `done`,
   verified both receipts, and closed.

Ledger events: `writer_acquired, stage_init, reserve, submitted, reserve, submitted,
writer_acquired, writer_takeover, terminal, charge, receipt, terminal, charge, receipt` —
**two submissions, two verifications, zero duplicate submits**. The stale lock is preserved as
`ledger/writer.stale.09cf7d9d…`. Each unit wrote `artifact.txt`, had exit 0 and a 5.0 s wall time;
total CPU charge 2.3 × 10⁻⁵ CPU-h recorded as **unverified** (the local backend has no independent
scheduler), 0 GPU-h. `stage_body_digest` in the ledger is
`beab34c58aaa8f6895bc3256af8d384d8843e05a6a1579307402734a4788f3b3`. Raw evidence:
`evidence/demo-b/` (`ledger/ledger.jsonl`, `ledger/state.json`, `run/*/status.json`,
`summary.json`, `manifest.json`, `ticks.jsonl` — the two `.jsonl` files are force-added because the
repository ignores `*.jsonl`), `evidence/demo-b-restart.log`. `evidence/demo-b-driver.log` is empty:
the driver printed only at exit and the first session crashed before printing.

The earlier `evidence/demo-a/` is kept as the round-1 record but is superseded: its manifest
`stage_id` was clock-derived and differed from the ledger's, which is review finding 1. `demo-b`
binds a stable, root-derived stage ID and the body digest.

### 4.1b deepthought, SIGKILL mid-batch, restart from a different checkout (tip)

Two **separate copies of the tip code**, `code-c` and `code-d` under
`/work/dwong/batch_adapter_20261213/`, ran against one durable ledger at
`/work/dwong/batch_adapter_20261213/demo-c` (stage `batch-adapter-demo-demo-c`, body digest
`ed6f2c81c80708cc60c528fef7aa7108df516a2d5485f6ce8be39debb857dcf2`). Session
`batch-adapter-demo-20261213e` started from `code-c`, submitted `…-3d8c1ad1b4e6-a01` (job id
3059036) and `…-e4c85a2be391-a01` (job id 3059037), and was killed with `SIGKILL` (monitor pid
3059032) while both units were running; the wrappers kept running. Session `…-f` then started from
the *different* checkout `code-d`, acquired the stale writer (`writer_takeover`, epoch 2), adopted the
same two job ids without a second submission, polled them to `done`, and verified both receipts.
Summary: `submitted=2, verified=2, failed=0, retried=0, orphans=0, frozen=null`; both units exit 0;
2.3 × 10⁻⁵ unverified CPU-h; 0 GPU-h. This closes the round-2 M3 gap for the monitor/adapter kill and
a different-checkout restart. Raw evidence: `evidence/demo-c/` (ledger with `writer.stale.3cd43cdd…`,
run statuses, receipts), `evidence/demo-c/driver-a.log`, `evidence/demo-c/driver-b.log`.

### 4.2 TASL-2, real GPU allocation probe

Session `batch-gpu-probe-20261213b` on the RTX 4090
(`GPU-4d623e76-7587-ee15-a633-46f60d220d94`): before 394 MiB at `2026-12-13T02:01:14Z`, peak
`2026-12-13T02:01:15Z` with a 458 MiB increase, compute-app PID 142638 at 450 MiB on the **expected**
UUID, no sibling GPU (single-card host). `verdict.ok = true`. The probe command requested a 64 MiB
allocation held about 4 s; the JSON records the before/peak snapshots, not the requested size or hold
duration, so the recorded facts are the +458 MiB rise, the expected UUID and PID 142638. Raw evidence:
`evidence/gpu-probe-b.json`, `evidence/gpu-probe-b.log`; the local copy is byte-identical to
`tasl2:/home/dowling/batch_adapter_20261213/gpu-probe-b.json` (sha256 `47fa422f…`), re-checked
read-only this round. The session is gone; the remote run directory is preserved (the local evidence
carries the JSON/log, not the run directory).

Actual use: an estimated **0.0011 GPU-h** on TASL-2 (derived from the 4 s hold, not a scheduler
charge) and **~0.000023 CPU-h** on deepthought, far below the card's 2 GPU-h engineering allowance.
No evidence input, test seed or signed-note campaign was touched.

## 5. Matched full suite

Base and tip were run with the same interpreter (Python 3.11.5), pytest 7.4.0 and
`AR_HARNESS_ROOT` (`…/.compute-supervisor/harness-0af0a49c`, HEAD `0af0a49c4b`), with the same two
environment-dependent ignores:

```
AR_HARNESS_ROOT=<harness> PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider r1/tests \
  --ignore=r1/tests/test_trackp_p4_runner.py --ignore=r1/tests/test_trackp_sft_select_stop.py
```

The tip capture is split into two raw files so the slow `test_c3_a4_freeze.py` file can be verified
on its own; the split is a capture choice, not a reduced selection: part A is every file except
that one, part B is that file alone, and the union is the whole suite.

| Side | Result | Log |
|---|---|---|
| base `70ba7fce` (whole suite) | **155 failed, 5564 passed, 183 skipped, 25 errors, 2 warnings** in 1990.80 s | `evidence/suite-base.txt` |
| tip `23075b56f` part A (all but `test_c3_a4_freeze.py`) | **155 failed, 5605 passed, 183 skipped, 25 errors** in 1700.91 s | `evidence/suite-tip.txt` |
| tip `23075b56f` part B (`test_c3_a4_freeze.py` alone) | **32 passed** in 90.49 s | `evidence/suite-tip-a4.txt` |
| tip union | **155 failed, 5637 passed, 183 skipped, 25 errors** | `evidence/suite-compare.txt` |

Failure-ID comparison: base 155 failed + 25 errors = 180 IDs; tip part A has the same 180 IDs;
**0 new and 0 missing**. Part B adds no failure. `evidence/suite-compare.txt` is the side-by-side
output of `evidence/compare_suite.py`.

The +73 passed at `23075b56f` is the 73 new batch tests (base has none). Later review rounds add 24
more regression tests, so the six-file batch set is 100 tests (all passing); `r1/batch` is imported
only by `r1/tests/test_batch_*`, so no other test's outcome can change with those commits. The
full-suite failure set is therefore unchanged on the final tip.

## 6. Limits and explicit non-claims

- **`tmux-ssh` is unit-tested, not run against a remote host.** The deepthought run used the
  local-subprocess backend on the authorised host. A future remote stage should exercise
  `TmuxAdapter` with its SSH runner on one non-evidence fixture before enabling production.
- **No HTCondor backend.** The batch protocol card names the host adapter, not a scheduler port; the
  local/tmux backends cover the T0/T1 lanes. Adding HTCondor needs its own reviewed unit and job-ID
  evidence.
- **One GPU, one probe.** The GPU probe proves visibility and occupancy on the expected UUID; the
  two-lane sibling-spill refusal is tested synthetically, not with two live GPU lanes. Two live lanes
  need two free cards and a separate authorised block.
- **No independent charge on the local backend.** The local wrapper reports `rusage`; the monitor
  records it as unverified. An HTCondor/scheduler backend must supply `scheduler_charge`; a production
  manifest leaves `accounting.require_independent_charge` at `true`, so a missing report freezes.
- **No production stage is enabled.** `authorization.authorized` is a claim the Coordinator records;
  the monitor refuses an unauthorised manifest, but no manifest here authorises a study.
- **Local schema handshake open.** `SCHEMA.md` is the proposed interchange; the card asked to agree
  it through reports. Local's confirmation or amendment is the remaining pair dependency.
- **GPU admission is pre-spawn only.** The monitor refuses a missing `gpu_uuid`, a card with any
  listed compute app that is not ours (even at low used memory), and a card whose used memory is
  above 64 MiB with **no** listed compute app (a display/container/stale context is treated as
  foreign-held). It still cannot
  attribute a child allocation to a card, so the post-spawn occupancy check (`assert_visible`)
  remains a service-level smoke and is not claimed here.
- **The command validator is strict by design.** It identifies exactly one stage-local script;
  arguments after it are the script's own argv and may be path-valued. It refuses a second
  executable or a valued flag before the script, and the pre-script flag set is limited to the
  reviewed no-value forms (`--` and `-I` are accepted; `-c`, `-m`, `-W`, ... are refused). A stage
  needing a second executable must extend the reviewed validator. This is a current limit, not a
  general-purpose job launcher.
- **Direct wrapper calls are not the production path.** The monitor always supplies the approved
  roots, script index and both digests. A direct `python -m r1.batch.wrapper` call without
  `--allowed-root` uses a compatibility/test fallback and is not covered by the execution-time
  check; production code must come through the monitor.
- **Bare executable names are PATH-trusted.** A path-valued `command[0]` is hashed and re-checked;
  a bare allowlisted name (`python3`) resolves from the inherited trusted PATH and is not
  content-bound.
- **The 4.2 GPU probe is pre-F5 evidence.** Its card showed 394 MiB used and no listed app, which the
  tightened `assert_free` now refuses. The probe is retained as a historical non-evidence receipt; no
  re-run was authorised.
- **No live request-ID/port/cache/service-context isolation.** The two-lane tests cover distinct
  tokens, keys, run dirs, artifacts and a sentinel; a live service pair with distinct ports and
  caches was not run.
- **Interruption.** `demo-b` kills the monitor and restarts it from the same copy; `demo-c` (§4.1b)
  kills the monitor and adapter with `SIGKILL` mid-batch and restarts from a *different* checkout
  against the same ledger, with zero duplicates and a clean reconciliation. A wrapper-only `SIGKILL`
  remains a status-path test, not an end-to-end demo.
- **A status read before the wrapper's first write freezes read-only.** `SubprocessAdapter.submit`
  returns after `Popen`; if the very next tick reads the status before the wrapper has written
  `status.json`, the unit is `absent` and the monitor freezes rather than resubmit. The production
  loop is 60 s, so this window is negligible; a sub-second test loop must allow the wrapper to write
  (the demo test waits 0.2 s per tick).
- **A/A is not a full pre-action restore.** The tests repeat a command and compare artifacts, pins
  and charge; they do not snapshot/restore the pre-action ledger, RNG, seeds, model version or caches.
- **A corrupt status/state file can traceback.** The monitor freezes on a torn event line and on a
  snapshot ahead of the log, but a corrupt `status.json` or `state.json` still raises out of the
  tick (round-3 F10, non-blocking); it never submits or duplicates.
- **Default receipt checks are thin.** Without `required_artifacts`/`expected_pins`, the monitor
  verifies state/exit/token/unit key and artifact presence, not command/seed/arm against the reserve;
  Local's validator is the other half of the interchange.

## 7. Round-1 independent review and closure

The first fresh-agent review (`review-20261213-a`, preserved as
[`REVIEW-20261213-a-CHANGES-REQUIRED.md`](REVIEW-20261213-a-CHANGES-REQUIRED.md)) returned **CHANGES
REQUIRED** with six blocking, two high and two minor findings. This delivery closes them as follows.

| Finding | Closure |
|---|---|
| 1 stage not bound after first tick | ledger stores and compares `stage_id`, `stage_digest` and canonical `stage_body_digest`; monitor freezes on mismatch; test added |
| 2 cap admission ignored in-flight reservations | `begin_attempt` records `reserved_charge`; `_admit` adds reserved, submitted, running, unknown and retry-pending charges; test added |
| 3 retry streak erased by a retry | `infra_roots` is durable in the ledger and is not reset by a successful retry; test added |
| 4 exclusion scan bypassable | normalised stem scan over command, root and host fields; the review's five probes and a split-string probe are tests |
| 5 cancellation racy/flaky | handlers installed before the first status write, post-`Popen` re-check, process-group signal; child no longer inherits a blocked mask; 8/8 repeated runs PASS |
| 6 charge reconciliation self-comparison | independent probe/scheduler report only; otherwise `unverified_charges`; `verified_utc` written; `require_independent_charge` default true; test added |
| 7 completed orphans invisible | `scan_orphans` flags unaccounted `done`/`failed` directories; next-attempt names are not masked; tests added |
| 8 freeze stopped read-only reconciliation | reconcile loop continues after a freeze; sibling collected and verified; test added |
| 9 stale-fence check-then-act | `writer.guard` `flock` around acquire/heartbeat/append/release; acquisition-race test added |
| 10 test/evidence gaps | 100 tests (from 37), new-process restart, A/A pins/sentinel, stage/cap/streak/orphan tests, killed-wrapper liveness, complete suite logs |

## 7b. Round-2 independent review and closure

The second fresh review (`reviewer-batch`, preserved as
[`REVIEW-20261213-b-CHANGES-REQUIRED.md`](REVIEW-20261213-b-CHANGES-REQUIRED.md)) returned **CHANGES
REQUIRED** with B1–B2, H1–H4 and M1–M6/m1–m4. This revision closes the blocking and high findings:

| Finding | Closure |
|---|---|
| B1 exclusion still bypassable | inline-code flags, shell substitution and script paths outside `host.run_root`/`host.code_root` are refused; `chr()`, base64, `bash -lc` and `/tmp/x.py` probes are tests |
| B2 disk ignored in-flight reservations | `reserved_charge` carries `reserved_bytes`/`peak_bytes`; `_admit` sums every live unit into `disk_admission`; test with 10 GiB free and two 3 GiB units admits one |
| H1 post-launch submit exception retried | generic submit exceptions record `unknown`, not terminal/retry; the next tick reconciles by name; test asserts one job and no resubmission |
| H2 wrapper-only death left the child alive | the adapter reads `child_pid`; a live child reports `unknown` and the monitor freezes on the ambiguous state; test kills only the wrapper |
| H3 stable-name TOCTOU | an `O_EXCL` `claim` admits exactly one local launcher; the loser adopts or reports lost acknowledgement; two-thread test asserts one start |
| H4 GPU probe not wired | a root naming `gpu_uuid` is admitted through `default_probe` when no probe is injected; a missing UUID is blocked; test |
| M4 streak never reset | `_update_infra_streak` keeps a same-root retry success, resets on a different root's success and persists the list via an `infra_streak` event; test |
| M1 thinner receipts | documented as a limit; the monitor's checks and Local's validator are the two halves |
| M2 request-ID/port/cache/service contexts | documented as a non-claim: a live service pair was not run; distinct tokens, keys, run dirs, artifacts and the sentinel are tested |
| M3 interruption only partly demonstrated | closed for the monitor/adapter kill and a different-checkout restart (`demo-c`, §4.1b); a wrapper-only kill remains a status-path test |
| M5 stale demo provenance | corrected: the `demo-b` record ran `f78af7237`; the tip demo is repaired (stage-local unit scripts, because the B1 hardening refuses `python -c`) and re-run as `demo-c` (§4.1b); `test_batch_demo.py` pins it |
| M6 A/A is not a full pre-action restore | documented as a non-claim; the stage-specific snapshot of ledger/RNG/seeds/model/budgets/caches belongs to the first authorised stage |
| m1 orphan event missing | `record_orphan` is emitted before the freeze and `counters.orphans` increments; test |
| m2 unsupported claims | "two seconds" corrected to ~17.5 s; the 64 MiB/4 s size and the 0.0011 GPU-h figure are marked as estimates not recorded in the JSON |
| m3 duplicate tick id | documented: the restart resets the demo's tick counter; the raw stream is ambiguous but the ledger is authoritative |
| m4 narrow races | `frozen()` is read once; a torn event line raises `LedgerCorrupt` |

## 7c. Round-3 independent review and closure

A third fresh review (`reviewer-batch-c`, preserved as
[`REVIEW-20261213-c-FINAL.md`](REVIEW-20261213-c-FINAL.md)) reviewed `7f3dd91a` and returned
**CHANGES REQUIRED** with F1–F6. This revision closes them:

| Finding | Closure |
|---|---|
| F1 exclusion scan carried foreign scripts/executors | `manifest._check_command` is now an **allowlist**: only `python*`, `bash`, `sh`, `dash`, `zsh` may start a unit, exactly one script argument must resolve (symlinks included) under `host.run_root`/`host.code_root`, and `-m` joins the refused inline flags. `awk`, `ssh`, `env`, `xargs` and `perl` probes are tests. |
| F2 dead wrapper before `child_pid` retried with a live child | a `running`/`pending` status whose wrapper pid is dead and whose `child_pid` was never written is now `unknown` (ambiguous), so the monitor freezes; only a recorded dead child is a retryable `infrastructure_node`. A regression test pins the window. |
| F3 negative reservations defeated the disk margin | `manifest.validate` refuses negative `reserved_bytes`/`peak_bytes` (and negative charge fields/caps); `receipts.disk_admission` refuses a negative reservation itself. Tests. |
| F4 lost-ack roots never entered the durable streak; absence checks persisted | the absent path writes `infrastructure_lost_ack` into the terminal evidence and an `infra_streak` event; a new attempt clears `absence_checks`. Two distinct lost-ack roots now stop the second retry. Tests. |
| F5 GPU memory without a listed app was admitted | `gpu.assert_free` refuses a card with more than 64 MiB used and no listed compute app. Test. |
| F6 false/stale README and evidence claims | `demo-b` provenance corrected (eight `r1/batch` modules changed after `f78af7237`; its `python -c` manifest does not load under the tip validator), its `ledger.jsonl`/`ticks.jsonl` are force-added, the empty driver log is explained, the six-file test command and then-current test count are current, and §5 carries the completed tip captures. |

## 7d. Round-4 independent review and closure

A fourth fresh review (`reviewer-batch-d`, preserved as
[`REVIEW-20261213-d-FINAL.md`](REVIEW-20261213-d-FINAL.md) and its
[`REVIEW-VERDICT-d.json`](REVIEW-VERDICT-d.json)) reviewed `d289cb405` and returned
**CHANGES REQUIRED**. This revision closes the blocking findings:

| Finding | Closure |
|---|---|
| F1 relative symlink and foreign executable named `python3` | relative script and executable paths are now refused; scripts must be absolute paths under the stage roots; every symlink is resolved by `_is_under`, including one placed in the per-attempt `run_dir`, and the wrapper re-checks the resolved target immediately before `Popen` so a post-validation symlink is refused; a path-valued executable must also be stage-local, so a foreign binary merely named `python3` is refused. Regression tests cover the attempt-dir symlink and the foreign executable. |
| F5 listed foreign app at low used memory was admitted | `gpu.assert_free` now checks `snap.apps` before the `used <= 64 MiB` early return, so any listed foreign compute app is refused even on a nearly idle card; the README claim and a regression test match the code. |
| F6/F8 stale evidence and documentation | `suite-env.txt` names the real `23075b56f` part-A capture; the round-3 and round-4 reviews are tracked in the report directory; the split is stated as a capture choice (not a 20-minute limit); the file table names all six test files; the then-current batch count was 92 (74 + 12 + 6); and the stale count is corrected. |

Conditions taken: the adapter `unknown` wording now says the ledger unit stays `running` until the
freeze; `infra_streak` is in the SCHEMA event list; `cap_admission` refuses negative inputs; the
4.2 GPU probe is marked pre-F5 evidence (the card it used would now be refused); and the strict
one-script command rule is documented as a current limit rather than a general-purpose launcher.

## 7e. Round-5 to round-7 reviews and closure — execution-time command check

The fifth and sixth fresh reviews (`reviewer-batch-e`, `reviewer-batch-f`; preserved as
`REVIEW-20261213-e-FINAL.md` / `REVIEW-VERDICT-e.json` and `REVIEW-20261213-f-FINAL.md` /
`REVIEW-VERDICT-f.json`) closed the relative-path and `code_root` parts of the earlier F1 finding,
but the seventh (`reviewer-batch-g`, `REVIEW-20261213-g-FINAL.md` / `REVIEW-VERDICT-g.json`)
returned **CHANGES REQUIRED**: the exact round-6 TOCTOU was closed, while four validate-then-plant
variants still executed foreign code through the real monitor — the path-valued executable, a
valued interpreter flag (`-W`) occupying the script slot, a `code_root` parent-directory symlink,
and a same-filesystem hardlink.

This revision closes them by binding validation and execution to the same approved command:

| Finding | Closure |
|---|---|
| executable TOCTOU (F1-a) | `manifest.validate` requires a path-valued executable to be an existing regular non-symlink file under the stage roots; `Root` records the script index and sha256; the monitor passes both roots, the index and the digest to the wrapper; the wrapper re-checks `command[0]`, the exact script index, both roots and the digest immediately before `Popen`. |
| `-W` decoy / wrong absolute argument (F1-b) | interpreter and shell flags are restricted to reviewed no-value flags; valued or unknown flags are refused at validation, so a flag value cannot occupy the script slot. The script index is recorded at validation instead of being re-derived from the first absolute argument. |
| `code_root` parent symlink (F1-c) | both `host.run_root` and `host.code_root` are passed to the wrapper; the resolved executable and script must remain under one of them. |
| hardlink or rename after validation (F1-d) | the script sha256 recorded at validation is recomputed immediately before `Popen`; changed content is refused even when the path is a regular file. |
| documentation | §2 and SCHEMA now state the narrower truth: validation requires a regular non-symlink script, and the wrapper re-checks the exact validated index/digest against both approved roots. |

The new regressions cover both validation refusals and end-to-end refusals through
`Monitor` + `SubprocessAdapter`; the foreign sentinel is absent in every execution-path case.
At that revision the six-file batch set was **97 passed** (11 + 19 + 6 + 24 + 36 + 1).

## 7f. Round-8 re-review and closure — executable digest and command grammar

The eighth fresh review (`reviewer-batch-h`, `REVIEW-20261213-h-FINAL.md` / `REVIEW-VERDICT-h.json`)
confirmed the four round-7 probes closed, then returned **CHANGES REQUIRED** for three residuals:

| Finding | Closure |
|---|---|
| H1 executable content unbound | validation records the sha256 of a path-valued executable as well as the script; the monitor passes it to the adapter and wrapper, which recompute both immediately before `Popen`. A hardlinked or renamed executable is refused. |
| H2 digest/index enforcement was opt-in | `SubprocessAdapter` and `TmuxAdapter` refuse to submit when approved roots are supplied without the script index/digest (and, for a path-valued executable, its digest); the wrapper refuses the same incomplete request. |
| H3 options after the script were refused | the flag allowlist applies only before the script index. Arguments after the script are unit data, so ordinary options (`--config`, `-c`, ...) are accepted; a valued flag before the script is still refused. |
| H4 documentation | the README/SCHEMA text names the narrower enforcement (executable and script hashes, exact index, both roots) and the example no longer uses `-m`. |

The residual check-then-`Popen` race (H5) remains a documented limit: the wrapper recomputes the
digests immediately before `Popen`, and a same-user process that can replace a file in that narrow
window could still race it. A production stage keeps its roots writable only to its own units.

The tmux backend has the same class of residual at `new-session`: the fence is re-checked
immediately before the call, but a takeover that lands during the final ssh round-trip can still
start both sessions.  `scan_duplicates` freezes the stage on the next tick once the earlier
session is visible; it does not prevent the overlap.

The six-file batch set is **100 passed** (11 + 19 + 6 + 24 + 39 + 1).

## 8. Card discrepancies and open items

- The card says "pair with Local card `local/20261213-03`", but the 13 Dec queue lists
  `local/20261213-02` as the batch manifest/ledger/validator unit and `local/20261213-03` as the C1
  chain rebind. This delivery pairs with `local/20261213-02`; the schema note is addressed `for: local`.
- `TmuxAdapter.status`/`cancel` use `tmux has-session`-style stable names; a remote host whose tmux
  server is not running returns `absent`, not an error. The monitor freezes rather than guessing when
  an acknowledged unit is absent.
- The writer's `stale_after_s` default is 120 s; a deliberate crash/restart demonstration needs a
  lower value (`--stale-after 1`) or a 2-minute wait. Production should keep the default.
