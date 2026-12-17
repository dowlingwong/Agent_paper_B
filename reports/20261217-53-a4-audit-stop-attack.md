# local/20261217-53 — P0 §4A audit stop-behaviour attack (tier 2)

for: coordinator / science

## Stated before the work

- **Task ID.** `local/20261217-53` (tier 2, P0): independent attack on the §4A audit stop/charge behaviour at candidate `61499926743081aa83d500a1870dc566721a8db9` (branch `coord-20261217-53-a4-audit-stop`; base on `origin/main` `1bafc9ed45a2dac46869331a7ab322ab18f0ca40`). Tests and report only; no runner source changed. Synthetic fits and test seeds only; no campaign data, real seed, outcome or protected read. No full suite per the card (only the attack tests, `test_a4_v9_stop.py` and the two v8 audit test files beside them).
- **Pause and holder.** Checked first and again before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same Claude Code session (tmux session 40); `STATE.md` RUNNING under the owner restart, card `tasks/local/20261217-53-a4-audit-stop-attack.md` and its 15:39 addendum read. No blocker.
- **Base SHAs.** `origin/main` `1bafc9ed45a2dac46869331a7ab322ab18f0ca40`; `origin/coord/coordinator` `adeb39b10886c2d4be28a5e0833e33e8b1755d69`; `origin/coord/local` `d7590effa814cced3ba8109f2c9d2c8a1f96e84e`. Candidate `614999267` was already on the remote branch (no waiting needed).
- **Slot, branches and counts.** Reused the released detached task slot `.scratch/gate-wrapper-base-20261213` (was clean at `26f749ae7`, released and published in `origin/coord/local`; `--check-reuse` passed) at `614999267`; reused the released report slot `.scratch/local-report-20261213-90-storage-inventory` at `d7590effa` (`--check-reuse` passed). Zero local branches created; no worktree added/removed/pruned. Shared counts at start/end: worktrees 321/32 (full; additions frozen), local branches 24/20 (no Local-created branch; the count moved from 25 to 24 by external Coordinator action during the round, not by Local).
- **Next action stated before the work.** Read the candidate stop/charge runner and its 24 plants, attack every fault point between admission and next admission, try a worker failure hiding an identity fault and a fit result file outside the audit folder, then push tests and report.

## Findings (5; each has failing test(s) on `local-20261217-53-a4-audit-stop-attack`)

### 1. HIGH — a state-write fault after an unconfirmed fit loses the all-remaining durable charge and can admit a repeat

**Failing test:** `test_state_write_fault_on_an_uncertain_fit_keeps_the_all_remaining_charge` (Mac and Linux).

**Trigger.** Fit 4 of the synthetic plan ends with an unconfirmed end (`AuditEndUncertain`: e.g. the group check cannot confirm the end / a monitor or reap fault leaves it uncertain), and the post-fit `_write_fit_state` call in the `except BaseException` handler raises `OSError`. In the test, about 8.01 / 8.02 CPU-s is left in `audit_fits_state.json` on Mac/Linux while the in-memory `audit_records.json` has `audit_cpu.used_child_cpu_seconds = 15480.0` (the whole 4.3 h allowance). `check_audit_admission` on the durable state values admits the repeat (remaining CPU 15472 s > the 240 s bound), although the fit may still run and use all remaining CPU. The card's charge rule ("one that may still run can use all that is left, and then no repeat is admitted") is not durable when that write fails.

**Smallest remedy (Coordinator owns the runner).** On `AuditEndUncertain`, never leave a valid state file that still carries only the pre-fit reservation: either persist the all-remaining charge (retry/ensure the state write before propagating, or roll back to an invalid/missing state so admission refuses) or make admission cross-check/refuse when `audit_records.json` and `audit_fits_state.json` disagree. A test should assert the state charge after the fault equals the all-remaining charge and that `check_audit_admission` refuses.

### 2. REACHABLE — the released `harness_runner` turns a worker-reported training failure into `RuntimeError` and stops the whole audit

**Failing test:** `test_training_failure_on_the_released_runner_stays_a_missing_audit` (Mac and Linux).

**Trigger.** `G6.harness_runner` calls `r1.c3.audit.run_config(..., stop_on_failure=True, stop_on_invalid=True)` (`r1/c3/d3/audit.py:470`). A failed training row (`success=False`, `changed_files=False`) makes the real `run_config` break and then raise `RuntimeError('STOP: invalid B1 audit result at seed ...')` at `r1/c3/audit.py:395-396`, before returning the row. `G6.harness_runner` therefore never raises `AuditFitFailed`; `_run_fit` returns the generic error and `_note_stop` sets `halted = "AuditError"`. The candidate's `test_released_runner_marks_only_failed_training` passes only because it monkeypatches `r1.c3.audit.run_config` to return the row and bypasses the real control flow. Reachable by the real worker/harness for every ordinary training failure.

**Consequence.** A training failure the candidate intends to leave as one missing audit instead stops the whole audit: no further fits, remaining campaigns MISSING, status INCOMPLETE, no N (the no-N rule still holds, but the stop taxonomy and the v8 exception for a worker-reported failure are not what v8 records/claims). The candidate commit message and ruling v8 point 1 treat this case as the only non-halting worker failure.

**Smallest remedy.** Let a well-formed failed row reach `harness_runner` (e.g. pass `stop_on_invalid=False` when `stop_on_failure=True`, or catch/validate that failure in a way that still returns/reports the row) so `harness_runner` checks `changed_files` and the requested seed first and then raises `AuditFitFailed`; change the released-runner test to exercise this real path.

### 3. ADVICE (not reachable through today's `run_config`) — a failed row for a foreign seed is accepted as a worker failure and further fits start

**Failing test:** `test_failed_worker_row_for_a_foreign_seed_is_not_a_worker_failure` (Mac and Linux).

**Trigger.** A runner returns `[{"seed": requested+1, "success": False, "failure": "x", "metric": None, "changed_files": False}]`. `harness_runner` raises `AuditFitFailed` without checking that the row seed is one of the requested seeds; `_receipt_runner` sets `stop_class="worker_failure"`; `_note_stop` treats it as the allowed training failure and the audit continues to later fits. The released `run_config` builds `"seed": s` from the requested seed (and currently hits finding 2 first), so this is not reachable by the current production worker; it becomes reachable with a custom/future runner returning rows, and the claim explicitly says "a training failure that the worker itself reported for the requested seed". `changed_files=True` with `success=False` is already refused as `AuditStop` (`test_failed_worker_row_with_changed_files_is_not_a_training_failure` passes).

**Smallest remedy.** In `harness_runner`, validate the row seeds against the requested seeds (and `changed_files is False`) before raising `AuditFitFailed`; or pass the requested seeds with `AuditFitFailed` and verify them in `_receipt_runner` before setting `stop_class`.

### 4. LOW — a state-write fault before a fit leaves the durable fit count one below the records

**Failing test:** `test_state_write_before_a_fit_keeps_state_and_records_consistent` (Mac and Linux).

**Trigger.** `_write_fit_state` raises `OSError` at the pre-fit write of fit 4 (after `audit_fits_used` was incremented, before `_run_fit_in_group`). No fit 4 starts, no CPU is used or charged for it; the handler halts with `AuditError`. `audit_records.json` reports `audit_fits.used = 4` while `audit_fits_state.json` reports `fits_started = 3`. No N; repeat admission reads the truthful started count from state, but records and durable state disagree and a phantom admitted fit is counted in records.

**Smallest remedy.** Write the state before incrementing `audit_fits_used`, or roll back the increment if that write fails, so both files record the same started fits (3) after the fault.

### 5. LOW/MEDIUM — a state-write fault while charging a CPU-limit fit loses the BUDGET_STOP classification and flags

**Failing test:** `test_state_write_fault_while_charging_a_cpu_limit_keeps_the_budget_stop` (Mac and Linux).

**Trigger.** A fit reaches its reservation (`_FitCpuLimit`) and `_write_fit_state` raises `OSError` in the `except _FitCpuLimit` branch. No further fit starts and the persisted charge is 0.2 CPU-s equal to the in-memory 0.2 CPU-s in the probe, but `_note_stop` is never reached, so `audit_records.json` says `status="INCOMPLETE"`, `halted="AuditError"`, `audit_cpu.stop=false`, `audit_fits.stop=false`, failure error `AuditError` instead of `AuditBudgetStop` / `BUDGET_STOP`. If the measured limit charge exceeds the pre-fit reservation, the persisted state charge can be below the in-memory charge as well. No N; the budget-stop public indicator is lost.

**Smallest remedy.** Set `budget_stopped`/`cpu_stopped` (and the same conservative charge handling as the normal limit path) before or around the state write, so a state-write fault still reports the CPU STOP and keeps the charge bound.

## Attempts that found nothing (all pass on Mac and Linux)

- **Guard:** fit reaches guard fork OSError at AT; guard handshake OSError at AT — each stops with `AuditRunError`, one failure, no further admission, state/records agree, fit charged. (`test_guard_fork_fault_stops_and_charges_the_fit`, `test_guard_handshake_fault_stops_and_charges_the_fit`.)
- **Reap / group check:** `os.wait4` OSError at AT; `_group_alive` raises `AuditRunError` at AT — both stop and charge all remaining CPU exactly (`used_child_cpu_seconds = limit_hours * 3600`); no further admission. (`test_reap_fault_stops_and_charges_the_remaining_allowance`, `test_group_state_fault_stops_and_charges_the_remaining_allowance`.)
- **Receipt write / cache write:** OSError on the receipt file open at AT (receipt line count stays AT-1, state/records agree, fit charged measured CPU); OSError in `G6.Cache.put` at AT (receipt line count stays AT, state/records agree, fit charged measured CPU) — both stop with `AuditError`, no further admission. (`test_receipt_write_fault_stops_and_charges_the_fit`, `test_cache_write_fault_stops_and_charges_the_fit`.)
- **Payload missing/truncated:** result payload read as empty at AT — stops with `AuditRunError`, charges the reservation, state/records agree, no further admission. (`test_missing_result_payload_stops_and_charges_the_fit`.) Existing `test_a4_v9_stop.py` covers scan None/OSError/KeyError, fit fork, fit handshake, bad pickle, post-fit state write, receipt/cache corruption, receipt check, private-error write and worker wrong-seed/changed-files/dies/foreign-error at AT; all 24 pass.
- **Private-error write on a training failure:** `_private_error` OSError at AT after a worker failure raises `OSError` (as the candidate's private-error test expects) with raw state/receipts/cache preserved and no `audit_records.json`/no further admission; fail-closed, recorded as a raw-records observation, not a separate finding (`test_private_error_fault_on_a_training_failure_keeps_raw_records`).
- **Fit result file outside the audit folder:** with `TMPDIR` pointing to a separate directory, a fit killed after writing its pickle leaves one `a4-audit-*.pickle` under `tmp_path/audit-scratch` (mode 0600 in a 0700 folder) and none under `TMPDIR` (`test_result_file_stays_out_of_the_default_temporary_directory`; candidate's own killed-fit test passes). No escape from the configured scratch folder was found in the tested paths. The remaining architectural question (whether a caller-supplied `--scratch` outside the sealed root is permitted) is not reachable through the default `run_audit_plan` path and was left to the Coordinator.

## Tests, branch, slots and jobs

- **New attack test file:** `r1/tests/test_a4_v53_attack.py`, sha256 `cdbd38e7b9d1d9674328ac23992163b66ce6c13a14957c361affb8d6d43050b2` (362 lines, 15 tests; 10 pass and 5 fail on the candidate on both Mac and Linux).
- **Candidate's plants:** `r1/tests/test_a4_v9_stop.py` on candidate `614999267`: **24 passed in 7.94 s** (Mac, log sha256 `5eb5ce300a720ef1f6a5a0fc176fdc2423fd8a7fcd8c38fad427d9254e0046e9`).
- **Mac combined run (pinned venv Python 3.14.5, pytest 9.2.0, `AR_HARNESS_ROOT=.scratch/frozen18h`, fresh `TMPDIR`, `-q -p no:cacheprovider`):** `test_a4_v53_attack.py test_a4_v9_stop.py` — **34 passed, 5 failed in 22.39 s**; log sha256 `35aad74bbd0e2c86e598eb9cfe0cd0586429497f28ab4a99a9b4ccda39056d97`. The 5 failures are the 5 findings above.
- **Linux combined run (deepthought CPUs 8-23, `/tmp/pbc-card53-attack` copy only, `/tmp/pbc-card53-tmp`, system Python 3.12.2/pytest 7.4.4, `AR_HARNESS_ROOT=/tmp/pbc-card50-harness`, `taskset`, foreground):** `test_a4_v53_attack.py test_a4_v9_stop.py test_a4_v8_points.py test_a4_v8_tree.py` — **59 passed, 5 failed in 84.53 s**; log sha256 `c8faf72c23d86cf971b9be138a65c104fe4e8f9591768d38a7b1b4d64b3fbb9f`. Same 5 failures; no Linux-only failure. No full suite was run per the card.
- **Branch:** remote task branch **`local-20261217-53-a4-audit-stop-attack`** at full SHA `b80d529a4d27c44850c7b182c65e4e45401e2544`, parent candidate `61499926743081aa83d500a1870dc566721a8db9`; one new file only; pushed from detached HEAD without force; advertised SHA verified. No local branch created.
- **Slots released.** Task slot `.scratch/gate-wrapper-base-20261213` clean/detached at `b80d529a4d27c44850c7b182c65e4e45401e2544` (`--check-reuse` passed). Report slot `.scratch/local-report-20261213-90-storage-inventory` detached at the report tip; this report pushed from detached HEAD to `HEAD:refs/heads/coord/local` without force. Remaining Local dependencies: none; the task branch stays for Coordinator/Science reading and remedy implementation. No inherited temporary local branch name (`none`).
- **Jobs and limits.** No local background job remains; no remote scheduler job, submission or billing ID created or changed; all remote tests ran foreground under `taskset` and exited; no production root, real seed, protected data or run root touched. Remote scratch `/tmp/pbc-card53-attack` and `/tmp/pbc-card53-tmp` are test copies only.
- **Next action.** Coordinator technical acceptance/read of tests and findings; candidate fixes for findings 1 and 2 first (state durability on uncertain end; released training-failure path and its regression test), then 3-5. Local waits for the next ready card; `-50` part B remains behind the pilot per the 14:44 note.
