# Batch host adapter, monitor and recovery — `compute/20261213-02`

**Engineering, non-evidence. Base `origin/main` `70ba7fce`; planning revision
`codex/paper-bc-restart-dec13` `d24a0159`. 13 December 2026.** This delivery
authorizes no stage, release, read or production campaign. It is the Compute row
of `docs/r1/runbooks/BATCH_EXECUTION.md` §5 and the adapter/monitor half of the
pair with Local's manifest/ledger/validator (`local/20261213-02`; the card text
names `local/20261213-03`, but that card is the C1 rebind — see §7).

## 1. What is in it

| File | Purpose |
|---|---|
| `r1/batch/manifest.py` | `r1.batch.stage/v1` validation, exclusion scan, capability refusal |
| `r1/batch/ledger.py` | durable append-only ledger, fenced writer, snapshot + tail replay, unit state machine |
| `r1/batch/adapter.py` | `SyntheticAdapter`, `SubprocessAdapter`, `TmuxAdapter`; stable-name idempotency |
| `r1/batch/wrapper.py` | one unit runner: refuses duplicate start, writes `status.json`, charge, pins, artefact hashes |
| `r1/batch/monitor.py` | independent tick/loop: reconcile → collect → verify → freeze → refill |
| `r1/batch/receipts.py` | receipt checks, charge reconciliation, disk/cap admission, retry rules |
| `r1/batch/gpu.py` | `nvidia-smi` visibility/occupancy probe; torch or ctypes CUDA allocation |
| `r1/batch/demo.py` | `ENGINEERING_ONLY` two-unit demonstration and simulated-crash restart |
| `r1/tests/test_batch_ledger.py` | fencing, intent-before-submit, replay, freeze |
| `r1/tests/test_batch_monitor.py` | serial, two-lane, lost ack, absence, retry, orphan, charge, disk, interruption, A/A |
| `r1/tests/test_batch_isolation.py` | two local lanes, sentinel, cancellation, A/A, tmux idempotency |
| `r1/tests/test_batch_admission.py` | manifest/exclusion, admission, receipt, retry, GPU parse |

The interchange contract (manifest, events, status, receipt) is in
[`SCHEMA.md`](SCHEMA.md).

## 2. Safety properties

- **Intent before submission.** `begin_attempt` appends and fsyncs a `reserve`
  event and writes `intent-<n>.json` before `adapter.submit` is called.
- **One writer.** `writer.lock` is `O_EXCL`; a fresh lock returns
  `WriterBusy`, a stale lock is renamed to `writer.stale.<token>` and the old
  process's next append raises `Fenced`.
- **Never duplicate a live attempt.** The stable remote name is queried first;
  an existing status returns the existing submission. A lost acknowledgement
  leaves the unit `unknown` and reconciles in place.
- **No silent re-dispatch after a vanished acknowledged job.** An acknowledged
  unit that disappears from the adapter freezes the stage.
- **No scheduler path to evidence.** Manifest commands naming release, gate,
  C1, scoring, unblinding or sealed paths are refused before any ledger write;
  there is no adapter method that reads a label partition.
- **Ledger corruption is a stop.** A snapshot ahead of the event log raises
  `LedgerCorrupt`; a missing acknowledgement is never assumed idle.

## 3. Test matrix

Command (run from the branch checkout, harness env pinned for the repo tests):

```
AR_HARNESS_ROOT=<harness checkout> PYTHONPATH=<checkout> \
  python3 -m pytest -q -p no:cacheprovider \
  r1/tests/test_batch_ledger.py r1/tests/test_batch_monitor.py \
  r1/tests/test_batch_isolation.py r1/tests/test_batch_admission.py
```

| Requirement | Case | Result |
|---|---|---|
| Serial, roster order | `test_serial_concurrency_one_dispatches_in_roster_order` | PASS |
| Two-lane overlapping, distinct keys/names | `test_two_lane_concurrency_starts_both_and_keeps_keys_separate` | PASS |
| Lost acknowledgement, no duplicate (synthetic) | `test_lost_acknowledgement_is_reconciled_in_place_without_a_duplicate` | PASS |
| Lost acknowledgement on the real subprocess backend, no orphan and no duplicate | `test_local_lost_acknowledgement_is_not_an_orphan_and_is_not_duplicated` | PASS |
| Intent with no submission, two absence proofs, retry | `test_intent_without_submission_is_proved_absent_twice_then_retried` | PASS |
| Orphan detection freezes submissions | `test_orphan_remote_freezes_new_submissions` | PASS |
| Charge mismatch freezes | `test_charge_mismatch_freezes_before_acceptance` | PASS |
| Disk shortfall (`reserved + peak + 5 GiB`) blocks | `test_disk_shortfall_blocks_without_freezing_or_submitting` | PASS |
| Second failure on one unit stops | `test_second_failure_on_one_unit_stops` | PASS |
| Two distinct roots streak rule | `test_retry_requires_allowlist_first_failure_and_one_distinct_root` | PASS |
| Interruption + restart from a new process, no duplicate | `test_interruption_and_restart_from_a_new_process_does_not_resubmit` | PASS |
| A/A restore of the same expected state | `test_a_a_restore_repeats_the_same_expected_state` | PASS |
| Writer fence and stale takeover | `test_writer_fence_blocks_a_second_writer_and_stale_takeover_fences_the_first` | PASS |
| Replay after a lost snapshot | `test_snapshot_tail_replay_after_a_crash` | PASS |
| Snapshot ahead of log is a stop | `test_snapshot_ahead_of_log_is_a_stop_not_a_guess` | PASS |
| Excluded release/gate/C1/scoring/sealed commands | `test_manifest_refuses_release_gate_c1_scoring_and_sealed_paths` | PASS |
| Local two-lane isolation, sentinel invisible | `test_two_local_lanes_have_distinct_ownership_paths_and_sentinels` | PASS |
| Cancellation is token-scoped and cannot stop the sibling | `test_cancel_requires_the_ownership_token_and_ends_only_its_own_lane` | PASS |
| tmux adapter idempotent + status parse | `test_tmux_adapter_is_idempotent_by_stable_name_and_parses_status` | PASS |
| GPU visibility/occupancy and sibling-spill refusal | `test_gpu_snapshot_parses_and_detects_sibling_spill` | PASS |

**37 new tests pass** (`37 passed in 3.22s`, Python 3.11.5, pytest 7.4.0).
The matched full-suite base-versus-tip result is in §5.

## 4. Real non-evidence demonstration

### 4.1 deepthought, two CPU units, simulated monitor crash and restart

Code copied to `/work/dwong/batch_adapter_20261213/code`; run root
`/work/dwong/batch_adapter_20261213/demo-a`.

1. Session `batch-adapter-demo-20261213a` ran one tick, submitted
   `bdddddddd-3d8c1ad1b4e6-a01` and `bdddddddd-e4c85a2be391-a01`, then exited
   through `os._exit(9)` without releasing the writer lock (simulated crash).
   Producer journal: intent + submitted recorded before the session started.
2. Two seconds later session `batch-adapter-demo-20261213b` started with
   `--stale-after 1`, took over the stale fence, found both units `running`
   and did not resubmit them. It polled to `done`, verified both receipts and
   charges, and closed.

Ledger events: `writer_acquired, stage_init, reserve, submitted, reserve,
submitted, writer_acquired, poll, poll, terminal, charge, receipt, terminal,
charge, receipt` — **two submissions, two verifications, zero duplicate
submits**. The stale lock is preserved as
`ledger/writer.stale.345fa871…`. Each unit wrote `artifact.txt`, had exit 0 and
a 25.08 s wall time; total CPU charge 2.3 × 10⁻⁵ CPU-h, 0 GPU-h. Raw evidence:
`evidence/demo-a/` (`ledger/`, `run/*/status.json`, `summary.json`, logs).
The preserved `ticks.jsonl` was written before a cosmetic cumulative-counter
field was added to the tick summary; `summary.json` and `ledger/state.json` are
the authoritative counts (2 submitted, 2 verified).

### 4.2 TASL-2, real GPU allocation probe

Session `batch-gpu-probe-20261213a` on the free RTX 4090
(`GPU-4d623e76-…`): before 394 MiB, peak 852 MiB with compute-app PID 55005 on
the **expected** UUID, no sibling GPU (single-card host). `verdict.ok = true`,
64 MiB held ~4 s. Raw evidence: `evidence/gpu-probe.json`, `gpu-probe.log`; the local copy is
byte-identical to `tasl2:/home/dowling/batch_adapter_20261213/gpu-probe.json`
(sha256 `428a98e61bf1d0508c23f0c6ebb96fa9d00a2eee4b6a687d4144f0e3445dd275`), re-checked read-only
this round. The session is gone and the run directory is preserved.

Actual use: **0.0011 GPU-h** on TASL-2 and **~0.000023 CPU-h** on deepthought,
far below the card's 2 GPU-h engineering allowance. No evidence input, test
seed or signed-note campaign was touched.

## 5. Matched full suite

`r1/tests` was run on the base (`70ba7fce`) and on this branch with the same
Python, pytest and `AR_HARNESS_ROOT`:

| Side | Result | Log |
|---|---|---|
| base `70ba7fce` | _filled by the delivery run_ | `docs/r1/reports/batch_adapter_20261213/evidence/suite-base.txt` |
| branch tip | _filled by the delivery run_ | `…/suite-tip.txt` |

The branch adds only `r1/batch/`, four new test files and this documentation;
no existing module is modified.

## 6. Limits and explicit non-claims

- **`tmux-ssh` is unit-tested, not run against a remote host.** The deepthought
  run used the local-subprocess backend on the authorised host. A future remote
  stage should exercise `TmuxAdapter` with its SSH runner on one non-evidence
  fixture before enabling production.
- **No HTCondor backend.** The batch protocol card names the host adapter, not a
  scheduler port; the local/tmux backends cover the T0/T1 lanes. Adding HTCondor
  would need its own reviewed unit and job-ID evidence.
- **One GPU, one probe.** The GPU probe proves visibility and occupancy on the
  expected UUID; the two-lane sibling-spill refusal is tested synthetically
  (`test_gpu_snapshot_parses_and_detects_sibling_spill`), not with two live GPU
  lanes. Two live lanes need two free cards and a separate authorised block.
- **No production stage is enabled.** `authorization.authorized` is a claim the
  Coordinator records; the monitor refuses an unauthorised manifest, but no
  manifest here authorises a study.
- **Local schema handshake open.** `SCHEMA.md` is the proposed interchange; the
  card asked to agree it through reports. Local's confirmation or amendment is
  the remaining pair dependency.

## 7. Card discrepancies and open items

- The card says "pair with Local card `local/20261213-03`", but the 13 Dec queue
  lists `local/20261213-02` as the batch manifest/ledger/validator unit and
  `local/20261213-03` as the C1 chain rebind. This delivery pairs with
  `local/20261213-02`; the schema note is addressed `for: local`.
- `TmuxAdapter.status`/`cancel` use `tmux has-session`-style stable names; a
  remote host whose tmux server is not running returns `absent`, not an error.
  The monitor freezes rather than guessing when an acknowledged unit is absent.
- The writer's `stale_after_s` default is 120 s; a deliberate crash/restart
  demonstration needs a lower value (`--stale-after 1`) or a 2-minute wait.
  Production should keep the default.
