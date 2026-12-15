# Independent review — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `3b08274f7d179e0d270d4ab0605b56db02b3050a`
- **Base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Review branch:** `review-20261215-02-d3c-production-driver`
- **Review date:** 2026-12-15
- **Verdict:** **CHANGES REQUIRED**
- **Reviewed inputs:** coordinator card `tasks/local/20261215-02-d3c-production-driver.md` at `origin/coord/coordinator` `b4236b16e`; Compute spec `reports/20261215-10-r3-compute-items.md` and evidence `evidence/PRODUCTION_DRIVER_DELTA_20261215.md` / `production_driver_delta.json` at `origin/coord/compute`; diff `3ab5a3be..3b08274f` (`r1/c3/d3c_production.py`, `r1/c3/d3c_runner.py`, `r1/tests/test_d3c_production.py`). No production code was edited.

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `c673ae7f5836af28e7ce17033bce8269bdbbb65eefacdf449a922869d64d53ce` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `3b48f9f499c32169f546353431ff2be4c9c1ae6ca97514796bfe854670848405` |

## Test evidence

- New focused lane (16 expected, 0 skips):
  `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs`
  → **16 passed in 6.14s**, 0 skipped.
- Additive runner smoke regression check:
  `... -m pytest -q -p no:cacheprovider r1/tests/test_d3c_smoke.py r1/tests/test_d3c_runner.py -rs`
  → **90 passed, 1 skipped** (the one skip is the pre-existing Linux `/proc` test at `r1/tests/test_d3c_smoke.py:1710`, not a new test). The `d3c_runner.py` diff only adds `PRODUCTION_STAGE` and includes it alongside `STAGE` in production-only branches; the `SMOKE_STAGE` branches (`scripts`, pin set, nodes, seeds, campaign ids, no production hasher) are unchanged. **No smoke-stage regression found.**
- Full `r1/tests` suite was not run (Local is running base/tip suites).
- Additional mutation checks against the launch-validation path were run to confirm the fail-open findings below (commands/results reproduced in each finding).

## What checked out

- **PD-1:** `load_production_spec` accepts only stage `d3c_t1_descriptive` and pins `N.NODES × 12 seeds × 4 arms = 144` (`d3c_production.py:253-262, 279-309`); no smoke node/seed path is used. Per-node suites (`MLAgentBench`, `MLGym`, `MLGym`), metric direction, run budget shape, environments (`torch312` for CIFAR/FMNIST, `jax312` for Breakout) are validated from pinned node specs (`378-426`). Controller sigma rule is structural (`312-350`).
- **PD-1/PD-5 node tree:** Route-1 symlink policy, tampered-manifest, extra-top-level, nested-symlink and Breakout no-data refusals work (`429-486`); tests cover them. Breakout env enforces `XLA_PYTHON_CLIENT_PREALLOCATE=false` (`369-370`) and the harness runner also sets it in the child env (`1751-1756`).
- **PD-3:** `NoReadTimeoutChat` bounds connect and sets `sock.settimeout(None)` before request/read (`663-716`); health probes remain bounded at 30 s (`832-847`); no `timeout=600` remains in the production source. Transport errors still map to `ManagerTransportStop` in the harness.
- **PD-6 admission arithmetic:** `arm_memory_requirements` gives A5 `1110 + 9360 + 2048 = 12,518 MiB` and non-A5 `1110 + 2048 = 3,158 MiB` (`583-602`); A5 requires the sidecar, non-A5 refuses a present sidecar (`605-641`).
- **PD-7:** `run_production` calls C6 `run_production_audit` serially after each campaign, with sidecar stopped first (`1853-1870, 2256-2269`); reuse/distinct/failure behavior is the reviewed `d3c_audit.audit_campaign` path and is tested.
- **PD-10 Gate A stub:** `run_gate_a_stub_rehearsal` runs 12 campaigns (3 nodes × 4 arms), all 12 C6 audits, 10-run reuse for A0 (`start == final`) vs 20 otherwise, shared start identity, and checks boundary verify pairs at calls 20/21/79/80 (`1949-2034`).
- **PD-2/PD-8 unit validators:** 12 h renewal gap, 24 h age, hash-link, identity-change, live `/health` pid/gpu/lease and `/models` id checks are implemented and tested (`740-876`).

## Findings

### B1 — BLOCKING (PD-2): no live attestation-renewal path; a multi-day run cannot renew

- **Where:** `validate_renewal_chain` / `build_renewal_record` (`r1/c3/d3c_production.py:797-829`), runtime load/pin (`2121-2122`, `1215-1216`), per-root check (`2194-2204`).
- **Gap:** `run_production` reads `runtime["proposer_renewal_chain"]` once and validates only what was already in the hash-pinned runtime file. `build_renewal_record` is called **only** by the test (`r1/tests/test_d3c_production.py:459`); grep of the production file shows no write/append to the renewal chain, the runtime or the run record. Renewal observations from the future are refused (`760, 779`), and the runtime SHA is pinned in the launch spec (`1215-1216`), so a pre-recorded chain cannot cover a 30–50 h production run. At the first root after 24 h from the last recorded observation, `809-810` raises STOP.
- **Evidence:** `grep -n "build_renewal_record\|proposer_renewal_chain" r1/c3/d3c_production.py` → only definition line 816 and read line 802; no caller in `run_production`. The only test (`test_production_pd2...`, lines 429-520) hand-builds one renewal and never invokes a live renewal step.
- **Effect:** PD-2's "hash-linked multi-day attestation renewal for the SAME live proposer" is not implemented in the driver; production cannot complete without externally rewriting a hash-pinned input, which validation forbids. This is fail-closed but blocks the stated production run.
- **Fix:** during `run_production`, at each root/proposer recheck, create a renewal record from the live `/health` + identity, verify it against the previous record, append it to the run record (and the in-memory chain used for the next root), and persist it hash-linked with an explicit chain digest before continuing; test a simulated >24 h run with actual renewal generation, not only the validator/builder.

### B2 — BLOCKING (PD-6): A5 OOM classification is dead code and not wired to the run

- **Where:** `classify_resource_loss` (`r1/c3/d3c_production.py:644-660`); `TimedRunner.run` (`1758-1789`); `run_production` stop logic (`2242-2243`, `2312-2316`); smoke co-tenancy classifier `r1/c3/d3c_smoke.py:1553-1600`.
- **Gap:** `classify_resource_loss` is called only by `r1/tests/test_d3c_production.py:695-701`. The production campaign runner delegates outcome handling to `S._stop_or_reclassify_co_tenancy`, which only reclassifies when `monitor.foreign_seen` is true (shared-card). An A5 OOM beside its own sidecar with `foreign_present=False, card_to_itself=True` therefore remains an `infrastructure_failure` (harness maps killed/timeout/OOM log pattern to infrastructure) and sets `state["infrastructure_failure"] = True` (`1780-1781`), producing a production STOP (`2315-2316`) instead of the required charged **proposal failure**.
- **Evidence:** repo-wide `grep -rn "classify_resource_loss" r1` → definition at line 644 and tests only; no production caller. `run_production` raises on `shared_resource_loss` before any classification call (`2242-2243`).
- **Effect:** PD-6's explicit A5 asymmetry rule ("A5 OOM beside own sidecar = proposal failure; with foreign process = infrastructure loss") is not applied to live outcomes. A5 OOM will be misclassified and needlessly STOP production.
- **Fix:** integrate `classify_resource_loss` into the production `TimedRunner`/post-run outcome path (using run log OOM, timeout flag, `monitor.foreign_seen`, `card_to_itself`, arm, and sidecar presence), and test the A5-own-sidecar vs foreign-process classification through the run path.

### B3 — BLOCKING (PD-8/PD-10): launch fixture receipt digests are trusted, not recomputed; real sidecar fixture is never exercised

- **Where:** `_validate_production_launch_fixtures` (`r1/c3/d3c_production.py:1130-1157`); unused helpers `production_fixture_parts` / `build_production_launch_fixture_receipt` / `exercise_production_real_fixture` (`1534-1590`); `run_production` (`2163-2275`).
- **Gap:** validation of each node launch fixture checks only that `features_bytes_sha256`, `prompt_bytes_sha256`, `model_input_bytes_sha256`, `cache_key` are hex strings (`1154`), and `call_index`/`sigma_node` are loosely valid; it never recomputes the fixture from the pinned E1 record/constants/model digest or compares the digests. `run_production` never calls the three fixture helpers (confirmed by `grep -rn "exercise_production_real_fixture\|build_production_launch_fixture_receipt" r1` — definitions only), so the live A5 sidecar is never exercised against the bound fixture receipt (smoke does this via `_check_launch_fixture` at `d3c_smoke.py:640-650` and `run_smoke` `2289-2295`).
- **Evidence (mutation):** starting from the committed test helper's valid full launch, changing `fixtures["mlab_cifar10"]["features_bytes_sha256"]` and `cache_key` to `"0"*64` and updating only the binding SHA makes **both** `_validate_production_launch_fixtures` and full `validate_production_launch(...)` return success. The committed test `_full_launch` already fills all fixture digest fields with dummy `"1"*64`/`"2"*64`/`"3"*64`/`"4"*64` values (`test_d3c_production.py:318-328`) and the full-binding test (`901-910`) passes.
- **Effect:** a forged or stale launch-fixture receipt passes the pre-signature binding and the live driver; the pinned model-input/prompt/feature identifiability is not enforced.
- **Fix:** recompute the expected fixture per node from the pinned E1 record/constants (`build_production_launch_fixture_receipt`) and require exact identity/digest equality in `_validate_production_launch_fixtures`; in live `run_production`, exercise the real sidecar fixture per node against the receipt (`exercise_production_real_fixture` + strict field comparison) before campaigns, as smoke does. Add a negative test with a mutated digest.

### B4 — BLOCKING (PD-8): static path/argv/pin walk is incomplete and fail-open

- **Where:** `REQUIRED_PAPER_PINS` / `REQUIRED_HARNESS_PINS` (`r1/c3/d3c_production.py:88-100`); `validate_production_runtime_files` sidecar section (`923-926`); `_walk_path_fields` / `walk_production_paths` (`1244-1325`); imports (`40-50, 319, 1508-1509, 1536-1537, 1649-1653, 2087`).
- **Gaps confirmed by mutation:**
  1. **`sidecar_command` is not pinned or checked against `pinned_argv`/`argv_file_pins`.** Validation only checks it is a non-empty string list (`923-926`); the walk only inspects `argv_file_pins` and `pinned_argv` (`1281-1303`). Setting `runtime["sidecar_command"] = ["/bin/sh", "-c", "true"]` still passes both `validate_production_runtime_files` and `walk_production_paths`.
  2. **Path walk misses non-`_path` fields and several bound paths.** `_walk_path_fields` only collects keys ending `_path` or `== "path"` containing `/` (`1244-1258`). `harness_root`, `a5_host_config`, `a3_artifacts`, `a5_artifacts`, `a5_base`, `driver_interpreter` are not walked. Setting `a5_host_config` and `a3_artifacts` to non-existent paths still passes `walk_production_paths` (`paths_checked=15`).
  3. **Pinned dependency closure omits actually-imported code.** A test-helper runtime containing exactly `REQUIRED_PAPER_PINS` (12 files) passes full launch validation, while the production driver imports `r1/c3/prior_model.py` (`50`), `r1.c3.d3.adapter` / `learned` (`319, 1508-1509`), `r1/c3/train/serialize.py` (`1536-1537`), `r1/c3/control.py` (via `d3_sidecar`), and the factory imports `autoresearch.trackg.isolation`, `outcome`, `diff_support` (`1649-1653`) plus `proposal_v2_diff` via the manager; none of those are required in `paper_file_pins`/`harness_file_pins`, and the committed test world's maps prove the gap (`test_d3c_production.py:124-129, 242-248`).
- **Effect:** a production runtime can execute an unpinned sidecar executable and load unpinned paper/harness dependencies while the static walk and binding validation report PASS. This defeats PD-8's "resolve every bound path and every argv path, pin full dependency list and r1/batch dependencies".
- **Fix:** cross-check `sidecar_command` (and every pinned argv role required by the note) against `pinned_argv`/`argv_file_pins`; walk all path-valued fields including `harness_root`, `a5_host_config`, artifact dirs and `driver_interpreter`; make the required pin sets cover the real import closure (or derive the closure mechanically and fail closed if any imported local module is unpinned).

### M1 — MAJOR (PD-9/bindings): production prior-attempt validation is materially weaker than smoke and fail-open

- **Where:** `_validate_production_prior_attempts` (`r1/c3/d3c_production.py:1160-1192`); compare smoke `_validate_prior_attempts` (`r1/c3/d3c_smoke.py:800-945`).
- **Gap:** production validation checks only schema/attempt sequence, root != current root, regex formats, worker hardware, and `T.verify_seal(prior_root)` with no required entries and no terminal-record inspection. It does not check `row["launch_id"] == spec.launch_id`, `_git_ancestor(row["paper_commit"], spec.paper_commit)`, duplicate roots, terminal `STOP.json`/summary existence, prior pins/harness supersessions, ordered campaign coverage, or prior admissions. Smoke's version checks all of these.
- **Evidence (mutation):** a prior-attempts receipt with an **empty** directory holding an empty `SHA256SUMS`, `launch_id: "wrong-launch"`, `paper_commit: "f"*40`, and matching seal SHA was accepted by `_validate_production_prior_attempts` for a spec at attempt 2.
- **Effect:** prior attempts are not proven to be hash-linked, same-launch, same-history, or complete terminal records.
- **Fix:** reuse the smoke validation contract (or factor it) for the production prior-attempts receipt, adapted only for production stage/roster/campaign semantics.

### M2 — MAJOR (PD-6/PD-9): A5 conservative pre-start admission and live call-80 peak enforcement are missing

- **Where:** `run_production` A5 start/admission (`r1/c3/d3c_production.py:2205-2230`); call-80 validation (`1009-1018`); summary peak (`2331-2332`).
- **Gap:** the A5 sidecar is started (`2208-2213`) *before* any card-level admission (`2222-2230`); smoke performs a card admission with no sidecar before starting the sidecar and another after (`d3c_smoke.py:2229-2239`). The delta requires a conservative card-level check before A5 service start. Also the call-80 longest-prompt measurement is only checked as a static runtime field; the live summary records `sidecar_peak_memory_mib` but never compares it to `sidecar_reserve_mib` or stops if peak > reserve (the delta says "enforce peak <= reserve").
- **Effect:** an insufficient-memory host can start the A5 service before being refused; live peak growth past reserve is recorded but not enforced.
- **Fix:** run the A5 card/free-memory admission before starting the sidecar (and re-admit after start), and enforce a live post-run `sidecar_peak_memory_mib <= sidecar_reserve_mib` condition (plus the existing overlap check).

### M3 — MAJOR (PD-4): live driver interpreter/version binding and 8 GiB scope lower bound are not enforced

- **Where:** `validate_production_runtime_files` (`r1/c3/d3c_production.py:903-908, 941-943`); `_validate_env_record` (`353-375`); `validate_cgroup_scopes` (`525-541`); `_validate_live_runtime_production` (`2037-2078`).
- **Gap:** the driver only compares the runtime string `driver_interpreter` to a constant; it never checks that `sys.executable` (the running driver) resolves to that interpreter, and `driver_environment` values (`lightgbm`, `numpy`, `python_version`) are only required to be non-empty strings (any values pass). Worker env versions (`python_version`, `numpy`, `torch`, `jax`) are likewise only non-empty strings. `worker_memory_limit` is only parsed as a size; there is no `>= 8 GiB`/worker-reserve lower bound, and the cgroup check only requires equality with that arbitrary size. Cgroup scope check accepts any sibling `.slice` parent, not specifically `app.slice`.
- **Evidence (mutation):** `worker_memory_limit="1M"`, `driver_environment={"python_version":"0","lightgbm":"0.0","numpy":"0.0"}`, and `environments.torch312.torch="0.0"` / `environments.jax312.jax="0.0"` all pass `validate_production_runtime_files`.
- **Effect:** a wrong driver interpreter or unpinned runtime package versions satisfy the binding, and a cgroup memory scope far below 8 GiB / the worker reserve is accepted.
- **Fix:** in live mode require the resolved `sys.executable` to equal the bound interpreter; bind exact `lightgbm`/`numpy`/Python and worker torch/JAX versions to expected constants (or at least compare against pinned values); require `worker_memory_limit >= 8 GiB` (and >= worker reserve) in both the runtime check and live cgroup validation; require the parent slice to be `app.slice` as specified.

### M4 — MAJOR (PD-9): recovery policy flag is inert in the driver; runtime flag has no effect

- **Where:** `plan_recovery` (`r1/c3/d3c_production.py:1336-1359`); `run_production` shared-loss handling (`2242-2243`); runtime validation (`983-988`); `ProductionHarnessCampaign.max_infra_reruns` (`1625-1641`).
- **Gap:** `plan_recovery` is called only by tests (`test_d3c_production.py:795-825`). `run_production` never reads `runtime["recovery_policy"]` and always raises `ProductionStop` on `shared_resource_loss` (`2242-2243`), so `affected_work_only`/`automatic_retry` bound in the signed runtime are inert. Conversely `worker_retry_policy.max_infra_reruns` accepts 0–2 (`980`) and forwards it to the harness (`1631, 1827`), which can perform in-campaign infrastructure reruns without the recovery planner. There is no test through `run_production` for lost verification, lost transport, affected-unit retry, or second-loss STOP.
- **Effect:** PD-9's "affected-unit recovery behind a flag defaulting to R2/R1-CARD-SHARE behaviour" exists only as a pure planner; the runtime flag cannot change driver behavior, and the harness retry path is not reconciled with the recovery contract.
- **Fix:** wire `plan_recovery` into the driver's loss handling (default R2/R1-CARD-SHARE unit/manual behavior when flag is false; affected-work-only/automatic retry when enabled, preserving STOP evidence), reconcile `max_infra_reruns` with the policy (e.g. force 0 unless the reviewed recovery path authorizes retries), and test the driver-level paths.

### M5 — MINOR/MAJOR (PD-10/PD-8): matched-suite focused evidence is under-validated; release watchdog is not wired

- **Where:** `_validate_production_matched_suite` (`r1/c3/d3c_production.py:1102-1115`); `ReleaseGuard` (`1362-1401`); `run_production`/`main` (`2109-2377`); `REQUIRED_RUNTIME` (`879-890`).
- **Gap:** production focused evidence only checks schema/check/pass and that `outputs` is a dict; for `final_fixture` it checks `outputs.skipped == 0` (`1114-1115`), but it does not bind exact focused commands/lanes, passed counts, log hashes, or the gate-A/audit/integration evidence outputs as smoke's `_validate_matched_suite_receipt` does (`d3c_smoke.py:652-770`). The `ReleaseGuard` client is implemented and unit-tested standalone but never instantiated in `run_production`/`main`, and `REQUIRED_RUNTIME` has no watchdog endpoint/hash or wrapper-argv requirement (PD-8 says the launch note binds watchdog final hash and wrapper argv; PD-10 includes watchdog/heartbeat checks).
- **Effect:** a matched-suite receipt can assert the five focused keys are PASS with minimal evidence; the production driver runs without arming/renewing/releasing a watchdog.
- **Fix:** validate focused evidence structure/commands/results to the same strength as the smoke contract (with production lanes), and define how `run_production` arms/heartbeats/releases the reviewed watchdog (or bind the wrapper/watchdog explicitly in the signed runtime and test the contract).

### Minor findings

- **Fork/join probe evidence PID is wrong:** `run_fork_join_probe` returns `"child_pid": os.getpid()` (`d3c_production.py:579`) — the driver/parent PID, not the joined child's PID. The live Linux probe is also not exercised by the focused lane (tests inject `executor`, `test_d3c_production.py:614-619`).
- **`sidecar_idle` is always true:** `_ProductionHostProbe` sets `"sidecar_idle": not runtime["worker_pids"]` (`1455`), and `worker_pids` is required to be empty and never updated, so admission's sidecar-idle check (`P.admit`) is effectively vacuous (same as smoke's `LocalHostProbe`, but still not a real idle check).
- **Matched-suite base/tip skip equivalence not checked:** `_validate_production_matched_suite` checks failed/error counts only (`1122-1126`); final-fixture evidence checks `skipped == 0` for only the `final_fixture` focused check. Card says "no required skip".
- **Test coverage gap:** no test drives `run_production` through a full synthetic 144-campaign / audit / renewal / recovery loop, which is why the dead-code integration gaps B1/B2/M4 and fixture verification B3 are invisible to the green focused lane.

## Additive runner change check

`git diff 3ab5a3be..3b08274f -- r1/c3/d3c_runner.py` adds `PRODUCTION_STAGE = "d3c_t1_descriptive"`, allows it in `LaunchSpec.from_launch` stage validation (`207-208`), includes it with `STAGE` for roster pins/nodes/instance blocks (`224`), code-state-hasher requirement (`690`, `762`), and C7 accounting (`723`). The `SMOKE_STAGE` branches (`218`, `310`, `318`, verify-seed law, smoke campaign ids, smoke pins) are untouched. `test_d3c_smoke.py + test_d3c_runner.py` pass 90/1 pre-existing skip.

## Blocking summary

1. **B1 (PD-2):** live multi-day attestation renewal is not implemented; runtime/file pins make a >24 h run impossible to renew.
2. **B2 (PD-6):** `classify_resource_loss` is not wired; A5 OOM beside its own sidecar is not classified as a charged proposal failure.
3. **B3 (PD-8/PD-10):** launch-fixture receipt digest/identity fields are not recomputed or exercised live; forged digests pass full binding validation.
4. **B4 (PD-8):** static path/argv/pin walk is fail-open (`sidecar_command` unpinned, path fields missed, required paper/harness pin closure omits imported modules).

`CHANGES REQUIRED`.
