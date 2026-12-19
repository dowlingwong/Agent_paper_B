# local/20261219-79 add. 4 — D.3c revision 5 re-check: ACCEPT (findings 1–2 cleared; runner wiring remains a launch condition)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-79` addendum 4 (tier 2; Mac CPU only; affected tests only), per card addendum 4 on `origin/coord/coordinator` `8cc6111ed` / `ba046ca4f`. Re-check Compute `compute-20261219-76-d3c-budget` @ **`fb31ff2817234bec94d2e37ed98da278712548fc`** (parent `0c551a7c0`, which contains Local -79 add. 3 attack tests unchanged; Compute report `reports/20261219-76-addendum-12-revision5.md` on `coord/compute`). No D.3c launch, lease, campaign, model call, protected read or fix to Compute's file by Local.
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Code session; queue RUNNING. No blocker.
- **Base SHAs / slot.** Review commit `fb31ff281`; previous review `85169a97a`; `origin/main` `8c6c59df7`; `origin/coord/coordinator` `ba046ca4f`; `origin/coord/local` `3ea8b1fd5` (my -74 add. 4 report). Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `--check-reuse` passed, switched from `df4663bbe` to `fb31ff281`. Zero new local branches; worktrees **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited; Local created none).
- **Changed inputs only.** Card -79 addendum 4; revision-5 diff/report; revision-4 code; Local -79 add. 3 attack tests. No §4A/§4F/C-pilot file or state touched.
- **Next action stated before the work.** Confirm both revision-5 fixes, try one extra undercount variant (telemetry time before `now`, plausible counter below the wall floor), state whether revision 5 changes production wiring and list exact call sites for the launch binding, run the affected tests and give a verdict. Done.

## Verdict

**ACCEPT** — both revision-4 findings are cleared in the guard code; no blocking finding remains for Compute's revision-5 scope. **Runner wiring is unchanged and remains a launch condition** (as recorded by the Coordinator): revision 5 changes no production module; exact call sites are listed below for the reviewed launch binding and its integration test.

### Finding 1 confirmed fixed · held-card wall floor and undercount STOP

`r1/c3/d3c_budget.py:493` computes `held_card_wall = cards * elapsed_wall`; `:510-534` flags telemetry below the held-card wall floor at the telemetry time (`floor_at_telemetry = cards * max(0, last_val - started)`; `observed + 1e-9 < floor_at_telemetry` → `telemetry_invalid`, `telemetry_undercount`, `uncertain`) and takes `conservative = max(observed + cards*gap, held_card_wall)`. The watchdog therefore triggers a persisted STOP and release hook before `U_max`, and `settle` withholds the outcome (`:617-670`). My two previously failing tests now pass. Extra variant probe (`undercount-variant-probe.log`):
- admit `["c1","c2"]` at 1000; `watchdog(2000, observed_card_seconds=1700, last_telemetry_at=1900)` (telemetry timestamp before `now`, plausible-looking counter still below the wall floor) → `budget_stop`, reason `invalid_or_untrusted_telemetry`, `card_seconds=2000`, hook called once, `stopped=True`, `telemetry_undercount=True`; `settle(..., actual=1700, status=complete, outcome=0.5)` → `scientific_outcome_assigned=False`, `outcome=None`.
- counter matching the telemetry-time floor (`observed=1800, last=1900, now=2000`) → `continue`, counted `card_seconds=2000` (wall floor applied);
- fresh telemetry below wall floor (`observed=1900, last=2000, now=2000`) → `budget_stop`, `card_seconds=2000`, `undercount=True`.

### Finding 2 confirmed fixed · independent dead-man timer started on admit

`r1/c3/d3c_budget.py:394-408`: `admit()` aligns the dead-man clock origin to the caller's `now` (`clock_offset = self.clock() - now_float`, `deadman_clock`), passes `poll_interval_s`/`clock`, arms at `now_float`, and calls `self.deadman.start()`. `settle()` stops the poller (`:665`). Compute's `test_guard_starts_independent_deadman_timer_on_admit_and_stops_on_settle` and my `test_independent_deadman_timer_thread_releases_after_detection_latency` pass: thread alive after admit, no release before 5 s, primary→fallback release at the 5 s detection latency, timer stopped on settle.

### Item 2 · Runner wiring unchanged by revision 5; exact call sites for the launch binding

Revision 5 changes only `r1/c3/d3c_budget.py` and its tests (`git diff 85169a97a..fb31ff281`); `r1/c3/d3c_production.py`, `r1/c3/d3c_audit.py`, `r1/c3/d3c_control.py` and `tools/d3c_production_wrapper.py` are byte-unchanged and contain **no** reference to `D3CBudgetGuard`, `DeadmanLeaseRelease` or `D3CStorageGuard` (`grep` empty). The isolation consumers remain integrated; the budget/deadman/storage guards are not. The reviewed launch binding must add and test these call sites in `run_production` (`fb31ff281` line numbers):
1. **Construct guards** near `r1/c3/d3c_production.py:4760-4974` (after runtime attestation, before `lease.acquire()` at `:4959`): import `d3c_budget`; create `D3CBudgetGuard(state_path=<attempt>/budget_guard.json, cap_gpu_h=128.0, deadman_primary_release=..., deadman_fallback_release=..., clock=time.monotonic)` and `D3CStorageGuard(<attempt>/storage_guard.json)`. Release callbacks must use the existing authenticated `/release` endpoint (`tools/d3c_production_wrapper.py:268-269`) and TASL-2 lease expiry/controlled release; `stop_hook` must release both held hosts through the existing release path (`d3c_production.py:4944-4946,5205-5212`).
2. **Storage admission** at `d3c_production.py:4959-4974` and before every further attempt: `storage.base_admission_check(unit_id, {"TASL-2": free, "TASL-7": free})` before the first start, and `storage.pre_attempt_check(attempt_id, host=..., free_bytes=..., retained_bytes=...)` before each start/attempt; refuse on `allow=false`.
3. **Per-start budget admission** in the start loop `d3c_production.py:4978-4995`, before `for arm in spec.arms:` (after `pending_arms`): `budget.admit(unit_id=R.instance_id(spec, node, seed), held_cards=["TASL-2","TASL-7"], now=..., projected_gpu_h=..., evidence=...)`; on `BudgetStop`, persist/enable the STOP and abort before any arm work.
4. **Watchdog/heartbeat telemetry** around the campaign/audit path `d3c_production.py:5002,5069,5121-5125`: the monitor/wrapper must feed `budget.watchdog(now, observed_card_seconds=..., last_telemetry_at=..., stop_hook=...)` with measured held-card seconds; the independent dead-man timer covers watchdog stall or hook failure. Isolation guard calls at those lines remain unchanged.
5. **Settle each start** at `d3c_production.py:5192-5195` (after the four campaigns and C6 audit, before `current_unit=None`): `budget.settle(unit_id, actual_card_seconds=<measured both-card held seconds>, status=..., outcome=...)`; interrupted/STOP units settle with `outcome=None`; include actual/clamped charges and guard events in the receipt; dead-man stopped by settle.
6. **Cleanup** at `d3c_production.py:5205-5212`: ensure any active unit is settled/stopped and the dead-man poller is stopped before lease/service cleanup; never leave an open reservation.

## Tests and artifacts

- **Command/result:** `PYTHONDONTWRITEBYTECODE=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/frozen18h TMPDIR=<fresh> <pinned venv Python 3.14.5> -B -m unittest -v r1.tests.test_d3c_budget r1.tests.test_d3c_audit_isolation r1.tests.test_d3c_budget_isolation_attack r1.tests.test_d3c_revision4 r1.tests.test_d3c_isolation_integration r1.tests.test_d3c_revision4_attack` at `fb31ff281` → **50 tests in 0.245 s, OK** (includes Local's 5 revision-4 attack tests unchanged, now 5/5 passing). Log: `reports/20261219-79-addendum-4-revision5-recheck/affected-tests.log`; variant probe: `undercount-variant-probe.log`; code hashes: `code-SHA256SUMS` (`d3c_budget.py` `e7430c00…`, `test_d3c_revision4.py` `75ff6949…`, attack test `17740ce7…`); `SHA256SUMS` at commit.
- **No code change, no new remote branch, no D.3c launch/lease/campaign/read.** §4A confirmation/-63, §4F, C pilot and all pins/STOPs untouched.

## Delivery, slots, jobs and next

- **Report push:** this report and artifacts are committed from detached report-slot HEAD (`3ea8b1fd5`) and pushed to `HEAD:refs/heads/coord/local` without force.
- **Slots:** `.scratch/gate-wrapper-recovery-20261213` clean/detached at `fb31ff2817234bec94d2e37ed98da278712548fc`; `--check-reuse` passed; released for reuse. Remaining dependencies: Coordinator resubmits the revision-5 stage record to Science; D.3c still requires Science ACCEPT + PLAN, healthy TASL-2, and the reviewed launch binding adding the six call sites above with an integration test. Report slot carries this report; Coordinator collection after acceptance.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved; Coordinator collection after acceptance.
- **Jobs:** none created; no background or remote job open.
- **Next:** Local takes `-78` addendum 11 (matched release suite on `395783f8d` + `e204815`, then the brief freshness/summary-path check) in the same round. No D.3c execution or launch performed.
