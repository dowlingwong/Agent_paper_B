# Independent review round 11 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `origin/local-20261215-02-d3c-production-driver`
- **Target tip:** `7be7d860b2534aedb947fb8c6d5c48d85cb0f050` (parent `3a8a6e36bb22790c29a5d1c816e176d75024f6fe`, R10)
- **Target tree:** `025a74ff7676f8b519468ad3b65df97387d3e7cb` (verified)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (branch base merge `3ab5a3be`; the only difference is `docs/r1/PLAN.md`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r11` at `/private/tmp/pb-local-review-20261215-02-r11` (child of `7be7d860b`)
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** coordinator card `origin/coord/coordinator:tasks/local/20261215-02-d3c-production-driver.md` (15 Dec ~13:55 integrated Tier-E REVISE); prior independent review R10 at `origin/review-20261215-02-d3c-production-driver-r10` (`d4f99a266`) / `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R10_20261215.md` (SHA-256 `9e97c84d470284b57984f9644243adca2ba0d3a3f7755a8537b3a35f6d8ad4e4`); R5 pre-declaration `origin/writer-20261215-01-r5-driver-r9:docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R5.md` §§8.2–8.5 and §9; PLAN §10 15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS` on `origin/main` at `25c9355...`; canon README/PAPER_B_PLAN/COMPUTE/local SOUL; and the harness checkout at `51c4a169` (`wt-route1-harness`) read-only. **No code under review was modified; the assigned dirty worktree and all other worktrees were left untouched.**

## Files and hashes at the target tip

| File | SHA-256 at `7be7d860b` | Change vs `3a8a6e36b` |
|---|---|---|
| `r1/c3/d3c_production.py` | `024e1603ac59ab493e395fda3d47b1cc46f93e804c9ad1e27731f7354f86b10c` | modified |
| `r1/tests/test_d3c_production.py` | `ca47a05e226862bc70b4fce00ec57aa4ca0cc12a385554476d45130e4fa43421` | modified |
| `r1/tests/test_d3c_production_wrapper.py` | `a17dcf8ea1e5ec8279ebc1b58e9a87ebed85f6aee6036b1423a2b41d12046873` | modified |
| `tools/d3c_production_wrapper.py` | `6c63600b934c335df9a2f85cdfd5b4d129f64660065b74ecc374abde22a8ba9c` | modified |
| `tools/d3c_proposer_heartbeat.py` | `d6efa291844eff864b691b9768d5686eef4e6df016611b42044220f143d04c91` | modified (was `a0192dc4...`, Compute `8f137627`) |
| `tools/d3c_proposer_release_watchdog.py` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` | **exact match to R5/`8f137627`** |
| `r1/tests/test_d3c_proposer_release_watchdog.py` | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` | unchanged; Darwin-only shim hash verified |

## Scope / diff checks

- `git diff --name-status 3a8a6e36b 7be7d860b` and `git diff --name-status 1e7ea0d32 7be7d860b`
  show exactly the intended files: the five modified files above vs R10, and the seven
  files above (including the two added at R10) vs `1e7ea0d32`. `git diff --check 3a8a6e36b 7be7d860b`
  is clean.
- No pinned driver/paper/runtime path changed: `d3c_runner.py`
  `6ca8b0db...`, `d3c_smoke.py` `5fdb5744...`, `d3c_audit.py` `dc7493f2...`,
  `d3c_outcome.py` `da298be1...`, `d3c_namespaces.py` `72dbf25d...`,
  `d3c_control.py` `9fe873d4...`, `d3c_placement.py` `2e5d82fe...`,
  `d3c_tree.py` `863bb247...`, `d3c_sidecar.py` `d1007edc...`,
  `d3c_features.py` `4a296bf3...`, and the watchdog tool `9f76088f...` all match
  R10/R5. `docs/r1/PLAN.md` is unchanged by this commit.
- AST parse/compile passes for all five changed files. Docstrings are present on
  the new helper; summary/STOP and analysis schemas are unchanged (no schema-string
  bump). No hard-coded 40/64-hex commit literals in the changed files. No new
  launch, lease, model, host, label or protected-partition read was added. The
  changed tests use only local loopback sockets, temp trees and dummy processes.

## Focused test lane

Ran exactly as specified in the clean review worktree:

```
cd /private/tmp/pb-local-review-20261215-02-r11
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
-m pytest -q -p no:cacheprovider -rs \
r1/tests/test_d3c_production.py r1/tests/test_d3c_production_wrapper.py \
r1/tests/test_d3c_proposer_release_watchdog.py r1/tests/test_d3c_audit.py \
r1/tests/test_d3c_final_fixture_receipt.py
```

→ **67 passed, 0 skipped, 0 failed in 153.96 s (exit 0)**. The full `r1/tests` suite
and host Gate A were **not** run by this review.

## R10 findings resolved at `7be7d860b`

### B1 — FIXED (non-executed runner calls excluded from sharing ledger)

- `r1/c3/d3c_production.py:2460-2478` (`_record_worker_run_monitor`) now appends a
  `co_tenancy` record and a `worker_intervals` row only when
  `result.record["executed"] is True`. `build_production_campaign_factory`'s
  `TimedRunner.run` (`:2730-2748`) returns the non-executed result before
  `apply_production_resource_classification`, so `runs_seen` (`:2511`) increments
  only for charged/executed worker runs. This matches the harness timeline
  (`runner.py:273-277` sets `executed=False` for refused/inert diffs; ledger
  `_executed_run_ids` counts only `executed is True`) and the resolver's ledger
  equality checks.
- Regression test added at `r1/tests/test_d3c_production.py:2197-2221`
  (`test_production_non_executed_runner_calls_stay_out_of_sharing_reconciliation`):
  an inert row stays out of both lists and an executed row still reconciles to
  exclusive `(True, None)`. The focused lane passes.
- Residual minor n1 below: skipping classification also skips the monitor-error
  check and drops any mid-call card observation for non-executed calls.

### M1 — FIXED (STOP `failed_unit` cross-checks ledger/worker ids or fails closed false)

- `r1/c3/d3c_production.py:3669-3702`: the STOP handler now slices the interrupted
  campaign's `worker_intervals` (`current_worker_before`), reads
  `runs/campaign_ledger.jsonl` if present, extracts the charged/executed run ids
  through `R._executed_run_ids`, and passes both `ledger_run_ids` and
  `worker_run_ids` to `resolve_campaign_card_to_itself`. A malformed/unreadable
  ledger takes the fail-closed branch `(False, "campaign ledger is unreadable")`.
  The `current_worker_before` slice resets between campaigns (`:3534`).
- Regression test added at `r1/tests/test_d3c_production.py:2223-2283`
  (`test_production_stop_failed_unit_sharing_reconciles_against_the_ledger`):
  Writer probe 1 (one monitor `run_id` replaced by `"other"` with clean summary
  flags and `runs_seen` unchanged) produces a STOP `failed_unit.card_to_itself is
  False` with reason `co-tenancy monitor run ids differ from the campaign
  ledger`; no analysis campaign row is emitted. The focused lane passes.
- Extra synthetic probe (outside the commit, `/private/tmp/pb-r11-probes/test_probe_stop_ledger.py`):
  the same STOP world with (a) malformed ledger JSON and (b) a deleted ledger
  both STOP with `failed_unit.card_to_itself = False`, reasons
  `campaign ledger is unreadable` and
  `co-tenancy worker interval run ids differ from the campaign ledger`
  respectively (2 passed).

### M2 — FIXED; sender source change is necessary and safe under R5 §8.3

- `tools/d3c_proposer_heartbeat.py:52-75` adds a PID-reuse-resistant
  `process_identity` shared with the wrapper (`/proc/<pid>/stat` starttime on
  Linux, `psutil` or `ps -o lstart=` fallback on macOS), rejects zombies/missing
  PIDs, and the main loop (`:129-138`) verifies wrapper and driver identity tokens
  **before every beat** (and therefore before any beat after the sleep loop too).
  Any mismatch or unreadable identity exits cleanly (`HEARTBEAT_STOPPED
  ..._identity_changed`, rc 0) so no further heartbeat arms/extends the lease.
- `tools/d3c_production_wrapper.py:75-98` uses the identical token scheme;
  `:284-294` computes wrapper identity before spawning the driver and driver
  identity immediately after, and fails closed with rc 2 (after terminating the
  driver and requesting release) if either is unavailable. `:295-306` passes
  `--wrapper-identity` and `--driver-identity` to the sender. `:239-257`
  (`_check_identity`) now fails closed when the stored identity or live identity
  is unavailable instead of skipping the comparison.
- Tests added: `r1/tests/test_d3c_production_wrapper.py:427-449`
  (`test_heartbeat_sender_stops_on_pid_identity_mismatch`) and the updated
  wrapper identity-change test at `:331-364` (uses the real `orig` identity so
  the sender token agrees with the wrapper's). The focused lane passes.
- Extra synthetic probes (`/private/tmp/pb-r11-probes/probe_units.py`):
  `process_identity` returns identical tokens in the wrapper and heartbeat modules
  for a live child (`psutil:1797342140.261872`); a sender with correct tokens sent
  one heartbeat (`hits=1`, rc 0), while replacing the driver token with `bogus`
  sent zero heartbeats and logged `reason=driver_identity_changed` (rc 0).
- **R5 §8.3 assessment.** R5 §8.3 item 2 explicitly requires process-identity
  verification through the integration on every beat because PIDs can be reused;
  the reviewed `8f137627` sender (`a0192dc4...`) only checked liveness/zombie
  state and had no identity token, so a sender change is necessary to satisfy
  item 2. R5 §8.3 item 5 permits a source change with new hashes, tests and
  review: this R11 review accepts the new sender source/hash
  `d6efa291844eff864b691b9768d5686eef4e6df016611b42044220f143d04c91`, and the
  focused lane exercises the real sender subprocesses. The watchdog tool itself
  remains exact `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`,
  and the Darwin-only watchdog test shim remains exact
  `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33`. This is
  **not blocking**, but R6/the launch binding must rebind
  `heartbeat_sender_sha256` to `d6efa291...` (R5 still has `a0192dc4...`), include
  the two identity flags in the exact wrapper/sender argv binding, and rerun the
  focused/matched suite receipt at the accepted tip. Launch tests must use the
  wrapper path (which always supplies tokens); direct invocations without the
  flags retain backward compatibility and do not verify identities.

### m3 — FIXED (duplicate worker-interval run ids refused)

- `r1/c3/d3c_production.py:2300-2310` (`_run_id_set`) now rejects duplicate run
  ids (`"... contain a duplicated run id"`), covering worker-interval ids and
  ledger ids; the resolver returns `(False, reason)` on duplicates.
- Assertion added in `r1/tests/test_d3c_production.py:2179-2188`; the focused
  lane passes. Probe output and code confirm duplicate worker ids cannot collapse
  through the set comparison.

### m1 — PARTIALLY FIXED (residual minor)

- `tools/d3c_production_wrapper.py:191-205` now requires HTTP 200,
  `status == "RELEASED"`, `lease_lock_free` not false, `remaining_pids` not a
  non-empty list, and `errors` not a non-empty list; HTTP 500/`FAILED` and
  missing `status` are rejected, and the new test
  `test_wrapper_release_requires_complete_released_record`
  (`r1/tests/test_d3c_production_wrapper.py:382-425`) covers `{}`, false
  `lease_lock_free`, non-empty `remaining_pids`, `FAILED`, and the complete
  valid record.
- **Residual:** the check still accepts `None` for each proof field
  (`(lease_free is None or lease_free is True)`, etc.), so
  `{"status": "RELEASED"}` alone is accepted as success. My probe
  (`/private/tmp/pb-r11-probes/probe_units.py`) returned `True` for
  `{"status":"RELEASED"}` and for each variant missing one of
  `lease_lock_free`/`remaining_pids`/`errors`. This is weaker than R10 m1's
  suggested strict fail-closed check and the 13:55 bullet ("only complete
  `status=RELEASED` with `lease_lock_free=true`, no remaining pids/errors").
  Non-blocking because the bounded watchdog always emits all fields on a
  `RELEASED` record (`tools/d3c_proposer_release_watchdog.py:283-304`), but it is
  a fail-open for a malformed/proxy/older 200 response; recommend strict
  equality (`lease_free is True and remaining == [] and errors == []`) and tests
  for missing proof fields before Gate A.

## Remaining minors (non-blocking)

- **m2 (unchanged).** Recovery summary/STOP top-level `co_tenancy` and
  `audit_co_tenancy` still cover only the current attempt:
  `r1/c3/d3c_production.py:3631-3632` and `:3718-3719` emit only the factory/current
  attempt lists while imported completed campaigns' rows remain in
  `admissions[*].co_tenancy` and the sealed prior roots referenced by
  `campaign_provenance` (`:3330-3337`). `analysis_inputs` and admissions rows do
  carry every campaign's flags, so analysis-input correctness is unaffected.
- **m4 (unchanged).** `plan_recovery`/`production_loss_plan` implement
  `prior_losses_same_unit >= 1` → STOP (`r1/c3/d3c_production.py:1964-2025`), but
  the manual recovery attempt gate at `:3283-3289` still checks only the latest
  prior STOP's allowlisted loss/terminal state and completed count; it does not
  compute prior losses on the same unit from `attempt_info`. A third attempt
  after two losses on one campaign is therefore accepted if a fresh signed
  binding/receipt is supplied. Clarify in R6 whether every new signed attempt is
  the reconciliation or wire the second-loss stop into the driver gate.
- **m5 (partially addressed; test gaps remain).**
  - Added: end-to-end shared-card audit-loss STOP
    (`r1/tests/test_d3c_production.py:944-1024`, asserts
    `loss_type=shared_card_resource_loss`, failed unit, `audit_co_tenancy` and
    `recovery_plan`), non-executed helper/resolver regression (`:2197-2221`),
    STOP ledger probe-1 regression (`:2223-2283`), sender identity mismatch
    (`r1/tests/test_d3c_production_wrapper.py:427-449`), release-record checks
    (`:382-425`).
  - Still absent: a recovery attempt actually rerunning an interrupted
    campaign+audit after an audit loss (the new test only verifies the STOP);
    STOP-path probes for the other three Writer inconsistencies (the shared
    resolver tests cover them on the completed path); a full `TimedRunner.run`
    end-to-end `executed=False` test (the added test calls the helper directly);
    wrapper tests for catchable `TERM`/`HUP` release, driver exit 0 with failed
    release (wrapper should exit 1), wrapper `identity_unavailable` refusal, and
    wrapper driver-identity unavailable after start; and a positive sender beat
    assertion in `test_heartbeat_sender_stops_on_pid_identity_mismatch` (the
    "good" call passes `wrapper_identity="x"`/`driver_identity="y"`, i.e. both
    mismatch, and only asserts rc 0; the wrapper integration tests do exercise
    matching identities).
- **n1 (new minor from the B1 fix).** For a non-executed call,
  `TimedRunner.run` returns at `r1/c3/d3c_production.py:2744-2748` before
  `apply_production_resource_classification`, whose first check raises STOP on
  `monitor.errors` (`:2489-2490`), and `_record_worker_run_monitor`
  (`:2460-2478`) discards the monitor record. A monitor failure or foreign
  sighting during an inert/refused proposal is therefore silently dropped, which
  is slightly looser than R5 §8.2 ("three failed retries STOP"; preserve
  observations/card flag). My probe with a non-executed result and a monitor
  reporting an error plus a foreign sighting returned `None` with no exception
  and zero recorded rows. Non-blocking because no charged worker run exists and
  ledger/reconciliation remains exact; recommend checking `monitor.errors`
  before returning and optionally preserving the card observation separately
  (without adding run/worker ids or changing `runs_seen`).
- **n2 (new minor robustness).** `tools/d3c_production_wrapper.py:187-194`
  assumes the parsed release response is a JSON object; a valid non-object JSON
  body (for example `[]`) raises `AttributeError` at `payload.get`, which is not
  caught by the `except (OSError, URLError, ValueError)` at `:215-217` and escapes
  `_request_release` instead of logging `ALERT` and returning `False`. Probe
  confirmed `RAISED AttributeError 'list' object has no attribute 'get'`. The
  wrapper still ends nonzero (fail-closed) but without the structured alert;
  check `isinstance(payload, Mapping)` after parsing. Minor doc nit: the
  heartbeat module docstring (`:1-15`) still describes only PID liveness/zombie
  checks and omits the new identity verification.

## Integration / validity assessment

- Only the five intended files changed vs R10 (`3a8a6e36b`) and only the seven
  intended files changed vs `1e7ea0d32`; no pinned paper/driver/watchdog file was
  touched, no launch/lease/model/protected read was added, and no commit literal
  was hard-coded. Schema names are unchanged; summary/STOP fields remain
  backward-compatible with only this driver's prior-attempt records.
- All R10 **blocking/major** findings are resolved: B1 narrowed exactly to
  charged/executed worker runs and reconciles with `R._executed_run_ids`; M1
  cross-checks STOP `failed_unit` against the ledger and worker intervals and
  fails closed on unreadable/missing evidence; M2 verifies PID identities before
  every beat and fails closed on unavailable identity in both wrapper and sender.
  m3 is fixed and m1 is improved but incomplete.
- **Verdict: ACCEPTED WITH MINORS.** No blocking or major issue remains in this
  commit. The minor residuals (m1 incomplete `RELEASED` proof check, m2, m4,
  m5 test gaps, n1, n2) do not invalidate the reviewed driver for Gate A progress
  but should be closed or explicitly accepted before the signed launch binding.

## Residual caveats / follow-ups outside this commit

- This review ran the focused lane only (67 passed, 0 skipped); Local/the
  coordinator must run the matched full `r1/tests` suite at the rebound/accepted
  tip and report zero new FAILED/ERROR IDs and no required skip. The Darwin-only
  watchdog shim was exercised on macOS; Linux must still exercise the non-empty
  marker path.
- R5 still has null `production_driver_commit`, `production_driver_tree`,
  `production_driver_sha256`, `runner_sha256` and `signed_by`; its
  `heartbeat_sender_sha256` is stale (`a0192dc4...` → `d6efa291...`) and its
  `watchdog_tests_sha256` is stale (`ce4c2fc7...` → `80ce7de1...`). R6/the launch
  binding must fill every field for the accepted tip, bind the new heartbeat hash
  and exact wrapper/sender argv (including `--wrapper-identity`/`--driver-identity`),
  keep the exact watchdog hash `9f76088f...`, update the two-file focused
  watchdog receipt, and regenerate import-closure maps. The heartbeat source
  change is reviewed here under R5 §8.3 item 5; the coordinator must still record
  the new hash in the launch binding.
- Host Gate A (R5 §8.3–8.5) has not been run: measured SIGKILL-wrapper/driver-loss/
  stalled-client/failed-release release ≤ 60 s with the 20 s default, >600 s reply
  under a simulated clock, attestation boundaries, sidecar call-80 peak, Breakout
  no-data/scope/fork-join, 3×4 stub rehearsal through C6, and fabricated-loss
  recovery through the new path. TASL-2/TASL-7 reachability and the R5 §6.2
  sensitivity estimator/pre-signature items remain before signature and are
  outside this code commit review.
