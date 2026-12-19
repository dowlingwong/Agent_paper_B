# local/20261219-80 addendum 12 — §4F final launch-binding class check at `d5b92e0c4` (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 12 (tier 2; Mac CPU only; write the complete launch-binding acceptance criteria first, then test every criterion and list every remaining issue at once; run addendum 6/8/9/10/11 tests unchanged; no launch, lease, GPU, campaign, model call, data read, protected read or edit to Compute production files).
- **Pause and holder.** Checked before work: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; `STATE.md` RUNNING. No blocker.
- **Base SHAs.** Reviewed tip `d5b92e0c4a3daf8a91e77de7a742b82e8c4d64d3` (parent `a0c5183f324ef6538641a2a9860a0f3e1b8ebd0b`) on `compute-20261219-75-b4f-launch-binding`; `origin/coord/compute` `388645b95a52e045ed055eba195d99fb2fa118e6` (addendum 40, record rev 8c); `origin/coord/coordinator` `f8a5adc9ae3915e7876b7ebd0034c662999da2d7`; `origin/main` `4dbd604e88009f52ab5ba21ea82e0f5c6645f0a2`; `origin/coord/local` at start and delivery `39d6b4b09100c47ce1a2222f83b6fbeb1c7ebe7b`. Reused clean detached `.scratch/gate-wrapper-recovery-20261213` after `tools/worktree_budget.py --check-reuse` passed (released by `local/20261219-80` addendum 11), switched to `d5b92e0c4`; zero new local branches; worktrees **281/32** (full, inherited excess); local branches **20/20** (Local created none).
- **Changed inputs only.** Card -80 addendum 12; Compute -75 addendum 40 report/pin/stage record revision 8c (`coord/compute` `388645b95`); diff `a0c5183f3..d5b92e0c4` touching `r1/c3/b4f_executor.py`, `r1/c3/b4f_runner.py`, `tools/b4f_job_wrapper.py`; prior Local addendum 6/8/9/10/11 attack files unchanged; unchanged canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`, `b4f_guards.py` `51a31979…`. §4A/-63, C pilot, D.3c, pins, STOPs, attempts, limits and remote jobs untouched.
- **Next action stated before the work.** Write the full launch-binding class acceptance criteria in this report, run addendum 6/8/9/10/11 attack files unchanged and the affected six files, add addendum 12 criteria tests, verify stage-record revision 8c packet hashes, and give one verdict for the §4F launch-binding code as a whole at `d5b92e0c4`. Done.

## Acceptance criteria for the launch-binding class (written before testing)

Written to `ACCEPTANCE_CRITERIA_WRITTEN_BEFORE_TESTING.md` at **2026-12-19T17:45:05Z**, sha256 `0bed2ccc9086e01e304ee1e8c220f2337bdf9e51e18c7a1b4fc8d45b6c8e2901`, **before any addendum 12 test was run**. The §4F launch-binding class is ACCEPT only if every criterion below holds and every prior unchanged attack file (add.6, add.8, add.9, add.10, add.11) still passes.

### C1. Bound once and recorded

- `B4FJobWrapper` reads launch_config and executor_config (mapping or JSON path) exactly once at construction; no later run-path step re-reads executor_config_path or the environment.
- The bound object records launch_config_sha256, executor_config_sha256 and, for a path, source_file_sha256; changing or deleting the JSON file after binding does not change the BoundLaunch or what the wrapper/runner/executors use.
- BoundLaunch is immutable: direct field assignment fails; every nested dict and list in launch_config, executor_config, callables and hook_identities refuses mutation; the frozen config serialises/snapshots without exposing mutable backing state.

### C2. No re-resolution on the run path

- No module re-import, string lookup, path re-read or config fallback (including PBC_B4F_EXECUTOR_CONFIG / attempt-root lookup and removed `_resolve_config`) occurs on the wrapper -> runner -> arm_executor/audit_executor path.
- A hook string reaching an executor is refused, not resolved.
- A module attribute monkeypatched after binding has no effect on any bound hook (arm, audit, probe, manager, worker, x_supply, tokenizers, audit_runner); the captured object is used.
- A BoundLaunch handed to strict wrapper/runner binding must retain its pinned status; a lenient BoundLaunch carrying an unpinned module:name declaration is refused.

### C3. Pin or refuse every hook key

- Every hook key matched by `_is_hook_key` in launch_config or executor_config (top-level or nested, including manager_factory, worker_factory, x_supply, audit_runner, tokenizers) is either (a) a callable on the direct unit-test path, or (b) a module:name declaration whose resolved object matches a stage-record production identity by module, qualname and module file sha256; otherwise binding fails closed.
- The pinned production identities match the stage record: `r1.c3.b4f_executor:arm_executor`, `:audit_executor` and `:production_audit_environment_probe`, with the module file sha256 recorded at revision 8c.
- Alias/re-export under another module path, a same-named callable in another module, an unresolvable/non-callable declaration, and a pre-binding monkeypatch of the production attribute are all refused.
- All three pinned hooks are checked from both mapping and executor_config_path.

### C4. Attack cases fail

- All five prior attack files pass unchanged; their hashes match the reviewed copies.
- Mutating BoundLaunch or any nested dict/list raises TypeError/FrozenInstanceError.
- Aliases, re-exports, post-binding monkeypatches (including substituting module attrs after wrapper/runner construction and before executor use) and string declarations supplied only via executor_config_path fail or have no effect.

### C5. Production path

- A production JSON-shaped launch config (executor_config_path or JSON mapping with module:name declarations only, per execution_plan/pins) binds only the pinned production objects; the wrapper/runner/executors consume the BoundLaunch without test injections.
- Production cannot be steered to an injected callable through the JSON launch config, environment fallback, executor_config_path re-read, alias, or post-binding monkeypatch.
- A production JSON-shaped config must also be able to run the approved audit path: every hook that production execution requires (notably audit_executor's audit_runner) must be either supplied as a declared production identity or defaulted to a pinned production implementation; otherwise binding must refuse before any arm runs (no late failure after four campaigns).

### C6. No silent weakening

- Fixes for B1–B8, B10 and M1/B9 remain in force at `d5b92e0c4`: registry metric (no hardcoded fallback), real event-stream fallback rule, E2E MLP+OpenML fixture, audit environment probe required/refused before fit, proposer_manifest required, and all earlier binding guards.
- The stage-record revision 8c packet verifies (197/197) and file hashes equal Compute's report; canonical modules unchanged.
- No launch, GPU, lease, campaign, refit, audit, model call, protected read, or edit to Compute production files; affected tests only, no full suite.

## Verdict

**§4F launch-binding code as a whole at `d5b92e0c4` — NOT ACCEPT.** Two blocking findings remain. Everything else in C1–C6 passed, including all prior attack files and the stage-record revision 8c packet.

### Blocking finding 1 — `BoundLaunch.hook_identities` nested dicts are mutable, and strict revalidation trusts them

`_bind_hook_tree` stores each identity as a plain `dict` (`r1/c3/b4f_runner.py:334-339`) and wraps only the outer mapping in `_FrozenDict` (`r1/c3/b4f_runner.py:424`, `:467`; field declared `r1/c3/b4f_runner.py:196`). `BoundLaunch` itself is frozen and launch_config/executor_config/callables are read-only, but this nested metadata is not:

```python
bound = BR.bind_executor_config(cfg, strict=True, require_manifest=True, require_probe=True)
bound.hook_identities["executor.audit_environment_probe"]["pinned"] = False  # succeeds
bound.hook_identities["executor.audit_environment_probe"]["declaration"] = "injected_callable"  # succeeds
```

`snapshot()` and strict revalidation (`r1/c3/b4f_runner.py:382-389`) read this mutable metadata. Changing `declaration` to `"injected_callable"` on a lenient `BoundLaunch` carrying an unpinned `module:name` hook defeats the strict refusal loop and lets strict wrapper/runner binding accept it. This violates C1/C4 (“mutating BoundLaunch or its nested dicts and lists” must fail) and weakens the pin-or-refuse revalidation path.

**Reproducer:** `test_bound_launch_hook_identities_nested_dict_is_immutable` — failed `DID NOT RAISE TypeError` at `r1/tests/test_local_80_addendum_12_b4f_attack.py:117` (first nested mutation at line 113; exact run log in artifacts).

**Required correction.** Freeze every nested identity dict as well (same read-only mapping mechanism as the config) and make the strict `BoundLaunch` revalidation use only immutable captured state (or re-check the pinned identity of the bound callable object); add the nested-mutation attack so it fails with TypeError.

### Blocking finding 2 — production JSON launch cannot bind the required `audit_runner` and is not refused before the four arms

`audit_executor` requires a bound `audit_runner` callable (`r1/c3/b4f_executor.py:987-994` raises `executor_config.audit_runner is required (bound callable)` when absent). A production JSON config cannot carry a Python callable, and strict binding refuses every non-pinned `module:name` declaration (`r1/c3/b4f_runner.py:53-56` pins only `arm_executor`, `audit_executor`, `audit_environment_probe`; `_is_hook_key` includes `audit_runner` at `:85`; strict refusal at `:297-300`). The wrapper nevertheless accepts the production-shaped JSON config with no bound `audit_runner` (`tools/b4f_job_wrapper.py:182-188`), and `_validate_bound_launch_requirements` (`r1/c3/b4f_runner.py:350-374`) only requires proposer_manifest and the environment probe. The execution plan likewise lists no production identity or default for `audit_runner`.

Failure path: the unit is admitted and runs its four arm campaigns (spending GPU and writing search evidence), then `audit_executor` raises at `r1/c3/b4f_executor.py:994` and no paired audit is produced; the unit settles interrupted after exposure. This also means the approved §4F production path cannot execute its audit step from the documented JSON launch.

**Reproducer:** `test_production_json_launch_binds_required_audit_runner_or_refuses_before_arms` — wrapper constructs, `wrapper.bound_launch.executor_hook("audit_runner")` is `None`, and the direct `audit_executor` call raises `audit_runner is required (bound callable)` (assertion failed at `r1/tests/test_local_80_addendum_12_b4f_attack.py:400`).

**Required correction.** Declare and pin the production `audit_runner` identity in the stage record and `PINNED_LAUNCH_HOOKS` (module, qualname, module file sha256) and use it on the run path, or provide a pinned production default in `audit_executor`; in either case require it at wrapper/runner launch binding so a missing production audit runner fails closed before any arm runs.

## Verified

- **All prior Local attack files unchanged and passing:** addendum 6 **9 passed** (sha256 `850a76f0…`), addendum 8 **9 passed** (`8ecfd3c9…`), addendum 9 **7 passed** (`f0c4271b…`), addendum 10 **13 passed** (`f5ffd323…`), addendum 11 **10 passed** (`6f987862…`).
- **Affected suite:** Compute-owned affected six files **88 passed**; combined affected suite including the five unchanged Local attack files **136 passed**. No full suite (tier-2 review, not a final code release candidate).
- **New addendum 12 criteria tests:** **11 passed, 2 failed** — the two failures are the blocking findings above (nested `hook_identities` immutability; production JSON missing `audit_runner`/no early refusal).
- **Verified criteria:** one-time config read and recorded hashes incl. source_file_sha256; post-binding file mutation/deletion has no effect; fields/nested config/callables frozen; pre-binding monkeypatch spoofing module+qualname refused by module file sha256; post-binding monkeypatch cannot replace arm/audit/probe/declared non-pinned hooks; strict binding refuses a lenient `BoundLaunch` with unpinned `module:name`; unpinned declarations refused from executor mapping/path and launch mapping; no `_resolve_config`; executor refuses unbound strings; production JSON binds only the three pinned production objects; production JSON handles no injected Python callables.
- **Stage record / packet revision 8c.** Regenerating `verify_packet.py` in a temporary archive root gives **197/197 checks passed**; committed packet hashes equal Compute's report (`verification.json` `10ba2fee…`, `packet_hashes.json` `35e8e085…`, `SHA256SUMS` `3944ccc1…`); fresh regeneration differs only in `verified_utc`/`generated_utc` (`verified_utc` `2026-12-19T17:47:11Z`).
- **Code hashes at `d5b92e0c4`** (`code-SHA256SUMS`): `b4f_executor.py` `23c459f25aa2689e9fb9e9959b67eacbc6cc2005caf50f2f5fa37e293ec7b2cd` (equals `PINNED_EXECUTOR_MODULE_SHA256` and stage record), `b4f_runner.py` `01759beea0ae609f626f53908eee149fe61a25dbcffdc00d102c15f98e073bcc`, `tools/b4f_job_wrapper.py` `d0ae4a470d1840f3d2a5fcb5037f0728c0d526c197a240e671480c782a4f7491`; unchanged canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`, `b4f_guards.py` `51a31979…`.

## Tests, branches and artifacts

- **Review branch:** `local-20261219-80-addendum-12-b4f-recheck` @ **`f9217210b011427649af1c80b3b73f235d3f17fc`** (parent `d5b92e0c4a3daf8a91e77de7a742b82e8c4d64d3`), adding `r1/tests/test_local_80_addendum_12_b4f_attack.py` sha256 `664191f8b8fe04326056cf7f8ca1b32f3a1d4a3e4461c790e3dce3ee1308e892` plus prior addendum 6/8/9/10/11 attack files unchanged. Pushed detached without force; advertised SHA verified.
- **Artifacts:** `reports/20261219-80-addendum-12-b4f-recheck/` (logs, `code-SHA256SUMS`, `tests-env.txt`, acceptance-criteria draft copy/hash/timestamp, fresh verify log).
- **Delivery:** report committed from detached report-slot HEAD `39d6b4b09100c47ce1a2222f83b6fbeb1c7ebe7b` and pushed to `HEAD:refs/heads/coord/local` without force; advertised SHA verified.

## Slots, jobs, limits

- **Code slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` clean/detached at `f9217210b011427649af1c80b3b73f235d3f17fc`; `--check-reuse` passed after commit; released for reuse after push (remaining dependency: Coordinator/Compute use the remote review branch tests; technical acceptance/publication).
- **Report slot:** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report at the new `coord/local` commit; remaining dependency: Coordinator collection after acceptance.
- **Inherited temporary local name:** `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved (pre-existing staged/WIP untouched); remaining dependencies: Coordinator collection after acceptance; WIP preserved. No other inherited local name.
- **Jobs/limits:** No background or remote job, submission, intent or job ID; no new local branch or worktree; no worktree add/remove/prune. Worktrees 281/32 full (inherited excess, no additions); local branches 20/20 (no new). §4A/-63 first and untouched; D.3c remains P2 held on Linger; pins, STOPs, attempts, limits and remote jobs preserved.

## Next

Compute fixes the two remaining class-level blockers at a new tip: (1) freeze every nested `hook_identities` dict and make strict `BoundLaunch` revalidation use immutable captured state; (2) declare/pin or default the production `audit_runner` and require it at launch binding so production JSON can audit or fails closed before arms. Local re-checks only the changed paths, the two addendum 12 reproducers, and unchanged addendum 6/8/9/10/11 attack files. Coordinator technical acceptance, Science stage ACCEPT + PLAN, cost qualification and real-path cost check remain required before any §4F launch; §4F launch stays blocked. No idle report or push.
