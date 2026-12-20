# §4F decision-boundary checkpoint: feasibility note and batch 1 evidence (Local -83)

Card: `tasks/local/20261220-83-paperb-4f-decision-boundary-checkpoint.md`. Authority: owner decision B4F-SEGMENT-20 (20 Dec 2026, 18:36 CET).
Scope: development work only (tier 1/2), CPU only, on released, unsealed fixtures. It changes no protocol and releases no GPU work, spending or contact.
Pinned code read: Compute task branch `compute-20261219-75-b4f-launch-binding` at `01e23e4cc` and harness `9bb416805175149eb87b71f28d77530572aa4bce`.
**CPU agreement does not show GPU equivalence.** No execution change follows from this note before an independent technical review and a Science review (`20261220-4f-segment-checkpoint-criteria`).

**Mid-decision interference that changes an outcome cannot be repaired by rolling the decision back.** This design only moves the process boundary *between* committed decisions. A decision that was disturbed while in flight stays disturbed. The checkpoint can only refuse to continue (STOP) and hand the case to reconciliation.

## 1 · The decision boundary in the pinned code

One §4F arm campaign is `b4f_executor.arm_executor` → D.3 `run_chunk` → harness `run_real_campaign` (campaign.py at 9bb4168). The harness loop handles one decision per budget index `b`, starting at 1 (`BudgetState.next_budget_index = consumed + 1`):

`trial_started` → E0 controller → memory context → proposal (plus inactive-key revisions) → pending guard acquired (`<ledger>_pending.json`) → E1 controller → worker run → E2 controller → verify runs → `TrialRecord` appended (`trial_record_appended`) → pending guard released (`pending_guard_released`) → workspace restored or incumbent pushed → `budget_state.consume_one()` (campaign.py:1317–1988).

**Boundary B(b)** = after `consume_one()` of decision `b-1` and before the `trial_started` event of decision `b`. At that instant all of the following must hold (all are checked by `b4f_checkpoint.check_boundary`):

- the ledger holds exactly the records `1..b-1`;
- for `b-1`, `trial_record_appended` is followed by `pending_guard_released`, and no event follows it;
- `trial_started` has not been emitted for `b`;
- no pending-guard file exists;
- no proposer send is reserved without an answer or abandonment (option (b) `SendReservation`);
- no worker child is alive;
- no sidecar forecast is outstanding;
- no audit is in progress.

In §4F, audits run only after all four arms (`B4FUnitRunner.execute`), and refits are settled before order 0.

There is also a coarser **arm boundary**: between two arm campaigns of one start, inside `execute`.

Durability gap: the harness appends the trial ledger and the event stream **without fsync** (`append_store.py:18–21`, `event_store.py:17–21`). A decision is *durably* committed only once the checkpoint has copied and fsynced those files.

## 2 · State that must go into one atomic checkpoint

The column "Reachable at B(b)" asks whether the state can be read at the boundary without changing pinned code.

| State | Where it lives (pinned code) | Reachable at B(b) | Reconstructible | Prototype |
|---|---|---|---|---|
| Start, unit, attempt, campaign id | roster row; `B4FConsumerBoundary`; `ChunkSpec.instance_id` | yes | yes | binding |
| Arm, roster order, arm index | roster row `arm_order` | yes | yes | binding; a different arm or order is refused (`stale_identity`) |
| Versions | executor file, `campaign.py`, harness pin, checkpoint module | yes | yes | binding (sha256) |
| Model pin | routing table route (deployed model sha256, ladder constants sha256) | yes | yes | binding |
| Input and artifact digests | roster row, routing table, D.3 manifest, constants | yes | yes | binding |
| Exact history | trial ledger `ledger.jsonl`; `events.jsonl`; hash-chained forecast ledger `a4_ledger.jsonl` (recovers and verifies on open, `live_ablation.py:596–621`); `shadow.jsonl` | files | yes (the memory context is rebuilt from the ledger for every decision) | blobs (sha256) |
| Workspace | node directory: editable files and branch state (`artifacts`, `results.tsv`, …) | files | yes | blobs; exact restore (extra files deleted) |
| Loop state: `current_best`, incumbent stack (demote snapshots, verified flags), seen-config hash sets, `compute_budget` (runs, worker seconds, LLM calls), `budget_state`, `pending_unknown_marker` | **locals of `run_real_campaign`** | **no hook**: E2 fires before the verify runs and E0 after the E0 controller call | partly from the ledger (`current_best`, trial count). The stack contents and the seen sets need per-trial configs. `run_real_campaign` *accepts* them back (`initial_current_best`, `initial_incumbent_stack`, `initial_seen_*`, `compute_budget`) | read from the loop frame at `trial_started` (**test-only**); restored through those keyword arguments |
| Search and selector state | `D3SidecarRuleController` (K/P/X) and `LadderController` (L): `_plans`, `_pending`, `log`, `revisions_requested` | in memory | per-decision plans are only consulted for the current index; all of it is hashed into G1 `controller_state_sha256` | captured and restored as typed `_Plan`/`Forecast` objects |
| Arm wrapper | `LiveA4Arm`: `decide_calls`, `ledger_seals`, `_meta_by_budget`, `_pending_e2`, `_decision_events`, `shadow_records` | in memory | the forecast ledger recovers from its file | captured; dropping them changed no output (negative test) |
| Priors | `ReleasedSidecarPrior.forecast_calls`; `D3SidecarPrior` forecasts/fallbacks/wait_polls; the **sidecar service** (separate process, model on GPU) | client counters in memory; **service state not reachable** | client counters yes; service only by re-verifying its digest pin | counters captured; the service is replaced in-process (no sockets in the sandbox) |
| G1 recorder | `SnapshotRecorder`: `count`, `start_config`, `_trial`, `_last_budget`, `_controller_calls`, `_written`, `_pre_written`, `_post_decision_state`, `_trial_configs` (the input to G6 per-keep audits), `controller_stopped` | in memory, no restore API | no | captured and restored; **dropping it → `SnapshotParityStop` at the first E0** (fails closed) |
| Campaign caps | `B4FCampaignLimits.counts` (manager calls, runs, forecasts), `audit_fits` | in memory, **no restore API** | no | attribute restore; a counter below its checkpoint value is refused (`allowance_reset`) |
| Budget guard | `R4.BudgetGuard`: runs, requests, pair hours; `deadline` is **process-local monotonic** | yes | runs, requests and hours yes, via `prior_usage`; the deadline only if persisted as an absolute time | carried through `prior_usage` (no reset) |
| Worker meter | `_B4FLimitedWorker.invocations` (add. 68 independent meter) | in memory | no | restored; **dropping it → `worker_accounting` disagreement (2) → the arm would STOP** |
| Proposer accounting | option (b) manager: `proposal_calls`, `failed_call_attempts`, `SendReservation`; `_RequestMeter.sent/last_seed` | in memory | no | **not exercised**: the scripted proposer is deterministic, so LLM calls = 0 (batch 2) |
| Random streams | proposer: scripted RNG `default_rng([seed, repetition, b])` is counter-based; live llama.cpp sampling is server-side; worker: train/split seed = start seed; verify seeds `verify_seed_base + 10·b + pair` | yes / **server: no** | scripted and worker: yes. Live proposer and sidecar: only if the server is deterministic and stateless, and GPU numerics are not | recorded as a description |
| Caches | proposer prompt/KV cache (server), sidecar model state, OpenML cache files (digest-bound), tokenizers (local files), verified harness tree | server caches: **no** | file caches: yes, re-verified on resume | files only |
| Pending IDs | pending guard; reserved send IDs; worker child pids; outstanding sidecar request; audit consumption, refit receipts (JSON files) | yes | yes | at a boundary every one is empty, otherwise `not_at_decision_boundary` |
| Counters, charges, audit, STOP state | items above, plus `B4FAuditGuard` and `B4FRefitGuard` state files, runner `_stop_reason`, the dead-man and watchdog (budget state file), arm terminal status | mixed | files yes; runner memory no | a terminal STOP in the checkpoint is never overridden (`terminal_stop`) |

**Not reachable or not reconstructible today:**

- (a) The loop state at the boundary. The harness has no post-commit hook; the frame read used here is acceptable only in tests.
- (b) Live proposer and sidecar service state, server caches and GPU numerics. These are not checkpointable, only re-verifiable by pin.
- (c) The in-memory meters, which have no restore API: limits, worker invocations, the option-(b) call records and reservation, `_RequestMeter`, the G1 recorder.
- (d) Process-local monotonic deadlines and held-GPU clocks. They must be persisted as charged amounts or absolute deadlines, and are never re-armed fresh.
- (e) Ledger and event durability (no fsync).
- (f) **The production entry points refuse to re-enter.** `B4FUnitRunner.admit` creates the attempt root with `exist_ok=False`. `arm_executor` refuses an existing arm attempt directory (b4f_executor.py:1299–1300), and `run_chunk` refuses an existing chunk directory. So no production resume path exists today.

## 3 · Interface points proposed (no edit to Compute's modules)

- **I1 (harness/executor).** A post-commit boundary hook carrying the loop state, or a `run_real_campaign` result that returns it. It would replace the test-only event interception and frame read.
- **I2 (executor/chunk).** A `resume_from=<checkpoint>` path in `arm_executor` and `run_chunk` that, after claim and reconcile, reuses the same attempt and passes `initial_*` and `compute_budget` to `run_real_campaign`. The new segment identity must stay inside the same `attempt_id`.
- **I3 (restore constructors).**
  - `B4FCampaignLimits(counts=…)`
  - `_B4FLimitedWorker(invocations=…)`
  - `SnapshotRecorder.from_state(…)`
  - option-(b) manager state export and import
  - `BudgetGuard` already accepts `prior_usage`.
- **I4 (clocks, with Compute add. 133).** Release and restart time are charged to the same held-GPU and pair-hour totals. Deadlines are absolute and persisted. The 600 s worker cutoff is unchanged per run. No allowance or timeout is reset or hidden.
- **I5 (runner).** Segment admission under the same `attempt_id`. Release is confirmed through the existing `release_primary`/`release_fallback`. Dead-man and watchdog continuity holds across the gap.
- **I6.** fsync of the ledger and events at commit, or checkpoint-only durability, stated explicitly.

## 4 · CPU prototype (`r1/c3/b4f_checkpoint.py`, inactive, imported by no launch path)

- **Atomic checkpoint.**
  - Blobs and the manifest are written to `.ckpt-NNN.tmp-<pid>`, with every file fsynced.
  - The directory is renamed and the parent fsynced.
  - The `CURRENT` pointer is replaced the same way.
  - The manifest is self-digested.
  - An existing checkpoint is never overwritten.
- **Release.** The pausing process must confirm the release of every resource it owns; otherwise `release_unconfirmed`. Release time and cost are recorded.
- **Resume.**
  - One `O_EXCL` claim per checkpoint (`duplicate_resume`).
  - Identity check (`stale_identity`).
  - Terminal STOP check (`terminal_stop`).
  - Every digest is verified (`checkpoint_corrupt`). A stray partial write is refused (`checkpoint_ambiguous`).
  - Reconciliation runs exactly once against the observed live state (`reconcile_failed` on ledger drift, a pending guard, another owner, unknown remote jobs or a later checkpoint).
  - Only the next uncommitted decision runs; `NoReplayGuard` refuses any committed index.
  - Allowances are carried (`allowance_reset` if any counter falls below its checkpoint value).
- **Trigger.** The trigger is prospective and frozen before the start, and its digest is bound into every checkpoint. It reads only resource fields (`next_index`, held card-seconds, lease remaining, wall time, runs and calls used). Any other field is refused (`outcome_dependent_trigger`).

## 5 · Batch 1 matched tests (`r1/tests/test_local_83_checkpoint.py`)

**Method.** Each segment is a fresh Python process (`r1.tests.local_83_driver`). The campaign is composed by the production §4F factory `b4f_executor._make_factory` and run by the pinned `run_real_campaign`, exactly as `run_chunk` calls it. The `run_chunk` campaign finalisation (ended_on, parity, `write_final_live`) is reproduced. The split run restores into a **fresh directory**.

**Replaced parts** (listed in every outcome):
- scripted proposer (Compute's executor fixture);
- fixture worker;
- K/P sidecar → in-process deterministic prior (the sandbox forbids sockets);
- X fixed supply vector;
- the chunk-level records of `run_chunk` are not written;
- the pause is taken at `trial_started` with a frame read.

**What is compared**, between an uninterrupted run and the split run on identical inputs and seeds:
- every decision, proposal, control action, metric and keep;
- the full trial ledger;
- the hash-chained forecast ledger;
- all decision events;
- limits;
- budget guard;
- charged runs and LLM calls;
- ended_on;
- controller state (projection and hash);
- trial configurations;
- `final.json`;
- all G1 snapshots (normalised);
- history entries;
- fallback rule;
- worker accounting;
- audit eligibility;
- a fixture score.

The fixture score is the mean gain of the final over the start configuration on the ten roster audit seeds, using Compute's fixture audit function. **It is not the §4F audit.**

**Excluded as wall-clock fields**, listed in full:
- `timestamp*`, `event_id`, `elapsed_seconds`, `worker_seconds`, `wall_clock_seconds`, `timestamp_utc`, `elapsed_ns`;
- the derived `input_hash` of control-decision events. The harness ControlView budget block carries `worker_seconds_used`. The control test shows that two *uninterrupted* K runs already differ there.

**Expected differences**, each reported:
- one extra `campaign_started` per resumed segment and no `campaign_completed` for a paused segment;
- raw snapshot and final file hashes, which differ in `timestamp_utc` only.

**Controls** (Science item 5; card add. 1):
- **Uninterrupted control.** Three uninterrupted runs per arm (K, P, L, X) agree on every compared field. Raw file hashes differ only by timestamps. The control is **stable**, so equivalence is decidable in this fixture.
- **Zero-pause control.** A checkpoint-enabled zero-pause run per arm equals the uninterrupted run.

**Results** (59 passed, 0 skipped, at the delivered commit; log in the report):

| Arm | Pauses | First divergence | Checkpoint size | Write | Fresh-process wall per segment |
|---|---|---|---|---|---|
| K, P, L, X | early [2] | none | ≈15–16 KB | ≈2 ms | 1.0–1.5 s against 1.4–1.8 s for one uninterrupted process (interpreter start and imports dominate; composition ≈25–32 ms) |
| K, P, L, X | middle [10] | none | in `results/matched-*-{middle,last}.json` | idem | idem |
| K, P, L, X | late [18] | none | ≈229–253 KB | ≈4–5 ms | idem |
| K, P, L, X | last nonterminal [20 for L, 21 for K/P/X] | none | in `results/matched-*-{middle,last}.json` | idem | idem |
| K, P, L, X | multiple [3, 8, 14] | none | 27→188 KB | 2–6 ms each | idem |
| L | slowed segment 0 (30 ms per run) with the wall-clock resource trigger | none (it paused at 7) | 78 KB | ≈2 ms | idem |

- **Loop state at the boundary.** At pause 5, the checkpointed loop state equals the true uninterrupted loop state at the same boundary for every arm. The only field excluded is `worker_seconds`.
- **Negative tests.** Each refuses or names the divergence:
  - duplicate resume;
  - terminal STOP;
  - stale identity (L checkpoint, X resume);
  - interrupted write before the rename or before the pointer;
  - a stray partial write after a valid checkpoint;
  - a corrupted blob;
  - in-flight loss: the process dies in decision 7, so no checkpoint is written. A later resume is refused (`duplicate_resume`, then `reconcile_failed` on a fresh claim, because the live ledger has 6 records against 3 at the checkpoint and the lost decision's pending guard is still on disk);
  - an outcome-field trigger;
  - a non-prospective trigger;
  - boundary refusals (in-flight send, worker child, audit, next decision started, missing commit event, gap in the ledger, pending guard);
  - unconfirmed release;
  - replay of a committed index;
  - checkpoint overwrite.
- **Dropped-state tests.**
  - Without the worker meter, worker accounting disagrees (the arm would STOP).
  - Without the K controller state, the controller-state projection and the G1 final record change while the decisions do not.
  - Without the recorder state, the run fails with `SnapshotParityStop`.
  - Without the limits, `allowance_reset` is refused.
  - The L arm-wrapper counters change no output.

**Not covered in batch 1:**
- proposer LLM-call accounting (the scripted proposer is deterministic: 0 calls);
- the option-(b) manager;
- the live sidecar and proposer services;
- deadline, OOM, audit and in-segment STOP cases;
- `arm_executor`/`run_chunk` re-entry (blocked by (f));
- arm-order effects through shared services;
- any GPU path.

In this fixture, X and K reach identical decisions (an artefact of the fixture prior). The incremental cost measured here excludes lease acquisition, model and sidecar start, proposer warm-up and settlement, which dominate on a GPU and are unknown on the CPU.

### Coverage against the Science criteria (`20261220-4f-segment-checkpoint-criteria`, binding by add. 1)

- **Item 2, ordered logical events at every decision.** Covered for:
  - the trial ledger, forecast ledger and decision events, in order;
  - selector state, recorder snapshots and accounting.

  Not covered: proposer tokens, finish reasons, transport outcomes and token debits, because the proposer is scripted.

  Recorded separately:
  - wall-clock fields;
  - the derived `input_hash`, which enters the controller's ControlView through `worker_seconds_used`. It is a clock-derived *input*, but no decision here depends on it (item 4 threat; recorded, not hidden).
- **Item 3, recovery invariant.**
  - Covered: commit, no outstanding work, atomic binding, release confirmation, a single claimant, reconcile once, stale, corrupt and terminal refusals, no rollback.
  - Pending: independent durable ownership and attempt records outside the checkpoint root (add. 2/3).
- **Item 4.**
  - Covered: a prebound trigger (indices, or a resource ceiling) whose digest is bound.
  - Pending: exposure tables by task, arm and position, counterbalanced order, reversed slowdowns, and K/P precedence or X-last exposure.
- **Item 5.**
  - Covered: stability and zero-pause controls; every arm; early, middle, late and last-nonterminal boundaries; multiple pauses within an arm; asymmetric slowdown (one direction).
  - Pending: pauses across arms, reversed orders, cold or reconstructed caches (server caches are not representable on the CPU), invalid proposals (one skipped decision occurs in K/P/X) and near-ceiling decisions (the late and last boundaries sit at w = 18–20 of 20).
- **Item 6.**
  - Covered: duplicate resume, interrupted writes on both sides of publication, in-flight loss, stale identity, corrupt state, pending work at the boundary, and allowance reset.
  - Pending: concurrent claimants, conflicting leases, late completion, OOM, deadline crossings, STOP through the final audit and settlement.
- **Item 7, missingness.** Pending (batch 2).

## 6 · Next (batch 2)

- A non-deterministic scripted proposer through the option-(b) manager (LLM calls, send reservation, failed attempts).
- Deadline (persisted absolute deadline, pair hours, held-GPU seconds per Compute's clock map when it lands).
- OOM and divergent-run failures inside a segment.
- A segment-local STOP and a cap STOP at W or at the 80-call cap.
- The audit executor on the split final (eligibility and score through the §4F audit path with the injected runner).
- Order effects across arms.
- Interface sketches I1–I6 for Compute.
- Card add. 2/3 (owner B4F-A100-20, Science A100 ruling item 9):
  - one durable atomic claim per start across lanes and routes, with a durable generation and fenced ownership;
  - concurrent-claim tests;
  - HTCondor-style eviction mid-decision and between decisions;
  - lost or late completion, and loss around release and claim;
  - uncontrolled restart and requeue disabled;
  - a route switch only with reconciled unstarted work;
  - aggregate admission of the worst-case outstanding liability across lanes, with no double reservation and charges counted once.

  Order per card: after the -80 add. 46 re-check.
