# D.3c S2 live smoke driver — independent recheck

**Task:** `local/20261210-05` · D.3c S2 live smoke driver  
**Classification:** `ENGINEERING_ONLY` · static recheck plus requested focused tests  
**Rechecked candidate:** `643283b008c9e4dea9de2d96ed4ee635bc5f8d87`  
**Candidate base:** `33e4625f6af8b04a4745f08508b0440cef783d47`  
**Delta reviewed:** `a0d646ecc7aa6adc5615c2a298c51420fddbf192..643283b008c9e4dea9de2d96ed4ee635bc5f8d87`  
**Review branch HEAD before this record:** `f6ab4b10072b1e63b6e545a92909ba8b86661cbb` (merge of the hardened candidate)  
**Prior review preserved:** `3f67d4518efec8642375f226999392a5818c3f4f`, `D3C_S2_SMOKE_DRIVER_INDEPENDENT_REVIEW_20261212.md`

## Scope and evidence

Reviewed the full hardening delta. It changes only `r1/c3/d3c_smoke.py`, `r1/tests/test_d3c_smoke.py`, and `r1/tests/test_d3c_smoke_harness.py` (1,078 insertions, 104 deletions); `r1/c3/d3c_control.py` is unchanged. I re-read the hardened driver/tests and the relevant accepted C5/C7/C8/tree/sidecar code and pinned harness behavior. `git diff --check` passed.

Focused command run once, with a fresh temporary directory:

```text
TMPDIR=/tmp/d3c-s2-recheck.JUcNgC OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py r1/tests/test_d3c_smoke_harness.py
```

Result: **26 passed in 11.81s**. This matches the lead-reported result. The worktree remained clean after the run.

I did not run the full suite, access a host/GPU/lease/model/network service/live smoke, or access label/test/evaluation data. No implementation file was modified.

## Status of the prior findings

| Prior finding | Recheck status |
|---|---|
| B1 worker GPU/CPU/memory/cgroup | **Partially closed.** Real `ResourceLimits` and live runtime attestation were added, but node isolation, frozen-kit integrity, and cgroup-memory-vs-signed-reserve validation remain open. |
| B2 placeholders/code/attempt identity | **Mostly closed.** Placeholders, exact paper/harness HEAD/detached state, required code pins, and exact output-root declaration are fixed. Exact-input TOCTOU and retry-history validation remain open. |
| B3 namespace/full-suite/preflight gates | **Open.** `R.check_preconditions` now runs, but its result is not sealed; matched-suite and final-fixture receipt validation is not semantically sufficient. |
| B4 real A5 fixture POST | **Closed.** The owned real sidecar now receives the fixed fixture before campaigns, with probability/identity checks and counter reset. |
| B5 cleanup/operational STOP | **Partially closed.** Cleanup now precedes PASS and operational failures seal STOP, but a final-seal failure can leave both a PASS summary and STOP. |
| B6 protected-data boundary | **Open.** The start hash is now editable-code-only, but snapshots still copy/hash materialized data, and frozen non-data code is no longer pinned. |
| M1 lease/placement/host/proposer | **Partially closed.** Lease-path inclusion, placement host/GPU, GPU model, and static proposer-record parsing improved. Arbitrary own-PID whitelisting, live proposer identity, and memory-reserve consistency remain open. |
| M2 idle/overlap/co-tenancy | **Partially closed.** Per-run sampling, overlap detection, sidecar peak sampling, and shared timeout/OOM reclassification were added. Measurement timing, active-sidecar accounting, and fresh-attempt infrastructure handling remain open. |
| M3 campaign/verify/accounting validation | **Open.** Full C7 accounting was added, but the production-seed substitution rejects valid smoke verify blocks; the standalone verify validator is also incomplete. |
| M4 A5 zero/counter accounting | **Partially closed.** Zero forecasts now STOP and counters are reconciled, but empty rule-skip forecast objects are miscounted as forecasts. |
| M5 STOP scene | **Mostly closed.** Binding hashes, fault/admission/runtime/co-tenancy context are now preserved. Attempt/pins, structured failed unit, and the completed-campaign boundary remain incomplete. |
| M6 runtime/endpoint lifecycle | **Partially closed.** Runtime typing, port-free check, parent-death signal, and sidecar logging improved. Live proposer verification, post-start listener ownership, child cleanup, and strict unknown-key handling remain open. |

## Remaining blocking findings

### R1 — Valid smoke verify blocks are rejected by the C7 seed substitution

`validate_smoke_campaign` copies the campaign, replaces `instance_seed` with the first production FMNIST seed `71013`, and calls `O._account_campaign` with its default `production=True` (`r1/c3/d3c_smoke.py:1135-1141`). C7 then requires per-call verify seeds from the production law (`r1/c3/d3c_outcome.py:362-364`), i.e. 73,001+, while a valid smoke verify block contains 79,201+. Any controlled campaign that actually verifies therefore fails validation before `_validate_verify_block` can run.

The new unit test calls `_validate_verify_block` directly (`r1/tests/test_d3c_smoke.py:454-473`); it does not exercise `validate_smoke_campaign` or C7 accounting and omits the verify block's `seeds` field. `_validate_verify_block` itself checks pair/planned seeds but never compares `verify["seeds"]` to the expected pair (`d3c_smoke.py:1104-1122`).

**Required fix:** use `O._account_campaign(..., production=False)` for structural/accounting validation, then explicitly validate the complete verify block against `spec.verify_seeds(seed, step)`, including `verify["seeds"]`, run IDs, pair records, values/deltas, and four charges. Add an end-to-end synthetic campaign containing a real smoke verify block.

### R2 — A5 rule skips/no-feature decisions break counter reconciliation

`_ledger_a5_counts` counts every E1 `forecast` value that is a dict (`r1/c3/d3c_smoke.py:1267-1277`). `D3CController._decision` converts an absent forecast to `{}` (`r1/c3/d3c_control.py:40-45`), and rule-layer skips return exactly that shape (`:107-116`). The A5 prior counters increment only on actual sidecar forecast/fallback calls (`r1/c3/d3_sidecar.py:200-205`). An A5 inert/duplicate/refused proposal, or a no-feature execution, therefore makes ledger forecasts exceed prior forecasts and triggers the new counter-mismatch STOP (`d3c_smoke.py:1373-1375`).

The injected A5 tests always fabricate a nonempty forecast and do not cover rule skips (`r1/tests/test_d3c_smoke.py:201-225`).

**Required fix:** count only actual forecast records (for example, records carrying the pinned digest/version/probs), reconcile both counters and ledgers, and add A5 rule-skip and no-feature cases.

### R3 — A final seal failure can leave a sealed PASS beside STOP

The PASS summary is written before the final seal (`r1/c3/d3c_smoke.py:1402-1403`). If `T.seal` raises after that write, the outer exception handler writes `STOP.json` and calls `T.seal` again (`:1407-1429`) but never removes or invalidates `smoke-summary.json`. A transient first-seal failure followed by a successful STOP seal leaves both a valid sealed PASS summary and a sealed STOP. `T.seal` writes `SHA256SUMS` directly and is not atomic (`r1/c3/d3c_tree.py:234-249`).

The cleanup-failure test covers cleanup before summary (`r1/tests/test_d3c_smoke.py:377-390`), not this terminal-seal window.

**Required fix:** make the terminal receipt atomic and singular: stage the summary, complete cleanup, seal once, and on any exception ensure no PASS summary remains sealable (or replace it with a STOP summary) before writing/sealing STOP. Add a final-seal-failure test.

### R4 — The data-boundary fix neither excludes data from snapshots nor pins frozen code

The start check now uses `code_state_hashes` (`r1/c3/d3c_smoke.py:997-999`), which hashes only editable files (`src/autoresearch/trackg/diff_support.py:315-336` in harness `100dd560`). This avoids reading data at the start check, but introduces two problems:

1. The snapshot policy still requires `materialized: true` and `external_symlinks: false` (`d3c_smoke.py:417-422`). The harness copies the whole node into each work/code tree (`src/autoresearch/trackg/runner.py:194-203`, `:278-283` in harness `100dd560`), and C5 copies that tree into campaign snapshots (`r1/c3/d3c_runner.py:498-517`). `T.copy_tree`/`T.manifest` hash every regular file and do not exclude `data/` (`r1/c3/d3c_tree.py:29-30`, `:74-119`). The pinned FMNIST setup stores `test_x.npy`/`test_y.npy` under `data/` (`third_party/mlgym/nodes/mlgym_fmnist/prepare_data.py:30`, `:59-62`). Protected test bytes are therefore still read/copied into sealed snapshots.
2. Frozen node-kit code is no longer pinned. The harness computes `frozen_file_hashes` from the staged kit at campaign start and uses it only to detect later mutation; it does not compare the kit to a signed pre-launch manifest. A modified `ar_parent.py` or `run_fixed_budget.py` passes the editable-state start check.

The new test only proves that `code_state_hashes` ignores a synthetic `data/test_y.npy` (`r1/tests/test_d3c_smoke_harness.py:99-109`); it does not exercise snapshots or frozen-code tampering.

**Required fix:** pin a signed code-only manifest covering all non-protected node files, including frozen code, and make campaign snapshots exclude protected data. Test both data exclusion and frozen-code tampering.

### R5 — Launch/addendum/runtime hashes and parsed bytes can come from different reads

`load_launch_binding` hashes the file and then re-opens it for parsing (`r1/c3/d3c_smoke.py:177-184`). `load_runtime` does the same (`:210-216`). `run_smoke` hashes `launch_path` and then `R.load_launch` reads it again (`:1303-1304`). The parsed bytes are never rehashed. A concurrent swap can make the driver authorize one digest but parse/execute another addendum, runtime, or launch spec.

**Required fix:** read each authority file once, hash those exact bytes, and parse the same buffer (or rehash and compare after parsing). Add a swap/TOCTOU regression test.

### R6 — Full-suite and final-fixture receipts are not semantically validated

`_validate_matched_suite_receipt` checks the schema, a `zero_new_failures` flag, an empty `new_failure_error_ids` list, base/tip commits, two dicts, and a command substring (`r1/c3/d3c_smoke.py:268-279`). It does not require or reconcile `base_failure_error_ids`, `tip_failure_error_ids`, missing IDs, summary counts, environment, or the actual command. The synthetic receipt has nonzero failed/error counts but empty base/tip ID lists and is accepted (`r1/tests/test_d3c_smoke.py:139-148`).

`_validate_final_fixture_receipt` permits `candidate_commit` to be any ancestor of the launch commit and treats `candidate_tree` as an unbound hex string (`r1/c3/d3c_smoke.py:250-265`). A stale fixture receipt from the base can therefore pass. It also does not validate the fixture coverage or test identities behind `pytest_passed >= 2`.

`R.check_preconditions(spec)` now runs (`:1311`), but its namespace receipt is discarded and is not included in the summary or STOP.

**Required fix:** strictly validate receipt schemas; require exact candidate commit/tree binding; reconcile base/tip failure/error ID sets and counts; validate the command/environment; require the fixed-fixture coverage; and seal the namespace precondition result.

## Remaining major findings

### R7 — Admission still trusts arbitrary own PIDs and a static proposer record; memory/isolation are under-bound

- `own_pids` must be nonempty (`r1/c3/d3c_smoke.py:510-513`) but is only checked for liveness and same UID (`:366-372`). Both `LocalHostProbe` and `_CoTenancyMonitor` then treat those PIDs as owned (`:664-666`, `:735-738`). A foreign same-user GPU process can be whitelisted by declaration. Requiring a nonempty staged PID list is also unnecessary because the driver already adds itself, the sidecar, and worker-cgroup PIDs.
- The proposer identity is parsed and matched to the runtime URL/model (`:456-470`), but no live proposer health/identity, TASL-7 host, GPU UUID, lease, or server process is checked. A different server at the URL can still answer.
- `_validate_live_runtime` checks cgroup `memory.max` against `worker_memory_limit` (`:348-350`) but never checks that the limit meets `spec.worker["required_mib"]` or the placement reserve. The focused resource test uses an 8G limit with a 16,000 MiB signed requirement and passes (`r1/tests/test_d3c_smoke_harness.py:112-137`).
- `build_campaign_factory` does not require `node_spec.isolation` and still passes `unisolated_reason` (`r1/c3/d3c_smoke.py:993-999`, `:1076-1079`). A signed but non-isolated FMNIST node spec would not be refused.

**Required fix:** derive own PIDs from the supervised process tree/cgroup; validate the live proposer and its host/GPU/lease; require the worker memory cap to meet the signed reserve; and refuse a non-isolated FMNIST node.

### R8 — Co-tenancy measurement misses sidecar inference and does not implement fresh-attempt infrastructure handling

`TimedRunner` starts `_CoTenancyMonitor` only around `WorkingCopyRunner.run` (`r1/c3/d3c_smoke.py:1014-1032`). A5 forecasts occur in the controller before that runner starts (`:1047-1049`), and the real-sidecar fixture also runs outside the monitor. The reported `sidecar_peak_memory_mib` is therefore sampled during worker runs, not during sidecar inference; unknown sidecar memory is converted to zero (`:750-755`). The forecast intervals are used only for an overlap count and are not sealed (`:1377-1397`), so active sidecar time is lost. Manager calls are also not timed (`:1053-1058`), so proposer overhead cannot be sealed from the campaign records.

`_apply_shared_resource_reclassification` converts a shared timeout/OOM to infrastructure and returns it to the harness (`:800-813`). The accepted harness then retries within the same campaign directory, while `R.run_campaign` is called with the default `infra_attempts=1` (`r1/c3/d3c_runner.py:675-679`). The S2 card requires infrastructure losses to supply no outcome and retry the affected unit in a fresh attempt directory with preserved charges/IDs.

**Required fix:** monitor sidecar memory during preflight and forecasts, seal forecast/worker intervals, active sidecar time, and proposer-call timing, fail closed on unknown sidecar memory, and seal/STOP shared-resource losses for a fresh authorized attempt with correct infrastructure accounting.

### R9 — STOP context is improved but still incomplete at the failed-unit boundary

The outer STOP now includes binding hashes, fault/real-fixture/runtime/co-tenancy context and cleanup errors (`r1/c3/d3c_smoke.py:1415-1424`). It still omits the attempt number, paper/harness commits, pins, and a structured failed arm/node/seed. `_run_campaigns` appends `done` only after the end admission (`:1190-1195`), so a campaign that completed but whose end admission failed is omitted from `campaigns_done`; `CAMPAIGN-STOP` has the same boundary (`:1211-1216`).

**Required fix:** include the full attempt/launch identity and structured failed unit, and mark a campaign complete immediately after its sealed record validates, before end admission.

### R10 — Retry history and earlier attempt IDs are not verified

The exact output-root declaration is now enforced (`r1/c3/d3c_smoke.py:315-320`), and an existing root is refused (`:1315-1317`). However, the driver has no registry/receipt of earlier attempt IDs, does not verify `spec.attempt` against prior attempts, and does not preserve a retry chain. A new signed path with a reused launch ID/attempt number is not detected. This leaves the card's “verify earlier IDs before retry” requirement to an unchecked external process.

**Required fix:** bind and validate an attempt-history receipt (or an equivalent reviewed registry) before admitting a retry, and record the predecessor/fresh-attempt relationship in the sealed launch/STOP context.

## Minors and residuals

- The summary still lacks explicit `classification: ENGINEERING_ONLY` / `evidence_authority: false` fields (`r1/c3/d3c_smoke.py:1389-1401`).
- `out_root` is not required to be outside the paper checkout, harness, or node tree (`:1315-1326`).
- Note signature/date handling remains attestation-only (`:148-152`), and the independent-review commit is not verified as an existing accepted review object.
- The sidecar port-free check occurs before start (`:565-575`), but listener ownership is not rechecked after start; `stop()` signals only the direct process (`:624-634`).
- Runtime/receipt JSON parsers still accept duplicate keys and most unknown keys; strict schema validation is incomplete.

## Closed behavior confirmed

- `build_resource_limits` now binds GPU UUID, CPU list, external memory limit, cgroup parent, and measured timeout (`r1/c3/d3c_smoke.py:970-977`), with live cgroup/CPU/GPU attestation (`:333-375`).
- Signed-note placeholders are rejected and note/addendum values must match exactly (`:156-162`, `:382-384`).
- Live paper and harness checkouts must match the signed commits, be clean, and be detached (`:282-312`).
- The signed fresh-attempt declaration must name the exact resolved output root (`:315-320`).
- The real sidecar receives the fixed fixture before campaigns, with 12 finite normalized pinned probabilities and counter reset (`:1248-1264`, `:1357-1362`).
- Cleanup occurs before PASS, and operational failures after root creation seal STOP (`:1366-1369`, `:1407-1429`).
- Per-run co-tenancy samples exclude foreign PIDs, record counts/memory, and reclassify shared timeout/OOM (`:692-813`).
- Zero forecasts now STOP and prior/ledger counters are compared (`:1370-1388`).
- Manager/arm isolation remains sound: per-seed stateless managers, per-arm/seed controllers, separate ledger paths, and sequential campaigns.

## Tests reviewed and requested recheck

The 26 focused tests pass, but they do not cover the remaining blockers: no full `validate_smoke_campaign` verify case, no A5 rule-skip reconciliation, no final-seal failure, no snapshot/frozen-code boundary test, no authority-file TOCTOU, no receipt ID reconciliation, no arbitrary-own-PID test, and no memory-reserve/isolation negative test.

After fixes, rerun the focused suite and add targeted regressions for R1–R10. A matched full `r1/tests` comparison with zero new failure/error IDs remains required before live launch; I did not run it.

**Verdict for candidate `643283b008c9e4dea9de2d96ed4ee635bc5f8d87`: changes required.**

FINAL VERDICT: CHANGES REQUIRED — 643283b008c9e4dea9de2d96ed4ee635bc5f8d87
