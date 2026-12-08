# D.3b stage-b launch code: independent review (Claude, tier E)

Code-Commit: ee04e1b968bc98f2339c883d0244a972f2e58f25
Verdict: ACCEPTED WITH MINORS

**Reviewed.** Local `local-20261208-02-d3b-stage-b-launch` @ `ee04e1b968bc98f2339c883d0244a972f2e58f25`, one commit
on `8be8f38a`. It was compared with `8be8f38a` (the parity prep recheck at `72b9a7a4`) and with `main` `18af12b7`.
- **New:** `r1/c3/d3/d3b_launch.py`, the stage-b branch of `campaign_chunk.main`, `job_gpu.check_job`,
  `learned.serve_a5`, `r1/tests/test_d3b_stage_b_launch.py`.
- **Doc edits:** the D.3b draft note, the smoke spec, PROTOCOL, the manifest and the deployment drafts.

**Method.**
- I read only committed bytes, in a scratch clone.
- The harness at `9bb41680` came from a local clone.
- I opened no sealed payload, label or credential.
- I ran the tests with `/Users/wongdowling/anaconda3/bin/python3.11`.

**Checked against.**
- Rev 7 §§2, 3.1, 6 and 10.
- `D3B_AUTHORIZATION_DRAFT_20261130.md`.
- `D3B_SAME_JOB_SMOKE_SPEC_20261130.md`.
- `D3B_SIDECAR_CHECKS_20261130.md`.
- The D.3a launch code and records: `d3a_production_ada_20261129/production_driver.sh`,
  `d3a_launch_binding_20261129/manifest.json`, and the `adapter`/`campaign_chunk` paths at the D.3a paper commit
  `421559da`.

## What the code does, and whether it matches the authority

| Requirement | Finding |
|---|---|
| Stage b is refused without exact published author authority | `read_authority` requires all of the following: (1) a canonical `docs/r1/authorizations/d3b_YYYYMMDD.md` read from published `origin/main` (local ref equal to `ls-remote`); (2) one `text` key block with `approved: true`, `signed_by: author`, `a6_entered: false`, EVIDENCE/d3b_closed_loop and the R1-D3B-SIDECAR route; (3) a PLAN §10 `R1-D3B-LAUNCH` row binding the note path, its SHA-256 and `paper_commit`; (4) an `R1-D3B-ENV` row binding the manifest's lock SHA-256; (5) checkout `HEAD == paper_commit`, an ancestor of main, `r1/` clean, and no ignored `.py`/`.so` files; (6) a published review with exact `Code-Commit:` and `Verdict: ACCEPTED…` lines. The run ID, harness, constants and rev 7 pins in the note must equal the launch and manifest values. **PASS.** |
| Design unchanged: 252 campaigns, 14 chunks, 7 nodes × {A3, A5}, seeds 6201–6218, rep 0, W = 20, cap 80, `a6_entered=false` | `verify_roster` requires 14 rows, 252 campaigns, exactly the arm × node product, those seeds, rep, W, cap and the RTX 6000 Ada class. The launch must be one of the roster's chunks. Deployment, roster and note all require `a6_entered` false. The manifest's arms must be `("A3","A5")`. **PASS.** |
| A3/A5 bound through the arms-frozen record | The published record SHA-256 must equal the note and the staged copy. `load_a3` and `bind_a5` load the priors, and `check_deployment_prior` compares them with the deployment pins. The note's `a3_model_calibration_sha256s` and `a5_adapter_head_calibration_sha256s` must equal the deployment. Placeholders stay `<pending>` until the freeze, so stage b cannot run before it. **PASS.** |
| A2-shared behaviour (pairing) | A3 is built as `RuleController(frozen_prior, ctx, sigma_cmp, fallback=A1, verify_runs=2, split_policy="vary")`, the same arguments as A2 except the prior. A5 uses `D3SidecarRuleController` with the same options. Both use `make_campaign_factory` → `campaign_kwargs` (W, cap, trial budget, verify seed base 20000), the same `_manager` (model, temperature, repetition), the instance-id `campaign_id`, `prepare_node_dir` on the D.3a data cache, and `build_worker(node_dir, seed)`. `d3_verify_namespaces` runs before each A3/A5 campaign. `control.py`, `rules.py` and `prior_model.py` are unchanged since `421559da`. **PASS.** |
| R1-D3B-ENV overlay | `verify_campaign_environment` requires: the interpreter path and hash from rev 7; `PYTHONPATH` exactly `shim:overlay` (D.3a was `shim`); the shim and overlay tree hashes by the rev 7 method; every pinned package version through `importlib.metadata`; and the CPU binding. **PASS.** |
| CPU 64–79 and GPU lease | `check_cpu_binding` runs in the campaign process, in every `job_gpu exec`/`check`, and in `serve_a5`. It checks the exact 16-CPU affinity, `cpus-64-79.lock` on FD 8 (`samestat` + `flock`) and no thread variables, matching D.3a driver lines 183–189 and 237. The GPU lease is on FD 9. `leased_environment` checks the live UUID. **PASS.** |
| `CUDA_VISIBLE_DEVICES` and PID checks for the proposer, sidecar and workers | `verify_services` runs before each campaign and at the end sample. It requires the campaign PID to be inside the supervisor's tree, and every job-tree process (including workers when live) to carry exactly `CUDA_VISIBLE_DEVICES=<UUID>`. The proposer and sidecar must have a context only on the leased card. It also runs `verify_endpoint` (lease FDs, sole listener, `/props` model, n_ctx and slots) and checks the live proposer's argv against the signed `server_argv`. For A5 it checks that the sidecar is the sole listener on 18088, holds the lease, returns `/health` 200 `ok`, and serves exactly the frozen digest. Workers inherit `os.environ` through the harness's `seed_environment`, and the T0 node code is sklearn-only. **PASS.** |
| A STOP on missing or non-positive per-call tokens | `summary.manager_token_counts` (positive integers, one `llm_call` event per charged call) runs in the D.3b summary. A `SummaryStop` becomes `ChunkStop` and exits rc 2. The smoke receipt must also carry positive `manager_usage`. **PASS.** |
| SidecarLost accounting per R1-D3B-SIDECAR | `SidecarLost` is raised by a transport failure, a dead sidecar or unreachable health. The chunk entry then writes `stage_b_stop.json` (`infrastructure_lost`, run/attempt ID, arm, node, UUID, end co-tenant sample) and seals `SHA256SUMS` over the partial chunk, with no `chunk.json`. It exits 3 with a co-tenant sample and 2 without. Re-admission needs the existing retry-ledger loss receipt (`evidence_accounting`, state `infrastructure_lost`). A sidecar pin mismatch is a STOP. Reply-level failures fall back, and G7 applies the 1 % STOP. **PASS.** |
| Sealed records in fresh attempt directories | Stage b refuses an existing `--out`, and `run_chunk` refuses existing directories. **PASS.** |
| Receipts before launch | Before launch, two published receipts must match the note's SHA-256 values. The environment receipt (`r1_d3b_campaign_environment/v1`) must carry the lock SHA-256, the A3 booster and calibration equal to the deployment, `a3_train_dev_only`, `a3_deterministic` and max diff ≤ 1e-12. The smoke receipt (`r1_d3b_same_job_smoke/v1`) must show PASS with cases 1–9 on the same freeze, environment receipt, paper commit and harness. **PASS.** |
| m7/m8 wording | The draft note now states the digest / ≤ 1e-12 / determinism criterion. It lists the paper-code differences since `421559da` and that workers can see the overlay. The smoke spec adds per-tokenizer counts, P.4 serialized-prompt equality and the sidecar `torch.get_num_threads()`. **Done.** One residual word is noted in N1. |

## m6 coordinator ruling: receipt verified, but not yet bound

- **The receipt bytes check out.** Compute `1de0ac59` adds `captures/a3_reproduction_traindev.json`, which hashes to
  `7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc` as stated. The script
  `a3_reproduce_traindev.py` hashes to `ceb28bde…` as stated.
- **The receipt's content.**
  - Booster `0f54e1ae…`, calibration `dcc60720…`, predictions `ba72b524…`.
  - Split v2 `4dd46796…`.
  - 3,355 train/dev targets out of 6,658, with 3,303 test rows excluded.
  - 1,839 rows exact, 1,516 nonzero rows, max 1.1102230246251565e-16, 0 rows > 1e-12.
  - `distinct_diffs` is now explained: it was rounded to 15 decimals.
- **The script matches the ruling's facts.** It loads the full gate-source tables with `load_table_rows`, which refuses
  label keys, then filters to train/dev before scoring. That is what the ruling describes.
- **Two gaps remain (m1, m2 below):**
  - Compute's wording is not yet the ruled wording. The script docstring still says "No label, test proposal … is
    read".
  - `ee04e1b9` does not yet bind the receipt. The manifest carries only the disclosed `db021ddb…` receipt, and
    PROTOCOL says "[SHA-256 pending Compute]".

## Findings

### MINOR

- **m1. Wording for m6.** Adopt the ruled wording in Compute's RECORD and in the `a3_reproduce_traindev.py`
  docstring: "scored train/dev only; tables loaded in full as in the A3 fit". The docstring's "No … test proposal …
  is read" is inaccurate.
- **m2. Bind the successor receipt.** Bind
  `docs/r1/reports/d3b_env_lock_20261208/captures/a3_reproduction_traindev.json`
  (`7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc`, Compute commit `1de0ac59`) in three places:
  the manifest's `extension_proposal`, PROTOCOL, and the R1-D3B-ENV draft line. Then refresh `SHA256SUMS` and the
  deployment's manifest hash.
- **m3. The environment receipt's A3 fields are trusted as written.** `verify_receipts` accepts the receipt's own
  `a3_train_dev_only`, `a3_deterministic` and `a3_max_abs_diff` values. Add `a3_reproduction_receipt_sha256` to the
  `r1_d3b_campaign_environment/v1` schema, and require it to equal the bound train/dev receipt (or its successor
  re-run in the installed overlay). The receipt-chain gap then closes in code.
- **m4. The sidecar interpreter is not pinned in code.**
  - **The gap.** `serve_a5` does not check that it runs in the P.4 venv: no `sys.executable` path or hash, and no torch
    2.6.0+cu124 or transformers 5.19.0 check. The manifest has no sidecar-interpreter field.
  - **The extra imports.** It imports `r1.c3.d3.adapter` for `load_manifest`. That import runs `import_harness()`
    and loads harness modules into the P.4 process.
  - **Never tried.** The rehearsal started the sidecar with `r1.c3.serve`, not `r1.c3.d3.learned`.
  - **Fix.** Either pin the interpreter and versions (a manifest field plus a check), or make the smoke receipt record
    them and `verify_receipts` compare them. Before the smoke, also check that `-B -m r1.c3.d3.learned` imports
    cleanly under the P.4 interpreter with `PYTHONPATH=$REPO` and the harness reachable (`AR_HARNESS_ROOT`).
- **m5. A lost sidecar at the end sample discards a finished chunk.** `sample()` calls `check_live()`, so a sidecar
  lost after the last campaign makes a finished chunk an infrastructure loss that is re-attempted. This is
  conservative and consistent with "health … at the end". PROTOCOL should state it so the cost is expected.

### NIT

- **N1.** PROTOCOL's draft decision still says "exact A3 reproduction train/dev receipt". Drop "exact"; the criterion
  is stated right after it.
- **N2.** The live proposer check compares `argv[1:]` and the route binary's hash, but not `/proc/<pid>/exe`. This
  matches the D.3a guard. Comparing `exe` to `server_argv[0]` would cost one line.
- **N3.** `read_authority` runs `git ls-remote origin` from `ucrtasl`. The smoke should confirm GitHub is reachable
  there.
- **N4.** The worker-time CUDA check happens only in the driver's `job_gpu check` calls; the code checks at campaign
  boundaries. The risk is small: workers inherit `os.environ`, and the T0 node code uses no GPU.

## Tests

- `r1/tests/test_d3*.py` plus `test_c3_sidecar.py`: 589 passed, 9 failed, 4 skipped.
- The failures are the same 9 as on base and in the prior rechecks: `test_d3_gate_output` ×8 and
  `test_d3_hpo_runner::test_g6_default_runner_uses_the_bound_openml_cache`, both local-environment failures.
- The new `test_d3b_stage_b_launch.py` covers:
  - refusal of the note and PLAN authority;
  - the exact roster;
  - environment and smoke receipt fields, including train/dev and positive tokens;
  - a sidecar that is not job-owned or serves the wrong digest;
  - the CLI refusing stage b without authority (no `out` directory created);
  - sealing of a `SidecarLost` (exit 3, `stage_b_stop.json`, `SHA256SUMS`, no `chunk.json`).

## What remains before the same-job smoke can run, once the freeze exists

1. **Arms-frozen record.**
   - It must contain the A3 entry and the A5 family entries.
   - It must resolve the A5 dev-replay STOP (Kev-4B/pooled, 0.004279 > 1e-3) and carry the A5 predict-only signature.
   - It must be published, with the coordinator's postfreeze-fields completion.
2. **Author decision R1-D3B-ENV.** Give it on lock `d0c16787…` with the successor receipt `7a97751e…` bound (m1, m2),
   and record it as a PLAN §10 row citing the lock SHA-256.
3. **Install the overlay.**
   - Install it at its production path with `--only-binary :all: --no-deps --require-hashes`.
   - Publish the `r1_d3b_campaign_environment/v1` receipt. It must show the overlay path and tree SHA-256 by the rev 7
     method, and the venv freeze unchanged at `4dea727f…`. It must record the module origins and the six offline
     tokenizers, and the A3 fields (per m3, the train/dev receipt SHA-256).
4. **Finalise the deployment, manifest and roster.** Set `approved`, `production_run_id`, `arms_frozen_sha256`, the
   final A3/A5 pins and the environment receipt, then re-hash.
5. **Compute's smoke driver,** implementing PROTOCOL:
   - leases on FD 8 (CPU) and FD 9 (GPU);
   - a supervisor exec'd under `taskset -c 64-79` with the UUID in its environment;
   - the proposer and sidecar started via `job_gpu exec`, the sidecar with `env PYTHONPATH=$REPO` under the P.4
     interpreter (m4);
   - the campaign in the 20 GiB scope.
   Then run the nine-case smoke to PASS and publish the `r1_d3b_same_job_smoke/v1` receipt, with positive manager
   usage, per-tokenizer counts, P.4 serialized-prompt equality and the sidecar thread count.
6. **Production launch.** It additionally needs the signed `d3b_YYYYMMDD.md` note and the PLAN `R1-D3B-LAUNCH` row
   binding the final reviewed `paper_commit`. If m3 or m4 change the code, that commit needs a published review with
   `Code-Commit:`/`Verdict:` lines.

FINAL VERDICT: ACCEPTED WITH MINORS (stage-b entry is gated on exact published authority and preserves D.3a pairing; m1–m2 bind the m6 receipt with the ruled wording; m3–m4 recommended code hardening) @ ee04e1b968bc98f2339c883d0244a972f2e58f25
