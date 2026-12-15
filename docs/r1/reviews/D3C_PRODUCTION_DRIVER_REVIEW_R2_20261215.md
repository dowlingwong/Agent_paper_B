# Independent review round 2 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `e8a3c5f2e2c5683bf9e5e86bd806dfefd74ab31a`
- **Base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Review branch:** `review-20261215-02-d3c-production-driver-r2`
- **Review date:** 2026-12-15
- **Verdict:** **CHANGES REQUIRED**
- **Reviewed inputs:** prior review `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_20261215.md` (round 1, CHANGES REQUIRED, B1–B4 / M1–M5);
  fix commit `e8a3c5f2e` (`git diff 3b08274f7..e8a3c5f2e`) and full diff `3ab5a3be..e8a3c5f2e`
  (`r1/c3/d3c_production.py`, `r1/c3/d3c_runner.py`, `r1/tests/test_d3c_production.py`);
  Compute delta list `reports/20261215-10-r3-compute-items.md` and
  `reports/20261215-10-r3-compute-items/evidence/PRODUCTION_DRIVER_DELTA_20261215.md` at `origin/coord/compute`;
  coordinator card `tasks/local/20261215-02-d3c-production-driver.md` at `origin/coord/coordinator`;
  watched release watchdog `tools/d3c_proposer_release_watchdog.py` and its test at
  `compute-20261215-10-watchdog-fix` / `8f137627e` (branch not merged into base).
  **No production code was edited.**

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `33aea2c5cb80f5d3c4261b4130460832c8fd222f28721147c37c7d3901f29b77` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `9605d30cce573bb032816cc3a4cdab4a6d10903748ba8422ec5b6cbf35cf3681` |

`r1/c3/d3c_runner.py` is unchanged from round 1 (same SHA-256); the fix commit touches only
`r1/c3/d3c_production.py` and `r1/tests/test_d3c_production.py`.

## Test evidence

- Focused lane (23 tests, 0 skips):
  `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs`
  → **23 passed in 58.46s**, exit 0, 0 skipped.
- Full `r1/tests` was **not** run (Local is running base/tip matched suites).
- Additional focused mutation/integration probes run by this reviewer (all against the review worktree):
  1. **Watchdog protocol probe** (real `tools/d3c_proposer_release_watchdog.py` from
     `compute-20261215-10-watchdog-fix` started on `127.0.0.1`, token file):
     `PX.ReleaseGuard(base_url, token).heartbeat(...)` →
     `HTTPError: HTTP Error 403: Forbidden`. A direct request with the real
     `X-D3C-Release-Token` header returns `{"status":"ok","heartbeat":{"armed":true,...}}`
     (no top-level `armed`/`released`). Confirms F1 below.
  2. **Monitor-error probe:** `apply_production_resource_classification` with
     `monitor.errors = ["nvidia-smi ... failed"]` and a normal outcome returns `None`
     without raising and leaves `state` unchanged. Confirms F2 below.
  3. **Static-walk / closure probes:**
     - `runtime["environments"][*]["python"]` and all `runtime["nodes"][*]["interpreter"]`
       set to a nonexistent path → `validate_production_runtime_files` and
       `walk_production_paths` both PASS.
     - nonexistent path appended to `runtime["lease_paths"]` → `walk_production_paths` PASS.
     - harness `runner.py` changed to `from . import extra_local`, `extra_local.py` created,
       `runner.py` pin updated → `validate_production_runtime_files` PASS and
       `required_harness_pins` does not contain `extra_local.py`; the absolute control
       `import autoresearch.trackg.extra_local` is refused with
       `runtime harness_file_pins lacks imported closure files: ['src/autoresearch/trackg/extra_local.py']`.
       Confirms F3 below.
  4. `runtime["driver_environment"]["python_version"] = "0"` → `validate_production_runtime_files`
     PASS. Confirms F4 below.
  5. `runtime["sidecar_command"] = ["/bin/sh","-c","true"]` → refused
     (`sidecar_command differs from pinned_argv.sidecar`). Confirms the B4 sidecar-argv part.
  6. `sidecar_state["forecast_active"]` is never written in `run_production`
     (only `build_production_campaign_factory`'s internal `state` changes it), so
     `sidecar_idle` remains constant `True` (prior minor not actually fixed).

## What checked out (fix verification)

- **B1 (PD-2) — FIXED (one metadata nit, see F11).**
  `production_root_check` (`d3c_production.py:983-1013`) now validates the historical chain with
  `require_original_fresh=False`, performs the live `/health`+`/models` identity check, builds a
  hash-linked renewal from the live health payload when the effective attestation is
  `>= RENEWAL_DUE_AGE_S` (8 h), validates it against the previous record, appends it to the
  in-memory chain, and calls `renewal_writer`. `run_production` initializes `renewals`
  (`2640`), passes it and `_append_renewal_line` (`2680-2683`), and records the final chain in both
  `production-summary.json` (`2846`) and `STOP.json` (`2887`); `_append_renewal_line`
  (`2565-2573`) writes fsynced hash-linked records to `out/proposer_renewals.jsonl` before the run
  continues. `validate_renewal_chain` (`906-926`) allows historical renewals and enforces the 24 h
  bound only on the effective latest record. Negative boundaries (23h59/24h01, >12 h gap, stale at
  expiry, PID/GPU/lease/model/server/adapter changes, live health/model mismatch) still raise
  (`test_d3c_production.py:478-569`). New multi-day root-check test (`1028-1077`) passes.
- **B2 (PD-6 A5 OOM) — A5-OOM wiring fixed; new blocking regression found (F2).**
  `apply_production_resource_classification` (`2004-2039`) reads `run.log` OOM, process timeout,
  `monitor.foreign_seen`, computes `card_to_itself`, calls `classify_resource_loss`
  (`752-768`), converts an A5 own-sidecar OOM to `RunOutcome.divergent` (charged proposal
  failure) and a foreign-process loss to `RunOutcome.infrastructure_failure`
  `shared_card_resource_loss`. It is called by production `TimedRunner.run` at `2231`; the
  `infrastructure_failure` flag is set only for the remaining infrastructure outcome (`2232-2233`).
  Helper test at `1080-1124` passes. However the replacement dropped the `monitor.errors`
  fail-closed check that the prior smoke helper had (see F2).
- **B3 (PD-8/PD-10 fixtures) — FIXED.** `_validate_production_launch_fixtures` (`1448-1474`)
  recomputes each node receipt with `build_production_launch_fixture_receipt` (from the pinned E1
  record, constants, model digest and tokenizers) and strict-compares every identity and digest
  field (`LAUNCH_FIXTURE_IDENTITY_FIELDS + LAUNCH_FIXTURE_DIGEST_FIELDS`). Live
  `run_production` exercises `exercise_production_real_fixture` per node after each node's sidecar
  is healthy (`2708-2715`) and strict-checks it with `S._check_launch_fixture`
  (`d3c_smoke.py:640-648`, identity then four byte digests). Mutation test
  `test_production_launch_fixture_digest_mutation_fails_full_binding` (`1214-1233`) is in the
  23-test green lane. One test-coverage nuance: the real-fixture path is verified by inspection,
  not by a `run_production` test (F10).
- **B4 (PD-8 static walk and pin closure) — PARTIALLY FIXED (blocking residual F3).**
  - `sidecar_command == pinned_argv.sidecar` and required roles `{sidecar, wrapper, watchdog,
    heartbeat}` are enforced in `validate_argv_binding` (`1102-1121`), called from
    `validate_production_runtime_files` (`1189`) and `walk_production_paths` (`1709`); mutation
    test at `1139-1143` passes.
  - `PATH_FIELD_KEYS` (`72-75`) adds `harness_root`, `a5_host_config`, `a3_artifacts`,
    `a5_artifacts`, `a5_base`, `driver_interpreter` to `_walk_path_fields` (`1660-1674`); tests
    `1144-1156` pass.
  - Required paper/harness pin closure is derived mechanically (`import_closure` `245-278`,
    `required_paper_pins` `280-283`, `required_harness_pins` `286-289`; enforced at
    `1239-1244`) and an absolute-import mutation is caught (`1157-1165`).
  - Residuals: path-valued fields `environments.*.python`, `nodes.*.interpreter`, and
    `lease_paths[]` are not resolved; relative imports are mis-resolved and missed by the closure
    (F3).
- **M1 (PD-9 prior attempts) — FIXED (minor exception-type note F9).**
  `_validate_production_prior_attempts` (`1477-1609`) now checks `launch_id`, paper-commit
  ancestry, duplicate/current-root aliasing, seal hash/lines/protected-data paths, terminal
  `STOP.json` or `production-summary.json` presence and identity/schema/stage/pins/supersessions,
  ordered campaign prefix (STOP) or exact 144-roster (summary), ordered admission prefix/full
  roster with worker host/GPU, and per-campaign verified `run.json`/`campaign.json` identity and
  pins. Forged/empty/wrong-launch negative test (`1168-1185`) passes.
- **M2 (PD-6 admission/peak) — FIXED (minor F6; prior `sidecar_idle` nit still present).**
  `pre_admit_a5` (`1030-1038`) is called before `sidecar.start()` (`2692-2698`) using a
  sidecar-absent host probe, and the post-start A5 admission remains (`2721-2731`). Live
  post-run peak is checked against `sidecar_reserve_mib` (`2813-2823`, stop reason
  `sidecar_peak_above_reserve`), and static call-80 peak remains validated (`1278-1287`).
  Tests `752-756, 1125-1132` pass. Note `enforce_sidecar_peak` is not called by the driver (F6),
  and `sidecar_idle` is still always `True` because `sidecar_state["forecast_active"]` is never
  updated (see "prior minor" below).
- **M3 (PD-4) — MOSTLY FIXED (minor residual F4).**
  Live mode binds the driver interpreter to `DRIVER_INTERPRETER` and checks resolved
  `sys.executable` (`2495-2498`). Driver `lightgbm`/`numpy` are exact-pinned (`99, 1164-1170`);
  worker env records are exact-pinned on `python_version`, `numpy`, `torch`, `jax`
  (`99-102, 451-476`) and match the preflight evidence (`3.12.16`, `2.5.4`, `2.6.0+cu124`,
  `0.4.35`). `worker_memory_limit` must be `>= 8 GiB` and cover the worker reserve
  (`1205-1210`); live cgroup `memory.max` must be `>= 8 GiB` (`639-643`); sibling scopes must be
  under `app.slice` (`624-628`). Residual: driver `python_version` is still any nonempty string
  (F4).
- **M4 (PD-9 recovery/retry) — FIXED AS SCOPED.**
  `worker_retry_policy.max_infra_reruns` must be exactly `0` with `lost_verification` and
  `manager_transport` = `stop` (`1245-1251`); `ProductionHarnessCampaign` forwards `0`
  (`2064-2090`, `2279`). `run_production` classifies driver losses
  (`classify_driver_loss` `1041-1055`, `production_loss_plan` `1058-1073`) and records
  `loss_type` and `recovery_plan` in `STOP.json` (`2878-2891`), respecting
  `recovery_policy` flags (`affected_work_only`, `automatic_retry`). The full synthetic
  144-campaign driver test (`1236-1328`) passes and exercises both the default R2 plan and a
  work-only/auto plan in a STOP payload. Note: as scoped by the card/round-2 request, `automatic_retry`
  only selects the recorded recovery plan; the driver still always stops and never resumes
  automatically.
- **M5 (PD-10/PD-8 matched evidence + watchdog) — PARTIALLY FIXED / BLOCKING (F1).**
  Matched-suite receipt validation is strengthened: exact full-suite command (`1363-1370`),
  `required_skips == 0`, base/tip skip-count equality (`1356-1358, 1437-1445`), exact focused
  command per key and per-key output contracts (`1374-1430`), and `focused_tests` log binding
  (`1399-1409`). Watchdog runtime config validation is implemented (`1124-1148`), called at
  `1190`, and `run_production` live mode arms the guard and releases it on success/exception
  (`2649-2652, 2785-2789, 2872-2876`, summary `2859-2860`); tests `1188-1211` pass.
  **Blocking:** the `ReleaseGuard` wire protocol does not match the reviewed watchdog tool, and
  the required watchdog focused test/tools are absent from this tip (F1, F5).

## Findings

### F1 — BLOCKING (M5 / PD-8 / PD-10): `ReleaseGuard` wire protocol does not match the reviewed watchdog

- **Where:** `r1/c3/d3c_production.py:1782-1808` (`ReleaseGuard._post`, `heartbeat`, `release`),
  `:1076-1085` (`arm_release_guard`), `:2649-2652` (live wiring).
- **Actual reviewed watchdog:** `tools/d3c_proposer_release_watchdog.py` at
  `compute-20261215-10-watchdog-fix` / `8f137627e` (also `review-20261215-10-watchdog-hardened`):
  - `:346` authenticates only the `X-D3C-Release-Token` header (`Authorization: Bearer` is
    rejected with 403). The launch-08 addendum
    `docs/r1/authorizations/D3C_SMOKE_LAUNCH_ADDENDUM_20261215I.md:14` also states the wrapper
    trap uses `X-D3C-Release-Token`.
  - `:365-378` `POST /heartbeat` returns `{"status":"ok","heartbeat":{"armed":...,"count":...}}`
    (armed is **nested**); `POST /release` returns the release record with `"status":
    "RELEASED"` / `"FAILED"` and has **no** top-level `"released"` boolean.
  - `ReleaseGuard._post` sends `Authorization: Bearer <token>` and expects top-level
    `record.get("armed") is True` (`:1795-1796`) and `record.get("released") is True`
    (`:1805-1806`). So authentication fails first (403), and even with the right header the
    response-shape checks would falsely STOP.
- **Evidence (probe):** starting the real watchdog script from the branch in a temp dir and
  calling `PX.ReleaseGuard(base_url, token).heartbeat(100,101)` produced
  `HTTPError: HTTP Error 403: Forbidden`; a direct `POST /heartbeat` with
  `X-D3C-Release-Token` returned `{"status":"ok","heartbeat":{"armed":true,...}}`.
- **Effect:** `run_production` calls `arm_release_guard` in the live branch (`2649-2652`) before
  lease acquisition/campaigns, so every live production attempt STOPs at watchdog arming. The
  focused test (`r1/tests/test_d3c_production.py:926-948`) passes only because its mock opener
  implements the invented top-level `armed`/`released` + Bearer protocol rather than the real
  watchdog.
- **Fix:** use `X-D3C-Release-Token` in `ReleaseGuard._post`, read
  `record["heartbeat"]["armed"]` from `/heartbeat`, treat `/release` success as
  `record.get("status") == "RELEASED"` (or share one protocol module/constant with the watchdog),
  add an integration test against the real `tools/d3c_proposer_release_watchdog.py` on loopback,
  and merge/bind the watchdog branch so the tool and test are in the launch tree.

### F2 — BLOCKING (B2 / PD-6 regression): co-tenancy monitor errors no longer STOP production

- **Where:** `apply_production_resource_classification`
  (`r1/c3/d3c_production.py:2004-2039`, early `return None` at `2014-2015`),
  `TimedRunner.run` (`2210-2231`). Compare the smoke helper it replaced:
  `r1/c3/d3c_smoke.py:1579-1580` (`if monitor.errors: raise SmokeStop(...)`).
- **Gap:** the new helper never inspects `monitor.errors`. `_CoTenancyMonitor.sample`
  (`d3c_smoke.py:1466-1502`) records `nvidia-smi` failures and unknown sidecar memory in
  `monitor.errors`; `monitor.record` stores them in the co-tenancy record, but neither
  `TimedRunner.run` nor `run_production` checks them. Before the fix commit, production called
  `S._stop_or_reclassify_co_tenancy`, which raised on `monitor.errors`.
- **Evidence (probe):** calling `apply_production_resource_classification` with
  `monitor.errors = ["nvidia-smi co-tenancy sample failed: timeout"]` and a normal outcome
  returned `None` silently and left `state`/`record` unchanged; `grep monitor.errors
  r1/c3/d3c_production.py` has no hits.
- **Effect:** a failed co-tenancy monitor (sampling failure / unknown sidecar memory) lets a
  production campaign continue as if the card were clean; the summary can PASS with incomplete
  co-tenancy evidence.
- **Fix:** in `apply_production_resource_classification` (before the classification `None`
  return) raise `ProductionStop(f"co-tenancy monitoring failed: {monitor.errors[:3]}")` when
  `getattr(monitor, "errors", None)`; add a negative test through the helper/runner.

### F3 — BLOCKING (B4 / PD-8 residual): static walk omits bound path fields; import closure misses relative imports

- **Where:** `PATH_FIELD_KEYS` (`r1/c3/d3c_production.py:72-75`),
  `_walk_path_fields` (`:1660-1674`), `walk_production_paths` (`:1677-1732`);
  `_resolve_relative` (`:233-243`), `import_closure` (`:245-278`).
- **Gaps (confirmed by probes above):**
  1. `environments.*.python` and `nodes.*.interpreter` are bound executable paths but are not
     walked or existence-checked anywhere before campaign execution
     (`validate_node_spec:514-518` only checks equality). Setting all `environments.*.python`
     and `nodes.*.interpreter` to a nonexistent path passes both
     `validate_production_runtime_files` and `walk_production_paths`.
  2. `lease_paths` is a list of path strings; `_walk_path_fields` only recurses into lists for
     Mapping/list elements (`:1670-1673`) and ignores scalar strings. Appending a nonexistent
     path to `lease_paths` passes `walk_production_paths`.
  3. `_resolve_relative` is off by one for non-`__init__` modules: for
     `rel="r1/c3/foo.py"` and `level=1` it computes `parts = ["r1","c3","foo"]` and returns
     `r1.c3.foo` (the module itself) instead of `r1.c3` (the package). Consequently
     `from . import extra_local` / `from .extra_local import x` in a pinned file does not add
     `extra_local.py` to the closure. Probe: adding `from . import extra_local` to harness
     `runner.py` and updating its pin still passes `validate_production_runtime_files` and
     `required_harness_pins` lacks `extra_local.py`; the absolute-import control is refused.
- **Effect:** PD-8's "resolve every bound path and every argv path" and "full dependency list"
  remain fail-open for the worker interpreters, lease files and any local module imported by
  relative import.
- **Fix:** walk `environments.*.python`, `nodes.*.interpreter`, and scalar path entries of
  `lease_paths` (and any other scalar-list path fields) with existence checks; correct
  `_resolve_relative` to compute the package base (drop the module filename for level >= 1:
  `base = parts[:len(parts)-level]`, or for `__init__.py`
  `base = parts[:len(parts)-level+1]`); add a relative-import mutation test (harness and paper).

### F4 — MINOR (M3 residual): driver `python_version` is still unbound

- **Where:** `EXPECTED_DRIVER_ENV` (`r1/c3/d3c_production.py:99`),
  `validate_production_runtime_files` (`:1164-1170`).
- **Gap:** only `lightgbm` and `numpy` are compared to expected constants;
  `driver_environment["python_version"]` only has to be a nonempty string. Probe:
  `runtime["driver_environment"]["python_version"] = "0"` passes
  `validate_production_runtime_files`. Round 1 M3 asked to bind exact lightgbm/numpy/Python.
- **Fix:** add the expected trackp-gpu driver Python version to `EXPECTED_DRIVER_ENV` (or bind
  the runtime's reported version to a signed/pinned value).

### F5 — MINOR (M5): production focused watchdog evidence references an absent test/tool at this tip

- **Where:** `PRODUCTION_FOCUSED_TESTS["watchdog"] = ("r1/tests/test_d3c_proposer_release_watchdog.py",)`
  (`r1/c3/d3c_production.py:76`); focused validation `:1374-1430`.
- **Gap:** `r1/tests/test_d3c_proposer_release_watchdog.py` and
  `tools/d3c_proposer_release_watchdog.py` are **not present** in this worktree/base; they exist
  only on the unmerged `compute-20261215-10-watchdog-fix` / `review-20261215-10-watchdog-hardened`
  branches (`8f137627e`, `92d794f71`). The focused validator checks the command string but never
  checks that the expected test paths exist, and (except `focused_tests`) does not verify a log
  hash. The test helper fabricates the command/outputs (`r1/tests/test_d3c_production.py:341-363`).
- **Fix:** merge the watchdog branch into the launch commit (or bind the reviewed tool/test
  explicitly), require the expected test paths to exist in the paper tree during validation, and
  consider binding command logs/result evidence like `focused_tests`.

### F6 — MINOR (M2): `enforce_sidecar_peak` is dead code in the driver

- **Where:** definition `r1/c3/d3c_production.py:1021-1027`; only caller is the test
  (`r1/tests/test_d3c_production.py:1130-1132`). `run_production` duplicates the comparison
  inline at `2813-2823` and appends `sidecar_peak_above_reserve`.
- **Effect:** behavior exists, but malformed-peak handling in the helper is not applied to the
  live summary. Low risk; call `enforce_sidecar_peak` (or raise `ProductionStop` on > reserve)
  for consistency.

### F7 — MINOR (B2 evidence): `result.record["card_to_itself"]` not set on normal production runs

- **Where:** `apply_production_resource_classification` returns `None` at `2014-2015` before
  writing `result.record["card_to_itself"]`; it is only set on shared-card loss (`2027`). Smoke
  sets it for every run (`r1/c3/d3c_smoke.py:1593-1596`). The co-tenancy record already carries
  `card_to_itself` from `monitor.record` (`d3c_smoke.py:1527`), so this is evidence completeness
  only.

### F8 — MINOR (M5 compatibility): production matched-suite receipt requires a new `required_skips` field

- **Where:** `_validate_production_matched_suite` requires `receipt.get("required_skips") == 0`
  (`r1/c3/d3c_production.py:1356-1358`). The existing smoke matched-suite receipt
  (`r1/c3/d3c_smoke.py` validator and `r1/tests/test_d3c_smoke.py` fixture) has no
  `required_skips` key. The production receipt generator must add it; document the production
  receipt schema change with the launch-binding tooling.

### F9 — MINOR (M1): prior-pin supersession failures raise `SmokeStop`, not `ProductionStop`

- **Where:** `S._require_prior_pins(...)` called at `r1/c3/d3c_production.py:1551, 1564, 1605`;
  it raises `SmokeStop` (`d3c_smoke.py:485-501`). `run_production` validates prior attempts
  before its `try` (`2597-2612`), so this escapes as `SmokeStop` without `STOP.json` (the attempt
  root is not created yet). Wrap `PUBLIC_ERROR`/`SmokeStop` into `ProductionStop` for a
  consistent launch refusal type.

### F10 — MINOR (test coverage): live wiring paths are verified by inspection, not end-to-end

- **Where:** B1 renewal is tested directly against `production_root_check`
  (`r1/tests/test_d3c_production.py:1028-1077`); B2 classification is tested against the helper
  (`1080-1124`); M2 pre-start admission/peak helper tests (`1125-1132`); the full synthetic
  144-campaign driver test (`1236-1328`) injects both `campaign_factory` and
  `admission_factory`, so `TimedRunner.run` classification (`2231`), live `production_root_check`
  renewal (`2680-2683`), `pre_admit_a5` (`2692-2698`) and `exercise_production_real_fixture`
  (`2708-2715`) are not executed through `run_production`. Wiring was verified by inspection;
  add a synthetic run exercising those branches (e.g., via injectable `_ProductionHostProbe`/
  factory hooks).

### Prior minor findings status

- Fork/join probe `child_pid` now reports the joined child PID (`d3c_production.py:671-688`) and
  validates it is not the parent; fixed.
- Matched-suite base/tip skip equivalence is now checked (`1444-1445`); fixed.
- Full 144-campaign synthetic driver loop test added (`1236-1328`); fixed.
- `sidecar_idle` remains always `True`: it is now sourced from
  `sidecar_state.get("forecast_active")` (`2726-2727, 2753-2754`) but `sidecar_state` is never
  updated (`forecast_active` is only written on the factory's internal `state` at `2159, 2175`);
  residual nit.
- Live Linux fork/join probe and real sidecar fixture/nvidia-smi paths remain desk-synthetic; not
  runnable on macOS, noted for TASL-2 rehearsal.

### Other minor note

- `production_root_check` returns `effective_attestation_digest` from the pre-renewal
  `live` result (`1006-1013`) while `effective_observed_utc` reports the just-added renewal;
  when a renewal is added the two fields refer to different records. Not used in STOP logic, but
  align it if downstream consumers rely on the pair.

## Disposition summary

| Finding | Disposition |
|---|---|
| B1 PD-2 renewal | **FIXED** (metadata nit: see Other minor note) |
| B2 PD-6 A5 OOM classification | **A5-OOM wiring FIXED**, but new **BLOCKING regression F2** (`monitor.errors` no longer STOPs) |
| B3 PD-8/PD-10 launch fixtures | **FIXED** (real-sidecar path by inspection/test gap F10) |
| B4 PD-8 static walk/pin closure | **PARTIALLY FIXED** — sidecar argv, named path fields and absolute-import closure fixed; **BLOCKING residual F3** (env/node interpreters, lease_paths, relative imports) |
| M1 prior attempts | **FIXED** (minor F9) |
| M2 A5 pre-start admission + peak | **FIXED** (minor F6; `sidecar_idle` nit remains) |
| M3 live interpreter/versions/8 GiB/app.slice | **FIXED except minor F4** (driver Python version unbound) |
| M4 recovery policy + retry reconciliation | **FIXED AS SCOPED** (plan in STOP; `max_infra_reruns=0`; 144-campaign test) |
| M5 focused evidence + watchdog | **PARTIALLY FIXED / BLOCKING F1** (guard protocol mismatch), minors F5/F8 |

## Blocking summary

1. **F1 (M5/PD-8/PD-10):** `ReleaseGuard` uses `Authorization: Bearer` and top-level
   `armed`/`released`, while the reviewed watchdog requires `X-D3C-Release-Token` and returns
   nested `heartbeat.armed` / `status: RELEASED`; live `run_production` fails at arming with 403.
2. **F2 (B2/PD-6 regression):** `apply_production_resource_classification` ignores
   `monitor.errors`, so co-tenancy monitor failures no longer STOP production.
3. **F3 (B4/PD-8 residual):** static walk omits `environments.*.python`,
   `nodes.*.interpreter` and `lease_paths[]`; `import_closure` mis-resolves relative imports and
   misses unpinned local modules.

`CHANGES REQUIRED`
