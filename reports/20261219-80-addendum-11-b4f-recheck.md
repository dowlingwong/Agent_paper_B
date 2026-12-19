# local/20261219-80 addendum 11 — §4F launch-path hook binding re-check at `a0c5183f3` (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 11 (tier 2; Mac CPU only; re-check `resolve_launch_hook` in the wrapper and `B4FUnitRunner`; attack same-named callable in another module, alias/re-export under another path, hook monkeypatched after binding, and declaration supplied only through `executor_config_path`; run addendum 6/8/9/10 tests unchanged; no launch, lease, GPU, campaign, model call, data read, protected read or edit to Compute production files).
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING. No blocker.
- **Base SHAs / slot.** Reviewed tip `a0c5183f324ef6538641a2a9860a0f3e1b8ebd0b` (parent `8f80d9e11444d8d41b049d776526d49455eb3175`) on `compute-20261219-75-b4f-launch-binding`; `origin/coord/compute` `fecc54447e0b01496d6ebe698b80560ed36d547a` (addendum 39 report, record rev 8b); `origin/coord/coordinator` `6122246be501b2de333d799b86d18814a062c931`; `origin/main` `179fbbbdc74118f7d790c5df146dc472debce4d9`; `origin/coord/local` at start and delivery `7eed1d3732f7d81de605ea6057eb83658a673ff3`. Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `tools/worktree_budget.py --check-reuse` passed (released by `local/20261219-80` addendum 10), switched to `a0c5183f3`; zero new local branches; worktrees **321/32** (full, inherited excess); local branches **24/20** (over-limit inherited; Local created none).
- **Changed inputs only.** Card -80 addendum 11; Compute -75 addendum 39 report/pin/stage record revision 8b (`coord/compute` `fecc54447`); diff `8f80d9e11..a0c5183f3` touching `r1/c3/b4f_runner.py`, `tools/b4f_job_wrapper.py`, `r1/tests/test_b4f_launch_binding.py`; prior Local addendum 6/8/9/10 attack files unchanged; unchanged canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`, `b4f_guards.py` `51a31979…`, `b4f_executor.py` `55c2262f…`. §4A/-63, C pilot, D.3c, pins, STOPs, attempts, limits and remote jobs untouched.
- **Next action stated before the work.** Re-check `resolve_launch_hook` and the four hook attacks at `a0c5183f3`, verify the stage-record revision 8b packet hashes, run the affected six files and unchanged addendum 6/8/9/10 attack files, add addendum 11 adversarial tests, return one verdict for the §4F launch-binding code as a whole. Done.

## Verdict

**§4F launch-binding code at `a0c5183f3` — NOT ACCEPT. Two class-level blockers remain; the three explicitly named production hooks are pinned correctly, but the class-level rule is not complete and post-binding resolution still re-imports declared hooks.**

### Blocking finding 1 — non-pinned launch hooks accept any resolvable callable

The class-level rule says every `module:name` declaration on the launch path is pinned to its exact stage-record production identity before any arm. `PINNED_LAUNCH_HOOKS` (`r1/c3/b4f_runner.py:47-51`) maps only `arm_executor`, `audit_executor` and `audit_environment_probe`. `_require_declared_hooks` (`r1/c3/b4f_runner.py:283-291`) passes `pinned_spec=PINNED_LAUNCH_HOOKS.get(key_str)`, which is `None` for every other declared launch hook: `manager_factory`, `worker_factory`, `x_supply`, `audit_runner`, `tokenizers` and other hook keys matched by `_is_hook_key` (`r1/c3/b4f_runner.py:52-67`). `resolve_launch_hook` (`r1/c3/b4f_runner.py:70-102`) accepts any callable when `pinned_spec is None`. Both `tools/b4f_job_wrapper.py:190-193` and `B4FUnitRunner` use that validation.

Those hooks are used on the actual launch path: `x_supply` at `r1/c3/b4f_executor.py:328`; `manager_factory`, `worker_factory` and string `tokenizers` at `r1/c3/b4f_executor.py:715-719`; `audit_runner` at `r1/c3/b4f_executor.py:972`. A same-named callable in another module, or an alias module in its place, therefore passes both wrapper and runner binding validation.

Additionally, the allowed `audit_runner.environment_probe`/`preflight` fallback (`r1/c3/b4f_runner.py:250-261`) accepts a `module:name` `audit_runner` that is not pinned to the production probe identity.

**Reproducers (5 failing addendum 11 tests):**
- `test_other_declared_hooks_refuse_same_named_callables[manager_factory|worker_factory|x_supply|audit_runner|tokenizers]`: a non-production test module defining same-named callables for each key is accepted by `B4FJobWrapper` (mapping and `executor_config_path`) and by `B4FUnitRunner`.

**Required correction.** Pin every launch-path hook that may be declared in `executor_config`/`launch_config` to its exact stage-record production identity (declare the missing identities in the stage record and add them to `PINNED_LAUNCH_HOOKS`), or fail closed and refuse a `module:name` declaration for any hook that has no declared stage-record production identity. Injected callables stay only on the direct unit-test path.

### Blocking finding 2 — post-binding monkeypatch / string re-resolution replaces bound hooks

`resolve_launch_hook` validates the declaration text (`if pinned_spec is not None and spec != pinned_spec`, `r1/c3/b4f_runner.py:99-101`) and returns the imported target, but binding validation discards the resolved object for `executor_config` hooks. Execution then re-imports the strings through `r1/c3/b4f_executor.py:_resolve_callable` (`r1/c3/b4f_executor.py:140-155`) at `r1/c3/b4f_executor.py:328,715-719,936,972`; `_resolve_config` re-reads `executor_config_path` JSON (`r1/c3/b4f_executor.py:188-189`) and the wrapper re-reads it at run time (`tools/b4f_job_wrapper.py:322-325`). Consequently a module attribute monkeypatched after wrapper/runner binding substitutes the callable actually run. The check also never verifies that the resolved target object is the production callable (it checks only the declaration text), so a pre-binding monkeypatch of the production attribute is equally accepted.

**Reproducers (2 failing addendum 11 tests):**
- `test_post_binding_monkeypatch_replaces_bound_production_probe`: `B4FJobWrapper` and `B4FUnitRunner` validate the exact production probe string; after binding, `r1.c3.b4f_executor.production_audit_environment_probe` is monkeypatched; `E._environment_refusal_reason` (the execution helper called by `audit_executor` at `r1/c3/b4f_executor.py:977`) calls the patched fake (`calls == ['patched']`) and returns `None` instead of the production refusal.
- `test_post_binding_monkeypatch_replaces_declared_config_path_hook`: a `manager_factory` declaration supplied only through `executor_config_path` JSON is validated at binding; after binding, monkeypatching the declared module's `manager_factory` attribute makes `E._resolve_callable` return the patched function instead of the bound original.

**Required correction.** Resolve each declared launch-path hook once at binding validation, verify the resolved target is the exact production callable object (not only matching path text), snapshot any `executor_config_path` JSON, and pass/use the captured callables through the runner and executors instead of re-importing or re-reading by string at execution. Re-check identity where execution crosses a persistence/process boundary.

## Verified

- **Explicitly named production hooks.** Same-named callable in another module and alias/re-export under another module path are refused for `arm_executor`, `audit_executor` and `audit_environment_probe` by both `B4FJobWrapper` and `B4FUnitRunner`, from mapping and from `executor_config_path` JSON; a pinned-hook declaration supplied only through `executor_config_path` is validated/refused. Three addendum 11 tests pass.
- **Unchanged Local attack files.** addendum 6 **9 passed**, addendum 8 **9 passed**, addendum 9 **7 passed**, addendum 10 **13 passed**, all unchanged (hashes `850a76f0…`, `8ecfd3c9…`, `f0c4271b…`, `f5ffd323…`).
- **Affected suite.** Affected six existing files **88 passed**; combined affected suite including unchanged addendum 6/8/9/10 attack files **126 passed**. No full suite (tier-2 affected-tests review, not a final code release candidate).
- **Stage record / packet revision 8b.** Regenerating `verify_packet.py` in a temporary archive root gives **191/191 checks passed**; all committed files match Compute's report (`verification.json` `54e6e748a48276bb37813cc735f0d3e7b12e739dae104b64525c8202e9bc35ab`, `packet_hashes.json` `d52a10c2e3b82656c03b7f599b6d7c923623224c998d4bdbc9279057dcbdb785`, `SHA256SUMS` `0f95bb558196a44c79682e794eede61cf778ecde798cba8cc4bcd869d1abe267`); fresh regeneration differs only in `verified_utc`/`generated_utc`.
- **Code hashes at `a0c5183f3`** (`code-SHA256SUMS`): `b4f_runner.py` `638b2832…`; `tools/b4f_job_wrapper.py` `06cc2ca0…`; `b4f_executor.py` `55c2262f…`; `test_b4f_launch_binding.py` `3bb9eb3c…`; unchanged canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`, `b4f_guards.py` `51a31979…`.

## Tests, branches and artifacts

- **Review branch:** `local-20261219-80-addendum-11-b4f-recheck` @ **`452b3dbc89c6586b6cc1d2efbad4f0ab234ddc7f`** (parent `a0c5183f324ef6538641a2a9860a0f3e1b8ebd0b`), adding `r1/tests/test_local_80_addendum_11_b4f_attack.py` sha256 `6f9878621e3db22697c3e7cd01383b8248afe618aae66978a74e7a8be55590fc` plus the prior addendum 6/8/9/10 attack files unchanged. Pushed detached without force; advertised SHA verified.
- **New addendum 11 attack file only:** **7 failed, 3 passed** (the 7 failures are the two class-level blockers above: 5 hook substitutions and 2 post-binding monkeypatch substitutions).
- **Artifacts:** `reports/20261219-80-addendum-11-b4f-recheck/` (SHA256SUMS `1cb3e94accaa1c13063aaa4daf7edac1834c93d7721dceb0a38712bef13eb681`).
- **Delivery:** report committed from detached report-slot HEAD `7eed1d373` and pushed to `HEAD:refs/heads/coord/local` without force; advertised SHA verified.

## Slots, jobs, limits

- **Code slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` clean/detached at `452b3dbc89c6586b6cc1d2efbad4f0ab234ddc7f`; `--check-reuse` passed after commit; released for reuse after push (remaining dependency: Coordinator/Compute use the remote review branch tests; technical acceptance/publication).
- **Report slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report at the new `coord/local` commit; remaining dependency: Coordinator collection after acceptance.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved (pre-existing staged/WIP untouched); remaining dependencies: Coordinator collection after acceptance; WIP preserved. No other inherited local name.
- **No background or remote job, submission, intent or job ID; no new local branch or worktree; no worktree add/remove/prune.** §4A/-63 first; D.3c remains P2 held on Linger; pins, STOPs, attempts and limits preserved.

## Next

Compute fixes the two class-level binding gaps: pin every declared launch hook to its exact production identity (or refuse unpinned declarations), resolve once at binding, verify the resolved object identity, snapshot config paths, and use the captured callables at execution. Local re-checks only the changed paths, the seven addendum 11 reproducers and the unchanged addendum 6/8/9/10 attack files. Coordinator technical acceptance, Science stage ACCEPT + PLAN, cost qualification and real-path cost check remain required before any §4F launch; §4F launch stays blocked.
