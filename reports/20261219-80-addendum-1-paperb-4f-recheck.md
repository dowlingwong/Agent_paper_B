# local/20261219-80 addendum 1 — §4F joint root-cause re-check: NOT ACCEPT (unconfirmed cleanup release settles and stops the poller; generic interrupted recovery; unknown attempt directory skipped; cross-arm directory access)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 1 (tier 2; Mac CPU only; no launch, lease, GPU, campaign, refit, audit, model call or protected read; no fix to Compute's production files), per card addendum 1 on `origin/coord/coordinator` `51422c1766a3540fd2e1e1990aa8d0e79265a4d0` (fetched tip). Re-check of Compute `compute-20261219-75-b4f-launch-binding` @ **`e2055be4b492614126e50793632cc440647ab339`** (parent merge `63ee91317` includes Local -74 add. 5 `3083cd6b9`; Compute report `reports/20261219-75-addendum-28-launch-binding-fixes.md` @ `coord/compute` `e36edfb07`), jointly with Local -79 addendum 6 on `compute-20261219-76-d3c-budget` @ `35a1975bc`.
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; queue RUNNING. No blocker.
- **Base SHAs / slot.** Review commit `e2055be4b`; previous review `44d1532fb`; `origin/main` `b04561362fdcb0dee46c6f3716f7acf8e86645e1`; `origin/coord/coordinator` `51422c1766a3540fd2e1e1990aa8d0e79265a4d0`; `origin/coord/local` `171f4e4ebe7fccd67569c85aefb853a6437f0df2` (my -79 add. 5 report). Reused clean detached `.scratch/gate-wrapper-base-20261213` after `tools/worktree_budget.py --check-reuse` passed, switched from `44d1532fb` to `e2055be4b`. Zero new local branches; worktrees **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited; Local created none). Report slot `.scratch/local-report-20261213-90-storage-inventory` @ `171f4e4eb`.
- **Changed inputs only.** Card -80 addendum 1; §4F launch binding `e2055be4b` and its tests; Compute -75 addendum 28 report; Local -74 add. 5 `3083cd6b9` (merged); §4F stage record revision 2a and budget/storage terms; Local -80 attack tests (`fb446511…`); D.3c revision-6 attack patterns for the cross-port. No §4A/-63, D.3c execution, C pilot, pins, STOPs or other worker's state touched.
- **Next action stated before the work.** Re-check findings 1–6 at `e2055be4b` on changed paths only; run the 19 attack tests unchanged plus Compute's 3 new tests; port the D.3c release/dead-man attack patterns that apply onto `e2055be4b`; add adversarial tests for any remaining gap; give one combined blocker list, a canonical-module recommendation and the verdict. Done.

## Verdict

**NOT ACCEPT** — the 56 existing affected tests pass (including the 19 unchanged -80 attack tests and Compute's 3 new tests), and the shared primary/fallback release deadline, bounded failure cleanup, STOP-before-release and fail-closed admission checks now pass; but four blocking gaps remain on changed paths, reproduced by `r1/tests/test_b4f_launch_binding_joint_attack.py` on review branch `7fed2f89b` (5 failed, 3 passed).

### Remaining blockers (with file:line and reproducers)

1. **Unconfirmed release in the failure-cleanup path still settles the unit and stops the independent dead-man poller.**
   - `r1/c3/b4f_runner.py:153-168` `abort_active_unit` persists STOP and calls bounded `_bounded_release_unit`, then **unconditionally** calls `self.budget.settle(...)` at line 161 even when `release.get("released")` is false. `r1/c3/b4f_guards.py:1033-1035` clears `active` and stops `self.deadman` in `settle`. This path is reachable from `r1/c3/b4f_runner.py:295-301` (admission failure after dead-man start) and `tools/b4f_job_wrapper.py:267-270` (wrapper failure before settlement), so the poller does not stay alive until release is confirmed and the unit is settled while the card may still be held.
   - `abort_active_unit` also does not persist a `terminal.json` receipt (direct `budget.settle` at line 161), unlike `settle` at `b4f_runner.py:435-468`.
   - Reproduced: `test_unconfirmed_release_keeps_poller_alive_and_unit_unsettled` (fails: `settled` is not None, `active` is None, dead-man `armed` is False). The boundedness part alone passes: `test_failure_cleanup_release_is_bounded`.

2. **Recovery eligibility accepts a generic zero-arm interrupted/failed attempt as a zero-exposure admission failure.**
   - `r1/c3/b4f_guards.py:665-687` `check_recovery_eligibility` allows any prior record with `status` in `{interrupted, stopped, failed, admission_failed, budget_stop, infrastructure_failure}` (`:683-686`) and no completed arm/outcome exposure flag. The stage record limits recovery to a **zero-exposure admission failure** shown by its receipt (before any proposer/sidecar request, campaign ledger record, data or audit read). A prior `__a01` with `status: "interrupted"`, `completed_arms: []`, `error: "RuntimeError: mid-arm failure"`, `actual_gpu_h: 0.2` is admitted as `__a02`.
   - Reproduced: `test_recovery_refuses_generic_interrupted_attempt_without_admission_failure_receipt`.

3. **Attempt directories without `terminal.json` are silently skipped in the cumulative ledger, so unknown spend is treated as S = 0.**
   - `r1/c3/b4f_guards.py:611-663` `reconcile_attempt_directories` scans only children with `terminal.json` (`:632-634`); any crashed/partial attempt directory without `terminal.json` (for example holding `admission.json`) is skipped. `reconcile_ledger` at `:542-550` treats empty entries as reconciled S = 0. The stage record requires every admission to reconcile cumulative actual spend and refuse duplicate/unknown/ambiguous state.
   - Reproduced: `test_attempt_directory_without_terminal_refuses_admission`.

4. **Cross-arm isolation still permits one arm to read/write sibling paths under another arm's directory.**
   - `r1/c3/b4f_consumers.py:124-135` `_check_path` records ownership only for the exact resolved path previously written through the boundary (`_path_owners` at `:84`, `:129-134`); the canonical `AuditIsolationGuard` (`r1/c3/d3c_audit_isolation.py:184-206`) only constrains paths to `unit_root`/policy roots, not to a campaign subroot. `prepare_roots` (`b4f_consumers.py:146-153`) creates shared roots. After arm K obtains its directory path through `search_write` and writes files beneath it, arm P can read those child paths and write new files inside K's directory.
   - Reproduced: `test_cross_arm_directory_read_refused`, `test_cross_arm_directory_write_refused`. The existing exact-path test `test_cross_arm_search_output_refused` still passes, so the regression test needed ancestor/campaign-root containment.

### Cross-port checks that pass at `e2055be4b`

- **Primary and fallback share one per-host deadline:** `test_deadman_primary_and_fallback_share_one_host_deadline` passes (both channels stay within one bounded deadline; both stalled remain unconfirmed).
- **Several hosts share one detection instant:** not applicable to §4F, which holds exactly one A100 card per admission unit (`HELD_CARDS = 1`, `b4f_guards.py:44`); the D.3c two-host form is covered in the -79 addendum 6 report.
- **Failure-cleanup path is bounded:** `test_failure_cleanup_release_is_bounded` passes (the remaining defect is the unconfirmed-release settlement in finding 1).
- **Dead-man persists STOP before release:** unchanged `test_deadman_release_persists_stop_before_release` passes; wrapped callbacks at `b4f_guards.py:774-782`.
- **Admission fails closed without both callbacks and refuses NaN/negative projected cost:** `test_admission_refuses_negative_cost_and_missing_release_callbacks` passes; `b4f_guards.py:725-748`.
- **Audit per-start allowance across attempts:** unchanged `test_audit_recovery_attempt_cannot_charge_second_50_fits_for_same_start` passes; `b4f_guards.py:1157-1294`.

### Re-check of the six -80 findings

- **Finding 1 (bounded release/dead-man, submit-host path):** bounded release and STOP-before-release are implemented; submit-host log/start-deadline path added; the unchanged 19 attack tests pass. Residual blocker: failure-cleanup unconfirmed release (finding 1 above).
- **Finding 2 (acquisition-to-release accounting/dead-man, STOP before release, fail-closed callbacks):** acquisition time is propagated (`b4f_runner.py:204,258-265`), STOP precedes release, callbacks are required; residual blocker: `abort_active_unit` settles/stops on unconfirmed release (finding 1 above).
- **Finding 3 (cumulative S, recovery eligibility, NaN):** NaN/negative refusal and terminal-directory spend reconciliation are fixed; residual blockers: unknown attempt directories ignored (finding 3 above) and generic interrupted recovery accepted (finding 2 above).
- **Finding 4 (baseline identity, consumer isolation, cross-arm paths):** baseline namespace/scoring-only join and exact-path cross-arm refusal are fixed; residual blocker: cross-arm directory/ancestor containment (finding 4 above).
- **Finding 5 (storage copy/retained checks):** `pre_attempt_check` fails closed on `copy_host=None`, wrapper requires `copy_host`, `copy_free_bytes`, `copy_free_entries`, `retained_bytes`, `retained_entries`, and the unchanged storage test passes. **Remark (not blocking this verdict):** direct `B4FUnitRunner.admit` still substitutes `copy_host=self.host` and the host's own free values when omitted (`b4f_runner.py:235-238`), and retained bytes/entries remain caller-supplied; the wrapper is the bound launch entrypoint, but the launch binding must still supply measured actual copy and retained-output values and fail closed if the runner is called directly.
- **Finding 6 (per-start audit limits wired):** fixed; runner admits/settles audit units and charges returned fits (`b4f_runner.py:382-405,479-486`), and Compute's audit-refusal test passes.

## Joint root-cause check (with local/20261219-79 addendum 6)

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

Details, rulings and artifacts for D3C-1..5 are in `reports/20261219-79-addendum-6-d3c-recheck.md`.

### Canonical module recommendation

**Make one canonical release/dead-man module now (not only a shared attack suite).** The same failure class has now returned from both stages (D.3c rev 5, rev 6 and §4F -80/addendum 1), and the two implementations have already diverged in behavior: D.3c returns `released: true, confirmed: false` for a fallback stalled at the bound while §4F returns `released: false`; §4F already has wrapped STOP-before-release and fail-closed callback admission while D.3c lacks both. A shared attack suite would still require maintaining and fixing two implementations and would not prevent the semantic drift already observed. Use one parameterized canonical module (as `r1/c3/d3c_audit_isolation.py` @ `f7468b4f` was made canonical), with §4F/D.3c constants and callbacks injected, plus one shared attack suite run against both entrypoints; one implementer (Compute, per R1-BC-EXPERIMENT-TIME rule 4) should apply the fix on both branches in the same repair pass. This is part of the repair, not an unrelated refactor.

## Tests and artifacts

- **Existing affected tests at `e2055be4b`:** `r1/tests/test_b4f.py`, `test_b4f_contracts.py`, `test_b4f_launch_binding.py`, `test_b4f_launch_binding_attack.py` → **56 passed in 4.53 s** (the 19 -80 attack tests are unchanged, SHA-256 `fb4465118b35c90e0102d0f3867b66a34809f4dc8134f25641150bbab1cd034e`; includes Compute's 3 new tests). Log `reports/20261219-80-addendum-1-paperb-4f-recheck/existing-tests.log`.
- **New joint attack tests:** `r1/tests/test_b4f_launch_binding_joint_attack.py` @ `7fed2f89b` → **5 failed, 3 passed in 1.10 s**; the five failures reproduce §4F-1..4. File SHA-256 `6d970bc3f8dd9f21dc5579ae9513ecfb45c6e496e91def6f82fd028a6418416d`; log `.../joint-attack-tests.log`.
- **Environment:** `.scratch/venv-bc-20261216/bin/python -B` Python 3.14.5, pytest 9.2.0, `AR_HARNESS_ROOT=.scratch/frozen18h`, fresh `TMPDIR` per run, one run at a time. Receipt: `reports/20261219-80-addendum-1-paperb-4f-recheck/tests-env.txt`.
- **Code SHA-256:** `reports/20261219-80-addendum-1-paperb-4f-recheck/code-SHA256SUMS` (changed production code: `b4f_guards.py` `56f0a80d…`, `b4f_runner.py` `7acadc8f…`, `b4f_consumers.py` `e07f20d3…`, `tools/b4f_job_wrapper.py` `1b64f59b…`, `tools/b4f_submit_deadman.py` `4dac99ed…`; canonical isolation `f7468b4f…`). Artifact hashes in `.../SHA256SUMS`.
- **No formal operation, no launch/release/read:** no §4F launch, lease, GPU, campaign, refit, audit, model call or protected data read; §4A/-63, D.3c execution, C pilot and all pins/STOPs/attempts/limits/remote jobs untouched.

## Delivery, slots, jobs and next

- **Review branch:** remote task branch `local-20261219-80-addendum-1-paperb-4f-crossport` @ **`7fed2f89b9504c677c88d470f929b232c4f20d08`** (parent `e2055be4b492614126e50793632cc440647ab339`; pushed detached HEAD without force; advertised SHA verified), adding only `r1/tests/test_b4f_launch_binding_joint_attack.py`.
- **Report push:** this report and `reports/20261219-80-addendum-1-paperb-4f-recheck/` are committed from detached report-slot HEAD `171f4e4ebe7fccd67569c85aefb853a6437f0df2` and pushed to `HEAD:refs/heads/coord/local` without force.
- **Slots:** `.scratch/gate-wrapper-base-20261213` clean/detached at `7fed2f89b9504c677c88d470f929b232c4f20d08`; `--check-reuse` passed; released for reuse. Remaining dependencies: Compute fixes §4F-1..4 on `compute-20261219-75-b4f-launch-binding` (and the joint canonical-module/repair with D3C-1..5) and delivers the revised tip/tests; Local re-checks changed paths and the new attack tests; Coordinator rebinds the §4F stage record/code binding to final Local -74 add. 5 + fixed launch binding; Science ACCEPT + PLAN, technical acceptance/publication and live checks remain before any §4F launch. §4F remains P1 with no launch authority.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved; Coordinator collection after acceptance.
- **Jobs:** existing test jobs completed; no background or remote job open; no HTCondor submission/intent/job ID. Existing -63 and other workers' jobs untouched.
- **Next:** Local took `-79` addendum 6 in the same round (companion report); no §4F launch/refit/campaign; after delivery fetch the queue again and continue with the next ready task.
