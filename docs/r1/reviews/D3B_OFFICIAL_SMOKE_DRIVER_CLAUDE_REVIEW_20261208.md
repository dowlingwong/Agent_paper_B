# D.3b official nine-case same-job smoke driver: independent review (Claude, tier E)

Code-Commit: c6c579b1420e4d185ffee9037fd9ec25796b6972
Verdict: ACCEPTED WITH MINORS

**Reviewed.** Local `local-20261208-05-d3b-official-smoke` @ `c6c579b1420e4d185ffee9037fd9ec25796b6972`. These are the
three commits on main `8afef317` (`bd61337a`, `729fcb99`, `c6c579b1`). They add:
- `r1/c3/d3/d3b_smoke.py`, the Ada host driver;
- `d3b_smoke_cases.py`, the nine cases;
- `d3b_smoke_fixture.py`;
- `d3b_smoke_reference.py`, the P.4 offline reference and the measured loader;
- `r1/tests/test_d3b_smoke.py`;
- the package `docs/r1/proposals/d3b_same_job_smoke_20261208/` (`PROTOCOL.md`, `run.sh`, `fixture.json`, `staging.json`).

They also make two small changes to production code:
- `d3b_launch.py`: `verify_environment_receipt` is split out of `verify_receipts`, and `verify_sidecar` now returns its
  observation.
- `learned.py`: `serve_a5` gains an optional `--engineering-metrics`.

**Authority read.**
- `D3B_SAME_JOB_SMOKE_SPEC_20261130.md`, `D3B_SIDECAR_CHECKS_20261130.md` (acceptance item 3), the D.3b authorization
  draft, the launch prep `PROTOCOL.md` and its manifest/deployment drafts.
- `d3b_launch.verify_receipts`, the rehearsal record `d3b_smoke_rehearsal_20261208`, the arms-frozen record
  `4818c70b…`, the PLAN §10 rows R1-D3B-SIDECAR, R1-D3B-ENV and R1-ARMS-FROZEN-CONFIRM, and the card
  `tasks/local/20261208-05-d3b-official-smoke.md`.
- Compute's staging record (`compute-20261208-d3b-staging` @ `9a4965a3`).

**Method.**
- I read committed bytes only, in a scratch clone. I used a clean harness clone at the manifest pin `9bb41680`. I
  opened no sealed payloads, labels or credentials.
- Python 3.11 (Anaconda), with no torch and no lightgbm locally.

## Checks performed

- **Tests.** `r1/tests/test_d3b_smoke.py`: **15 passed, 0 skipped** (8.9 s).
  - The D.3 family is `r1/tests/test_d3*.py`, 28 files. At `c6c579b1` it gives 599 passed, 9 failed and 4 skipped.
  - At base `8afef317` the same files minus the new test file give **identical failure IDs**: 8 in
    `test_d3_gate_output.py` and 1 in `test_d3_hpo_runner.py`. These are local-environment failures.
  - Locally skipped: `test_d3_learned.py:124` (torch), the endpoint guard (needs /proc) and the HPO tests
    (ConfigSpace/SMAC).
- **Bindings exercised directly.** These calls pass against committed bytes:
  - `plan_row(R1-ARMS-FROZEN-CONFIRM, record, 4818c70b…)` and `plan_row(R1-D3B-ENV, d0c16787…)`;
  - `published_bytes` for the record and the environment receipt (`7aa7918a…`);
  - `verify_environment_receipt` against the drafts;
  - `server_route`, and the manifest hash `e3a6db2b…` equal to `deployment.campaign_manifest.sha256`.
- **Unexercised host code I ran with fakes.**
  - `AdaSmoke.finish()` with synthetic samples and metrics.
  - `AdaSmoke.snapshot_tokenizers()` over a fake HF cache in the six-snapshot layout.
  - Both ran without error.
- **Harness contract.**
  - At `9bb41680`, `LangGraphManager` puts `cache_prompt` in `llm_meta` for the llamacpp provider.
  - `run_real_campaign._emit_llm_call` copies `llm_meta` into the `llm_call` payload.
  - The harness reads `schema_version`/`deterministic` with `getattr`.
  - `TimedManager` is therefore charged one call, and its `cache_prompt` check reads a real field.

## 1. Spec case → code → test

| Spec case and pass criterion | Code | Pass test / fail test |
|---|---|---|
| **01 startup.** Proposer resident; A3/A5 preflight; real sidecar in P.4 venv; first health and lease ownership before the first forecast. Spec item 5: one charged call with an `llm_call` event and two positive ints. Item 3: six offline tokenizers, a per-tokenizer count, P.4 byte equality. | `AdaSmoke.admit` then `startup`: `load_a3`/`bind_a5` and `check_deployment_prior`; both `check-learned`; offline P.4 reference, then the co-tenant count is 0; `campaign_prompts` gives byte equality and counts; proposer and sidecar via `job_gpu exec`; `live("first-health")`; `manager_trial` uses `manager_token_counts` and requires `cache_prompt is False`; `snapshot_tokenizers` matches the env receipt. | all-cases test / `startup` refusal; `test_charged_manager_event_comes_from_harness` (0 tokens and missing event raise `SummaryStop`) |
| **02 A5 E1/E2.** Identical serialized prompts and bin order; offline frozen calibration applied once; 12 bins within 1e-6 and the same mode; reuse adds nothing. | `Smoke.a5_e1_e2`, `parity`, `a5_reference` (`apply_temperature` once on the raw `belief_logits`), `MeasuredLoader` prompt hash | all-cases / wrong prompt hash |
| **03 A3.** Independent booster and temperature on the ordered features; 1e-6 and the same mode; zero sidecar calls. | `Smoke.a3_e1_e2`, `a3_reference` | all-cases / A3 vector differs |
| **04 delayed response.** Partial body held until journaled progress; one request; progress tied to the forecast; one fresh forecast; zero fallback. | `fault_endpoint(delayed=True)`, `Attempt.progress` (epoch and budget_index identity), `progress_released` | all-cases / progress sink dropped |
| **05 reply failures.** 503, invalid JSON, absent bins, non-numeric bins, and an invalid sum with a matched digest. Each gives the fallback prior and one linked `prior_unavailable`, counted 1/1. | `Smoke.reply_failures` uses `fallback_stop` linkage and checks the fallback vector | all-cases / replies routed to the clean service |
| **06 process loss.** Stop only the job's sidecar; `SidecarLost`; seal with co-tenants and zero admitted entries; fresh attempt path; restart passes health and a clean forecast. | `stop_sidecar` (SIGINT, rc 0, PID gone), `expected_failure(SidecarLost)`, `seal("infrastructure_lost")`, `start_sidecar`, `live("after-restart")` | all-cases / sidecar not actually stopped |
| **07 wrong digest.** Wrong health digest; wrong forecast digest after valid health; STOP; no follow-on; no fallback; digests recorded. | Production `verify_sidecar` and `D3SidecarPrior`; `requests == [one]`; `counts(0,0)` | all-cases / forecast routed to the right digest |
| **08 accounting boundary.** 100 fresh: 1 fallback passes, 2 STOP; reuse control; lost attempt excluded and refused when offered; one-to-one identity; zero LLM calls. | `accounting_chunk` and `assemble.check_stage_b_fallbacks` (`2/100` and `complete accepted attempt` matches) | all-cases / 99 forecasts |
| **09 last health and exit.** Final clean forecast; last health with the same job and lease; final snapshot; clean exit; zero exit only if all passed. | `last_health_exit` and `stop_services`; then `finish`, then launcher `verify_receipts`, before `status = "PASS"` | all-cases / final forecast returns the fallback vector |

Nothing is renamed or weakened in a way that changes a disposition. The one wording deviation, the fresh-E2 fixture,
is MINOR m3 below.

The same-job route matches R1-D3B-SIDECAR and the reviewed launch prep:
- `run.sh` takes the CPU lease (FD 8 on `cpus-64-79.lock`, the manifest `cpu_lease_path`) and the GPU lease (FD 9 on
  `gpu<i>.lock`). It unsets the thread variables and exports `CUDA_VISIBLE_DEVICES=<UUID>` before `exec taskset -c
  64-79`. Its `PYTHONPATH` is shim:overlay, and `verify_campaign_environment` checks that exact string against the
  manifest and receipt.
- The proposer, the offline reference and the sidecar all run through `job_gpu exec`, which is `os.execvpe`, so each
  PID is preserved.
- The sidecar gets `PYTHONPATH=<checkout>` only, and `serve_a5` re-checks it.
- `live()` runs `job_gpu.check_job` (job tree, CUDA environ, PIDs on the leased UUID), the endpoint guard on the
  proposer (lease FD, listener, `/props`, compute UUID), a live argv comparison and `verify_sidecar`. It does this
  first, before each forecast phase, after the restart and at the end.

## 2. Frozen binding and fixture

- **Frozen arms.** A3 and A5 bind only through `learned.load_a3` and `learned.bind_a5` against the published record.
  `check_deployment_prior` ties them to `deployment.draft.json`.
  - `admit` requires the record and environment receipt on the checkout to equal `origin/main`.
  - It requires the manifest SHA from the deployment, `approved: false`, `a6_entered: false`, the record SHA in
    R1-ARMS-FROZEN-CONFIRM and the environment SHA in `held_fields`.
  - The offline reference and both sidecar starts re-run `bind_a5`. The driver requires the offline pin digest to
    equal the supervisor's.
- **Staging.** `staging.json` lists the record roster, STATIC and P.4 pin/weight hashes. Its test proves the
  roster's entries equal the record. Compute's staging record reports 203/203 files and 79/79 record bindings
  rehashed on Ada.
- **Fixture is label-free.** It is typed `digits_mlp` start constants identical to the harness node. It has two
  invented earlier trials, invented `val_score`s, and an invented SFT placeholder and worker metric. The campaign ID is
  `digits_mlp__s91001`, not a production seed (6201–6218).
  - Nothing reads D.3a outputs, the 126 production instances, `a5-predict-only` tables, labels or evaluation
    values.
  - The one real LLM call edits a scratch synthetic workspace, and the worker returns the invented metric.

## 3. Receipt and false-PASS analysis

- **Schema.** `receipt.json` has schema `r1_d3b_same_job_smoke/v1` with exactly the fields `verify_receipts` reads:
  `status`, `cases_passed`, `arms_frozen_sha256`, `campaign_environment_receipt_sha256`, `paper_commit`,
  `harness_commit`, `sidecar_runtime` and `manager_usage.{prompt,completion}_tokens`.
- **No path writes PASS early.**
  - `Smoke.run` starts with `status="FAIL"`, `cases_passed=[]`.
  - It appends a case only after that case's method returns a non-empty dict.
  - Each case method raises (`LaunchStop` via `require`, or the underlying exception) on any failed assertion.
  - `expected_failure` re-raises any non-matching exception, and raises if the expected one does not occur.
  - `SidecarLost`, `SidecarPinMismatch`, `LaunchStop`, `AssembleStop` and `PinError` are sibling `RuntimeError`
    subclasses, so none can satisfy another's expectation.
  - `status="PASS"` is assigned only after all nine cases have run, then `host.finish()` (co-resident samples, four
    measured forecasts with positive CUDA time, sampler error check), then the launcher's own `verify_receipts`.
  - `except BaseException` records the failure and leaves FAIL; `finally` writes the receipt.
  - The admission failure path in `main` writes FAIL with `case: 0`.
  - The PASS line and exit 0 come only after `run` returns.
- **No defaulted field can pass the launcher.** `manager_usage` comes only from `manager_token_counts` (positive
  ints, event count equal to charged calls). `sidecar_runtime` is the live sidecar's echo, after
  `check_sidecar_runtime` checked the interpreter path, SHA, Python, torch and transformers.
- **Required records are present.**
  - per-call tokens;
  - per-tokenizer counts for both prompts;
  - P.4 byte equality, the campaign serialization against the P.4 `sft_data` replay;
  - sidecar `torch_num_threads`, required to be a positive int and identical across the restart;
  - capacity: synthetic-campaign wall, proposer and worker seconds; Kev sidecar CUDA-event GPU seconds (sum of four);
    allocator peaks; held device-hours; proposer and sidecar residency; 1 s NVML samples with joint peak and free
    memory.
- **Tests.** The parametrised test fails each case in turn. It proves `cases_passed` is the exact prefix, the last
  row is that case's FAIL, and the launcher refuses the receipt. A separate test proves an end-validation rejection
  never stores PASS.

I found **no path that can emit PASS without all nine cases running and passing.**

## 4–5. Unexercised production paths

The desk tests drive `Smoke` through a fake host (`FakeAda`). The following real-run code is executed by **no** test.
Failures in it end in a FAIL receipt, not a false PASS, but it runs for the first time on Ada.

- **All of `AdaSmoke`, and `run.sh`:**
  - `admit`, `startup`, `command`, `ready`, `start_sidecar` log parsing, `live`, `sample`/`gpu`/`cotenants`;
  - `freeze` (`uv pip freeze`), `stop_sidecar`, `stop_services`, `cleanup`;
  - `main`.
  - I ran `finish` and `snapshot_tokenizers` with fakes (above).
- **`d3b_smoke_reference.main`, `a5_reference` and `MeasuredLoader`.** These need torch and CUDA.
- **`d3b_smoke_fixture.a3_reference`.** It needs lightgbm.
- **`learned.serve_a5 --engineering-metrics`,** in the P.4 interpreter.
- **The existing torch test `test_d3_learned.py::test_frozen_a5_uses_sft_input_once_per_new_forecast_and_keeps_bin_order`**
  is skipped locally.

I read the whole run path line by line for KeyError-class defects. I checked:
- deployment keys (`approved`, `held_fields`, `campaign_manifest`, `a3`/`a5` pins);
- route keys (`host`, `account`, `driver`, `cpu_lease_path`, `sidecar_url`, `sidecar_runtime`, `server_argv`,
  `environment.extension_proposal.freeze_after_sha256`);
- `parse_gpu` key names;
- the environment receipt `overlay_path`/`tokenizers`/module origins;
- the harness keyword arguments.

I found none. The remaining risk is environmental: `uv` on PATH, `HF_HUB_CACHE` spelling, `AR_HARNESS_ROOT`, and the
P.4 imports. The required on-Ada pre-checks are below.

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR m1 — first execution of the host path and the torch paths is the smoke itself.** See §4–5. The
consequence is a wasted engineering attempt, never a false PASS. Before dispatch, Compute must run the pre-checks in
"Ada commands" (P.4 import of the measured entry and reference chain, the campaign import, the torch desk test in
the P.4 venv) and report any SKIP. This mirrors the A5 lesson.

**MINOR m2 — the measured sidecar is instrumented, not the literal `Sidecar(pin, FrozenA5Loader())`.**
- The smoke always passes `--engineering-metrics`, so it serves `Sidecar(pin, MeasuredLoader(FrozenA5Loader()))`.
- The wrapper does not change the outputs. It adds CUDA events, a synchronize and a second lock.
- Its import chain (`d3b_smoke_reference` → `d3b_smoke_cases` → `d3_sidecar` → `control` → `import_harness`, plus
  `assemble` → scipy) puts the harness `src` on `sys.path` in the P.4 process. The production entry does not do this.
- The un-instrumented branch is a strict subset of the run code. It is never run in the smoke.
- The coordinator should record that the smoke accepts the instrumented sidecar as equivalent. Later, `append` and
  `prompt_sha` should move to a light module so the sidecar does not import `control`/`assemble`.

**MINOR m3 — fresh-E2 fixture wording.**
- The spec asks for "a fresh-E2 prefix with changed admissible context" and "a fresh E2 on a changed causal view".
- The fixture keeps the same prefix and `current_best` and changes the proposal (`ALPHA` 1e-2).
- This is the only way the production `keep_prior` re-forecasts at E2: a changed proposal key. A changed prefix alone
  would reuse the E1 forecast. The two serialized views differ and are hashed.
- `PROTOCOL.md` discloses the choice. The coordinator should acknowledge this reading.

**MINOR m4 — the A3 reference is independent only in the booster load.** `a3_reference` reloads the booster and
calibration by hash. It reuses production `featurize_view`, `proposal_row`, `feature_matrix` and
`arms_freeze.apply_calibration`. It records `feature_order`, but does not compare it with
`booster.feature_name()`/`num_feature()`. Add that check, or accept the shared featurizer explicitly.

**MINOR m5 — the production systemd scope is not exercised.**
- Production runs the campaign parent under `systemd-run --user --scope -p MemoryMax=20G -p MemorySwapMax=0` (launch
  prep PROTOCOL; manifest `route.scope`).
- `run.sh` runs the smoke supervisor, which hosts the harness campaign and the A3 controller, outside that scope.
- The smoke therefore says nothing about affinity surviving scope entry, or the 20 GiB cap.
- The spec does not require this. The launch note should not cite the smoke for it.

**MINOR m6 — capacity attribution.**
- During the offline A5 reference, `sample()` counts the job's own reference process as a co-tenant, because only
  the proposer and sidecar are "own".
- The receipt carries the samples, but not the co-tenant contribution or the difference between sampled and
  allocator memory that the spec's Compute receipt asks for. Both are derivable.
- Compute's report should label reference-phase samples and compute both values.
- The synthetic worker seconds must not be used for production capacity; PROTOCOL says so.

**MINOR m7 — commit coupling.** `verify_receipts` requires `smoke.paper_commit == note.paper_commit`, so the smoke
must run on the exact `main` commit that the launch note will bind. Any later code change needs a new smoke. The
launch's `Code-Commit` review must name that same commit, which will be a merge commit, not `c6c579b1`.

**NIT n1.** `TimedManager.inner` is built at class definition, before `apply_proposer_environment`. This is harmless
because the LLM is created lazily. `TimedManager` also lacks `schema_version`, so `campaign_started` omits
`proposal_schema`.

**NIT n2.** `Fixture.context` hard-codes `20, "append_only_summary", 80` rather than using `adapter.W`,
`MEMORY_MODE` and `TRIAL_BUDGET`. The values are equal today.

**NIT n3.** The driver does not assert `reference["bin_order"] == list(BIN_OPTIONS)`. Both sides check the order
internally.

**NIT n4.** `start_sidecar` loops without a bound if a live sidecar never prints its receipt line. A torn line read
raises `JSONDecodeError`, which gives FAIL. `int(used_memory)` fails on `[N/A]`, which also gives FAIL.

**NIT n5.** In the success path, `finally` writes the PASS receipt before `sha256sums`. If the checksum write
raised, the exit would be nonzero while `receipt.json` says PASS. Compute must require exit 0, the `PASS <id> <sha>`
line and a verified `SHA256SUMS`. Also, if `finish()` fails, the receipt shows `cases_passed` 1–9 with status FAIL;
the `failure` field disambiguates.

**NIT n6.** No test covers a case returning `{}`, or a `finish()` failure. Both are guarded in code.

## Ada commands (Compute)

The checkout must be a fresh detached clone at the published `main` commit carrying this code (`$CODE_COMMIT`).
Run the pre-checks in a **separate scratch clone** of the same commit, so the smoke checkout stays clean.

```bash
# Common environment (ucrtasl, zli538)
export PATH=/home/zli538/.local/bin:$PATH            # the uv that produced freeze 4dea727f
export AR_HARNESS_ROOT=<clean harness checkout at 9bb416805175149eb87b71f28d77530572aa4bce>
export HF_HUB_CACHE="$(realpath /data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub)"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
P4=/data1/zli538/paperb_p4_20261127/venv/bin/python
CAMPAIGN=/data1/zli538/paperb_d3a_20261129/venv/bin/python
SHIMPATH=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada:/data1/zli538/paperb_d3a_20261129/pydeps_d3b_overlay_20261208

# Pre-checks (no GPU lease; in the scratch clone $PRE)
cd "$PRE"
env PYTHONPATH="$PRE" "$P4" -B -c "import yaml, torch, r1.c3.d3.learned, r1.c3.d3.d3b_smoke_reference; print(torch.__version__)"
env PYTHONPATH="$PRE" "$P4" -B -m r1.c3.d3.learned --help >/dev/null && echo P4_ENTRY_OK
env PYTHONPATH="$SHIMPATH" "$CAMPAIGN" -B -c "import r1.c3.d3.d3b_smoke; print('CAMPAIGN_IMPORT_OK')"
env PYTHONPATH="$PRE" CUDA_VISIBLE_DEVICES= "$P4" -B -m pytest -q -p no:cacheprovider -rs \
  r1/tests/test_d3_learned.py -k frozen_a5_uses_sft_input   # must PASS, not SKIP (use a uv --with pytest scratch env if pytest is absent)

# Official smoke (one empty Ada card; fresh ID; output outside the checkout)
cd "$REPO"   # clean detached checkout at $CODE_COMMIT
SMOKE_ID=d3b-smoke-eng-20261208a
SMOKE_ROOT=/data1/zli538/paperb_d3b_smoke_20261208
ARTIFACT_ROOT=/data1/zli538/paperb_arms_frozen_20261208/artefacts
bash -n docs/r1/proposals/d3b_same_job_smoke_20261208/run.sh
bash docs/r1/proposals/d3b_same_job_smoke_20261208/run.sh "$GPU_INDEX" "$GPU_UUID" \
  --job-id "$SMOKE_ID" --out "$SMOKE_ROOT/$SMOKE_ID" --code-commit "$CODE_COMMIT" \
  --artifacts "$ARTIFACT_ROOT" --base "$BASE_DIR" --host-config "$P4_HOST_CONFIG" \
  --tokenizer-cache "$HF_HUB_CACHE"; echo "SMOKE_EXIT=$?"
(cd "$SMOKE_ROOT/$SMOKE_ID" && sha256sum --check --strict SHA256SUMS)
```

**Acceptance for Compute's report.** All of the following:
- `SMOKE_EXIT=0` and the stdout line `PASS <id> <sha>`;
- `receipt.json` with `status: PASS` and `cases_passed` `[1…9]`;
- a clean `SHA256SUMS` check;
- the receipt SHA-256, the pre-check outputs, any SKIP, and the m6 capacity labelling.

A FAIL keeps its receipt, and a new check uses a fresh `d3b-smoke-eng-*` ID.

FINAL VERDICT: ACCEPTED WITH MINORS (all nine spec cases implemented with their dispositions and tested pass/fail; no false-PASS path; frozen A3/A5 bound via load_a3/bind_a5 and deployment pins; label-free synthetic fixture; m1 requires the listed Ada pre-checks before dispatch; m2/m3/m4 need coordinator acknowledgement) @ c6c579b1420e4d185ffee9037fd9ec25796b6972
