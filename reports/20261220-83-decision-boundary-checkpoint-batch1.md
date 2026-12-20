# Local -83 · batch 1 (first evidence) · §4F decision-boundary checkpoint: feasibility note, CPU prototype, matched split tests

- **Task:** `tasks/local/20261220-83-paperb-4f-decision-boundary-checkpoint.md`, with add. 1 (Science criteria binding) applied to this batch. Authority: owner decision B4F-SEGMENT-20.
- **Base (pinned code read and extended):** Compute `compute-20261219-75-b4f-launch-binding` at `01e23e4ccfa5002f765b8bd9b762d991933b9725`; harness `9bb416805175149eb87b71f28d77530572aa4bce`.
- **Delivered tip:** `34e1bb37ba7de198455e14d41455f5b0cb1161a7` on remote ref `local-20261220-83-b4f-decision-boundary-checkpoint`. It is one commit on 01e23e4cc and adds 5 files; no existing file changes.
- **Tier:** 1/2 development only, CPU only, on released, unsealed fixtures. No GPU, lease, socket, model, sidecar, Ada, reservation, spending or protected read.
- **Status: FIRST EVIDENCE DELIVERED, not accepted.** An independent technical review and a Science review are required before any execution change. **CPU agreement does not show GPU equivalence.**

## What was delivered

| File | Content |
|---|---|
| `docs/r1/proposals/B4F_DECISION_BOUNDARY_CHECKPOINT_FEASIBILITY_20261220.md` | The feasibility note: decision boundary, full state inventory (where each item lives, whether it is reachable or reconstructible), unreachable state, interface points I1–I6, coverage against the Science criteria |
| `r1/c3/b4f_checkpoint.py` | Inactive prototype, imported by nothing except the -83 tests (`importers.txt`): boundary check, prospective resource-only trigger, atomic checkpoint (fsync + rename + pointer), confirmed release, one O_EXCL claim, reconcile once, no replay, terminal STOP never overridden, allowances carried |
| `r1/tests/local_83_driver.py` | One fresh process per segment. Production §4F factory `b4f_executor._make_factory` plus the pinned `run_real_campaign`, with the `run_chunk` finalisation reproduced |
| `r1/tests/local_83_compare.py` | First-divergence comparison |
| `r1/tests/test_local_83_checkpoint.py` | 59 tests: matched, control and negative |

Replaced parts (the driver lists them in every outcome):
- scripted proposer and fixture worker (Compute's executor fixture);
- K/P sidecar → an in-process deterministic prior (the sandbox forbids sockets);
- X fixed vector;
- `run_chunk` chunk-level records not written;
- the pause is taken at `trial_started` with a read of the loop frame. This is test-only: the harness has no post-commit hook (interface I1).

## Tests

All runs are on an archive export of `34e1bb37b`: `pytest r1/tests/test_local_83_checkpoint.py`, run once at the final code. **59 passed, 0 failed, 0 skipped** (`test_local_83_checkpoint-34e1bb37b.log`).

- **Controls (Science item 5, add. 1).**
  - **Uninterrupted control is stable.** Three uninterrupted runs per arm agree on every compared field. The only differences are raw file hashes, which carry timestamps.
  - **Zero-pause control.** A checkpoint-enabled zero-pause run per arm equals the uninterrupted run.
  - Two uninterrupted K runs differ in `input_hash`. That hash covers the ControlView budget block, which includes `worker_seconds_used` (wall clock). It is a clock-derived controller input, recorded separately; no decision depends on it here.
- **Matched (4 arms × 5 boundaries = 20).** Boundaries: early [2], middle [10], late [18], last nonterminal [20 for L, 21 for K/P/X], and multiple [3, 8, 14]. Each case compares, on identical inputs and seeds, the split run in fresh processes (restored into a fresh directory) with the uninterrupted run:
  - every decision, proposal, control action, metric and keep;
  - the full trial ledger;
  - the hash-chained forecast ledger;
  - all decision events in order;
  - limits, budget guard, charged runs and LLM calls, ended_on;
  - the controller state projection;
  - trial configurations;
  - `final.json` and all G1 snapshots (normalised);
  - history entries, fallback rule, worker accounting;
  - audit eligibility;
  - a fixture score (Compute's fixture audit function on the ten roster audit seeds; **not the §4F audit**).

  **First divergence: none in all 20 cases.**

  Expected differences, reported in each record:
  - one extra `campaign_started` per resumed segment and no `campaign_completed` for a paused one;
  - raw snapshot and final file hashes (`timestamp_utc` only).
- **Boundary state.** At pause 5, the checkpointed loop state (`current_best`, incumbent stack, seen sets, compute budget) equals the true uninterrupted loop state for every arm, `worker_seconds` excepted.
- **Asymmetric slowdown.** Segment 0 is slowed by 30 ms per run and a prebound wall-clock trigger fires (pause at 7). The outcome is identical.
- **Refusals.**
  - duplicate resume;
  - terminal STOP;
  - stale identity;
  - interrupted write before the rename or before the pointer;
  - a stray partial write after a valid checkpoint (`checkpoint_ambiguous`);
  - a corrupted blob;
  - **in-flight loss:** the process dies in decision 7, so no checkpoint is written; the live ledger holds 6 records against 3 at the checkpoint, and the lost decision's guard remains. The resume is refused (`duplicate_resume`; on a fresh claim, `reconcile_failed`), and nothing is rolled back;
  - outcome-field trigger and non-prospective trigger;
  - seven boundary refusals;
  - unconfirmed release;
  - replay of a committed index;
  - checkpoint overwrite.
- **Dropped state.**
  - Without the worker meter, worker accounting disagrees (2 disagreements), so the arm would STOP.
  - Without the K controller state, the controller projection and the G1 final record change while the decisions do not.
  - Without the recorder, the run fails with `SnapshotParityStop` at the first E0.
  - Without the limits, `allowance_reset` is refused.
  - Without the L arm-wrapper counters, no output changes.
- **Incremental costs (CPU fixture).**
  - Checkpoint write: 2–6 ms; size 15–16 KB early, 116–132 KB middle, 229–253 KB late, up to 301 KB at the last boundary. Workspace copies and G1 snapshots dominate.
  - Fresh-process wall per segment: 1.0–1.5 s, against 1.4–1.8 s for one uninterrupted process. Interpreter start and imports dominate; composition takes ≈25–32 ms.
  - Excluded: lease acquisition, model and sidecar start, proposer warm-up and settlement, which dominate on a GPU and are unknown here.

Per-test records: `results/*.json`. The summary is in `summary.txt`.

## Main findings of the feasibility note

Details and file and line references are in the note.

1. **The decision boundary exists and can be checked.** It lies after `consume_one()` of decision b-1 and before `trial_started` of decision b. The commit events are present and no work is outstanding. However, the harness appends the trial ledger and the events **without fsync**. A decision is durable only after the checkpoint has copied and fsynced them.
2. **No production resume path exists today.** `B4FUnitRunner.admit` (attempt root `exist_ok=False`), `arm_executor` (b4f_executor.py:1299–1300) and `run_chunk` all refuse to re-enter.
3. **State not reachable at the boundary without code changes:**
   - the loop locals of `run_real_campaign` (no post-commit hook; `run_real_campaign` does accept them back);
   - in-memory meters with no restore API: `B4FCampaignLimits`, `_B4FLimitedWorker.invocations`, the option-(b) call records and `SendReservation`, `_RequestMeter`, the G1 `SnapshotRecorder`.
4. **Not checkpointable at all:**
   - live proposer and sidecar server state, including prompt/KV caches and sessions;
   - GPU numerics.

   These can only be re-verified by pin and assessed empirically on the GPU. A process-local monotonic deadline must be persisted as an absolute time or charged amount, and never re-armed.
5. **Interface points for Compute** (proposed, not edited):
   - I1: a boundary hook;
   - I2: `resume_from` in `arm_executor`/`run_chunk`;
   - I3: restore constructors;
   - I4: clocks with add. 133, with no reset or hidden timeout;
   - I5: segment admission under the same `attempt_id`;
   - I6: fsync at commit.

## Not covered yet (batch 2 and add. 2/3)

- Proposer LLM-call and token accounting through the option-(b) manager (the scripted proposer makes 0 charged calls).
- Deadline crossings, OOM, STOP through audit and settlement, and the §4F audit executor on a split final.
- Missingness (item 7).
- Exposure tables by task, arm and position; order counterbalancing; pauses across arms.
- Concurrent claimants and conflicting leases.
- Add. 2/3: single ownership across lanes and routes, eviction reconciliation, aggregate admission.
- `arm_executor` re-entry, which is blocked by finding 2.

## Hashes

- `SHA256SUMS-code`: the four code and test files at `34e1bb37b`.
- `SHA256SUMS`: every artefact in this report directory.

## Worktrees, branches, jobs

- No worktree was added and no local branch was created (counts unchanged). The work ran in this worktree's `.scratch/local-83` as `git archive` exports. The commits were made with plumbing and a private index; the worktree index was not touched.
- The inherited, uncommitted G5 changes of 27 Nov in this worktree were left as they are.
- Remote ref pushed: `local-20261220-83-b4f-decision-boundary-checkpoint` → `34e1bb37b`. There is no inherited temporary local name.
- Remote jobs: none submitted. No job IDs.

## Next

1. `-80` add. 46: one re-check of the add. 45 fixes at `01e23e4cc`. This is next per the card order.
2. The -83 extensions per add. 2/3 and batch 2 (the list above).
3. Review needed before any execution change: an independent technical review of `34e1bb37b`, and the Science review.
