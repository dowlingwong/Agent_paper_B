# local/20261219-80 addendum 9 — §4F executor re-check at `5a68f3cf8` (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261219-80` addendum 9 (tier 2; Mac CPU only; re-check B1–B10 and M1 on the changed paths at `5a68f3cf8`; check the two E2E tasks with `val_score` and `val_auc`; run the addendum 6 and 8 tests unchanged; no launch, lease, GPU, campaign, model call, protected/data read or change to Compute's production files).
- **Pause and holder.** Checked before work and before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same Claude Code session; queue RUNNING. No blocker.
- **Base SHAs / slot.** Reviewed tip `5a68f3cf8f0a9ae2d9e74cc3997feec6fe8b742d` (parent `8be50642ebe94ae085bb98fb7caf1bd823c5c89d`); `origin/coord/coordinator` `1a59d66b7`; `origin/coord/compute` `99dea2944`; `origin/main` `179fbbbdc`; `origin/coord/local` at start `cf441411c`. Reused clean detached `.scratch/gate-wrapper-base-20261213` after `--check-reuse` passed; zero new local branches; worktrees **321/32** (full, inherited excess), local branches **24/20** (over-limit inherited; Local created none).
- **Changed inputs only.** Card -80 addendum 9; Compute -75 addenda 34/34a/37 reports and `8be50642e..5a68f3cf8`; changed `b4f_executor.py`, `b4f_guards.py`, `b4f_runner.py`, `tools/b4f_job_wrapper.py`, `test_b4f_executor.py`; stage record revision 8 and executor pin; prior Local addendum 6/8 attack files unchanged. Unchanged canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`. §4A/-63, C pilot, D.3c, pins, STOPs, attempts, limits and remote jobs untouched.
- **Next action stated before the work.** Re-check B1–B10/M1 on the changed paths; verify B1 against the real task registry including missing/unknown entries; verify B4 on the actual event stream; run the six affected files, the unchanged addendum 6/8 attack files and new addendum 9 attacks; list every E2E replaced part; return one verdict. Done.

## Verdict

**§4F executors at `5a68f3cf8` — NOT ACCEPT (two binding gaps remain: M1 launch config bypass and B9 producer not bound).** B1–B8 and B10 code/record fixes are verified and the unchanged addendum 6/8 tests pass (100 affected tests), but the executor launch/binding path still does not require `executor_config` when it is omitted and does not bind or require any pre-fit environment-refusal producer.

### Blocking findings

1. **M1 — a launch config with no `executor_config` bypasses the required `proposer_manifest` check.** `tools/b4f_job_wrapper.py:174-190` checks `executor_config` only when `raw_exec_cfg is not None`; `REQUIRED_CONFIG` (`:124-131`) does not require `executor_config` or `executor_config_path`. The wrapper then passes `executor_config=None` to `B4FUnitRunner` (`:296-302`), whose `_require_proposer_manifest` returns silently on `None` (`r1/c3/b4f_runner.py:136-140`). `arm_executor` can later resolve a config from `PBC_B4F_EXECUTOR_CONFIG` or an attempt-root file and `_validate_proposer_reset` also returns silently when `proposer_manifest` is absent (`r1/c3/b4f_executor.py:255-259`). The stage record says launch requires `executor_config` (mapping or path); the wrapper must refuse its absence. Reproducer: `test_wrapper_refuses_launch_without_executor_config` (FAIL; wrapper accepts the launch config).
2. **B9 — no environment-refusal producer is bound or required on the launch path.** `_environment_refusal_reason` returns `None` when `audit_environment_probe` and `runner_fn.environment_probe`/`preflight` are absent (`r1/c3/b4f_executor.py:868-897,925-936`). Neither `B4FUnitRunner` (`r1/c3/b4f_runner.py:136-151`) nor `tools/b4f_job_wrapper.py:174-190` requires a probe; the stage record `reports/20261219-4f-stage-record/execution_plan.json` lists only `proposer_manifest` under `executor_config_required`, and its `launch_config_required` description omits `audit_environment_probe`; no production `audit_runner` callable in the tree exposes `environment_probe`/`preflight`. Without a probe, a pre-fit environment failure reaches `run_fit` after `audit_fit(cpu_seconds=AUDIT_FIT_CEILING_S)` (`b4f_executor.py:943-952`), charges one fit and sets `label_read`, instead of producing zero-fit `environment_refusal`; the single stage-wide retry cannot be exercised. Required: require and bind `audit_environment_probe` (or a real audit runner with a probe) in the launch binding, stage record and packet check, or record the waiver in the binding. Reproducer: `test_launch_binding_requires_environment_refusal_producer` (FAIL; runner accepts a config with no producer).

### Verified B1–B10 / M1

- **B1 — PASS.** `arm_executor` resolves the registered `metric_name` through `A.load_registered_node` (`b4f_executor.py:489-495,705`), not a hardcoded metric; `test_arm_executor_reads_metric_from_registered_registry` passes with a synthetic registry metric and legacy `val_score` present. Missing `metric_name` and an unknown registry entry refuse before `run_chunk` (`test_arm_executor_refuses_unknown_or_metricless_registry_entry` passes). All seven roster tasks resolve through the real frozen harness registry (`test_real_registry_metric_names_cover_all_roster_tasks` passes; MLP tasks `val_score`, five OpenML tasks `val_auc`). The `_KNOWN_PRIMARY_METRICS` list in `_arm_terminal_entries` (`:63-65,515-519`) is retained only for direct helper calls with omitted `metric_name` so the unchanged addendum 8 test passes; production always passes the registry name.
- **B2 — PASS.** `CAP_STOP_ENDED_ON = {"worker_runs", "llm_call_cap"}` matches the released snapshot vocabulary; E2E terminals show `cap_stop=True` for both tasks.
- **B3 — PASS.** Non-COMPLETE arms call `R4._write_early_final(runtime_state, cdir, final_path)` and record `early_final_error` (`b4f_executor.py:788-790,829`); the addendum 8 infrastructure-stop reproducer passes unchanged.
- **B4 — PASS.** `_evaluate_fallback_rule` reads `cdir / "events.jsonl"` (`b4f_executor.py:569-643,785-787`), counts the frozen denominator, fallback share, non-ContextOverflow sidecar errors and proposer `llm_call_failed` events, fails closed on an unreadable/inconsistent stream, and sets `STOP` / endpoint `MISSING`; the audit executor refuses that endpoint (`:986-996`). E2E runs use the real released campaign event stream (digits_mlp: 19 sidecar calls counted; openml_climate passes); `test_arm_executor_fallback_rule_reads_actual_event_stream` passes.
- **B5 — PASS.** `audit_executor` requires the runner's `audit_fit` callback and charges `G.AUDIT_FIT_CEILING_S` before every fit plus `limits.audit_fit(1)` (`b4f_executor.py:910-911,943-952`); the runner no longer double-charges after the audit (`b4f_runner.py:486-497`). E2E audit uses 41 fits with the non-finite X endpoint preserved.
- **B6 — PASS.** All audit search-tree reads (root, `terminal.json`, `final.json`, `a4_ledger.jsonl`) go through `consumers.audit_read_search` (`b4f_executor.py:900-901,973-984,646-652`); the unchanged addendum 8 read-guard test passes.
- **B7 — PASS.** `apply_env=True` calls `A.apply_proposer_environment(d3_manifest)` before `run_chunk` (`b4f_executor.py:706-709`); unchanged addendum 8 test passes.
- **B8 — PASS.** `_trace_steps` emits K/P steps from the wrapped `ForecastLedger` record format (`b4f_executor.py:646-679,1019-1023`); E2E produces non-empty K/P traces (K 62 steps, P 60) and `test_trace_steps_map_real_sealed_ledger_format` passes.
- **B9 — NOT ACCEPT (blocking finding 2 above).** The hook exists and a directly bound probe produces zero-fit `environment_refusal` with one retry (Compute tests pass), but it is optional and not bound/required on the launch path.
- **B10 — PASS.** All file hashes in the revision 8 record and addendum 37 pin match the code tree at `5a68f3cf8`, including `test_b4f_launch_binding.py` `396bbf56…`; regenerating the packet in a temporary root gives `verify_packet.py` **179/179 checks passed** and the committed `verification.json` `365b7b82…`, `packet_hashes.json` `fa45b9d9…`, `SHA256SUMS` `4274d3e2…` match Compute's report (fresh regeneration differs only in `verified_utc`).
- **M1 — NOT ACCEPT (blocking finding 1 above).** The manifest requirement works when `executor_config` is supplied, but an omitted `executor_config` bypasses it.
- Minors/observations: duplicate `@staticmethod` at `b4f_runner.py:135-136`; `_trace_steps` reads the sealed ledger without re-verifying its hash chain; a missing `events.jsonl` is treated as an empty stream (`0/0 continue`) rather than a stop.

## E2E replaced parts (`r1/tests/test_b4f_executor.py`)

The E2E fixture runs the real `B4FUnitRunner`, `arm_executor`, `audit_executor`, released D3 `run_chunk`/`run_real_campaign`, `G6.load_snapshot`/`audit_config`/`Cache` and `b4f_analysis`. It replaces:

1. K/P sidecar servers with `r1.c3.serve.Sidecar` + `FakeLoader({"default": RAW})` returning a fixed 12-bin vector and synthetic pins.
2. The proposer manager with `ScriptedRandomManager`.
3. The worker with `FixtureWorker` (`SeededConfigMetricWorker`) computing synthetic config metrics, editing the first registered editable path, remapping the metric key to `node_spec.metric_name`, forcing one divergent P run and adding the X audit marker.
4. Tokenizers with a word-splitting stub.
5. X model supply with a lambda returning the fixed RAW vector (`version=fixture-X/v1`, digest `X_MODEL_SHA256`).
6. The audit runner with a deterministic `G6.Run` factory based on config hash/seed and injecting a non-finite X gain.
7. The D3 manifest `_d3_doc` and `_observed` record with placeholder digests/host values and `apply_env=False`.
8. Arm pins/refit guards with synthetic model paths and pre-settled fake refit receipts/published digests bound to the fake sidecar digests.
9. Roster row from real `R.build_roster(n=14)`; constants, harness registry, analysis and scoring real. Synthetic/cleared data and config; no real model, GPU, lease or data read.

## Tests, branches and artifacts

- **Review branch:** `local-20261219-80-addendum-9-b4f-executors` @ **`ddcc6a29489c713157fc024e819690f353b0352c`** (parent `5a68f3cf8`), adding `r1/tests/test_local_80_addendum_9_b4f_attack.py` sha256 `f0c4271b6d0cc0c4dc6576218b4162db9ca2e8e408a9f3945f65ce70880f52ab` and the prior addendum 6/8 attack files unchanged (hashes `850a76f0…`, `8ecfd3c9…`). Pushed detached without force; advertised SHA verified.
- **Affected six existing files:** **82 passed**. **Combined with unchanged addendum 6/8 attack files: 100 passed** (`affected-tests.log`). Local addendum 6 nine tests only **9 passed**; addendum 8 nine tests only **9 passed**.
- **New addendum 9 attack file only:** **2 failed, 5 passed** (`add9-new-tests.log`; failures are the two blocking reproducers above).
- **No full suite:** tier-2 affected-tests review, not a final code release candidate.
- **Code hashes at `5a68f3cf8`** (`code-SHA256SUMS`): `b4f_executor.py` `928583d6…`; `b4f_guards.py` `51a31979…`; `b4f_runner.py` `63071a03…`; `tools/b4f_job_wrapper.py` `8266b18d…`; `test_b4f_executor.py` `660bcbfd…`; `test_b4f_launch_binding.py` `396bbf56…`; `test_b4f_launch_binding_attack.py` `3d76ceef…`; canonical `a4_campaign_runner.py` `df455b99…`, `bc_lease_guard.py` `a1a95e24…`, `d3c_audit_isolation.py` `f7468b4f…`.
- **Artifacts:** `reports/20261219-80-addendum-9-b4f-executor-recheck/` (SHA256SUMS `4982b16f…`).
- **Delivery:** report committed from detached report-slot HEAD `cf441411c` and pushed to `HEAD:refs/heads/coord/local` without force; advertised SHA verified.

## Slots, jobs, limits

- Code slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213` clean/detached at `ddcc6a294`, `--check-reuse` passed before reuse; released for reuse after push (dependencies: none).
- Report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report at the new `coord/local` commit; remaining dependency: Coordinator collection after acceptance.
- Inherited temporary local name `mac-screen-arff-content-20261127` @ `cb684870f939eec3a32b499a11a6bcce44d4dd57` preserved (pre-existing staged/WIP untouched); remaining dependencies: Coordinator collection after acceptance; WIP preserved.
- No background or remote job, submission, intent or job ID; no new local branch or worktree.

## Next

Compute closes the two binding gaps (require `executor_config` in the launch wrapper and require/bind the pre-fit environment-refusal producer or record the waiver in revision 8); Local re-checks only those changes and the two failing tests. Coordinator technical acceptance, Science stage ACCEPT + PLAN, cost qualification and real-path cost check remain required before any §4F launch. §4F launch stays blocked; §4A/-63 first; D.3c remains P2. Queue fetched after delivery.
