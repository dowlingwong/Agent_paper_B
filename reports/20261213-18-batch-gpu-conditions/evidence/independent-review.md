# Review — compute/20261213-18 batch scheduler GPU conditions C1–C4

- Reviewer: independent code reviewer (`review-18`); author did not review own code.
- Task card: `.compute-supervisor/read-round-8348b7d0/coord/tasks/compute/20261213-18-batch-gpu-conditions.md`
- Worktree: `/private/tmp/pb-compute-18-batch`
- Branch: `compute-20261213-18-batch-gpu-conditions`
- Commit reviewed: `b0953f47d` (parent `c30c2e49e`)
- Diff: `git -C /private/tmp/pb-compute-18-batch diff c30c2e49e..b0953f47d`
- Review-only: no worktree file was created, edited, committed, pushed, or run on a remote/GPU host.

## Verdict: ACCEPT WITH MINORS

C1–C4 are implemented and covered by tests; the C1 Ada evidence is consistent and non-zero. No correctness
blocker was found. The minors are edge cases/operability gaps (C2 sub-millisecond rounding escape, C3
`retry_pending` treated as a physical card holder, C4 early-return skipping read-only reconciliation, and the
C4 launch-note half not being in this commit). They should be tracked, not necessarily fixed before the pilot.

## Checks run and exact results

1. `git -C /private/tmp/pb-compute-18-batch status --short` before and after review → **empty** (worktree clean; tests did not modify it).
2. Read the card, the full diff, `r1/batch/monitor.py`, `r1/batch/wrapper.py`, `r1/batch/receipts.py`,
   `r1/scripts/batch_gpu_accounting_probe.py`, and both changed test files; read surrounding ledger/`_admit` code for semantics.
3. Prescribed suite, exactly as given in the task (with `AR_HARNESS_ROOT=.../harness-0af0a49c`,
   `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`):
   **`358 passed in 7.88s`** (0 failed, 0 skipped, 0 errors).
4. Focused changed files (`test_batch_monitor.py` + `test_batch_gpu_accounting.py`): **`48 passed in 1.53s`**.
5. C2/C3/C4-specific substring run (`-k "sibling or batch_gpu_hours or env_override or same_card_foreign or cpu_stage ... measured_zero"`): **3 passed, 45 deselected** (the `-k` filter is global; the point was that the new cases run).
6. C1 evidence dir `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/c1-18-evidence-b/`
   (only `c1.log`, `c1.status`, `evidence.json`, `pre-state.txt`): `evidence.json` shows
   `unit_state=verified`, `charge_ok=true`, `gpu_hours=0.050629`, `gpu_hours_source=nvidia_smi_session`,
   `probe_lower_bound_gpu_hours=0.03355` (`sample_kind=host_process_counter`), `frozen=null`,
   `cancelled=false`, `counters.verified=1`, batch 1 closed. Engineering spend ≈ **0.05 GPU-h ≤ 1 GPU-h**.
7. Re-derived `stage_digest = sha256("c1-gpu-accounting-probe")` → `a54e1031bbf5…9a1c`, exactly the
   `stage_digest` in both `evidence.json` and the closed batch receipt (internally consistent evidence).
8. Computed the current file hashes for provenance:
   `monitor.py ae9650e3…9ac9d1`, `wrapper.py 313cd867…26cbe8`, `receipts.py f1d112bf…651d2f`,
   `batch_gpu_accounting_probe.py d0336443…5cc980`. `evidence.json` does **not** embed code hashes; the
   attempt-b ↔ worktree binding is taken from the task statement, not independently provable from the
   evidence alone (stage digest is consistent, which is the strongest in-file check).
9. Confirmed the parent `c30c2e49e` already froze on `gpu_hours_source == "no_sample"` (`monitor.py:448`);
   C2 is correctly a wrapper-side producer fix, not a duplicated monitor change.
10. Did not run the C1 GPU probe or any remote/GPU job (per review scope).

## Findings (numbered, with severity)

### 1. MINOR — C4 guard returns before read-only reconciliation of in-flight units
`r1/batch/monitor.py:151-162`: when `BATCH_GPU_HOURS` is set on a GPU stage the function calls
`ledger.freeze()` and `return result` **before** `self._reconcile(result)`. A freeze is supposed to stop new
submissions but still collect terminal states/charges of already-running units (`monitor.py:256-258`,
BATCH_EXECUTION §4; there is an explicit regression test `test_freeze_still_collects_a_running_sibling_read_only`).
So if the monitor is restarted with the variable accidentally set while a unit is in flight, that unit is
never collected and no charge is booked until an operator clears the freeze with a clean environment. Impact is
low (operator action is required anyway), but it is a behavioural inconsistency with the stated freeze
invariant. Prefer `freeze(...)` then fall through to reconcile (the existing frozen short-circuit already
prevents refill), or reconcile once before returning.

### 2. MINOR — C3 treats `retry_pending` as a physical card holder
`r1/batch/monitor.py:1171-1180`: the same-card loop includes `retry_pending` in the set of "in-flight"
states and returns `sibling=True` for them. A `retry_pending` unit has failed and has **not** been
re-submitted, so it holds no card. In the normal one-lane-per-card flow this self-resolves on the next
refill (the retry is dispatched), and a sibling-wait clears the transient streak. But if a ledger is resumed
with a `retry_pending` unit that can no longer be admitted (`_retry_admissible` returns false after a
manifest/retry-policy change or a manual ledger edit), a later root on that card is reported `sibling`
forever: the bounded stuck-lane counter never advances and no freeze occurs. Restrict the physical-holder
set to `reserved/submitted/running/unknown`, or only count `retry_pending` when it is dispatchable this tick.

### 3. MINOR — sibling wait records a durable `blocked_cap` event every tick
`r1/batch/monitor.py:921-935`: the old bounded path recorded at most `TRANSIENT_BLOCK_TICKS` events before
freezing; the C3 path records `blocked_cap` on every tick for as long as the sibling holds the card. At the
default 60 s cadence that is ~60 events/h/root in the append-only `ledger.jsonl` and a full `state.json`
rewrite per event, with no operator-facing alert. For a multi-hour training sibling this is log growth only
(no correctness effect), but it should be rate-limited or recorded once per root/card transition.

### 4. MINOR — C2 zero test happens before the 6-dp rounding, so a sub-millisecond positive measurement can still book 0 GPU-h
`r1/batch/wrapper.py:59-68` tests `float(gpu_seconds) <= 0.0`; `r1/batch/wrapper.py:82` then rounds
`gpu_hours` to 6 dp. A measured positive device time below ≈0.5e-6 h (~1.8 ms) becomes `gpu_hours: 0.0` with
`gpu_hours_source: nvidia_smi_session`, so the monitor's `no_sample` freeze (`monitor.py:458-468`) does not
fire. If there is no positive independent lower bound (no `charge_probe`, or a scheduler report of 0.0),
`reconcile_charge_lower_bound`/`reconcile_charge` can pass and a GPU-placed root verifies at 0 GPU-h — the
exact C2 failure class. The window is very narrow, but the fix is trivial: apply the zero test to the rounded
hours, or set `no_sample` when `round(gpu_hours, 6) <= 0.0` on an admitted card.

### 5. MINOR / EVIDENCE — the C4 launch-note half is not in this commit
The card's C4 is two-part: the code guard **and** "the remaining limits are declared in the launch note and
BATCH_GPU_HOURS stays unset." The diff contains only the guard (`monitor.py:151-162`, `469-484`); no launch
note is added or updated anywhere in the worktree, and the C1 evidence directory contains no launch note. The
code half is good and tested, but the declaration half must be confirmed by the coordinator/launch note
before the pilot, otherwise C4 is only half evidenced.

### 6. MINOR (probe safety/scope) — the C1 probe is clearly engineering-only and safe, with two small sharp edges
`r1/scripts/batch_gpu_accounting_probe.py`: safe overall — it refuses to rerun when `ledger/ledger.jsonl`
exists (77-83), builds an `authorization.scope="engineering"` stage, touches no sealed/evidence data, records
foreign compute PIDs/memory before/after, and cancels only its own token-scoped unit. Two edges:
- `:68-69` allows `--seconds` up to 3600, which with one sampling-interval overshoot can exceed the card's
  1 GPU-h engineering bound. The actual attempt used 180 s (0.05 GPU-h), so the evidence is fine; cap the
  argument well below 3600 (e.g. 1800) to keep the invariant unconditional.
- `:156-160`/`:193-197` query compute apps for **all** cards, not just `--gpu-uuid`, although the docstring
  says "on the chosen card" (it also does not filter the output to the chosen card). Cosmetic/evidence
  clarity only.
- `--root` is accepted with no path guard and `scripts/gpu_unit.py` is overwritten when the root exists but
  has no ledger. Acceptable for an operator-invoked engineering script; worth a note in the runbook.

### 7. MINOR (test quality) — coverage is good but four edge cases are missing
New/changed tests correctly cover C2 (wrapper `_charge`, wrapper end-to-end, plus the pre-existing monitor
`no_sample` freeze), C3 (sibling vs foreign busier, restart bound), and C4 (monitor pre-submit guard, CPU
stage ignores, wrapper-local `env_override`, `env_override_invalid`). Missing cases:
- `BATCH_GPU_HOURS=""` on a GPU stage should **not** freeze (empty is unset in both `monitor.py:151` and
  `wrapper.py:50/487`); only the non-empty path is tested.
- A sibling wait after a prior transient streak should clear `transient_blocks` (the `stale` sweep at
  `monitor.py:1067-1074` relies on the sibling root *not* being in `blocked_this_tick`; no test asserts it).
- The `retry_pending` sibling case above (finding 2).
- A wrapper-produced `no_sample` status consumed through the adapter by the monitor (the monitor-level test
  injects `gpu_hours_source` synthetically at `test_batch_monitor.py:738`; the new wrapper test stops at
  `status.json`).
Also note the old same-card transient test was replaced rather than dropped: `test_foreign_busy_lane_still_
freezes_after_the_bound` preserves the foreign-holder bound, and the restart test now uses distinct cards,
which is correct because same-card roots legitimately no longer freeze under C3.

## Residual risk

1. **C3 removes the only bounded-stuck mechanism for an in-stage sibling.** If the sibling unit genuinely
   hangs (or its adapter status never reaches terminal), the card is held and later same-card roots wait
   indefinitely; the monitor bounds foreign/transient refusals only. The card explicitly requests this
   trade-off, but the pilot needs an external wall-clock/owner watchdog for long-running siblings.
2. **Same-card roots serialize.** With one lane per card, two roots mapped to one card cannot overlap; a
   pilot sized for two lanes on one card will run at half throughput. Not a bug, but pilot sizing must match
   the one-card-per-lane deployment assumption in the task card.
3. **C2 now freezes legitimate zero-GPU-use roots too** (any admitted card unit whose whole-session sample
   never sees membership, including a unit that never initializes CUDA or is shorter than the sampling
   cadence). This is the card's intent, but it converts some short/edge units from "verified at 0" to
   "frozen"; the pilot's unit durations and card-membership visibility should be checked with the C1 probe
   pattern first.
4. **C4 is environment-scoped.** The monitor guard catches only its own environment; a wrapper launched with
   a clean monitor env but `BATCH_GPU_HOURS` in the unit/tmux environment is caught only at collect, after
   the unit has spent GPU time. The stage correctly refuses to *book* the value and freezes, but up to one
   unit of engineering spend can occur before detection.
5. **C1 code-hash binding is not embedded in the evidence.** The stage digest and the evidence are internally
   consistent, but `evidence.json` carries no source hashes; the "attempt b code hashes match the worktree"
   claim depends on the coordinator's record, not on the evidence artifact itself.

## Formal verdict

**ACCEPT WITH MINORS.** The three behavioural fixes are correct and tested, the prescribed suite is green
(358 passed), and the C1 Ada evidence shows a real, non-zero, independently lower-bounded GPU charge through
monitor → adapter → ledger at ~0.05 GPU-h. Findings 1–7 are edge cases/operability improvements; none blocks
the budget pilot, but findings 1, 2, and 5 should be resolved or explicitly accepted before the pilot uses
the scheduler.
