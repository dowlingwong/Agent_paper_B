# local/20261219-80 addendum 12 — acceptance criteria written BEFORE testing

Target: compute-20261219-75-b4f-launch-binding @ d5b92e0c4a3daf8a91e77de7a742b82e8c4d64d3
(parent a0c5183f324ef6538641a2a9860a0f3e1b8ebd0b), task card local/20261219-80 addendum 12.

Written before running any addendum 12 test (UTC 2026-12-19T18:52Z approx; hash below).

The §4F launch-binding class is ACCEPT only if every criterion below holds and every
prior unchanged attack file (add.6, add.8, add.9, add.10, add.11) still passes.

## C1. Bound once and recorded
- B4FJobWrapper reads launch_config and executor_config (mapping or JSON path) exactly once
  at construction; no later run-path step re-reads executor_config_path or the environment.
- The bound object records launch_config_sha256, executor_config_sha256 and, for a path,
  source_file_sha256; changing or deleting the JSON file after binding does not change the
  BoundLaunch or what the wrapper/runner/executors use.
- BoundLaunch is immutable: direct field assignment fails; every nested dict and list in
  launch_config, executor_config, callables and hook_identities refuses mutation; the
  frozen config serialises/snapshots without exposing mutable backing state.

## C2. No re-resolution on the run path
- No module re-import, string lookup, path re-read or config fallback (including
  PBC_B4F_EXECUTOR_CONFIG / attempt-root lookup and removed _resolve_config) occurs on the
  wrapper -> runner -> arm_executor/audit_executor path.
- A hook string reaching an executor is refused, not resolved.
- A module attribute monkeypatched after binding has no effect on any bound hook (arm,
  audit, probe, manager, worker, x_supply, tokenizers, audit_runner); the captured object
  is used.
- A BoundLaunch handed to strict wrapper/runner binding must retain its pinned status; a
  lenient BoundLaunch carrying an unpinned module:name declaration is refused.

## C3. Pin or refuse every hook key
- Every hook key matched by _is_hook_key in launch_config or executor_config (top-level or
  nested, including manager_factory, worker_factory, x_supply, audit_runner, tokenizers)
  is either (a) a callable on the direct unit-test path, or (b) a module:name declaration
  whose resolved object matches a stage-record production identity by module, qualname and
  module file sha256; otherwise binding fails closed.
- The pinned production identities match the stage record: r1.c3.b4f_executor:arm_executor,
  :audit_executor and :production_audit_environment_probe, with the module file sha256
  recorded at revision 8c.
- Alias/re-export under another module path, a same-named callable in another module, an
  unresolvable/non-callable declaration, and a pre-binding monkeypatch of the production
  attribute are all refused.
- All three pinned hooks are checked from both mapping and executor_config_path.

## C4. Attack cases fail
- All five prior attack files pass unchanged; their hashes match the reviewed copies.
- Mutating BoundLaunch or any nested dict/list raises TypeError/FrozenInstanceError.
- Aliases, re-exports, post-binding monkeypatches (including substituting module attrs
  after wrapper/runner construction and before executor use) and string declarations
  supplied only via executor_config_path fail or have no effect.

## C5. Production path
- A production JSON-shaped launch config (executor_config_path or JSON mapping with
  module:name declarations only, per execution_plan/pins) binds only the pinned production
  objects; the wrapper/runner/executors consume the BoundLaunch without test injections.
- Production cannot be steered to an injected callable through the JSON launch config,
  environment fallback, executor_config_path re-read, alias, or post-binding monkeypatch.
- A production JSON-shaped config must also be able to run the approved audit path: every
  hook that production execution requires (notably audit_executor's audit_runner) must be
  either supplied as a declared production identity or defaulted to a pinned production
  implementation; otherwise binding must refuse before any arm runs (no late failure
  after four campaigns).

## C6. No silent weakening
- Fixes for B1–B8, B10 and M1/B9 remain in force at d5b92e0c4: registry metric (no
  hardcoded fallback), real event-stream fallback rule, E2E MLP+OpenML fixture, audit
  environment probe required/refused before fit, proposer_manifest required, and all
  earlier binding guards.
- The stage-record revision 8c packet verifies (197/197) and file hashes equal Compute's
  report; canonical modules unchanged.
- No launch, GPU, lease, campaign, refit, audit, model call, protected read, or edit to
  Compute production files; affected tests only, no full suite.
