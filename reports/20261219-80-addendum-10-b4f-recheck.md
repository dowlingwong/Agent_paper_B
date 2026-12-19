# local/20261219-80 addendum 10 — §4F M1/B9 launch-binding re-check at `8f80d9e11` (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 10 (tier 2; Mac CPU only; re-check only the M1 and B9 gaps at `8f80d9e11`; run addendum 6/8/9 attack tests unchanged; attack a declared-but-not-callable probe, an always-pass probe and a refusal after a fit or label read; no launch, lease, GPU, campaign, model call, protected/data read or change to Compute's production files).
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING. No blocker.
- **Base SHAs / slot.** Reviewed tip `8f80d9e11444d8d41b049d776526d49455eb3175` (parent `5a68f3cf8f0a9ae2d9e74cc3997feec6fe8b742d`); `origin/coord/coordinator` `04c60da08f79b4b2739667146bebcb15ead4a8b6`; `origin/coord/compute` `764768a48e5db88d9196fb991663a760a1c42dfd`; `origin/main` `179fbbbdc74118f7d790c5df146dc472debce4d9`; `origin/coord/local` at start and delivery `41dce2d104187838ed8cbf3604e6b3a7118c14ad`. Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `tools/worktree_budget.py --check-reuse` passed (released by `local/20261219-79` addendum 6), switched to `8f80d9e11`; zero new local branches; worktrees **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited; Local created none).
- **Changed inputs only.** Card -80 addendum 10; Compute -75 addendum 38 report/pin/stage record revision 8a (`coord/compute` `764768a48`); diff `5a68f3cf8..8f80d9e11` touching `r1/c3/b4f_executor.py`, `r1/c3/b4f_runner.py`, `tools/b4f_job_wrapper.py`, `r1/tests/test_b4f_executor.py`, `r1/tests/test_b4f_launch_binding.py`, `r1/tests/test_b4f_launch_binding_attack.py`; prior Local addendum 6/8/9 attack files unchanged; unchanged canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`, `b4f_guards.py` `51a31979…`. §4A/-63, C pilot, D.3c, pins, STOPs, attempts, limits and remote jobs untouched.
- **Next action stated before the work.** Re-check M1 and B9 only at `8f80d9e11`; verify the stage record/packet hashes; run the affected suite and the unchanged addendum 6/8/9 attack files; add adversarial tests for the three probe attacks; return one verdict for the §4F launch-binding code as a whole. Done.

## Verdict

**§4F launch-binding code at `8f80d9e11` — NOT ACCEPT (one blocking B9 binding-validation gap remains; M1 is fixed and verified, and the production probe behaviour is correct).**

### Blocking finding

1. **B9 — a declared `module:name` probe string is never resolved or checked as the bound production producer.** `r1/c3/b4f_runner.py:161-192` (`_require_environment_probe`) accepts any string with one colon and two non-empty halves without importing it or verifying that the attribute exists, is callable, or is `r1.c3.b4f_executor:production_audit_environment_probe`; `tools/b4f_job_wrapper.py:186-195` delegates to the same check. Consequences:
   - A non-callable/unresolvable declaration (`"math:pi"`, `"definitely_missing_module_for_add10:probe"`) passes both wrapper construction and runner construction (including via `executor_config_path` JSON). The error surfaces only in `audit_executor` at `r1/c3/b4f_executor.py:936` (`_resolve_callable`) as a `B4FExecutorError`, after the four arm campaigns have already run; it settles `interrupted`, not `environment_refusal`, but the launch binding should have refused it before any arm.
   - An unrelated always-pass callable string (`"os:getcwd"`) also passes both checks, so a launch JSON can substitute a non-refusal probe for the required production producer; a real missing environment then becomes a charged post-fit failure instead of a zero-fit `environment_refusal`.

   **Required correction:** resolve string probes at binding validation (import module, require a callable) and require the bound production probe `r1.c3.b4f_executor:production_audit_environment_probe` for string/JSON launch configurations (preserving injected callables only where direct unit tests need them). Do not weaken the existing resolution, refusal and retry checks.

   **Reproducers (new addendum 10 attack file, 7 failures):**
   - `test_wrapper_refuses_declared_probe_not_resolving_to_callable[math:pi|definitely_missing_module_for_add10:probe]` (2)
   - `test_wrapper_refuses_declared_probe_not_resolving_from_config_path` (1)
   - `test_runner_refuses_declared_probe_not_resolving_to_callable[math:pi|definitely_missing_module_for_add10:probe]` (2)
   - `test_wrapper_refuses_always_passing_nonproduction_module_probe[os:getcwd]` (1)
   - `test_runner_refuses_always_passing_nonproduction_module_probe` (1)

### Verified M1 / B9 behaviour

- **M1 — PASS.** `tools/b4f_job_wrapper.py:141-145,174-195` requires `executor_config` or `executor_config_path`, refuses empty/missing configs and validates `proposer_manifest`; `r1/c3/b4f_runner.py:476-492,683-686` refuses a runner with `executor_config=None` at `execute()` and `admit_audit_unit()` before any arm/audit. Verified by the unchanged addendum 9 reproducers passing, plus new passing tests `test_wrapper_refuses_empty_executor_config_and_manifestless_path` and `test_runner_without_executor_config_refuses_launch_before_any_arm`.
- **B9 producer behaviour — PASS (the binding-validation gap above remains).** `production_audit_environment_probe` (`r1/c3/b4f_executor.py:871-918`) is a real fail-closed producer: missing `B4F_AUDIT_PYTHON`, missing `B4F_AUDIT_HARNESS_ROOT`, an unimportable required module, or a missing declared cache root each raise `B4FEnvironmentRefusal`; a complete environment passes (`test_production_probe_refuses_missing_environment_components` passes). The probe runs before cache/fit/search reads (`b4f_executor.py:976-992`).
- **Always-pass probe / post-fit refusal — PASS.** With an always-pass probe and a real failure after a charged fit, `audit_executor` keeps the fit, records no `environment-refusal-<attempt>.json`, and does not report `environment_refusal` (`test_always_passing_probe_plus_real_failure_after_fit_is_not_environment_refusal` passes). A runner audit that charges a fit and then raises `B4FEnvironmentRefusal` settles `interrupted`, not `environment_refusal`, and refuses the retry (`test_environment_refusal_after_fit_is_not_settled_as_environment_refusal` passes). A prior attempt with `label_read=True` (zero fits) refuses an `environment_refusal` retry (`test_prior_label_read_or_fit_refuses_environment_refusal_retry` passes).

### Minor / observations

- Two unchanged addendum 6 tests now pass through an earlier `B4FRunnerError`/`B4FBudgetStop` path because their fixtures omit `executor_config` (`test_add6_order_zero_weight_gate_is_not_skipped_on_missing_or_mistyped_order` and `test_add6_audit_admission_requires_ten_common_seeds`). They pass as required unchanged, but no longer exercise the intended weight-gate/seeds branches at this tip; noted for Compute/Coordinator follow-up, no Local attack file was edited.
- `B4FUnitRunner` still permits `executor_config=None` at construction (to preserve direct unit tests) and refuses at launch operations; wrapper refuses at construction. Consistent with Compute's stated semantic decision and verified before any arm.
- The always-pass callable probes used by Compute's unit tests (`lambda: {"ok": True}`) remain acceptable for direct unit tests; the blocking issue is the string/JSON launch-binding validation.

## Tests, branches and artifacts

- **Review branch:** `local-20261219-80-addendum-10-b4f-recheck` @ **`fef4971642e1a01f6d7aba097cb6cb8f2d3e6ff1`** (parent `8f80d9e11444d8d41b049d776526d49455eb3175`), adding `r1/tests/test_local_80_addendum_10_b4f_attack.py` sha256 `f5ffd323f4bfb543086e415441c333d051824a7f1b2fd5029422584b4c9ac18e` and the prior addendum 6/8/9 attack files unchanged (hashes `850a76f0…`, `8ecfd3c9…`, `f0c4271b…`). Pushed detached without force; advertised SHA verified.
- **Affected six existing files:** **85 passed**; unchanged addendum 6 only **9 passed**, addendum 8 only **9 passed**, addendum 9 only **7 passed**; combined affected suite incl. unchanged addendum 6/8/9 **110 passed**.
- **New addendum 10 attack file only:** **7 failed, 6 passed** (all 7 failures are the B9 binding-validation finding above; 6 passes verify M1, production-probe behaviour, post-fit refusal and label-read retry refusal).
- **No full suite:** tier-2 affected-tests review, not a final code release candidate.
- **Code hashes at `8f80d9e11`** (`code-SHA256SUMS`): `b4f_executor.py` `55c2262f…`; `b4f_runner.py` `87ee3581…`; `tools/b4f_job_wrapper.py` `b6ed7564…`; `test_b4f_executor.py` `1f521597…`; `test_b4f_launch_binding.py` `cf11013a…`; `test_b4f_launch_binding_attack.py` `78f8717e…`; canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`, `b4f_guards.py` `51a31979…`.
- **Stage record / packet 8a:** regenerating `verify_packet.py` in a temporary root gives **185/185 checks passed**; the committed `verification.json` `295d478a…`, `packet_hashes.json` `d3165e35…` and `SHA256SUMS` `fba8632e…` match Compute's report (fresh regeneration differs only in `verified_utc`).
- **Artifacts:** `reports/20261219-80-addendum-10-b4f-recheck/` (SHA256SUMS `1731cd6835628083cb56708ab72daa7a216cc303a4a0f2bff9d1f381b42c06cc`).
- **Delivery:** report committed from detached report-slot HEAD `41dce2d10` and pushed to `HEAD:refs/heads/coord/local` without force; advertised SHA verified.

## Slots, jobs, limits

- **Code slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` clean/detached at `fef4971642e1a01f6d7aba097cb6cb8f2d3e6ff1`; `--check-reuse` passed after commit; released for reuse after push (remaining dependency: Coordinator/Compute use the remote review branch tests; technical acceptance/publication).
- **Report slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report at the new `coord/local` commit; remaining dependency: Coordinator collection after acceptance.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved (pre-existing staged/WIP untouched); remaining dependencies: Coordinator collection after acceptance; WIP preserved. No other inherited local name.
- **No background or remote job, submission, intent or job ID; no new local branch or worktree; no worktree add/remove/prune.** §4A/-63 first; D.3c remains P2.

## Next

Compute resolves and enforces the B9 string probe validation (callable resolution plus the bound production producer) and delivers the changed tip/tests/hashes. Local re-checks only that change, the seven addendum 10 reproducers and the unchanged addendum 6/8/9 attack files. Coordinator technical acceptance, Science stage ACCEPT + PLAN, cost qualification and real-path cost check remain required before any §4F launch; §4F launch stays blocked. Queue fetched before delivery: no other ready Local card; the next Local action depends on Compute's B9 fix.
