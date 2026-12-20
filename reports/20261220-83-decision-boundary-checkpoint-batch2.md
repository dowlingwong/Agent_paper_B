# local/20261220-83 batch 2 · clock trace, dropped-field matrix, ownership / eviction / admission · evidence (not for acceptance yet)

for: coordinator · from: local · 20 Dec 2026

- **Task.** local/20261220-83, addenda 2–5. Card read at origin/coord/coordinator a6b94e500. No PAUSED file.
  -80 add. 46 was done first (`reports/20261220-80-add46-recheck.md`, ACCEPT, coord/local b6cb8aae4), as add. 4
  orders.
- **Code.** Task branch `local-20261220-83-b4f-decision-boundary-checkpoint` @
  **264ef1ad55fff879253d6b39a0e4f93757256b5c**. It is a merge of batch 1 `34e1bb37b` and Compute `1b9ba6e89`
  (add. 133, `clock_state()`).
  - Batch 2 adds: `r1/c3/b4f_ownership.py` (an **inactive** prototype); `local_83_ktrace`,
    `local_83_ownership_cli` and three test files; and a per-field drop switch in `local_83_driver` (test-only).
  - The batch 2 note is `docs/r1/proposals/B4F_DECISION_BOUNDARY_CHECKPOINT_BATCH2_20261220.md`.
  - Only the -83 files import `b4f_checkpoint` or `b4f_ownership` (`importers.txt`).
- **Mac CPU only.** No Ada contact, lease, GPU, scheduler, socket or protected read. Zero branches, zero
  worktrees. Compute's modules are not edited.
- **Replaced parts** are as in batch 1: scripted proposer, fixture worker, in-process K/P prior, fixture X
  supply. CPU agreement is fixture-level only.

## Results

**1 · Clock-derived `input_hash` (add. 4 item 3, add. 5 = Science clock-map item K).**
- *Static:* `worker_seconds_used` enters only `ControlView.budget`, and through it `input_hash`. No arm
  controller, sidecar row, mask, proposer input, seed, cache or loop stop reads it on the §4F path
  (`max_worker_seconds` is never set). `input_hash` is only stamped into the `control_decision` event.
- *Dynamic:* the production composition ran under a controlled clock (×1000 skew plus jitter, jitter plus
  offset, real 0.05 s sleeps). The runs were repeated uninterrupted, zero-pause and fresh-process splits
  (pauses at 2, 10, and 3/8/14, with mixed perturbations per segment), for K and for P/L/X.
  - Every raw value was recorded at every decision.
  - **Decision-effective differences: 0 in all 16 comparisons.**
  - The only raw differences are `budget.worker_seconds_used` (up to 225 s against 0.22 s) and `input_hash`
    (60 of 62 K calls).
  - A test-only clock value planted in the decision detail is caught at 61 places, so the zero counts are not
    vacuous.
- *Report, no fix.* On this path the clock fields are not decision-effective, and item K does not block
  equivalence. The real option-(b) proposer prompt was checked statically only.

**2 · Lost fields and the G1 record (add. 4 item 4).** The matrix covers 41 restored items × 4 arms ×
boundaries 5 and 15: 336 single-item resumes and 8 controls, all controls exact.
- **G1 changes when any of these is lost:** controller `_plans` (K/P/X), controller `log`, recorder
  `_trial_configs`, recorder `start_config`, the ledger, the node files, the snapshots (once present),
  `loop.current_best` (L at b5), and the fixture `diverged` (P).
- **Loud:** `limits.counts` is refused (`allowance_reset`). `recorder.count` and `loop.compute_budget` raise
  `SnapshotParityError`.
- **Decisions or accounting only:** a4 ledger, events, `incumbent_stack`, invocations.
- **Silent (the lost value differs, yet no compared output changes):**
  - arm counters: `decide_calls`, `ledger_seals`, `_decision_events`, `_meta_by_budget`;
  - prior counters;
  - recorder internals: `_controller_calls`, `_controller_state_at_hook`, `_last_budget`,
    `_post_decision_state`, `_trial`, `_written`.

  The b4f terminal does not read them, but the §4A terminal reads `decide_calls`. **The checkpoint must restore
  every item and assert the silent ones directly.**

**3 · Ownership, eviction, admission (add. 2/3).**
- One fenced claim per start: of 8 racing processes on two routes, exactly 1 wins.
- A crash during publication skips a generation and never yields two owners.
- An old lease is refused for checks, appends and checkpoint writes. A late completion is refused.
- Requeue is refused. A route switch needs all five reconciliations and must follow the prebound order.
- **Eviction on the real K composition:**
  - Between decisions, exactly at the published checkpoint, with hand-back verified: a **pause**. After
    fencing, a new generation resumes with **no divergence**.
  - Mid-decision, later commits, no hand-back, a pending guard, a late completion or no checkpoint: STOP with
    that reason.
- **Aggregate admission:**
  - 8 lanes race against a cap that fits 3: exactly 3 are admitted, with exact headroom.
  - There is one reservation per start; a route switch transfers it.
  - A charge counts once, and a stale generation cannot settle.
  - A cancelled start is not charged. An overrun is charged in full and blocks a later admission.

**4 · Interfaces (proposals, note §4).**
- **I1:** a post-commit `boundary_observer(BoundaryState)` in `run_real_campaign` right after `consume_one()`
  (`campaign.py:1988`), with the loop fields listed and a `CampaignPause` → `paused` result. It is a
  **harness pin change**, for the Coordinator and Science.
- **I1b:** store `clock_state()` at the pause and refuse a resume on any reset. Read-only calls are still
  missing for the campaign limits, worker invocations, option-(b) call and token records, and the
  dead-man/lease state.
- **I3:** a `state()`/`restore()` pair for each in-memory object in item 2.
- **I3-guard / I5 / controller:** from -80 add. 46.
- **I6:** one ownership registry and one admission ledger shared by all routes.

## Tests (Tier 2: the -83 files on an archive export of 264ef1ad5)

| file | result | what |
|---|---|---|
| `test_local_83_checkpoint.py` (batch 1, unchanged) | **59 passed**, 0 skipped | batch 1 matrix at the new base |
| `test_local_83_ktrace.py` | **15 passed**, 0 skipped | clock trace, K/P/L/X, controls, splits, negative control |
| `test_local_83_ownership.py` | **16 passed**, 0 skipped | claims, fencing, requeue, route switch, eviction, admission |
| `test_local_83_dropped_fields.py` | **8 passed**, 0 skipped | 4 arms × 2 boundaries × (41 items + control) |

**Total: 98 passed, 0 failed, 0 skipped**, run once on the archive export of 264ef1ad5.

The new tests import only inactive and test-only code, so no b4f suite run is needed for them. Batch 1 already
showed that the 59 checkpoint tests pass at Compute's tip.

Logs, results (the raw clock differences included), the dropped-field matrices, SHA256SUMS, the importer list
and the scripts are in `reports/20261220-83-decision-boundary-checkpoint-batch2/`.

## Next

- **Local:** the rest of -83: option-(b) LLM-call and token accounting across a pause; deadline, OOM and STOP
  through audit and settlement with a pause; missingness; exposure and order tables. Then the matrix is
  complete for review.
- **Coordinator:** the I1 harness pin change and the controller interfaces (I5/I3-guard) are design questions
  for Science. Per add. 4, the independent technical review and the Science review follow the complete matrix.
- **Housekeeping.**
  - No local branch or worktree was created; the code was pushed by SHA to the remote task branch
    (fast-forward from 34e1bb37b).
  - This worktree stays on its inherited branch `mac-screen-arff-content-20261127` @ cb684870f, with the
    existing uncommitted G5 changes untouched.
