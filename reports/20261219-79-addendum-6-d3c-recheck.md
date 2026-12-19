# local/20261219-79 addendum 6 — D.3c revision-7 joint root-cause re-check: NOT ACCEPT (fallback-stalled-at-bound treated as confirmed and poller stopped; NaN/negative and missing-callback admission fail-open; dead-man release does not persist STOP before release; unreconciled ledger admitted)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-79` addendum 6 (tier 2; Mac CPU only; affected tests only; no D.3c launch, lease, GPU, campaign, model call or protected read; no fix to Compute's files), per card addendum 6 on `origin/coord/coordinator` `51422c1766a3540fd2e1e1990aa8d0e79265a4d0` (fetched tip). Re-check of Compute `compute-20261219-76-d3c-budget` @ **`35a1975bca134521002de43019114fa131cae798`** (parent `d791ec17e`; Compute report `reports/20261219-76-addendum-14-release-bounds.md` @ `coord/compute` `e36edfb07`), jointly with Local -80 addendum 1 on §4F `e2055be4b`.
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; queue RUNNING. No blocker.
- **Base SHAs / slot.** Review commit `35a1975bc`; previous review `859b7443f`; `origin/main` `b04561362fdcb0dee46c6f3716f7acf8e86645e1`; `origin/coord/coordinator` `51422c1766a3540fd2e1e1990aa8d0e79265a4d0`; `origin/coord/local` `171f4e4ebe7fccd67569c85aefb853a6437f0df2` (my -79 add. 5 report). Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `tools/worktree_budget.py --check-reuse` passed, switched from `859b7443f` to `35a1975bc`. Zero new local branches; worktrees **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited; Local created none). Report slot `.scratch/local-report-20261213-90-storage-inventory` @ `171f4e4eb`.
- **Changed inputs only.** Card -79 addendum 6; D.3c revision-7 code/tests (`d3c_budget.py`, `d3c_launch_binding.py`, `test_d3c_revision6_attack.py`) and Compute addendum 14 report; prior Local -79 attack tests/review addenda 3–5; §4F attack patterns for the cross-port; D.3c stage record recovery/audit terms. No D.3c launch/lease/campaign/read, §4F execution, C pilot, §4A/-63, pins, STOPs or other worker's state touched.
- **Next action stated before the work.** Re-check the three rev-6 findings on changed paths, run all 60 affected tests, rule on the half/remaining deadline split and on `confirmed: false` fallback-stalled-at-bound, cross-port the §4F attack patterns that apply, add adversarial tests for gaps, and report one combined blocker list and verdict. Done.

## Verdict

**NOT ACCEPT** — all 60 existing affected tests pass, and the shared per-host deadline, both-host release bound and bounded failure cleanup now pass; but five blocking gaps remain, reproduced by `r1/tests/test_d3c_joint_crossport_attack.py` on review branch `3c31aab62` (6 tests, 8 failures including subtests).

### Rulings requested by addendum 6

1. **Split of each host's deadline into a primary half and the remaining fallback time: ACCEPT the split shape.** `r1/c3/d3c_launch_binding.py:66-100` gives the primary at most half of the host release bound and the fallback the remaining time inside one shared deadline; `release_and_settle` starts one release deadline for both hosts (`:186-193`). Existing `test_stalled_primary_and_fallback_share_one_per_host_bound`, `test_both_hosts_release_within_one_shared_release_bound`, and new `test_fallback_stalled_at_bound_keeps_poller_alive_and_unit_unsettled` (elapsed check) confirm the bound. No defect found in the split itself.
2. **Recording a fallback still stalled at the bound as `confirmed: false`: the record exists, but the caller ignores it.** `_bounded_two_channel_release` returns `{"released": True, ..., "confirmed": False}` for a fallback still stalled at the deadline (`d3c_launch_binding.py:95-100`), and `release_and_settle` computes `all_confirmed = all(bool(host.get("released")))` at `:194-195`, ignoring `confirmed`. It then settles, clears `active`, and stops the poller (`:206-208`). **This fails the explicit ruling** that the poller then stays alive, the unit stays unsettled, and the reserve H still covers it. See blocker D3C-1 below. The H arithmetic itself remains `2 × 60 s / 3600 = 0.0333333 GPU-h` (`d3c_budget.py:39-42`), detection 5 + poll 1 + release 54 = 60 s per host, so H covers the bounded attempt once the binding stops treating `released: true` as confirmed. `DeadmanLeaseRelease.check` itself keeps `released = False` when its fallback stalls (`d3c_budget.py:215-232`); only the launch binding has the confirmation bug.

### Remaining blockers (with file:line and reproducers)

1. **D3C-1 — `release_and_settle` treats a fallback stalled at the bound as confirmed and stops the poller.**
   - `r1/c3/d3c_launch_binding.py:95-100` returns `released: True, fallback_stalled_at_bound: True, confirmed: False`; `:194-195` checks only `released`; `:197-208` therefore settles the unit and stops the dead-man (`d3c_budget.py:817-819` `settle` calls `deadman.stop()`).
   - Reproduced: `test_fallback_stalled_at_bound_keeps_poller_alive_and_unit_unsettled` (both host callbacks sleep past `release_timeout_s=0.05`; result has `released: True`, `settled` not None, `active` None, dead-man `armed` False, although each host reports `fallback_stalled_at_bound: True, confirmed: False`).

2. **D3C-2 — `D3CBudgetGuard.can_admit` accepts NaN and negative projected cost.**
   - `r1/c3/d3c_budget.py:519-523` checks only `float(projected_gpu_h) > U_MAX_GPU_H + 1e-12`; `NaN` compares false and negative values pass. It also does not parse with `_as_finite_float` and does not reject `< 0`.
   - Reproduced: `test_admission_refuses_nan_and_negative_projected_cost` fails for `nan` and `-0.5` (`inf` is already refused); both `can_admit` and `admit` accept them as `reason: "ok"`.

3. **D3C-3 — Admission fails open without both primary and fallback dead-man release callbacks.**
   - `r1/c3/d3c_budget.py:519-536` does not require release callbacks; `admit` at `:559-566` creates a dead-man only when `deadman_primary_release is not None` and never requires a fallback, so a guard with no callbacks or only one channel admits with `deadman_started: false` or no independent fallback.
   - Reproduced: `test_admission_fails_closed_without_both_release_callbacks` fails for none, primary-only and fallback-only callbacks. Note: Compute's existing 60-test helpers construct `D3CBudgetGuard()` without callbacks for non-release budget tests; those call sites will need explicit test callbacks (as §4F does) when the guard is made fail-closed.

4. **D3C-4 — The independent dead-man release callbacks do not persist STOP before releasing.**
   - `r1/c3/d3c_budget.py:559-566` passes the raw `deadman_primary_release`/`deadman_fallback_release` callbacks to `DeadmanLeaseRelease`; `DeadmanLeaseRelease.check` at `:205-223` invokes them directly with no state persistence before the call. Unlike §4F (`b4f_guards.py:774-782`), the guard state remains `stopped: false` while the release callback is already executing.
   - Reproduced: `test_deadman_persists_stop_before_release` (primary callback reads the persisted state file and sees `stopped` false; the callback runs and releases).

5. **D3C-5 — The launch binding admits with a budget guard whose ledger was never reconciled.**
   - `D3CBudgetGuard.__init__` defaults `require_reconciled_ledger=False` (`d3c_budget.py:364`) and seeds `ledger_reconciled = not require_reconciled_ledger` (`:384`), so `can_admit` at `:527` passes without any `reconcile_ledger` call; `D3CLeaseLaunchBinding.acquire_and_admit` (`d3c_launch_binding.py:138-152`) never requires the flag or a reconciled ledger before `budget.admit`. The stage record requires S to be read from the durable ledger reconciled before each admission.
   - Reproduced: `test_launch_binding_refuses_unreconciled_ledger` (default guard with callbacks admits through the binding without reconciliation). The binding should refuse to construct/acquire unless `budget.require_reconciled_ledger` is true and the ledger is reconciled (or fail closed with `D3CLaunchBindingError`).

### Areas verified clean

- **Release bounds and integration:** existing `test_stalled_release_callback_is_bounded_and_poller_stays_alive_until_confirmed` passes for explicit refusal; existing `test_both_hosts_release_within_one_shared_release_bound` and `test_stalled_primary_and_fallback_share_one_per_host_bound` pass; new `test_failure_cleanup_is_bounded` passes (one host acquired, second acquisition refused, release callbacks stalled; cleanup returns inside the shared deadline, no active unit/dead-man). Only the fallback-stalled confirmation path fails (D3C-1).
- **Single admission predicate and cumulative S when configured:** `ADMISSION_PREDICATE` quoted verbatim and `test_one_admission_predicate_with_reconciled_cumulative_spend` / `test_unreconciled_ambiguous_or_mismatched_ledger_refuses` pass (`d3c_budget.py:452-516,519-536`); the binding's failure to require the reconciled flag is D3C-5.
- **Terminal-audit `final_outcome` guard:** unchanged and passing (`d3c_audit_isolation.py` canonical `f7468b4f`).
- **Canonical isolation module:** unchanged `f7468b4f` on both `e2055be4b` and `35a1975bc`.

## Joint root-cause check (with local/20261219-80 addendum 1)

### Combined blocker list (both stages, one list)

- **§4F-1.** `B4FUnitRunner.abort_active_unit` settles and stops the dead-man poller on an unconfirmed release (`b4f_runner.py:153-168`, `:295-301`; `tools/b4f_job_wrapper.py:267-270`; `b4f_guards.py:1033-1035`) — repro `test_unconfirmed_release_keeps_poller_alive_and_unit_unsettled`.
- **§4F-2.** Recovery eligibility accepts generic interrupted/stopped/failed attempts without an explicit zero-exposure admission-failure receipt (`b4f_guards.py:665-687`) — repro `test_recovery_refuses_generic_interrupted_attempt_without_admission_failure_receipt`.
- **§4F-3.** Attempt directories without `terminal.json` are silently skipped, allowing S undercount (`b4f_guards.py:611-663`, `:542-550`) — repro `test_attempt_directory_without_terminal_refuses_admission`.
- **§4F-4.** Cross-arm directory containment is not enforced; exact-path ownership only (`b4f_consumers.py:84,124-135`) — repros `test_cross_arm_directory_read_refused`, `test_cross_arm_directory_write_refused`.
- **D3C-1.** `release_and_settle` treats fallback-stalled-at-bound (`released: true, confirmed: false`) as confirmed, settles and stops the poller (`d3c_launch_binding.py:95-100,194-208`) — repro `test_fallback_stalled_at_bound_keeps_poller_alive_and_unit_unsettled`.
- **D3C-2.** `D3CBudgetGuard.can_admit` accepts NaN and negative projected cost (`d3c_budget.py:519-523`) — repro `test_admission_refuses_nan_and_negative_projected_cost`.
- **D3C-3.** `D3CBudgetGuard.can_admit` admits without both primary and fallback release callbacks (`d3c_budget.py:519-536,559-566`) — repro `test_admission_fails_closed_without_both_release_callbacks`.
- **D3C-4.** D.3c dead-man release callbacks do not persist STOP before releasing (`d3c_budget.py:559-566`, `:205-223`) — repro `test_deadman_persists_stop_before_release`.
- **D3C-5.** D.3c launch binding admits with a guard whose ledger was never reconciled (`d3c_budget.py:364,384,527`; `d3c_launch_binding.py:143-152`) — repro `test_launch_binding_refuses_unreconciled_ledger`.

Details and artifacts for §4F-1..4 are in `reports/20261219-80-addendum-1-paperb-4f-recheck.md`.

### Cross-port of §4F attack patterns to D.3c

- **Dead-man persists STOP before release:** missing — D3C-4.
- **Admission fails closed without primary and fallback callbacks:** missing — D3C-3.
- **Projected cost NaN or negative is refused:** missing — D3C-2.
- **A recovery attempt cannot charge a second audit allowance:** **not applicable to the changed D.3c paths.** D.3c has no B4FAuditGuard-style per-start audit-fit allowance in `d3c_budget.py`/`d3c_launch_binding.py`; its audit allowance is the fixed `AUDIT_K` per campaign in `d3c_audit.py`/`d3c_production.py`, and recovery immutability/reuse is already covered by existing production tests `test_production_pd9_recovery_affected_unit_only_and_completed_immutable` and `test_production_recovery_reruns_only_interrupted_campaign_and_keeps_completed_immutable`. If the Coordinator intends a new D3c audit-unit guard analogous to §4F `B4FAuditGuard`, that is a new scope/card, not a missing check in the changed paths.

### Canonical module recommendation

**Make one canonical release/dead-man module now (not only a shared attack suite).** The same failure class has now returned from both stages (D.3c rev 5, rev 6 and §4F -80/addendum 1), and the two implementations have already diverged in behavior: D.3c returns `released: true, confirmed: false` for a fallback stalled at the bound while §4F returns `released: false`; §4F already has wrapped STOP-before-release and fail-closed callback admission while D.3c lacks both. A shared attack suite would still require maintaining and fixing two implementations and would not prevent the semantic drift already observed. Use one parameterized canonical module (as `r1/c3/d3c_audit_isolation.py` @ `f7468b4f` was made canonical), with §4F/D.3c constants and callbacks injected, plus one shared attack suite run against both entrypoints; one implementer (Compute, per R1-BC-EXPERIMENT-TIME rule 4) should apply the fix on both branches in the same repair pass. This is part of the repair, not an unrelated refactor.

## Tests and artifacts

- **Existing affected tests at `35a1975bc`:** `test_d3c_budget`, `test_d3c_audit_isolation`, `test_d3c_budget_isolation_attack`, `test_d3c_revision4`, `test_d3c_isolation_integration`, `test_d3c_revision4_attack`, `test_d3c_revision6`, `test_d3c_revision6_attack` → **60 tests OK in 0.430 s** (serial rerun three times OK). Log `reports/20261219-79-addendum-6-d3c-recheck/existing-tests.log`.
- **New joint cross-port attack tests:** `r1/tests/test_d3c_joint_crossport_attack.py` @ `3c31aab62` → **6 tests run, 8 failures (including subtests) in 0.110 s**, reproducing D3C-1..5. File SHA-256 `26b2fafa78312f93772eec5128887928c3b2841a5c8d0dc569fba857ba0d1ecf`; log `.../joint-attack-tests.log`.
- **Environment:** `.scratch/venv-bc-20261216/bin/python -B` Python 3.14.5, pytest 9.2.0 (unittest runner), `AR_HARNESS_ROOT=.scratch/frozen18h`, fresh `TMPDIR` per run, one run at a time. Receipt: `reports/20261219-79-addendum-6-d3c-recheck/tests-env.txt`.
- **Code SHA-256:** `reports/20261219-79-addendum-6-d3c-recheck/code-SHA256SUMS` (`d3c_budget.py` `924b2734…`, `d3c_launch_binding.py` `d89c9816…`, canonical `d3c_audit_isolation.py` `f7468b4f…`; existing and new attack tests). Artifact hashes in `.../SHA256SUMS`.
- **No formal operation, no launch/release/read:** no D.3c launch, lease, GPU, campaign, model call or protected read; §4A/-63, §4F execution, C pilot, pins, STOPs, attempts, limits and remote jobs preserved. D.3c remains P2.

## Delivery, slots, jobs and next

- **Review branch:** remote task branch `local-20261219-79-addendum-6-d3c-crossport` @ **`3c31aab628361fc9426675af3842548b966a6331`** (parent `35a1975bca134521002de43019114fa131cae798`; pushed detached HEAD without force; advertised SHA verified), adding only `r1/tests/test_d3c_joint_crossport_attack.py`.
- **Report push:** this report and `reports/20261219-79-addendum-6-d3c-recheck/` are committed from detached report-slot HEAD `171f4e4ebe7fccd67569c85aefb853a6437f0df2` and pushed to `HEAD:refs/heads/coord/local` without force.
- **Slots:** `.scratch/gate-wrapper-recovery-20261213` clean/detached at `3c31aab628361fc9426675af3842548b966a6331`; `--check-reuse` passed; released for reuse. Remaining dependencies: Compute fixes D3C-1..5 and §4F-1..4 in the joint repair (one canonical module recommended) and delivers revised tips/tests; Local re-checks changed paths and the new attack tests; Coordinator rebinds the D3c stage record/code binding from `35a1975bc` to the fixed tip and resumes Science review. D.3c production still requires Science ACCEPT + PLAN, healthy TASL-2, the reviewed launch binding and final technical receipts; D.3c stays P2.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved; Coordinator collection after acceptance.
- **Jobs:** existing test jobs completed; no background or remote job open; no new D.3c/HTCondor submission, intent or job ID. Existing -63, §4F and other workers' jobs untouched.
- **Next:** fetch the queue again after this report and continue with the next ready Local task; no D.3c execution or launch.
