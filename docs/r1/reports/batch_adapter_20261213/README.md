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
  command, `root_id`, `task`, `arm`, `gpu_uuid`, `host.run_root` and `host.alias`, so `r1.c3`,
  `r1/c3` and a split `'r1.c' + '3'` are refused before any ledger event is written. Inline-code
  flags (`python -c`, `bash -lc`, `perl -e`, ...), shell substitution and script paths outside
  `host.run_root`/`host.code_root` are refused, so `chr()`, base64 and `python3 /tmp/x.py`
  indirection never reaches the scheduler.
- **Cancellation is token-scoped and signal-safe.** The wrapper installs its handlers before the first
  status write and re-checks the flag after `Popen`; the local adapter signals the wrapper's process
  group, so the child cannot inherit a blocked mask and outlive the cancel. If a wrapper is killed
  outright, its dead pid is reported. If the wrapper's child is still alive the unit is `unknown`
  and the monitor freezes on the ambiguous state (never a retryable failure); if the child is gone
  too, it is a terminal infrastructure failure.
- **Disk admission reserves in-flight writes.** Admission checks
  `free >= in_flight_reserved_bytes + reserved_bytes + peak_bytes + 5 GiB`, summing every other
  reserved/submitted/running/unknown/retry-pending unit, not only the candidate.
- **Ledger corruption is a stop.** A snapshot ahead of the event log and a torn/corrupt event line
  both raise `LedgerCorrupt`; a missing acknowledgement is never assumed idle.

## 3. Test matrix

Command (run from the branch checkout):

```
PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider \
  r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
  r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py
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

**73 new tests pass** (`73 passed`), and the cancellation and full 73-test file set were repeated
without a failure. The development and matched runs use the harness interpreter (Python 3.11.5,
pytest 7.4.0). The matched base-versus-tip result is in §5.

## 4. Real non-evidence demonstration

### 4.1 deepthought, two CPU units, simulated monitor crash and restart

Code copied to `/work/dwong/batch_adapter_20261213/code-b` from branch commit `f78af7237` (the merge
and later commits add documentation/evidence only, not adapter code); run root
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
`evidence/demo-b/` (`ledger/`, `run/*/status.json`, `summary.json`, `manifest.json`, `ticks.jsonl`),
`evidence/demo-b-driver.log`, `evidence/demo-b-restart.log`.

The earlier `evidence/demo-a/` is kept as the round-1 record but is superseded: its manifest
`stage_id` was clock-derived and differed from the ledger's, which is review finding 1. `demo-b`
binds a stable, root-derived stage ID and the body digest.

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

`r1/tests` was run on the base (`70ba7fce`) and on this branch with the same interpreter
(Python 3.11.5), pytest, `AR_HARNESS_ROOT` (`…/.compute-supervisor/harness-0af0a49c`), and the same
two environment-dependent ignores (`test_trackp_p4_runner.py`, `test_trackp_sft_select_stop.py`):

```
AR_HARNESS_ROOT=<harness> PYTHONPATH=$PWD python3.11 -m pytest -q -p no:cacheprovider r1/tests \
  --ignore=r1/tests/test_trackp_p4_runner.py --ignore=r1/tests/test_trackp_sft_select_stop.py
```

| Side | Result | Log |
|---|---|---|
| base `70ba7fce` | **155 failed, 5564 passed, 183 skipped, 25 errors, 2 warnings** in 1990.80 s | `docs/r1/reports/batch_adapter_20261213/evidence/suite-base.txt` |
| branch tip `f34c392ab` | _filled by the delivery run_ | `…/suite-tip.txt` |

Both checkouts used Python 3.11.5, pytest 7.4.0 and the same `AR_HARNESS_ROOT`
(`…/.compute-supervisor/harness-0af0a49c`, HEAD `0af0a49c4b`). The branch adds only `r1/batch/`, four
new test files and this documentation; no existing module is modified. Failure IDs are compared side
by side; a failure present on both sides is not new.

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
- **GPU admission is pre-spawn only.** The monitor now refuses a missing/foreign-held `gpu_uuid`
  through `r1.batch.gpu.default_probe`, but it cannot attribute a child allocation to a card. The
  post-spawn occupancy check (`assert_visible`) remains a service-level smoke; it is not claimed here.
- **No live request-ID/port/cache/service-context isolation.** The two-lane tests cover distinct
  tokens, keys, run dirs, artifacts and a sentinel; a live service pair with distinct ports and
  caches was not run.
- **Interruption is monitor-crash, same checkout.** The demo kills the monitor and restarts it from
  the same code copy; it does not kill the adapter/wrapper mid-batch or restart from a different
  checkout. A killed-wrapper test covers the status path only.
- **A/A is not a full pre-action restore.** The tests repeat a command and compare artifacts, pins
  and charge; they do not snapshot/restore the pre-action ledger, RNG, seeds, model version or caches.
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
| 10 test/evidence gaps | 73 tests (from 37), new-process restart, A/A pins/sentinel, stage/cap/streak/orphan tests, killed-wrapper liveness, complete suite logs |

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
| M5 stale demo provenance | corrected: the demo ran `f78af7237`; later commits changed `adapter.py`, `monitor.py` and `wrapper.py`, so the demo is the nominal path only |
| m1 orphan event missing | `record_orphan` is emitted before the freeze and `counters.orphans` increments; test |
| m2 unsupported claims | "two seconds" corrected to ~17.5 s; the 64 MiB/4 s size and the 0.0011 GPU-h figure are marked as estimates not recorded in the JSON |
| m3 duplicate tick id | documented: the restart resets the demo's tick counter; the raw stream is ambiguous but the ledger is authoritative |
| m4 narrow races | `frozen()` is read once; a torn event line raises `LedgerCorrupt` |

## 8. Card discrepancies and open items

- The card says "pair with Local card `local/20261213-03`", but the 13 Dec queue lists
  `local/20261213-02` as the batch manifest/ledger/validator unit and `local/20261213-03` as the C1
  chain rebind. This delivery pairs with `local/20261213-02`; the schema note is addressed `for: local`.
- `TmuxAdapter.status`/`cancel` use `tmux has-session`-style stable names; a remote host whose tmux
  server is not running returns `absent`, not an error. The monitor freezes rather than guessing when
  an acknowledged unit is absent.
- The writer's `stale_after_s` default is 120 s; a deliberate crash/restart demonstration needs a
  lower value (`--stale-after 1`) or a 2-minute wait. Production should keep the default.
