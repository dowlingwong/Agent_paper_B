# Compute -75 add. 141 — independent technical review of Local -83 (decision-boundary checkpoint)

- **Card:** `tasks/compute/20261219-75-h200-single-card-dual-service-test.md`, addendum 141 (coord a512161af / 1382c08fa).
- **Order kept:** add. 140 was committed first (code `7854f96b2`, report coord/compute `fe4a2ef7c`).
- **Target:**
  - packet `reports/20261220-83-decision-boundary-checkpoint-packet.md` (coord/local `64c1ec009`);
  - code `ce5cfafdc15ead02fd99a5a03d34f3e8ee9e680f` on `local-20261220-83-b4f-decision-boundary-checkpoint`, base `1b9ba6e89`;
  - harness pin `9bb416805175149eb87b71f28d77530572aa4bce`.
- **Mode:** Tier 2, Mac CPU only.
  - The code is a `git archive` export of ce5cfafdc under `.compute-supervisor/work-rbc-75-add141/tip` (not a worktree; no branch).
  - Local's files were read and imported, never edited.
  - No GPU, remote host, contact or spending.
- **Read with:** the Science ruling `B4F_CHECKPOINT_PACKET_SCIENCE_RULING.md` (ACCEPT, design only). I reviewed the code itself, which the ruling's "Limits" section says Science did not inspect.

## Verdict: **ACCEPT WITH MINORS** — the prototype as a Tier 2 investigation; this is not a clearance for integration

- The prototypes do what the packet says for the paths the tests drive.
- The 151 tests reproduce (see Tests).
- I found no replay, no rollback and no terminal-STOP override.
- **But** several protocol checks pass by *absence* of an observation, and the matched driver hard-codes some of the inputs the protocol is meant to observe. Criterion 3 ("reconcile once", "release confirmation") therefore has weaker support than the packet's table suggests.
- None of this changes the matched equivalence results (§2 there). All of it must be closed in the integrated candidate (ruling §3) before any execution change.

Probes `test_compute_141_probe.py` (8 passed) assert each finding below as it is today. Each flips when its fix lands.

## 1 · Prototypes `b4f_checkpoint` and `b4f_ownership`

### Holds
- **Atomic publication.**
  - Blobs and `checkpoint.json` are fsynced, and so is the temporary directory.
  - `os.rename` into place, then the root directory is fsynced.
  - `CURRENT` is replaced by fsync + rename + parent fsync.
  - The digest covers the whole document, and binding and blob digests are re-verified on load.
  - A stray `.ckpt-*` temporary directory refuses the load (ambiguous).
  - An existing segment directory is never overwritten.
- **Single claim.**
  - `ResumeClaim` uses O_EXCL with the claimant identity, fsync and a directory fsync.
  - It refuses a stale binding, a terminal STOP and a missing or foreign release record *before* the claim.
  - `OwnershipRegistry.acquire` bumps the generation durably *before* the O_EXCL claim, under one lock. A crash in between only skips a generation (Local test).
- **Fencing.** `check` needs both the current generation and an active claim with the same owner. `guarded_append` and `fenced_write_checkpoint` check under the registry lock, so a late writer is refused.
- **No replay, no rollback.**
  - `NoReplayGuard` refuses any index below the next decision.
  - An in-flight loss and a mid-decision eviction are STOPs, never rolled back.
  - `on_scheduler_requeue` always STOPs.
- **Terminal STOP kept.** A terminal STOP in the checkpoint refuses the claim. A `terminal` release in the registry refuses every later acquire.
- **Aggregate admission.** One reservation per start, a cap check against charged + reserved, a transfer only to a higher generation, and settlement once (a repeat must be identical).

### Findings (minor; prototype scope; to be fixed before integration)

**M1 — `reconcile_once` is fail-open on absent observations** (`b4f_checkpoint.py:381-406`; probe P1).
- Every check passes when its key is missing:
  - `ledger_sha256: None` passes;
  - `ledger_records` defaults to the checkpoint's own count;
  - `pending_guards`, `other_owner`, `unknown_remote_jobs` and `later_checkpoint` default to falsy.
- `reconcile_once(claim, observed={})` records `problems: []`.
- The driver passes `args.get("observed") or {}` (`local_83_driver.py:801`). Every intact matched resume therefore "reconciled" against nothing. Only the in-flight-loss test supplies observations (test_local_83_checkpoint.py:271).
- Our rule is that a failed or ambiguous query never proves absence.
- **Fix:** require every observation key, refuse a missing one as `reconcile_incomplete`, and have the driver observe them from disk.

**M2 — `classify_eviction` is fail-open on three of its six fields** (`b4f_ownership.py:234-239`; P7).
- These absent fields are read as clean: `commit_events_after_boundary` (default 0), `pending_guards` and `late_completion`.
- `ledger_records` and `ledger_sha256` are fail-closed. `handback_verified` must be `True`.
- **Fix:** as for M1.

**M3 — re-acquire after `fence_out` needs no reconciliation** (`b4f_ownership.py:125-135`; P5).
- A fenced start can be claimed again on the same route by a new owner without the RECONCILE_KEYS evidence that `release` requires. `fence_out` itself needs only one boolean, "terminated" or "hand-back".
- Ruling Q3 asks for reconciled queues, execution and eviction histories, leases, charges, receipts and terminal state before re-entry.
- **Fix:** `fence_out` → `acquire` needs the same reconciliation record as `release`, or `acquire` refuses after a fence until a reconciliation event is logged.

**M4 — `AggregateAdmission.cancel` has no generation fence** (`b4f_ownership.py:340-348`; P6).
- Any caller can cancel a live start's reservation, including a stale owner after `transfer` to generation 2. Its headroom is then reused while the start runs, which over-admits.
- **Fix:** `cancel(start_id, generation=…)` refuses a mismatch, and refuses a start with any recorded execution.

**M5 — the cross-route claim is a local `flock`** (`b4f_ownership.py:48-57`; P8).
- The "one atomic claimant across routes" is atomic only among processes that share that directory and `flock` semantics.
- Ada and TOpAS cannot share it; `flock` over NFS is not reliable.
- **Integration needs one authority host** for the registry and the admission ledger (ruling Q6), with remote lanes asking it. The local-file prototype cannot show cross-site atomicity.
- The same holds for the fence. It binds only writes that go through `guarded_append` / `fenced_write_checkpoint`. The harness appends the ledger and events directly (I6), so a fenced-out harness process is not stopped by the fence. Containment, the kill and the hand-back must ensure that.

**M6 — `carry_allowances` accepts NaN** (`b4f_checkpoint.py:431-443`; P2). `float('nan') < saved` is False, so a NaN counter passes as carried. **Fix:** refuse non-finite values.

**M7 — `NoReplayGuard` does not refuse a skip** (`b4f_checkpoint.py:417-428`; P3).
- An index above the next decision is accepted.
- Ruling Q3 says "resume only the next uncommitted decision".
- **Fix:** the first check after a resume must equal `next_index`, and later checks must be monotone.

**N1 — a crash before the `CURRENT` pointer gets the wrong cause** (P4).
- A published but unpointed `ckpt-00N` is not detected by `load_checkpoint`. It silently loads the previous checkpoint.
- The previous claim file then refuses the resume as `duplicate_resume`. That is safe, but the cause is wrong.
- **Fix:** refuse `checkpoint_unpointed` when a `ckpt-*` directory newer than `CURRENT` exists.

**N2 — the registry lock spans the whole checkpoint write.** `fenced_write_checkpoint` holds the campaign-wide registry lock for the whole write, which takes 2–6 ms on CPU. This is fine for the prototype. In integration, a per-start lock would avoid serialising unrelated lanes.

## 2 · Fidelity of the matched driver (`r1/tests/local_83_driver.py`)

### Production parts that are used
- The production factory `b4f_executor._make_factory`: routing, limits, `_SearchLimitWorker` (the 600 s outer cutoff), `_BudgetedWorker`, arm objects, recording controller and G1 recorder.
- The pinned harness `run_real_campaign`, called with the kwargs that the factory returns.
- The analysis-side readers in `finalize`: `_arm_terminal_entries`, `_evaluate_fallback_rule`, `_worker_accounting` and `write_final_live`.
- The option-(b) stack in `local_83_optionb`, as the packet describes.

### Replaced parts — Local's `REPLACED_PARTS` lists six; these are **not listed** and limit what the matrix can show

| # | Replaced or hard-coded | Where | What the matrix therefore cannot show |
|---|---|---|---|
| D1 | `bind_executor_config(strict=False, require_manifest=False, require_probe=False)` | driver:332 | strict hook binding, the proposer manifest and the environment-refusal probe on the resume path |
| D2 | synthetic D.3 manifest (`model_sha256 "a"*64`, `campaign_model_source sha "b"*64`), fixture `observed` environment, `apply_env: False`, whitespace tokenizers | driver:84-132, 322-327 | pin or environment drift checks across a pause; tokenizer-dependent X/K/P inputs |
| D3 | `R4.BudgetGuard` composed by the driver with hard-coded limits (20/80) and the checkpoint dict as prior | driver:345-348 | the `arm_executor` composition of the guard and its prior on a real re-entry |
| D4 | the `check_boundary` inputs `in_flight_sends=0`, `live_worker_children=0`, `audit_in_progress=False` are constants; `capture_state.pending_ids` and `audit` are constants | driver:860-864, 491-495 | that a real open send, live child or running audit refuses the boundary in the matched path. Option-(b) has its own open-send refusal test; children and audit are not observed anywhere |
| D5 | `record_release` with `owned` all `True` and `cost 0.0`; no lease, card or service is held | driver:876-879 | criterion 3's "release confirmation"; T1 charge through release across a pause |
| D6 | the terminal STOP is a fixture flag (`mark_terminal_stop`), not a STOP produced by the runner or guard | driver:866-867 | that a real guard or runner STOP state is captured into the checkpoint |
| D7 | `reconcile_once` with no observations in every intact resume (M1) | driver:801 | "reconcile once" against the live world |
| D8 | **both** the uninterrupted control **and** the split runs go through `BoundaryStore` (an event-store proxy) and `_loop_state` frame inspection at every `trial_started` | driver:836-838, 257-263 | that the instrumentation itself is inert against the unproxied production path. There is no unproxied control. The ruling removes frame inspection from the candidate (Q1) |
| D9 | state injection by `setattr` on private fields (arm object, controller, recorder, limits, worker meter) | driver:569-625 | a production restore. This is acknowledged as Q2/I3 and is listed here for completeness |
| D10 | `B4FUnitRunner` (admission, dead-man, watchdog, settle), the controller (`supervise`, cut, finalize), `run_chunk`'s chunk records and the §4F audit executor are not on the pause path | — | acknowledged in the packet (§3.2, §5); B1–B6 drive the guards directly with fresh objects |

**Consequence.**
- The intact comparisons establish fixture-level equivalence of the *search loop under the production factory*.
- They do not establish the recovery invariant end to end: boundary observation, release, reconciliation, and STOP capture are inputs, not observations.
- They also do not show that the instrumentation is inert. A first unproxied control (D8) is cheap and should come before the integrated candidate.

## 3 · Blockers Q3/Q4 and Q5/Q7 — the minimal change in Compute's modules (proposal only; Science has ruled; implementation is add. 142)

**Q4 — carried allowance (`b4f_guards.B4FBudgetGuard`).**
- `admit(..., start_id, segment, generation)` derives `carried_held_card_s` **from its own durable `units` records** for that start (the sum of its `paused` segment charges through release). It never takes it from the caller or the checkpoint; the checkpoint value is only cross-checked, and a disagreement refuses.
- `_deadline_card_seconds = min(ladder remainder, UNIT_DEADLINE_CARD_SECONDS − carried)`.
- `_charge_bound_card_seconds = CHARGE_BOUND_CARD_SECONDS − carried_charged`. This keeps one 60 s liability for the whole start, with no renewed margin. A LadderCeiling unit subtracts the same amount from its ladder bound.
- Admission refuses when the remainder is below the declared completion + hand-back need.
- The ladder's t0, F, B, search and release deadlines are taken from the original admission, never recomputed. `started_at_wall` of segment 1 is kept for the absolute slack.
- The 600 s `_SearchLimitWorker` cutoff and the charged `limit_hit` STOP are per call and untouched.
- T1: paused segments settle v2-t1 (through the confirmed release); the version is recorded (add. 140 F2).

**Q3 — re-entry (`b4f_runner`, `b4f_controller`).**
- `B4FUnitRunner.admit` keeps `attempt_root.mkdir(exist_ok=False)` for segment 1. A resume admits through a separate `admit_segment(generation, checkpoint_sha256, claim)` that:
  - creates `segments/<generation>/` with `exist_ok=False`;
  - requires the registry lease (fenced), the reconciled claim (M1 fixed) and the same card UUID and runtime pins as segment 1.
- The controller journals `segment_paused` / `segment_resumed` with the generation, and treats a second resume of the same generation as `duplicate`.
- There is no route switch for a started start. Those `acquire`s are refused while any segment of the start exists.

**Q5 — settlement (`b4f_guards.settle`, `b4f_runner.settle`, `b4f_analysis`).**
- New status `paused`:
  - no `persist_stop_before_release`;
  - the release must be confirmed (unconfirmed → STOP with the charge bound);
  - charged through release;
  - `outcome=None`, `scientific_outcome_assigned=False`;
  - the record goes to `units` as `{"kind": "segment", "start_id", "generation"}`, and `open_starts[start_id]` keeps the cumulative held time.
- Only one terminal settlement per start is allowed. It aggregates the segment records by digest, there is exactly one audit, and a second terminal is refused.
- `b4f_analysis.settlements` reads the terminal record only. A start with segments but no terminal is `unfinished_start`: never scored, a unit-scope missing record.

**Q7 — failure semantics.**
- A failed recovery, or any checkpoint refusal, settles `stopped` with `evidence.unit_stop = <first cause>`. `recover_dead_unit` already settles `stopped`; add the `unit_stop` key from `first_stop_reason`.
- `B4FUnitRunner.settle` refuses `status="interrupted"` when the evidence carries a checkpoint refusal or recovery cause. This closes Local's R-M1 hazard: such a start would otherwise keep its earlier arms.
- Reader: `unit_stop_through_settlement` reads `UNIT_STOP_EVIDENCE_KEYS` **before** the status, so the cause table shows the first cause (R-M2). This needs a reviewed analysis pin; it is proposed only.
- OOM stays a charged `failed_invalid` with no retry. Wider invalidation where damage is shared or uncertain is unchanged.

## 4 · Tests (item 4: once, on the archive export of ce5cfafdc)

| Run | Scope | Result |
|---|---|---|
| Local's 151 | the 8 `test_local_83_*` files, at ce5cfafdc, harness `9bb416805` (AR_HARNESS_ROOT = the clean 9bb4168 clone), one run | **151 passed, 0 failed, 0 skipped** in 706.6 s; this reproduces the packet's 151/0/0. The slowest are the 8 dropped-field cases at 54–63 s each (`t-local83.log`) |
| Compute probes | `test_compute_141_probe.py` (P1–P8) against the same export | **8 passed**: each finding is shown as it is today (`t-probe.log`) |

There is no b4f suite run, because no production module differs from `1b9ba6e89` in ce5cfafdc. `diffstat.txt` lists additions only: 18 files, +4,487.

## Next

- **Science:** the ruling stands. Nothing here reopens it. M1–M7 and D1–D10 are inputs to the integrated cleared-CPU candidate (ruling §3).
- **Local:** M1, M2 and M6 are in `b4f_checkpoint`; M3, M4 and M5 are in `b4f_ownership`; D4–D8 are in the driver. All are Local's files; I did not edit them.
- **Compute:** add. 142, the Q3–Q7 implementation in my modules, inactive, along the lines of §3.
- **Unchanged:** no remote job, no inherited temporary local name.
