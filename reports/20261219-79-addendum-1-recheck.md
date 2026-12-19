# local/20261219-79 add. 1 — brief re-check of Compute's D.3c guard/isolation fixes (tier 2)

for: coordinator / compute

## Stated before the work

- **Task ID.** `local/20261219-79` addendum 1 (tier 2; Mac CPU only; affected tests only), per card addendum 1 at `origin/coord/coordinator` `794f42947` / `ea1f81416`. Re-check `compute-20261219-76-d3c-budget` @ **`c13afdfe0cb382608b2c980b2aed7e0e0c47f641`** (fix commit `4ec13689a` on `1610e2778`; Local attack file merged byte-identical `e443fc5d…`; Compute report `coord/compute` `5c97b5636` / addendum 10). No D.3c launch, lease, campaign, model call, protected read or code fix by Local.
- **Pause and holder.** Checked before work and before delivery: Mac `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude session; queue RUNNING. No blocker.
- **Base / slots / jobs.** Review commit `c13afdfe0`; `origin/coord/coordinator` `ea1f81416`; `origin/coord/local` `c6d270449` (my NOT ACCEPT report). Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `worktree_budget.py --check-reuse`, switched from `471f78d03` to `c13afdfe0`; report slot `.scratch/local-report-20261213-90-storage-inventory` @ `c6d270449`. Zero new local branches; worktrees **321/32**, local branches **24/20** (over-limit inherited). The `-78` matched final full suite rerun was running concurrently in `.scratch/gate-wrapper-base-20261213` (background job `bash-7d83c3521f214008`); no remote job/submission/attempt/billing ID; D.3c P2 untouched.
- **Next action stated before the work.** Confirm each of the five repros, hook-exception/reload path, recursive list history, and attempt-bound reuse; check double STOP, clamped-charge visibility and any new regression; run the 30 affected tests; give verdict. Done.

## Verdict

**ACCEPT WITH MINORS.** All five blocking findings from my `local/20261219-79` review are fixed; findings 6–7 are also fixed; **30/30** affected tests pass. One minor new regression/edge from the fixes is recorded below.

### Confirmed fixes (at `c13afdfe0`)

1. **Future/backward/clock-skewed telemetry (finding 1).** `test_future_telemetry_must_not_delay_hard_deadline` passes; `last_telemetry_at > now` or `< started_at` is untrusted, counts elapsed wall card-seconds and triggers STOP (`d3c_budget.py:226-241,264,272`). Repro log: future timestamp at `start+1_000_000` now returns `budget_stop` with one hook call.
2. **Stop before release / hook exception (finding 2).** `test_watchdog_stop_hook_exception_must_persist_stop` passes: STOP event is persisted before the hook (`d3c_budget.py:283-305`); a hook `RuntimeError` is recorded (`stop_hook_error="RuntimeError: release down"`), re-raised, and reload keeps `stopped=True`, `can_admit()["admit"]=False` with one stop event. No duplicate STOP event on a repeated watchdog call.
3. **No outcome after stop/deadline/uncertainty (finding 3).** `test_settle_after_stop_must_not_assign_scientific_outcome` passes: `stopped_or_interrupted` (`:345-359`) forces `outcome=None`, `scientific_outcome_assigned=False` regardless of caller status `"complete"`.
4. **Non-finite/overflow telemetry (finding 4).** `test_overflow_telemetry_must_safe_stop_and_persist` and `test_nan_telemetry_must_safe_stop_and_persist` pass; invalid telemetry is sanitized to a finite safe STOP and persisted; no `ValueError`.
5. **Recursive history isolation (finding 5).** `test_nested_audit_or_outcome_keys_in_history_refused` passes; `_check_history_keys` (`d3c_audit_isolation.py:50-62,182`) rejects nested dict and list-of-dict audit/outcome keys (`entry.rows[0].nested.audit_result`, `entry.rows[0][0].deep.outcome`) and accepts benign `{"step":2,"decision":"kept"}`.
6. **Attempt binding (finding 6).** `allow_audit_reuse` (`d3c_audit_isolation.py:194-210`) accepts same-unit/same-tree/same-attempt; rejects cross-attempt source/current mismatch and a current attempt different from the guard's `current_attempt_id`.
7. **Overrun clamp visible in ledger (finding 7).** `settle(actual_card_seconds=200*3600)` records `charged_card_seconds=460800.0`, `requested_card_seconds=720000.0`, `overrun_clamped=True`, `scientific_outcome_assigned=False`, `outcome=None`, `spent_gpu_h=128.0`, `balance_gpu_h=0.0`, stopped `budget_stop_overrun_attempt`; the requested amount and `overrun_clamped` are in the unit record/event, so the clamp does not hide the overrun.

### One minor new regression / edge

- **Zero future-skew tolerance causes an immediate STOP on millisecond telemetry skew.** `d3c_budget.py:226` treats any `last_telemetry_at > now` as invalid (`trigger` at `:264`; reason `invalid_or_untrusted_telemetry` at `:272`). Repro in `recheck-probes.log`: admit `["c1","c2"]` at `start=1000`, then `watchdog(1010, observed_card_seconds=20, last_telemetry_at=1010.0005, ...)` → `action=budget_stop`, `stopped=True`, reason `invalid_or_untrusted_telemetry`, at 0.5 ms future skew (also 2 ms, 50 ms, 500 ms). A small tolerance (e.g., treat a few ms future timestamp as `last=now`/uncertain without suppressing the hard deadline) would avoid false STOPs from benign telemetry/clock ordering. Safe fail-closed behavior, hence minor, not blocking.

## Tests run

- **Command/result:** `PYTHONDONTWRITEBYTECODE=1 TMPDIR=<fresh> <pinned venv Python 3.14.5> -B -m unittest -v r1.tests.test_d3c_budget r1.tests.test_d3c_audit_isolation r1.tests.test_d3c_budget_isolation_attack` at `c13afdfe0` → **30 tests in 0.034 s, OK** (all pass; including my 10 attack tests unchanged and Compute's 7 new regressions). Log: `reports/20261219-79-addendum-1-recheck/recheck-tests.log` SHA-256 `8599f2d83d02b64a9797a2d6f18583ee802dcb914b6bdb039850c8b894821909`.
- **Probe log:** `reports/20261219-79-addendum-1-recheck/recheck-probes.log` SHA-256 `ace75f94e7088193bf1ccac03b42b21437d7d316b2472adf874556974b8967ef`; `SHA256SUMS` `298d7a74447708bb0f3973a20f3934de962dd8894dcfb058e272db416550cfed`.
- **Files verified:** `r1/c3/d3c_budget.py` SHA-256 `447b445f7dfbd8417f61ce9aed9fc2e92559bed4aae5019f3351cac6f1a96bbd`; `r1/c3/d3c_audit_isolation.py` `8894619fa665b642da1b2bd88e2abf115136840a7d23176330d6efb4fb47f124`; attack test unchanged `e443fc5d…`.

## Delivery, slots, jobs and next

- **Report push:** this report and `reports/20261219-79-addendum-1-recheck/` are pushed from detached report-slot HEAD to `HEAD:refs/heads/coord/local` without force.
- **Slots on release:** `.scratch/gate-wrapper-recovery-20261213` clean/detached at `c13afdfe0cb382608b2c980b2aed7e0e0c47f641`; dependencies: Coordinator resubmission to Science and collection after acceptance. `.scratch/gate-wrapper-base-20261213` remains at `-78` final tip `395783f8d` with the final suite rerun job `bash-7d83c3521f214008`; not released. Report slot carries this report; Coordinator collection.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved.
- **Next:** Coordinator may resubmit the D.3c revision-3 packet to Science with this ACCEPT WITH MINORS; `-78` final matched suite/report continues independently. No D.3c execution or launch performed.
