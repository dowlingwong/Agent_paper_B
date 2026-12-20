# compute/20261219-75 add. 133/134 · clock map: the 3,600 held-GPU-second watchdog and the 600 s worker cutoff

Owner decision B4F-SEGMENT-20 item 3 (`reports/20261220-owner/OWNER_DECISION_B4F_SEGMENT_20.md`); Science
segment-checkpoint criteria item 8 (`reports/20261219-sci-packets/B4F_SEGMENT_CHECKPOINT_CRITERIA_SCIENCE_RULING.md`).
CPU only. No GPU, no Ada contact for this item, no spending. Code `1b9ba6e89b6692e0054ead7c735eed704d633d6e` (task branch
`compute-20261219-75-b4f-launch-binding`, parent `01e23e4cc`); every change is **inactive** (exclusive path only,
or read-only). Line numbers refer to `1b9ba6e89`; the harness is `9bb41680`.

## 1. The two clocks are separate and neither is reset

| | **3,600 held-GPU-second watchdog** (U_max) | **600 s worker cutoff** |
|---|---|---|
| Constant | `b4f_guards.py:39,51` (`U_MAX_GPU_H = 1.0`, `UNIT_DEADLINE_CARD_SECONDS = 3600`); scheduler twin `SCHEDULER_JOB_LIMIT_S = 3599` `:66`; charge bound 3,660 `:58` | `a4_campaign_runner.py:56` (`SEARCH_RUN_LIMIT_S = 600.0`) |
| What it bounds | one admission unit (one start: four arms + audit) on one held card | one worker call (`run_trial` / `run_trial_at_seed`) |
| Start | admission instant `started_at = now` (`b4f_guards.py:671`), which the runner sets to `acquired_at` (`b4f_runner.py:976`); the wrapper passes `job_started_at`, else its own construction time (`b4f_job_wrapper.py:362,595`) | `time.monotonic()` just before the fork (`a4_campaign_runner.py:542`) |
| Measure | held card-seconds = `cards × (now − started_at)`, raised to telemetry if higher (`b4f_guards.py:781-867`, `:825`); fires at `>= deadline` (`:887`) | parent wall clock; deadline `started + 600` (`:617`); process group killed and confirmed empty, `WorkerLimitHit` (`:693,707`) |
| Ladder path (exclusive, inactive) | the ceiling replaces 3,600: held card-s at `release_start = F − 60` (`b4f_ladder.py:108,126`); admitted late → only the remainder (`b4f_runner.py:706-713`, `b4f_guards.py:389-396`) | unchanged |
| Consequence | `budget_stop_held_card_seconds_deadline`, unit scope (`b4f_controller.py:61`); interrupted, no outcome | arm STOP `limit_hit`, `retry_allowed=False` (`b4f_executor.py:1330`); arm scope `run_limit_hit` (`b4f_controller.py:58`, `b4f_runner.py:52`); the run is charged (`a4_campaign_runner.py:768-773`) |
| Reset? | **No.** One admission per attempt; a second attempt only after an explicit zero-exposure admission failure (`b4f_guards.py:585`, `bc_lease_guard.check_recovery_eligibility`), so no timed-out unit is re-admitted. On the ladder, re-admission keeps the original `t_acq`/F | **Per call by design** (each run has its own 600 s); not an allowance across runs. A checkpoint may only pause with no pending worker (owner item 4), so a resume cannot restart a running call's clock |

### Which clock includes what

| Interval | Held-card watchdog (default) | Ladder (exclusive, inactive) | 600 s worker clock | Charged where |
|---|---|---|---|---|
| Queue / waiting before the job starts | no | **consumes slack**: span clock from t0; late admission gets only the remainder (`b4f_runner.py:713`) | no | not charged (no card held) |
| Lane acquisition, service startup (proposer, sidecars) | **yes** (clock starts at job start, `b4f_job_wrapper.py:362,550,595`) | yes (after `t_acq`) | no | held-card ledger |
| Proposer requests, transport retries, sidecar polling | yes | yes (search deadline `B − A`) | **no** (own 600 s request reserve only in pair-hours mode, which §4F does not enable: `b4f_executor.py:1307`, `a4_campaign_runner.py:230,251`) | held-card; sends against the 80 cap |
| Worker call (fork, setup, command, metrics, result fsync) | yes | yes | **yes** (`a4_campaign_runner.py:542-707`) | held-card; charged run against the 20 cap |
| Worker kill and reap after 600 s | yes | yes | after the limit (bounded ≈ 0.15 s) | held-card |
| Audit (≤ 50 fits, CPU) | yes (inside the unit, `b4f_runner.py:1245-1253`) | yes (audit deadline B) | no | held-card **and** audit CPU ledger (per-fit ceiling 9.2136 s, cap 48 CPU-h: `b4f_guards.py:1064-1069,1647`) |
| Retries | no in-unit campaign retry (`retry_allowed=False` on limit hit); a recovery attempt is a new admission only after zero exposure | same; no rung escalation | none (limit hit ends the arm) | — |
| Teardown: release, service stop | **watchdog: yes** until settle; **charge: no** on a clean unit (finding T1) | **yes, fixed (inactive)** | no | see T1 |
| Uncertain occupancy / unconfirmed release | charged to the bound 3,660 (`b4f_guards.py:952`, `mark_release_unconfirmed`) | charged to `F − t_acq` | — | held-card ledger |

## 2. Findings

- **T1 (teardown not charged, default path).** `execute()` samples the held card-seconds **before** `settle()` releases
  the card (`b4f_runner.py:1303-1308`, release at `:1348`). A clean unit is charged to the pre-release sample; the
  release itself (≤ 60 s bound, services stop inside the release callbacks) is not charged. Uncertain, stopped and
  unconfirmed units are already charged to the bound. **Fixed on the exclusive path only (inactive):** after a
  confirmed release the charge is `max(sample, cards × (release confirmed − started_at))`, with both values kept in
  the settlement evidence (`b4f_runner.py:1368-1378`). **Proposed, not applied, for the default path** (Science).
- **W1 (inner timeout unreachable).** `LocalWorker` has its own 600 s `subprocess.run` timeout (harness
  `local_worker.py:298,308`), which would return a *failed trial*. It starts later than the outer clock (after the
  fork and the node setup), so the outer `_SearchLimitWorker` always fires first: a slow run is always an arm STOP
  `limit_hit`, never a failed trial. Shown by a test; **nothing changed** (failure semantics unchanged; any
  alignment would be a semantics change for Science).
- **W2 (scope of the 600 s).** It contains the worker's own setup and result write as well as the command. It does
  not include proposer waits. No relaxation proposed.
- **R1 (no reset).** Neither allowance resets: default-path re-admission is refused after any exposure; the ladder
  path carries the original `t_acq`/F and gives a late admission only the remainder, so waiting consumes absolute
  deadline slack (Science item 8). `test_ladder_ceiling_validation_and_late_admission` (r4) covers this; a new
  admission after a pause cannot extend F.

## 3. Scientific endpoints vs containment and timing proofs (owner item 2)

| | Scientific endpoints | Containment / timing proofs |
|---|---|---|
| Code path | `b4f_runner.execute` → `b4f_executor` (arms, audit) → `b4f_analysis.eligible_terminal`; on the exclusive path only via the controller's authenticated finalization | `b4f_containment` (sealed t0/T/R plan, F, in-job and external dead-men), `tools/b4f_containment_watchdog.py`, proof templates |
| Deadlines | ladder search/audit deadlines; a cut start is all-missing, never scored or replaced | hard F and `F + 21 ≤ t0 + R`; verdict by deadline |
| Elapsed time / partial work | a stopped or interrupted unit gets `scientific_outcome_assigned = False`, `outcome = None` (`b4f_guards.py` `settle`); an ineligible arm is missing | timing only, never a scientific gain |

## 4. Integration points for Local -83 (decision-boundary checkpoint)

`B4FUnitRunner.clock_state()` (`b4f_runner.py:1458`, read-only, copies only): admission instant, wall and observed
held card-seconds, the active deadline and ladder (t0, t_acq, F, B, `B − A` via `ladder`), uncertainty and
unconfirmed release, the charges (spent, actual, unconfirmed bound, reserved, audit CPU charged/actual), the STOP
state (budget, first cause, runner, audit) and the pending IDs (active unit, open audit unit, release confirmed).
Worker/request counters stay in the per-campaign `BudgetGuard` (`runs`, `requests`) and the consumers' campaign
limits. Local owns the checkpoint; nothing here pauses, resumes or resets anything.

For item 8, gross vs incremental: a pause → release → reacquire charges the first segment to its release (T1 on the
exclusive path) and the second from its own admission; the waiting in between is not charged but consumes the
ladder slack; startup, reconstruction, verification, audit and settlement fall on the held-card clock of the
segment in which they occur. Segmentation does not raise the held-card ceiling.

## Tests (tier 2)

- New `r1/tests/test_b4f_clock_map_133.py`: T1 exclusive vs default (2 cases), `clock_state` read-only, W1 outer
  clock fires first — **4 passed**.
- Affected modules (clock map, ladder r4, controller, Local add. 45 FINDING tests, timing fixtures r1–r3, b4f):
  152 passed, 2 failed. Both failures predate this change: Local's untracked add. 45 check tests
  `test_check_ladder_arithmetic_matches_the_report_and_release_label` and `test_check_scope_table_unknown_is_span_and_dead_entry`
  assert the release at F − δ and the dead `overrun_attempt` entry that add. 129 deliberately changed (release by F per
  Science ladder r4; prefix-stripped spelling in the unit scope). Same 2 at `01e23e4cc` (coord/compute ba957f79a `t-local45.log`). Local to update them.
- Full b4f suite on the final code `1b9ba6e89`: started detached at 17:53Z, not awaited in-turn; the result is reported with the step 5 read.

**Next:** Local review of the two inactive changes; Science on T1 (default path) and W1. Add. 132 step 5 (Ada CPU-only
A/S/δ run, submitted 17:42:40Z) is read separately.
