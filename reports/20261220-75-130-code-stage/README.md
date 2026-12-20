# compute/20261219-75 add. 129/130 (add. 132 steps 2–4) · Local add. 45 fixes and the add. 129 code items · code stage

CPU only. No GPU, no Ada contact, no submission, no spending. Every change is inactive on the existing launch
paths except the C6 audit-cap refusal, which applies everywhere.

- **Task branch** `compute-20261219-75-b4f-launch-binding` → **`01e23e4ccfa5002f765b8bd9b762d991933b9725`**
  (tree `9fe145f922c8e7a1126693b9c90c1b15c5d0daca`), fast-forward on `2b14dd15f`, no force.
- **One commit, not three.** The previous turn committed L1, L2, C1–C7, G1, D1 and the add. 129 code items
  together at 18:29 CET, four minutes before add. 132 asked for a split. Nothing was discarded and the history is
  not rewritten; steps 2, 3 and 4 of add. 132 are this single commit. The commit message (`commit_msg.txt`) maps
  every finding to the module and change.
- Code digests from git objects at the commit: `code-SHA256SUMS`. `b4f_executor.py` `6bac9e4e…` and
  `b4f_analysis.py` `6b78ec23…` are unchanged (stage-record identity and analysis digest kept).

## Local add. 45 findings → code

| Finding | Fix (01e23e4cc) | Local test on 01e23e4cc |
|---|---|---|
| L1 settle deadline omits the pre-settle release | settle cut at B + RELEASE_S + S (= F − δ) | PASS |
| L2 durable settlement before the deadline does not govern | after a journaled settlement, a late process is exit cleanup, not a cause | PASS |
| C1 restarted controller re-spawns a running start | journaled `unit_spawned` without `unit_exited` is never re-spawned; journaled group (pid + start time) killed and confirmed; start cut as `parent_loss` | PASS |
| C2 `supervise`/`close_span` ignore the campaign STOP | `supervise` refuses after STOP, outside the open span and for `not_run`; `close_span` refuses an unbegun span | PASS |
| C3 group kill confirms only the leader | TERM, SIGKILL the group as soon as the leader exits, confirm empty within GRACE_S + ESCALATION_S; unconfirmed → `kill_unconfirmed`, span scope, never released | PASS |
| C4 first cause by append time | cut records carry `first_cause_t`; spans order by it | PASS |
| C5 unit error after `audit_complete` scorable | an error in the settlement is a unit-scope cause | PASS |
| C6 audit-guard STOP invisible, later fits charged 0 | the audit guard records the crossing fit, persists the STOP, raises, refuses every later fit; runner turns it into a unit stop through settlement | PASS |
| C7 `_isolated_only` too broad | exemption covers arm-scope causes only; a unit/span-scope arm cause stops the unit at once (STOP persisted before release) | no Local test; own `test_runner_link_unit_or_span_scope_arm_cause_stops_the_unit_at_once` (real runner) PASS |
| G1 no fsync | guard state, charges and persisted STOP fsynced (file + directory) | no Local test; own `test_c130_G1_every_guard_write_is_fsynced` PASS |
| D1 damaged journal value crashes | NaN/Infinity refused; every parse or digest failure is a `DurabilityError`, classified | PASS |

## Add. 129 code items

- **Release table (item 1):** worst-case release ends at **F** (add. 128 listed F − δ).
- **Watchdog (item 2):** `LadderCeiling`; `held_card_ceiling_s = F − 60 − t_acq`, charge bound F − t_acq; the
  watchdog deadline, the unconfirmed-release charge and the uncertain settle use the unit's ceiling. Default
  U_max 3,600 unchanged where no ladder is bound. Independent kill, balance and release protection kept.
- **Controller (item 4):** `exclusive_path` requires the controller link with a ladder; terminals and settlements
  go through the guard's durable writer; `recover_guard`, `recover_dead_unit`, `late_span_invalidation`,
  `analyze_exclusive` (D18 unreachable on the exclusive path).
- **D19 (item 6):** `incident_scope` — service loss is arm scope only with `service_isolation_verified is True`,
  otherwise span invalidation.
- **Measurement tool (item 1):** `tools/b4f_ladder_measure.py` measures A, S and δ on the host it runs on (for the
  one Ada CPU-only run, step 5). `bounds_from_measurement`, `startup_fit`, `affordable_n` in `b4f_ladder`.

## Tests

| Run | Code | Result | Log |
|---|---|---|---|
| Local add. 45 tests (Local's files, byte-identical, SHA-256 in the log head) | 01e23e4cc | **9/9 FINDING PASS**; checks 5/7 PASS, 2 FAIL by intended change (below) | `t-local45.log` |
| New ladder r4 module | pre-commit tree | 23 passed | `t-new.log` |
| Controller module | pre-commit tree | 36 passed | `t-ctl.log` |
| **Full b4f suite, once, on the final code (detached)** | **01e23e4cc**, clean apart from Local's two untracked test files | **901 passed, 5 skipped (host-only), 0 failed** | `b4f-suite-final.log` |

The two Local **check** tests that now fail encode the old behaviour that this stage corrects:
1. `test_check_ladder_arithmetic_matches_the_report_and_release_label` asserts `release_by = F − 6`. Science r4
   item 1 requires release by **F**, and Local's own report (line 176) says it should be corrected to F. Ladder
   numbers (search, audit, F, reserves) still match in that test.
2. `test_check_scope_table_unknown_is_span_and_dead_entry` asserts `scope_of("budget_stop_overrun_attempt") ==
   "span"`, i.e. the dead table entry of Local's **N1**. The fix makes `scope_of` honour the table, so the entry
   resolves to **unit**. **For Local's decision:** this is less conservative than the old accidental span. If Local
   prefers span, the table entry changes, not `scope_of`. Unknown causes still resolve to span.

## Not in this commit (next steps)

- Add. 129 items 3, 5 and 7 (r5 rebinding preparation, order N/roster, r3 matched fields and transport linkage)
  have working material outside the commit; one test-only change (r3 matched fields) is uncommitted in the
  private clone. They go with the measurement report.
- **Step 5:** one Ada CPU-only A/S/δ run on 01e23e4cc (no GPU, no lease, scratch root, ≥ 5 min spacing), submitted
  detached and read in the next turn.
- **Routing:** code → Local (-80 re-review of 01e23e4cc); nothing to Science from this stage.
