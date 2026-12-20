# §4F decision-boundary checkpoint: batch 2 (Local -83, add. 2–5)

20 Dec 2026 · Local · CPU only · development evidence · **inactive**: no launch, runner, executor, controller,
ladder or proof path imports `b4f_checkpoint` or `b4f_ownership`.

**Base.** Compute `1b9ba6e89` (add. 133, `clock_state()`), merged with the batch 1 tip `34e1bb37b`. All 59 batch 1
tests pass unchanged at this base. Replaced parts are the same as in batch 1:
- scripted proposer;
- fixture worker;
- in-process K/P prior (no sockets in the sandbox);
- fixture X supply.

CPU agreement does not show GPU equivalence.

## 1 · The clock-derived `input_hash` (add. 4 item 3; Science clock-map ruling item K)

**Path, static.** Only one clock reaches decision time.
- `run_real_campaign` charges `time.perf_counter()` differences into `ComputeBudget.worker_seconds`
  (`campaign.py:736-753, 1683-1699` at harness `9bb41680`).
- `_budget_view` copies them into `ControlView.budget` as `worker_seconds_used` and `worker_seconds_remaining`
  (`campaign.py:246-250`, `budget.py:107-118`).
- `ControlView.input_hash()` digests the whole payload, budget included (`controller.py:94-119`).

Who reads each value:

| consumer | reads | clock? |
|---|---|---|
| K/P `D3SidecarRuleController.decide` (`control.py:243-320`) | `epoch`, `budget_index`, `proposal`, `provisional`; `input_hash()` only to stamp `ControlDecision.input_hash` | no |
| sidecar row (`serialize_view` → `featurize_view`, `train/serialize.py:180-218`, `features.py:226-245, 495`) | ledger prefix, incumbent, proposal; the budget line counts worker runs from **ledger rows** (`row_worker_runs`) | no |
| L / X arm (`a4_live_binding.py:382-391`) | `worker_runs_*`, `llm_calls_*` | no |
| legality mask (`compute_mask`, `controller.py:227-252`) | `budget_index`, worker runs remaining, LLM cap | no |
| proposer (`_manager_status`, `campaign.py:211-245`; `langgraph_manager.py:57-69, 122`) | campaign id, budget index, constants, metric; seed = (campaign, budget index, repetition, revision attempt) | no |
| loop stop (`compute_budget.exhausted`, `campaign.py:1317`) | `max_worker_seconds`, which is never set on the §4F path (`control.py:363`: runs and LLM calls only) | no |
| `ControlDecision.input_hash` | written to the `control_decision` event (`campaign.py:314`) only; no r1/c3 reader. G1 records `llm_calls`, not seconds (`d3/snapshots.py:537, 608`) | record only |

Proposer latency and transport-retry timing are **recorded** (`langgraph_manager.py:554-558`). The search-run
limit (`R4._SearchLimitWorker`), request timeouts and the held-card deadlines are physical limits and stay live.

**Path, dynamic** (`test_local_83_ktrace.py`, 15 tests, all pass).
- `local_83_ktrace` wraps the production composition.
- It perturbs **only** the harness campaign clock: `perf_counter` → `scale·t + offset + cumulative jitter`
  (monotonic). It can also add real worker sleeps.
- It records, raw, at every controller call: the full `ControlView` payload, the `input_hash`, the mask and the
  decision. It also records every row sent to the prior with its forecast, and every proposer input and proposal.

A value is *decision-effective* if it is any of these:
- the decision without `input_hash` (action, scores, detail, LLM calls, events, version);
- the mask;
- the payload with the two clock fields removed;
- every prior row and forecast;
- every proposer input and output;
- the normalised outcome (ledger, forecast ledger, decision events, controller state, G1 snapshots, history,
  fallback rule, worker accounting, eligibility, fixture score).

The other runs, each compared with an unperturbed control:

| run | `worker_seconds_used` at the last decision (control 0.22 s) | decision-effective differences | raw differences |
|---|---|---|---|
| K, two more unperturbed controls | 0.216 / 0.221 s | 0 / 0 | 120 / 120 (only `budget.worker_seconds_used`, `input_hash`) |
| K, ×1000 skew + jitter | 224.9 s | **0** | 120 (same two paths) |
| K, jitter + offset | 19.5 s | **0** | 120 |
| K, real 0.05 s sleep per run | 1.25 s | **0** | 120 |
| K, zero-pause segment mode, jitter | 19.5 s | **0** | 120 |
| K, fresh-process split at 10 (skew, then jitter) | 112.6 s | **0** | 120 |
| K, split at 3/8/14 (sleep, skew, jitter, none) | 63.9 s | **0** | 120 |
| K, split at 2 (none, then skew) | 206.5 s | **0** | 120 |
| P / L / X, ×1000 skew + jitter | 219 / 221 / 223 s | **0 / 0 / 0** | 120 / 116 / 120 |
| P / L / X, split at 10 (skew, then jitter) | 113 / 113 / 109 s | **0 / 0 / 0** | 120 / 116 / 120 |
| **negative control**: a test-only clock bucket planted in the decision detail | 220.5 s | **61** (detected) | 120 |

Counts per K run:
- 62 controller calls; 60 of them differ in `input_hash`;
- 19 prior rows;
- 21 proposer calls.

The raw differences are kept in `results/*.raw.json`.

**Conclusion (report, no fix).** On this path, at fixture level, `worker_seconds_used` and `input_hash` are
**not decision-effective**. No decision, prompt, sidecar row, forecast, mask, seed, selection or eligibility
changed under a 1000-fold clock change, in uninterrupted, zero-pause or fresh-process split runs. Equivalence
is therefore not blocked by item K. Under the ruling, the comparison may exclude the two clock fields and
`input_hash` *on this path*.

Limits:
- The proposer here is the scripted stand-in. The real option-(b) LangGraph prompt was checked statically (table
  above) but not run.
- The sidecar runs in process.
- Any change that lets a controller, prompt or cache read `ControlView.budget` seconds would re-open the
  question. A guard test should pin it: the comparison above, kept in CI.

## 2 · Which lost field changes the G1 record (add. 4 item 4)

`test_local_83_dropped_fields.py` covers 4 arms × boundaries 5 and 15. For each of the 41 restored items, the
resume runs in a fresh process with **that item alone** dropped. Each resume uses its own copy of the segment-0
checkpoint, which gives 336 resumes plus 8 full-restore controls; all 8 controls match exactly.

Each item is classified against the uninterrupted run by what changed: the G1 record (normalised `final.json`,
every snapshot, the trial-config digest), decisions, accounting, or nothing compared. Each resume also reports
whether the value it lost **differs** from what a fresh process builds (Δ) or equals it (=).

**The G1 record changes when any of these is lost:**
- `controller_inner._plans` (K/P/X), `controller_inner.log` (all arms);
- `recorder._trial_configs`, `recorder.start_config`;
- the restored files `ledger`, `node/*`, and `snapshots/*` (once snapshots exist: b15);
- `loop.current_best` (L at b5);
- the fixture `worker.diverged` (P; a replaced part).

**Refused or crashed (a loud loss):**
- `limits.counts` → `allowance_reset`;
- `recorder.count` and `loop.compute_budget` → `SnapshotParityError`.

**Decisions or accounting only, no G1 change:**
- `files.a4_ledger`, `files.events` and `loop.incumbent_stack` change the decisions;
- `files.events` and `invocations` change the worker accounting.

**Silent losses: the value differs, yet nothing compared changes at b5 or b15.**
- arm object: `decide_calls`, `ledger_seals`, `_decision_events`, `_meta_by_budget` (K/P/X);
- prior counters;
- recorder: `_controller_calls`, `_controller_state_at_hook`, `_last_budget`, `_post_decision_state`, `_trial`,
  `_written` (b15);
- the fixture `worker.runs`.

Notes on these:
- The b4f executor's terminal does not read them. The §4A runner's terminal does read `decide_calls` and
  `shadow_records` (`a4_campaign_runner.py:1902-1904`).
- The recorder fields are re-set at the next hook before use.
- `_meta_by_budget` is read only when an E2 spans the boundary (`a4_live_binding.py:525`), which a decision
  boundary excludes.

**Not exercised: no change because the fixture never reaches the case.**
- `loop.seen_*_hashes`: no duplicate proposal after the boundary.
- `limits.audit_fits`, `controller_inner._pending` / `revisions_requested`, `recorder._pending` /
  `_pre_written` / `_final_written` / `controller_stopped`, `arm_object._pending_e2` / `shadow_records`: equal
  to the fresh value at a boundary.

**Consequence.** The checkpoint must restore **every** item, not only those that change an output. A resume
test must compare the silent items **directly**, because no outcome comparison can see them. The batch 1
dropped-state tests showed that the compared outputs catch group-level losses. This matrix names the exceptions.

## 3 · Ownership, eviction and aggregate admission (add. 2/3; Science A100 items 8–10)

The prototype is `r1/c3/b4f_ownership.py` (inactive); its tests are `test_local_83_ownership.py`, 16 tests, all
pass.

**One claim per start, fenced:**
- `OwnershipRegistry.acquire` bumps a durable per-start generation, then publishes the claim with O_EXCL, all
  under one registry lock.
- 8 processes on two routes and 8 lanes, released together: exactly **one** claim, generation 1. The others are
  refused `duplicate_claim`, or `route_not_prebound` for a first claim off the prebound route.
- A crash between the generation bump and the claim skips a generation. There are never two owners.

**Fencing:**
- `fence_out` needs evidence that the owner can no longer act (terminated, or hand-back verified). Without it:
  `cannot_fence_live_owner`.
- After fencing, the old lease is refused on `check`, on `guarded_append` and on `fenced_write_checkpoint`
  (`fenced_out`). A **late completion** cannot publish or append.

**Requeue and route switch:**
- `on_scheduler_requeue` always STOPs (`uncontrolled_requeue`).
- A route switch needs a release with all five reconciliations (queues, pending submissions, leases, receipts,
  charges) and only to the next prebound route. A fenced owner is no route switch. A terminal release is final.

**Eviction** (`classify_eviction`, on the real K composition, fresh processes):

| case | result |
|---|---|
| between decisions, exactly at the published checkpoint, ledger digest equal, no pending guard, hand-back verified | **pause**. Fence, then a new generation resumes: **no divergence** from the uninterrupted run |
| mid-decision (lost after `trial_started` of 12) | STOP `eviction_mid_decision` |
| between decisions at 13, but the last published checkpoint is at 10 | STOP `subsequent_effects` |
| hand-back unverified / pending guard / late completion / no checkpoint | STOP with that reason |

**Aggregate admission** (`AggregateAdmission`):
- Before dispatch, one reservation per start of its worst-case liability: queued, startup, pauses, restore,
  eviction, hand-back and run. All seven are required (`incomplete_liability`).
- The test races 8 lanes on two routes against a cap that fits 3: exactly **3** reservations, the other 5
  refused `insufficient_headroom`, and the headroom is exact.
- A second reservation for a start on any lane or route is refused (`double_reservation`); a route switch
  **transfers** the reservation.
- An evicted generation cannot settle (`fenced_out`). A settlement counts once: a repeat is a no-op, a
  conflicting repeat is refused.
- A not-run start's reservation is cancelled without a charge. An overrun is charged in full and flagged, and
  it blocks a later admission that no longer fits.

## 4 · Interfaces (proposals only; Compute's modules are not edited)

- **I1 · Post-commit boundary hook (harness).**
  - *Needed:* `run_real_campaign(…, boundary_observer=None)`, called once per committed decision. The call goes
    right after `budget_state = budget_state.consume_one()` (`campaign.py:1988`): after `trial_record_appended`
    and `pending_guard_released`, and before the loop condition is re-checked.
  - *Argument:* a frozen `BoundaryState` with every value the test driver now reads from the
    `run_real_campaign` frame (`local_83_driver._loop_state`):
    - `next_budget_index`, `total_trials`, `current_best`;
    - `incumbent_stack` (contents, `current_best_before`, metric, verified);
    - `seen_effective_hashes`, `seen_active_hashes`, `incumbent_effective`, `pending_unknown_marker`;
    - `compute_budget` (runs, LLM calls, seconds), `records_written`.
  - *Pause:* the observer raises a harness-defined `CampaignPause`. The harness returns a `paused` result and
    writes no `campaign_completed` event.
  - *Default:* `None` keeps every existing run byte-identical.
  - This needs a **harness pin change** (`9bb41680` → new), which is a Coordinator and Science decision. Without
    it the pause keeps depending on the test-only frame read.
- **I1b · Runner clock and allowance state.**
  - Compute's `clock_state()` (`b4f_runner.py:1458`) gives the held-card start, ladder, charges, STOP and pending
    state.
  - The checkpoint should store it at the pause. On resume it should refuse any of these:
    - a changed `held_card.started_at` or ladder (t0, t_acq, F, B, B − A);
    - a charge that decreased;
    - a cleared STOP;
    - a changed audit unit;
    - a larger `deadline_card_seconds`.
  - `clock_state()` does **not** cover the per-campaign `B4FCampaignLimits` counts and audit fits, the
    `_B4FLimitedWorker.invocations`, the option-(b) manager call and token records, or the dead-man and lease
    state. These need their own read-only state calls.
- **I3 · Restore constructors** for every in-memory item in §2: `B4FCampaignLimits`, `_B4FLimitedWorker`,
  `SnapshotRecorder`, `D3SidecarRuleController` (`_plans` as `_Plan`/`Forecast`, `log`, `_pending`,
  `revisions_requested`), `LiveA4Arm`, and the prior counters. Each needs a `state()`/`restore()` pair, checked
  by digest.
- **I3-guard / I5 / I1-controller** (from the -80 add. 46 review, `reports/20261220-80-add46-recheck.md`):
  - a journaled `segment_paused` that `_unit_causes` treats as open (today a pause is cut `absent_audit`);
  - a `segment_resumed` carrying the fenced generation (section 3) and a fresh pid identity;
  - a guard settlement per segment, without a STOP, carrying the held card-seconds.
- **I6 · Ownership and admission** (section 3): one registry and one admission ledger for **all** lanes and
  routes, on storage both routes reach. Per-host files are not enough across sites.

## 5 · Still open

- Option-(b) manager LLM-call and token accounting across a pause (I1b).
- Deadline, OOM and STOP through audit and settlement with a pause, and the audit executor.
- The missingness rules (ruling item 7).
- Exposure tables and order counterbalancing for pauses across arms.
- Real-proposer and real-sidecar runs (GPU, not here).

The independent technical review and the Science review follow the complete matrix, as add. 4 says.
