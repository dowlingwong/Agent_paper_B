# local/20261219-80 add. 45 · review of the ladder, durable journals, controller, order rule and scoring gate at 2b14dd15f · NOT ACCEPT

for: coordinator · from: local · 20 Dec 2026

- **Task.** local/20261219-80, addendum 45. Card read at origin/coord/coordinator 2251d7a1a. Re-fetched 421961cf9
  before publishing: Science ladder-r4 REVISE filed, Compute -75 add. 129 dispatched ("Local's add. 45 review
  continues"), no revocation, nothing else for Local. No PAUSED file. Holder 76a2b79d.
- **Reviewed.** `compute-20261219-75-b4f-launch-binding` @ **2b14dd15faca8d95184e872cba99c0cc793dc8cb** (parent
  889b8d0ac; the code last accepted is 21dfb92d8, add. 43; 32654d7d2…889b8d0ac changed tests only). Compute report
  `reports/20261220-75-128-ladder-controller/` at coord/compute 5b5f06270. Code digests match the report:

  | file | sha256 at 2b14dd15f |
  |---|---|
  | `r1/c3/b4f_ladder.py` (new) | `c032cda6…` |
  | `r1/c3/b4f_durable.py` (new) | `50fc0e9d…` |
  | `r1/c3/b4f_controller.py` (new) | `2b7cfbec…` |
  | `r1/c3/b4f_analysis.py` | `6b78ec23…` |
  | `r1/c3/b4f_runner.py` | `835f9c47…` |
  | `r1/c3/b4f_guards.py` | `d0793d4b…` |
  | `r1/c3/b4f_roster.py` | `8a3345b8…` |

  Standard: Science `B4F_SHARE1_TRACE_R3_SCIENCE_RULING.md` items 1 and 4–7, and `B4F_SHARE1_LADDER_R4_SCIENCE_RULING.md`
  item 4 ("first-cause retention, no scoring after a unit stop through settlement, … exactly one all-missing record
  per cut start and campaign STOP before another span. D18 must be unreachable on this path. … prohibit replacement").
- **Mac CPU only.** `git archive` export to this worktree's `.scratch`. No Ada contact, lease, GPU, receipt or
  protected read. Zero branches, zero worktrees.

## Verdict: NOT ACCEPT (inactive code; nothing is activated)

Ten findings block activation. All are mechanical, with no design change. Each has a test in
`test_local_80_add45_controller.py`: `test_finding_*` asserts the required behaviour and fails at 2b14dd15f for
the stated reason. The six checks hold (7 `test_check_*` pass). The design Science adopted in r4 stands. These
findings are about the implementation keeping to it.

### Findings (all before activation)

**Ladder and clock mapping (check 4)**

- **L1 · The settle-phase deadline leaves out the release the runner performs before settling.**
  - `b4f_ladder.py:172` cuts the `settle` phase at B + S.
  - The runner releases the card first: `settle()` → `_bounded_release_unit`, up to RELEASE_S = 60 s
    (`b4f_runner.py:1300`). It writes the controller settlement only after that (`b4f_runner.py:1281`).
  - The ladder itself budgets B + 60 + S for this (= F − δ, its own `release_by`).
  - Effect: a start whose audit ends before B and which settles 6 s later is cut `settlement_deadline`
    (`test_finding_L1…`: `late_s` 0.04 s after B + S).
  - Fix: cut the settle phase at B + RELEASE_S + S, or settle before the release with the ladder re-derived.
    Either way the order and the arithmetic must match.
- **L2 · A durable settlement written before the deadline does not govern.**
  - After the `settlement` event, `supervise` keeps applying the settle deadline to the live process
    (`b4f_controller.py:269-275`). It records a unit-scope incident, and `_unit_causes` then cuts the start
    (`b4f_controller.py:360-362`).
  - The add. 128 README says the opposite: "after the durable settlement … the settlement governs".
  - `test_finding_L2…`: the settlement is journaled before B + S, the process exits 4 s later, and the start is cut.
  - Fix: after a journaled settlement, a kill is an exit-cleanup event outside the start's causes. Release is
    already confirmed by then.

**No replacement, and STOP before the next span (check 3, r4 item 4)**

- **C1 · A restarted controller re-spawns a start that is still running.**
  - `supervise` returns early only on `cut` or `start_settled` (`b4f_controller.py:255`).
  - After a controller kill between `unit_spawned` and the unit's exit, the restarted controller spawns the same
    start again. Meanwhile the first process, in its own session (`start_new_session=True`, line 259), keeps
    running unsupervised.
  - Result: a replacement, and two writers on a single-writer journal (`test_finding_C1…`: spawned twice, the
    orphan alive).
  - The same happens when `_kill_group`'s final `proc.wait(timeout=ESCALATION_S + 30)` raises (line 329): the
    controller dies, and the restart re-spawns.
  - Fix: a journaled `unit_spawned` without `unit_exited` means "interrupted". Never re-spawn. Kill and confirm
    the journaled process group (pid plus start-time identity, as in add. 42's F1), then cut it as parent or
    controller loss.
- **C2 · `supervise` and `close_span` ignore the campaign STOP.**
  - Only `begin_span` checks the STOP (line 242). `supervise` and `close_span` do not, and neither checks that
    the start's span was begun.
  - After the STOP, a start already recorded `not_run` is spawned, settled and **finalized**.
  - `audit_records` checks `finalized` before `not_run` (lines 474-481), so that start would be scored
    (`test_finding_C2…`).
  - Fix: refuse any start after `campaign_stop`, any start whose span is not the open one, and any start that is
    `not_run`. Make contradictory records a ControllerError in `audit_records`.
- **C3 · The group kill confirms only the leader before release.**
  - `_kill_group` (lines 315-329) sends SIGTERM to the group and returns as soon as the **leader** exits.
    SIGKILL goes to the group only if the leader outlives GRACE_S.
  - A child that ignores SIGTERM (a hung sidecar or proposer request in a subprocess) survives, and `release()`
    runs while it is still alive (`test_finding_C3…`).
  - δ's "confirmed exit" therefore covers the leader only.
  - Fix: after the leader exits, SIGKILL the group anyway. Confirm it is empty (`killpg(pgid, 0)` → ESRCH)
    before `release`. Bound that wait inside δ, and on overrun record and STOP rather than raise. A member that
    escapes the group stays containment's job (F, cgroup).
- **C4 · The span's first cause is ordered by the time the cut was appended, not by the time of the cause.**
  - `close_span` sorts cut starts by the time the `cut` record was appended (`c["t"]`, line 422), not by the
    time of that cut's first cause.
  - Example: a unit stop at t = 10, then a co-tenant incident at t = 20. The cut is appended at t ≥ 30, so
    the campaign STOP names the co-tenant (`test_finding_C4…`).
  - Fix: carry the first cause's time in the `cut` record and order by it.

**Unit-level failures through settlement (checks 1 and 3; D14)**

- **C5 · A unit error after `audit_complete` is finalized as scorable.**
  - `unit_error` is a unit-scope cause, but the controller raises it only on a non-zero exit **without** a
    settlement file (lines 293-295). Neither `_unit_causes` nor `unit_stop_through_settlement` reads
    `evidence.error`.
  - The runner journals `audit_complete` (`b4f_runner.py:1220`). An exception after it, e.g. in
    `settle_audit_unit` (1231), leads to:
    - settlement `interrupted` with `evidence.error` set;
    - the settlement written (1278-1281);
    - only then the raise (1283-1284).
  - `test_finding_C5…` replays this order through the real `UnitLink`: the start is finalized. The real-runner
    fixture needs loopback, which this sandbox denies.
  - Fix: an error in the settlement is a unit-scope cause in the controller and in D14.
- **C6 · The audit guard's own STOP is invisible inside the audit, and later fits are charged 0.**
  - `B4FAuditGuard.charge_fit` persists `audit_stop_cap_overrun` **without raising** (`b4f_guards.py:1516-1520`).
    It refuses no later fit: each later fit is charged `min(seconds, 0)` = 0 CPU-s, which undercounts the
    telemetry (a -79 attack pattern).
  - The linked audit-fit gate checks only the stop event and the GPU budget guard (`b4f_runner.py:718-731`). The
    settlement carries only the budget guard's stop fields (1267-1269).
  - So a start whose audit exhausted the audit CPU cap mid-audit settles `complete` and is finalized
    (`test_finding_C6…`, code-level; the runner fixture needs loopback).
  - Fix: refuse the fits after the overrun, and treat an audit-guard STOP inside the audit as a unit stop through
    settlement. Science may reclassify the scope; the undercount needs fixing in any case.
- **C7 · `_isolated_only` is too broad, so a unit-scope arm cause persists no STOP before release.**
  - `_isolated_only = invalid_arms and no error and not stopped` (`b4f_runner.py:1254`) covers **any** ineligible
    arm.
  - `pin_drift` (`_arm_cause`) is unit scope in the frozen table. On the controller path it therefore skips
    `persist_stop_before_release` (1295-1299). It also lets the remaining arms and the audit run on a start that
    will be cut.
  - D18 is correctly unreachable for arm-scope failures. The exemption must apply only when every ineligible arm's
    cause has `scope_of(...) == "arm"`. A unit-scope arm cause should stop the unit at once.

**Durability (check 2, r4 item 4 "durable recovery of every terminal, guard state and charge")**

- **G1 · Guard state, charges and the persisted STOP are not fsynced.**
  - `b4f_guards._atomic_json` (`b4f_guards.py:140-144`) does write, then rename. It has no file or directory
    fsync.
  - `_atomic_json_durable` (985-988) only wraps it, and `b4f_guards.py` contains no `fsync` at all.
  - This covers `persist_stop_before_release`, the budget settlement and charges, and the audit consumption and
    terminal records. A host crash can lose any of them. The controller path inherits this.
  - Fix: use `b4f_durable.atomic_json_durable`, or equivalent fsyncs, for every guard write that the r4 recovery
    claim covers.
- **D1 · A damaged journal value crashes the controller instead of being classified.**
  - `DurableLog.read` parses with `json.loads`, which accepts `NaN`. It then digests with `allow_nan=False`, which
    raises `ValueError`, not `DurabilityError` (`b4f_durable.py:105-113`).
  - `_unit_view` and `_unit_phase` catch only `DurabilityError` (lines 303, 338). A damaged unit journal
    therefore crashes `finalize_start` and `supervise`, instead of cutting the start `uncertain_impact`
    (`test_finding_D1…`).
  - Fix: parse with `parse_constant` refusing NaN and Infinity, and map every parse or digest exception to
    `DurabilityError`.

### Checks that hold

1. **Existing paths.** With `controller_link=None`, the diff changes behaviour only in four places:
   - D14 in `b4f_analysis` (scoring refusal), with additive output fields: `by_arm_cause`, `by_scope`, per-record
     `scope`, `paired_denominators`, `unconditional_comparison_supported`;
   - D16's additive `first_stop_reason` and `stop_incidents` in the guards (`stop_reason` is unchanged);
   - the new `first_stop_reason` evidence field in the runner;
   - the analysis digest. It moves to `6b78ec23…`, so the r5 rebind is needed (Coordinator).

   **D14 is not a blanket filter:**
   - An isolated arm failure settles `interrupted` with no stop field. The evidence is built before `settle()`,
     so D18's STOP never enters it.
   - The other arms keep their seals (`test_check_isolated_arm_failure…`).
   - A stale `first_stop_reason` cannot reach a later unit, because admission refuses once the guard has stopped
     (`b4f_guards.py:555-559`).
   - The default roster `d42d8af1…` is byte-identical (Compute test passes here).
2. **Durable writes.** Temp file, fsync, rename, directory fsync. Hash chain, and a torn tail truncated before the
   next append. The 17-crash-point controller proof and the torn-tail restart pass here (they need no loopback).
   C1 and D1 are the gaps.
3. **Controller.**
   - The frozen scope table defaults to span for an unknown cause.
   - Isolated arm-scope failures keep the span valid.
   - `begin_span` refuses after the STOP.
   - The leader-ignores-SIGTERM escalation works: SIGKILL, release once, one cut, campaign STOP; δ measured
     below 6 s (`test_check_kill_escalates…`, no loopback).
   - The controller never touches containment: no cgroup, lease or card action of its own; F stays independent.
   - C1–C5 are the gaps.
4. **Ladder arithmetic.** It reproduces every number in the report table: 23,786 / 24,392 / 24,468 and
   29,901 / 30,507 / 30,583, reserves 28,149 and 34,264 GPU-s, A 606 s, δ 6 s. F = B + 60 + S + δ exactly.
   - `to_json`'s `release_by` = F − δ. Science r4 item 1 already asks for this to be corrected to F.
   - The decision function's counterpart is L1.
5. **Sidecar rule.** `authenticated_endpoint` requires the settlement's seal for each arm. An ineligible arm has
   none, so the arm is missing. `primary_missing` holds when K or P is missing, which gives `MISSING_PRIMARY`.
   Compute's analysis-gate test passes here.
6. **Order rule.**
   - `paired_balanced_orders(per_task, task_index)` has no other input, so it is outcome-independent. The orders
     are identical under a different roster seed.
   - Each block of 8 has every arm in every position exactly 2 times (N = 56 and 112).
   - K/P precedence is balanced within 1.
   - `check_roster` enforces the declared rule.

### Notes (no gate)

- **N1.** The table entry `budget_stop_overrun_attempt` → unit is unreachable, because `scope_of` strips
  `budget_stop_` first. The result is span. That is conservative, but the table is wrong. The prefixed causes
  `budget_stop_before_admission`, `budget_stop_interrupted` and `budget_stop_recovery_refused` also resolve to
  span (`probe_causes.py`).
- **N2.** The ladder uses the wall clock with no clock-step check. Add. 42 added one for occupancy. A backward step
  delays a cut, though F stays independent. Measure and guard this with A, S and δ on Ada (add. 129 item 1).
- **N3.** A settle-time stop is never in the settlement's stop fields: an overrun clamp inside `budget.settle`
  (`b4f_guards.py:865-870`), or D18. The record shows only `overrun_clamped`. Science should say whether a
  settle-time overrun is a "unit stop through settlement" (`first_stop_reason` is captured before `settle()`).
- **N4.** D19: `proposer_service_lost` is arm scope in the frozen table. Under r4 item 6 that holds only once
  cross-arm service isolation is demonstrated (add. 129 item 6).
- **N5.** Every `_has` re-reads and re-verifies the whole controller journal, so cost is O(n²). That is fine at
  N ≤ 364. Defer.
- **Not checked here:**
  - ruling item 7 (deployed exclusion, occupancy, attribution, containment, cleanup and release through
    hand-back), which needs the activation wiring and an Ada run;
  - the server-side prompt overflow of build `7a946565`, which is add. 129 item 3.

## Tests (Tier 2, affected only; suite once on the final code)

- **Local `test_local_80_add45_controller.py`:** 16 tests. **9 fail**, the findings L1, L2, C1–C6 and D1, each
  for its stated reason. **7 pass** (the checks). C7 and G1 are code citations.
- **Compute `test_b4f_controller.py`:** 25 passed, 6 failed. The 6 are the five `runner_link_*` tests plus
  `hung_request`, all from the sandbox's loopback `PermissionError`.
- **Timing fixtures:** r3 5 passed / 9 errors; r2 4 / 23; r1 0 / 23. All errors are loopback `PermissionError`
  (count = errors).
- **`test_b4f`:** 11 passed.
- **b4f suite, run once on 2b14dd15f** (Local file removed): 734 passed, 10 skipped, 134 non-passes.
  - 73 are the **same IDs as 21dfb92d8**; none disappeared.
  - The **61 new IDs** are all in the four new loopback files: controller 6, fixtures r3 9, r2 23, r1 23, each
    with `PermissionError`.
  - The total of 878 equals Compute's 873 passed + 5 skipped. Compute's 873/0 comes from a sandbox that allows
    loopback.
- Logs, input hashes, the test file, the stub, the probes and the scripts are in
  `reports/20261220-80-add45-ladder-controller/`.

## Next

- **Compute (-75 add. 129, item 4 overlaps):**
  - fix L1, L2, C1–C7, G1 and D1 on the task branch, still inactive;
  - make the 9 FINDING tests pass unchanged (they assert the required behaviour), add the C7 and G1 tests,
    and run the full b4f suite once.
- **Local:** one re-check of these findings on Compute's fix tip, together with add. 129's controller items
  if the Coordinator joins them.
- **Science:** N3 (is a settle-time overrun a unit stop?) and C6 scope. Neither blocks Compute's mechanical fixes.
- **Housekeeping.**
  - No local branch or worktree was created.
  - This worktree stays on its inherited branch `mac-screen-arff-content-20261127` @ cb684870f, with the existing
    uncommitted G5 changes untouched. Local made no commit there.
