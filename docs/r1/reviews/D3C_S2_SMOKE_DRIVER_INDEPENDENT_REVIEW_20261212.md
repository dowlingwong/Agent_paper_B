# D.3c S2 live smoke driver — independent engineering review

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static code review only  
**Candidate:** `a0d646ecc7aa6adc5615c2a298c51420fddbf192` on `local-20261212-d3c-s2-smoke-driver`  
**Base:** `33e4625f6af8b04a4745f08508b0440cef783d47` (`origin/main`)  
**Review worktree:** `review-20261212-d3c-s2-smoke-driver`, detached at the candidate tip  
**Pinned harness inspected:** `100dd560a3819853aebe2d366eca581e0bd3014a`

## Scope and method

Reviewed the S2 card and authorization against the candidate driver/controllers/tests and the accepted C5 runner, C8 placement, tree/seal, C7 outcome/namespace, C4 feature/sidecar, D.3 sidecar failure, and pinned harness behavior. Harness-side paths below are relative to the `100dd560a3819853aebe2d366eca581e0bd3014a` harness root unless shown in full. The candidate diff contains only four new files (`r1/c3/d3c_smoke.py`, `r1/c3/d3c_control.py`, `r1/tests/test_d3c_smoke.py`, and `r1/tests/test_d3c_smoke_harness.py`; 1,341 inserted lines).

**Files reviewed:** `docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md`; `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md`; candidate `r1/c3/d3c_smoke.py`, `r1/c3/d3c_control.py`, `r1/tests/test_d3c_smoke.py`, and `r1/tests/test_d3c_smoke_harness.py`; accepted `r1/c3/d3c_runner.py`, `d3c_sidecar.py`, `d3_sidecar.py`, `d3c_features.py`, `d3c_placement.py`, `d3c_tree.py`, `d3c_outcome.py`, `d3c_namespaces.py`, `prior_model.py`, `d3/adapter.py`, and `analysis_guard.py`; accepted dependency tests `r1/tests/test_d3c_runner.py`, `test_d3c_outcome.py`, and `test_d3c_namespaces.py`; the per-call independent review; and pinned harness `campaign_v2_diff.py`, `controller_v2_diff.py`, `manager_v2_diff.py`, `runner.py`, `node_template.py`, plus the FMNIST node YAML, `prepare_data.py`, and `ar_data.py`.

I did not run pytest. The lead reported **8 focused tests passed**; that result is not independently claimed here. No full-suite result was available to this reviewer. `git diff --check` for the candidate range passed. I did not access a host, GPU, lease, model, network service, live smoke, or any label/test/evaluation data. No implementation file was modified.

## Findings

### Blocking findings

#### B1 — The real worker path is not bound to the required GPU, CPU, memory, or isolation resources

`build_campaign_factory` constructs `ResourceLimits` with only `uncapped_reason` and `measured_run_seconds` (`r1/c3/d3c_smoke.py:565-566`) and passes it to every `HarnessCampaign` (`:596-598`). It never supplies `gpu_uuids`, `cpu_list`, a memory limit/method, or `cgroup_parent`. The runtime required-key set has no corresponding worker CPU/GPU/memory/cgroup fields (`:240-249`).

This is not a hypothetical hardening issue:

- The pinned FMNIST node is isolated (`third_party/mlgym/configs/trackg/nodes/mlgym_fmnist.yaml:37-40` in harness `100dd560`).
- The accepted harness refuses an isolated run without a cgroup or an explicit waiver (`src/autoresearch/trackg/runner.py:226-236`). The candidate supplies neither, so the real baseline fails before execution.
- If isolation were absent/waived, the same harness writes `CUDA_VISIBLE_DEVICES=""` when `gpu_uuids` is empty (`runner.py:335-343`), applies no CPU affinity (`:238-242`), and applies no memory cap. That is not the authorized TASL-2 RTX 4090 worker configuration.
- The candidate also passes an unconditional `unisolated_reason` (`d3c_smoke.py:596-598`), although the production FMNIST path is isolated and the card requires matching production semantics.

**Required fix:** bind and validate the worker GPU UUID, reviewed CPU set excluding CPUs 8–11, memory reserve/limit, and cgroup/isolation policy; construct `ResourceLimits` from those values; refuse an unisolated FMNIST configuration; and add a synthetic test of the real factory's `ResourceLimits`, not only an injected campaign.

#### B2 — Signed-note placeholders and code/attempt identity are not exact

`load_signed_note` explicitly accepts `<pin>` for `launch_spec_sha256`, `independent_review_commit`, and `launch_id_and_fresh_attempt_root` (`r1/c3/d3c_smoke.py:116-122`). `validate_bindings` then skips note/addendum equality whenever the note value starts with `<` (`:196-198`). Thus the signed note can leave all three values unresolved while the addendum supplies the real values. The approved synthetic test relies on this behavior: `_note` defaults to placeholders (`r1/tests/test_d3c_smoke.py:24-35`) and the eight-campaign PASS test uses them (`:208-215`).

Code identity is also incomplete:

- The paper check only requires `note["paper_commit"]` to be an ancestor of `spec.paper_commit` (`d3c_smoke.py:183-200`). The live path checks only that the paper checkout is clean and detached (`:743-747`); it never checks `HEAD == spec.paper_commit`.
- The harness HEAD is checked (`:555-556`), but harness cleanliness is not. `_load_harness` imports the working tree before that HEAD check (`:517-525`, called at `:554`).
- `driver_sha256` binds only `d3c_smoke.py` (`:210`). The paper/harness file-pin maps may be empty (`:212-226`), so the new `d3c_control.py` and the rest of the executable closure are not necessarily bound.
- `launch_id_and_fresh_attempt_root` is compared as a string (`:208-209`) but never used to derive or validate `out_root`; the only freshness check is `out.exists()` (`:737-739`). There is no prior-attempt-ID check.

A clean detached checkout at the wrong paper commit, or a dirty harness checkout at the pinned harness commit, can therefore execute bytes different from those recorded in the launch receipt.

**Required fix:** reject placeholders in the signed note; require exact note/addendum/spec equality; require the actual paper HEAD to equal the signed launch commit; require a clean harness checkout before importing it; bind the complete executable closure; and bind/validate the declared fresh attempt root and prior attempt IDs.

#### B3 — Namespace and matched-full-suite/preflight gates are skipped

`_run_campaigns` calls `R.run_campaign(..., prechecked=True)` (`r1/c3/d3c_smoke.py:661-664`), but the driver never calls `R.check_preconditions`. The accepted namespace checker and its receipt-producing precondition function are at `r1/c3/d3c_runner.py:327-335`. Consequently the published seed-namespace collision check required by the card is not run or sealed.

The addendum binds only `final_fixture_receipt_path/sha256` (`r1/c3/d3c_smoke.py:128-133`). `load_launch_binding` hash-checks that file (`:159-161`) but never parses its schema, PASS value, fixture coverage, protected-read evidence, or suite comparison. There is no matched-full-suite receipt field. The synthetic receipt is only `{"schema": "d3c_final_fixture_receipt/v1", "pass": true}` (`r1/tests/test_d3c_smoke.py:69-70`).

This does not enforce authorization §2's requirement for fixture, focused, and matched full `r1/tests` comparisons with zero new failures (`docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md:106-115`), nor the fixed-fixture acceptance checks in §4.

**Required fix:** run and seal `R.check_preconditions(spec)` before lease/sidecar/attempt work. Bind an explicit matched-suite receipt (or a strictly schema-validated fixture receipt containing the required base/tip suite and zero-new-failure evidence), validate its contents and protected-read checks, and refuse a missing, malformed, failed, or mismatched receipt before admission.

#### B4 — The real A5 serving path never receives the required fixed-fixture forecast preflight

All four `exercise_sidecar_faults` cases, including `"normal"`, use `stub_sidecar` (`r1/c3/d3c_smoke.py:469-496`). In the live path, fault exercise occurs before the real sidecar starts (`:751-753`); after startup the driver only calls `sidecar.wait_healthy()` (`:761-764`), which is a `GET /health` check. No fixed-fixture `POST /forecast` is sent to the real `runtime["sidecar_url"]` before the eight campaigns.

The card requires the live A5 serving path to return 12 finite, calibrated, normalized probabilities with the pinned identities before campaigns (authorization §4.3, lines 157-162). A healthy endpoint with a broken forecast path is therefore discovered only after A0/A2/A3 have run.

**Required fix:** after real-sidecar health, send the fixed E1 fixture through `d3c_sidecar.forecast_online` to the real endpoint; validate probability shape/finiteness/normalization, deployment version/digest and calibration identity; seal the result; and only then construct/run campaigns. Keep the stub fault cases as separate protocol tests.

#### B5 — A sealed PASS can survive a cleanup/infrastructure failure, and pre-attempt operational failures have no STOP receipt

`_run_campaigns` seals the attempt at `r1/c3/d3c_smoke.py:685`. `run_smoke` then writes and seals `smoke-summary.json` with `"verdict": "PASS"` (`:776-785`). Only afterward does `finally` call `sidecar.stop()` and `lease.release()` (`:789-794`). `ProcessSidecar.stop` raises on a nonzero exit (`:341-348`). A sidecar shutdown failure or lease-release error therefore leaves a valid sealed PASS on disk while the command raises an infrastructure error.

The opposite preservation gap also exists: fault exercise, lease acquisition, admission, sidecar startup/health, and campaign-factory construction all occur before `_run_campaigns` creates the attempt root (`:748-767`; root creation at `:653`). A failure in any of those operational stages leaves no attempt-root STOP receipt or sealed scene.

**Required fix:** make terminal sealing a single fail-closed lifecycle. Perform cleanup before the final PASS seal; on any post-attempt-creation operational failure, write/seal STOP and ensure no valid PASS summary remains. Create the fresh root after static authorization validation but before operational preflight, or persist an equivalent sealed pre-attempt refusal record.

#### B6 — Protected-data path guards are absent, and the required materialized tree causes test-data hashing/copying

`_check_file_pin` blindly reads any supplied path (`r1/c3/d3c_smoke.py:235-237`); runtime and addendum paths are not checked with `refuse_sealed` or a label/test/evaluation-name guard before opening (`:136-176`, `:240-259`). A misconfigured runtime can therefore make the driver hash a protected input.

More specifically, `validate_bindings` requires a `materialized: true`, `external_symlinks: false` FMNIST snapshot policy (`:227-232`), and `validate_runtime_files` hashes the entire `node_dir` with `T.digest` (`:261`). `d3c_tree.manifest` hashes every regular file and does not ignore `data/` (`r1/c3/d3c_tree.py:29-30`, `:74-119`). The pinned FMNIST setup stores `test_x.npy` and `test_y.npy` alongside train data (`third_party/mlgym/nodes/mlgym_fmnist/prepare_data.py:30`, `:59-62`), and the node resolves its data as `node/data` (`third_party/mlgym/nodes/mlgym_fmnist/ar_data.py:115-117`). A self-contained materialized tree therefore causes the driver to hash test arrays, and accepted `SnapshotRecorder` copies the tree into campaign snapshots.

The current schema provides no code-only snapshot exclusion or protected-data binding that avoids this result.

**Required fix:** reject protected paths before any read and redesign staging so code snapshots/manifests exclude sealed test/label bytes. Bind protected data through an approved manifest/identity mechanism outside the snapshotted tree, or obtain a separately reviewed boundary adaptation. Do not require a materialized tree containing test arrays and then recursively hash/copy it.

### Major findings

#### M1 — Lease, placement, and host/proposer admission are not bound to the actual authorized resources

- `FileLease` accepts any nonempty `lease_paths` list (`r1/c3/d3c_smoke.py:268-270`). `LocalHostProbe` treats any held fd as proof of a lease (`:381-383`) and never checks `P.Request.lease_path` against the acquired paths. An unrelated lock can satisfy placement admission.
- `_admissions` (`:610-617`) does not compare `runtime["placement"]["required_worker_mib"]` with `spec.worker["required_mib"]`, nor directly compare the request's worker UUID with the spec. Worker admission uses the spec reserve (`:613`), while placement fit uses the independent request reserve (`r1/c3/d3c_placement.py:244-253`). The two checks can pass while the combined worker+sidecar reserve does not fit.
- `own_pids` is an arbitrary list of positive integers (`d3c_smoke.py:271-274`) and is added to the probe's own set (`:378-380`). A foreign GPU process can be whitelisted by declaration, defeating the zero-foreign-process worker admission.
- The GPU probe queries only UUID and memory (`:357-364`); it never observes/compares the GPU model or driver against `spec.gpu_models` and the authorized RTX 4090 configuration.
- `proposer_identity_path` is only hash-checked (`:259`). Its contents are never parsed, and no live proposer process, endpoint, model/schema, or TASL-7 GPU identity is verified. The sidecar and worker runtime files are likewise opaque pins rather than validated runtime records.

**Required fix:** require the placement lease path to be among the actually held locks; require placement/spec worker host, UUID, and reserve equality; derive own PIDs from the actual supervised process tree; observe GPU model/driver; and validate the proposer/worker/sidecar runtime records against the live processes and endpoints before admission.

#### M2 — Q6(a) idle/overlap evidence is vacuous, and foreign processes are not monitored during runs

`worker_pids` is required to be empty at pre-campaign admission (`r1/c3/d3c_smoke.py:275-276`). `LocalHostProbe` sets `sidecar_idle = not runtime["worker_pids"]` (`:400`), so it is always true. `_run_campaigns` probes only before and after each whole campaign (`:659`, `:666`), never while a worker is training. The placement check nevertheless treats `sidecar_idle` as the Q6(a) proof (`r1/c3/d3c_placement.py:231-232`, `:260`). No sidecar peak, active/idle overlap, or per-run co-tenancy sample is collected.

This also cannot enforce R1-CARD-SHARE's “no foreign-process budget decision”: a foreign process appearing mid-run is invisible, while the pinned harness classifies a measured timeout as a proposal divergence solely from `ResourceLimits.timeout_is_proposal_failure` (`src/autoresearch/trackg/runner.py:148-157`, `:297-304` in harness `100dd560`).

**Required fix:** sample the actual supervised worker/sidecar PIDs and card memory during runs, derive idle/overlap from those observations, record foreign counts/memory at the required boundaries, and route shared-card budget/OOM/reset/transport events through the reviewed infrastructure rule rather than a proposal outcome.

#### M3 — Smoke campaign validation is too shallow to establish the S2 acceptance checks

`validate_smoke_campaign` (`r1/c3/d3c_smoke.py:620-647`) checks only a seal, two files, basic caps/end reason, executed-count equality, a controlled E1/keep presence, an A5 non-fallback E1 presence, and campaign identity. It does not rederive:

- exact summary schema/counters/end-reason consistency or ledger-to-summary accounting;
- one baseline, contiguous proposal steps, outcomes, final configuration, or per-reason charges;
- A0 duplicate execution/strict-improvement behavior or controlled duplicate skips;
- complete r=2 verify blocks, four charged runs, candidate/incumbent pairing, or exact per-call smoke seeds;
- train/split seeds, runtime/ledger consistency, or admission receipt validity.

The accepted runner deliberately skips C7 accounting for smoke campaigns (`r1/c3/d3c_runner.py:719-726`). Per-call provider wiring itself is correct (`:834-835`; namespace law at `r1/c3/d3c_namespaces.py:74-79`), but the driver never validates the resulting sealed seeds. Even `O._account_campaign(..., production=False)` does not check the smoke seed law, so an explicit `spec.verify_seeds(instance_seed, step)` comparison is still required.

**Required fix:** rederive the full smoke accounting contract, explicitly validate every verify block against the per-call smoke namespace, check A0/controlled path semantics and seed bindings, and revalidate worker/placement admissions before PASS.

#### M4 — A5 aggregate accounting fails open on zero forecasts and trusts unreconciled in-memory counters

The summary computes `share = fallbacks / forecasts if forecasts else 0.0` and STOPs only when `share > 0.01` (`r1/c3/d3c_smoke.py:771-783`). Zero forecasts therefore produces `share=0`, `stop=false`. The counters are taken from the mutable prior object and are not reconciled with the sealed A5 ledgers. The per-campaign A5 check only asks whether some E1 forecast has `fallback is None` (`:640-644`); it does not independently require the sealed forecast digest/version to equal the bound deployment.

The live `forecast_online` wrapper does enforce digest/version (`r1/c3/d3c_sidecar.py:256-260`), which limits the current live exploit, but the aggregate gate itself is still fail-open and the sealed receipt is not independently checked.

**Required fix:** require `forecasts > 0`, `0 <= fallbacks <= forecasts`, reconcile counters with ledger forecasts/fallbacks, and require an accepted real-sidecar forecast with the exact deployment/calibration identity on both A5 seeds.

#### M5 — STOP receipts are not self-contained and lose the operational scene

On a campaign-stage failure, `_run_campaigns` writes only stage, launch ID, completed campaign IDs, and an error string (`r1/c3/d3c_smoke.py:687-697`). `launch.json` is written only on full success (`:679-685`). The STOP record omits the attempt number, note/spec/runtime/addendum hashes, pins, fault-injection result, admissions, lease duration, and the failed unit when failure occurs in admission. A completed campaign whose end admission fails is not yet in `done` (`:665-670`), so the root STOP under-reports completed work. Earlier sealed campaign records remain, but the root receipt does not bind or explain them.

**Required fix:** write a terminal receipt containing the full launch binding, attempt identity, fault/admission/lease scene, exact failed unit, completed/unresolved coverage, and links/hashes to preserved campaign records. Append `done` at the correct completed-campaign boundary.

#### M6 — Runtime and endpoint validation is presence-only and operationally incomplete

`validate_runtime_files` checks required-key presence and a few values (`r1/c3/d3c_smoke.py:240-276`), but does not reject unknown keys or validate most types/ranges. For example, `measured_run_seconds` is converted with `float` (`:566`) without a finite-positive check; the harness's `<= 0` check does not reject NaN (`runner.py:120-121`). The proposer check fixes only temperature/cache and exact key names (`d3c_smoke.py:263-267`), not the authorized model, endpoint, server/schema, or thinking-off identity.

The sidecar startup also has no listener-ownership check: `wait_healthy` accepts any healthy service at `sidecar_url` (`:331-339`), and the GPU probe ties the spawned PID to a GPU (`:388-394`) but not to the listening socket. A pre-existing service with the same deployment identity can answer forecasts while the spawned process merely appears on the card. `stop()` signals only the direct process (`:341-348`); there is no process-group/child cleanup or parent-death tie to the lease, and sidecar logs are not captured in the attempt.

**Required fix:** use a strict runtime schema with finite/range/type checks; validate all pinned runtime records and live identities; verify the endpoint listener belongs to the supervised sidecar; capture sidecar logs; and tie sidecar lifetime/children to the supervisor and lease.

### Minors

- **m1 — Summary does not explicitly disclaim evidence authority.** The summary has a generic `verdict` key but no `classification: ENGINEERING_ONLY` or `evidence_authority: false` (`r1/c3/d3c_smoke.py:776-783`). The schema/stage are smoke-specific, but an explicit marker would prevent detached reuse as a scientific verdict.
- **m2 — Fresh-output placement is under-checked.** The note/addendum must be outside the checkout (`:734-736`), but `out_root` is not required to be outside the paper checkout, harness, or node tree. An output root inside the node tree would change the tree after its pin check and contaminate snapshots.
- **m3 — Note signature/date validation is attestation-only.** `signed_by` need only be nonempty and not start with `<`, and `signed_utc` is a regex rather than a validated timestamp (`:108-112`). This is acceptable only if the expected note hash comes from a trusted author/coordinator channel; the driver cannot verify a cryptographic signature.

## Accepted behavior observed

- The launch roster is correctly fixed to FMNIST seeds 79,001/79,002 and A0/A2/A3/A5 by the accepted `LaunchSpec`; eight campaigns are constructed in arm/node/seed order.
- `HarnessCampaign` receives no controller/keep rule for A0 and `execute_duplicates=True`; controlled arms receive the same `D3CController` as controller and keep rule. The per-call provider is passed only to controlled arms (`r1/c3/d3c_runner.py:820-840`).
- Manager/arm isolation is otherwise sound: `V2DiffManager` stores configuration/transport only, campaign history is harness-local, controllers and plan state are per arm/seed, and ledger paths are separate. The shared A5 prior is used for aggregate counters, not cross-arm decisions (pinned `manager_v2_diff.py:112-158`; `campaign_v2_diff.py:493-501`).
- The sidecar failure classifications are correctly delegated to the reviewed client: malformed/error answers fall back, digest mismatch is a protocol STOP, and disconnect is infrastructure loss (`r1/c3/d3c_smoke.py:464-497`; `r1/c3/d3_sidecar.py:174-210`). The missing piece is the real-endpoint normal preflight and sealing.
- The driver restricts stage to `d3c_smoke` (`r1/c3/d3c_smoke.py:728-729`), uses driver-local smoke validation rather than production C7, and does not call the C7 table/analysis path or collect Y audits. No evidence-analysis authority was found.

## Tests and evidence reviewed

- Read all eight candidate tests. The six driver tests cover note refusal, existing-root refusal, an injected eight-campaign PASS, injected fallback STOP, macOS refusal, and stub fault classification; the two harness tests cover exact ledger-prefix reading and FMNIST constants. The campaign tests use injected campaign/admission/lease/sidecar factories. None exercises `build_campaign_factory` with the real isolated node, `LocalHostProbe`, `FileLease`, the default `run_smoke` lifecycle, protected paths, zero-forecast accounting, cleanup failure, note-placeholder rejection, or full-suite/namespace receipt validation.
- Lead-reported focused result: **8 passed** (not run by this reviewer).
- Full-suite requirement: **not verified by this reviewer**; no matched-suite receipt is bound by the candidate.
- Static checks: candidate/base/worktree SHA verified; pinned harness HEAD verified as `100dd560...`; `git diff --check` passed.
- No live smoke, host, lease, model, network, or protected data was accessed.

## Requested recheck

After fixes, re-review the new candidate SHA and require: focused negative tests for every blocking path; a real-factory synthetic test asserting GPU/CPU/memory/cgroup limits; note/HEAD/harness-cleanliness binding tests; namespace and matched-suite receipt tests; real-endpoint A5 preflight coverage with a synthetic service; cleanup-failure and pre-attempt STOP sealing tests; protected-path/data-boundary tests; per-call verify/accounting tests; zero-forecast A5 tests; and a matched full `r1/tests` comparison with zero new failure/error IDs. Do not launch the live smoke until the revised driver receives an accepted review.

**Verdict for candidate `a0d646ecc7aa6adc5615c2a298c51420fddbf192`: changes required.**

FINAL VERDICT: CHANGES REQUIRED
