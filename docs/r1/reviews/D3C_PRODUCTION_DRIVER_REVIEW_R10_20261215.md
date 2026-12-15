# Independent review round 10 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `origin/local-20261215-02-d3c-production-driver`
- **Target tip:** `3a8a6e36bb22790c29a5d1c816e176d75024f6fe` (parent `1e7ea0d327cdccd4b3f71ec03997393aba5f33a1`)
- **Target tree:** `8ebb9d99f86afbbc2e9179e19bbc8c60841be4fb` (verified)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (`3ab5a3be` differs only in `PLAN.md`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r10` at `/private/tmp/pb-local-review-20261215-02-r10` (child of `3a8a6e36b`)
- **Review date:** 2026-12-15
- **Verdict:** **REVISE**
- **Reviewed inputs:** coordinator card `origin/coord/coordinator:tasks/local/20261215-02-d3c-production-driver.md` (15 Dec ~13:55 integrated Tier-E REVISE section); prior review `origin/coord/coordinator:reports/20261215-d3c-production-r3-review.md`; pre-declaration R5 at `origin/writer-20261215-01-r5-driver-r9:docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R5.md` §§8.2–8.5 and §9; PLAN §10 15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS` on `origin/main`; `canon/README.md`, `canon/COMPUTE.md`, `canon/agents/local_worker/SOUL.md`, `canon/PAPER_B_PLAN.md`; runbooks `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` and `docs/r1/runbooks/BATCH_EXECUTION.md`; and the harness checkout at `51c4a169` (`wt-route1-harness`) read-only. **No code under review was modified.**

## Files and hashes at the target tip

| File | SHA-256 at `3a8a6e36b` | Note |
|---|---|---|
| `r1/c3/d3c_production.py` | `db7c58fd32cd3ab29c697e24ea20606ac5c819ad5dd924ce2538454bdce1164a` | modified |
| `r1/tests/test_d3c_production.py` | `6b706c6fdfd266715d5c3c92b9e85ba71034da502acace1172dc01f1fe8c054f` | modified |
| `r1/tests/test_d3c_production_wrapper.py` | `99159e117e4485d848c22df5ad435f29e0c25311926f2174e74a7e7bdfe86c97` | added |
| `r1/tests/test_d3c_proposer_release_watchdog.py` | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` | added; differs from R5 header `ce4c2fc7…` (test-only Darwin shim) |
| `tools/d3c_production_wrapper.py` | `1a9c525a2a26237a6509db635438d6016f8a061e54b027033653caeb952ed126` | added |
| `tools/d3c_proposer_heartbeat.py` | `a0192dc408fd0225a8275b2308cb47a8f0e76469d78d800e4805459e8bd1568b` | **exact match to R5/`8f137627`** |
| `tools/d3c_proposer_release_watchdog.py` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` | **exact match to R5/`8f137627`** |

## Scope / diff checks

- `git diff --name-status 1e7ea0d32 3a8a6e36b` → exactly the seven files above
  (`M` driver, `M` production test, `A` wrapper test, `A` watchdog test, `A` wrapper,
  `A` heartbeat, `A` watchdog). `git diff --check 1e7ea0d32 3a8a6e36b` is clean.
- All R5 §3.3/§4 pinned paper paths are untouched (verified hashes: `d3c_runner.py`
  `6ca8b0db…`, `d3c_smoke.py` `5fdb5744…`, `d3c_audit.py` `dc7493f2…`,
  `d3c_outcome.py` `da298be1…`, `d3c_namespaces.py` `72dbf25d…`,
  `d3c_control.py` `9fe873d4…`, `d3c_placement.py` `2e5d82fe…`,
  `d3c_tree.py` `863bb247…`, `d3c_sidecar.py` `d1007edc…`,
  `d3c_features.py` `4a296bf3…`).
- The only R5-header-pinned file changed is the pre-existing watchdog test file
  (`watchdog_tests_sha256` in R5 is `ce4c2fc7…`; target has `80ce7de1…`). The test
  change is a test-only Darwin shim (empty markers + reaper helper) because macOS has
  no `/proc`; it does not alter the two tool files (hashes above are exact) and is
  acceptable in itself. R6/the launch binding must update `watchdog_tests_sha256` to
  `80ce7de1…` and rebind the integrated tree; the Linux/matched lane must still
  exercise the non-empty marker path (the tool defaults are unchanged).
- AST parse/compile passes for all seven files; docstrings present; schema names
  unchanged; no hard-coded 40/64-hex commit literals in the added/changed code; no
  launch, lease, model, host or protected-partition read was added by the diff. The
  wrapper/heartbeat/watchdog tests use only loopback sockets and dummy processes.

## Focused test lane

Ran exactly as specified in the clean review worktree:

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
-m pytest -q -p no:cacheprovider -rs \
r1/tests/test_d3c_production.py r1/tests/test_d3c_production_wrapper.py \
r1/tests/test_d3c_proposer_release_watchdog.py r1/tests/test_d3c_audit.py \
r1/tests/test_d3c_final_fixture_receipt.py
```

→ **62 passed, 0 skipped, 0 failed in 152.46 s (exit 0)** (31 + 8 + 9 + 12 + 2 tests).
The full `r1/tests` suite and host Gate A were **not** run by this review.

## Findings

### BLOCKING — B1. Any non-executed runner call breaks the new ledger/monitor reconciliation and STOPs a normal campaign at completion

**Where.**
- `r1/c3/d3c_production.py:2697-2729` (`TimedRunner.run`): for **every** runner call,
  including calls whose result has `record["executed"] is False`, the `finally` appends
  a `co_tenancy_records` row (`:2715`) and a `worker_intervals` row (`:2716-2717`), then
  `apply_production_resource_classification` runs (`:2718-2719`).
- `r1/c3/d3c_production.py:2488`: `campaign_state["runs_seen"]` is incremented for every
  such call, with no `executed` check.
- Real harness timeline: `wt-route1-harness/src/autoresearch/trackg/runner.py:273-277`
  returns `executed=False` for any refused/inert diff (and duplicate when not executed);
  `campaign_v2_diff.py:712-713,728` appends that run row to the ledger (with the
  `run_id` and `executed: False`), and `:955` / `:1021` call `run_with_retries` for
  every A0 proposal and for controlled proposals the controller executes. A0 (36
  campaigns, no controller) has no pre-filter, so an inert/refused diff reaches the
  runner and returns `executed=False`.
- `r1/c3/d3c_production.py:3431-3438`: `worker_run_ids` is taken from **all**
  `worker_intervals`, while `ledger_run_ids = sorted(R._executed_run_ids(...))`.
  `r1/c3/d3c_runner.py:159-170` defines `_executed_run_ids` as only rows with
  `executed is True`, so the not-run row is absent from `ledger_run_ids` but present in
  `worker_run_ids`, the monitor rows, and `runs_seen`.
- `r1/c3/d3c_production.py:3477-3496`: the resolver returns
  `(False, "co-tenancy worker interval run ids differ from the campaign ledger")`;
  `run_production` records that reason and raises `ProductionStop`.

**Why it blocks.** The campaign has already run and its C6 audit has completed when the
resolver fails at `:3477`; `done`/`audits`/`provenance` already contain it. The STOP
message is not matched by `classify_driver_loss` (no allowlisted loss_type), and
`failed_unit` is still that same campaign while it is also in `campaigns_done`, so a
future recovery attempt is refused as an ineligible STOP / `failed_unit names a
completed campaign`. Thus **any** production campaign that ever includes one
inert/refused/not-executed proposal halts the whole 144-campaign production with a
non-recoverable STOP. This is not a live misclassification, but it makes the required
sharing fail-closed rule reject valid campaign evidence and breaks the recovery flow.

**Reproduced (probe A).** With a ledger containing `s000_baseline` executed and `s001`
`executed: False`, `R._executed_run_ids` returns `['s000_baseline']`, while the
monitor/worker rows are `['s000_baseline','s001']`, `apply_production_resource_classification`
increments `runs_seen` to `1`, and `resolve_campaign_card_to_itself(...,
ledger_run_ids=executed, worker_run_ids=all)` returns
`(False, 'co-tenancy worker interval run ids differ from the campaign ledger')`.

**Suggested fix.** Either (a) in `TimedRunner.run`/classification record co-tenancy,
worker interval and `runs_seen` only when `result.record.get("executed") is True` (a
non-executed diff has no worker execution; keep any card observation separately if
needed), or (b) include every ledger run record that was passed to the runner (both
`executed: True` and `False`) in the reconciliation identity set, consistently for
monitor rows, worker intervals and `runs_seen`. Whichever is chosen, add a test that
feeds a ledger row with `executed: False` plus its monitor/worker record (the real
harness timeline) and asserts a completed campaign exports exclusive without a
sharing STOP. Also verify the selected semantics against R5 §8.5 check 3 and the
`runs_seen`/ledger count rule.

### MAJOR — M1. STOP `failed_unit` sharing export still fails open for Writer probe 1 (no ledger/worker cross-check)

**Where.** `r1/c3/d3c_production.py:3640-3643` calls
`resolve_campaign_card_to_itself(factory.campaign_flags, unit_key,
co_tenancy_rows=current_co_tenancy, state=state)` in the exception handler **without**
`ledger_run_ids` or `worker_run_ids`. The resolver's docstring states it is the
fail-closed export for **both** analysis rows and STOP records.

**Why it matters.** The completed-campaign path passes all four Writer probes, but the
STOP `failed_unit` path only checks row count vs `runs_seen` and row-internal
consistency. With 20 monitor rows where one `run_id` is replaced by an unrelated ID
while `runs_seen=20`, calling the resolver as the STOP handler does returns
`(True, None)` (probe B); with ledger/worker IDs supplied the same input returns
`(False, 'co-tenancy monitor run ids differ from the campaign ledger')`. No analysis
row is emitted for `failed_unit`, but it is an exported `card_to_itself` flag in
`STOP.json` and the coordinator required the four probes never export exclusive.

**Suggested fix.** Capture the campaign's `worker_intervals` slice (as is already done
for completed campaigns) and, when the interrupted campaign's
`runs/<...>/campaign_ledger.jsonl` exists, pass the ledger run IDs to the resolver;
if the campaign failed before a ledger/monitor reconciliation is possible, export
`False` with a reason rather than `True`. Add a STOP-path probe for all four Writer
cases (including probe 1) asserting `failed_unit.card_to_itself is False`.

### MAJOR — M2. Sender does not verify process identity on every beat; wrapper identity check fails open on unreadable identity

**Where.** `tools/d3c_proposer_heartbeat.py:33-51` (`process_alive`) checks only
`os.kill(pid, 0)` and the Linux `/proc/<pid>/stat` zombie state; `:92` and `:123` call
it for the wrapper and driver PIDs. It carries no process start-time/identity token.
`tools/d3c_production_wrapper.py:224-241` (`_check_identity`) does compare identities
every 0.5 s **while the wrapper is alive**, but `:229` and `:233` skip the comparison
when `wrapper_now`/`driver_now` (or the stored identity) is `None`, i.e. fail open if
identity cannot be read.

**Why it matters.** R5 §8.3 item 2 says “Pass the original wrapper and driver PIDs.
The sender checks liveness and zombie state, but a PID can be reused. Verify process
identity through the integration on every beat. A surviving sender must cease on
either death.” After a SIGKILL of the wrapper, the wrapper's periodic check no longer
exists. If the wrapper PID is immediately reused by an unrelated process, the sender
sees `wrapper_pid` alive, keeps POSTing heartbeats, and the watchdog's
`heartbeat_timeout` never fires, leaving the proposer armed past the 60 s release
bound. Probability is low on an idle host, but the requirement is explicit and the
fix is straightforward.

**Suggested fix.** Compute a PID-reuse-resistant identity token (Linux
`/proc/<pid>/stat` starttime, with `ps -o lstart=` fallback) for wrapper and driver at
launch, pass them to the sender (`--wrapper-identity`/`--driver-identity`), and verify
them on every beat and in the sleep loop (stop on mismatch or unreadable identity).
Also make `_check_identity` fail closed when identity is unavailable. A Linux
`PR_SET_PDEATHSIG` on the sender is an additional guard, not a replacement for the
identity check. Add a probe where the wrapper PID is replaced by another live process
(or identity changes) and the sender exits and the watchdog releases via timeout.

### MINOR — m1. Wrapper accepts an HTTP 200 release response with no `status` field as success

**Where.** `tools/d3c_production_wrapper.py:184`:
`if response.status == 200 and status in {"RELEASED", None}` logs `RELEASE` and
returns `True`. It also does not check `lease_lock_free`, `remaining_pids`, or
`errors` in the returned record.

**Evidence.** Probe D against a local server returning HTTP 200 `{}` → `_request_release`
returned `True` and logged `RELEASE`. R5 §8.3 item 4 says a missing or FAILED record
blocks dispatch and requires escalation. An honest watchdog only returns 200 with
`status=="RELEASED"` when its checks passed, but a fail-closed client should require
`status == "RELEASED"`, `lease_lock_free is True`, `remaining_pids == []` and
`errors == []`. Probe E confirmed HTTP 500 `FAILED` correctly returns `False`.

### MINOR — m2. Recovery summary/STOP top-level `co_tenancy` and `audit_co_tenancy` cover only the new attempt

**Where.** `r1/c3/d3c_production.py:3297-3308` imports prior completed campaign records,
admissions, analysis rows and provenance, but `audit_co_tenancy_records` starts empty;
`co_tenancy`/`audit_co_tenancy` in the summary (`:3597-3598`) and STOP (`:3662`) list
only records from the current attempt. Prior monitor rows remain in the imported
admission rows (`admissions[*].co_tenancy`) and prior audit co-tenancy records remain
only in the sealed prior roots referenced by `campaign_provenance`.

**Why it matters.** A recovery summary claims 144 campaign/audit completions and 144
audit rows, but its top-level `audit_co_tenancy` (and `co_tenancy`) is incomplete for
the imported campaigns. If downstream analysis/reporting reads those top-level lists
expecting one record per campaign/audit run, it will silently miss prior attempts.
Suggested fix: aggregate the verified prior attempts' monitor/audit records into the
summary (or add a clearly named per-attempt field and document that imported records
live in the provenance roots). This is not an analysis-input flag error
(`analysis_inputs` and `admissions` carry the imported flags), so it is non-blocking.

### MINOR — m3. Duplicate worker-interval run IDs are collapsed by set comparison

**Where.** `r1/c3/d3c_production.py:2300-2309` (`_run_id_set`) converts
`worker_run_ids` to a set, so duplicate IDs are silently ignored; `:2420-2426` only
compares the sets and `len(rows)` against `len(ledger_ids)`. Probe C: `worker_ids =
ids + [ids[-1]]` with unique monitor rows and ledger IDs returned `(True, None)`.
Duplicated monitor rows are rejected, but duplicated `worker_intervals` rows are not.
Suggest checking sequence length/uniqueness (or compare sorted unique lists and require
`len(worker_run_ids) == len(ledger_ids)`) so the worker interval evidence is exactly
one per ledger run.

### MINOR — m4. Repeated loss on the same unit is not refused by the recovery attempt gate

`plan_recovery` (`r1/c3/d3c_production.py:1964-2025`) implements
`prior_losses_same_unit >= 1` → STOP, and `production_loss_plan` passes it through, but
`run_production`'s recovery gate (`:3246-3260`, `_validate_prior_attempts_data`) never
computes prior losses on the same unit from `attempt_info`; it checks only that the
latest prior STOP is `STOP.json`, has fewer than 144 completions and an allowlisted
`loss_type`. A third attempt after two losses on the same campaign is therefore
accepted if a new signed binding/receipt is supplied. This is manual operator recovery
rather than automatic retry, so it is non-blocking, but clarify in R6 whether every
new attempt binding is the required reconciliation or enforce the second-loss stop in
the driver gate.

### MINOR — m5. Test gaps (non-blocking, but recommended before Gate A)

- No focused test exercises `run_production` end-to-end with `_MonitoredAuditRunner`
  and asserts `audit_co_tenancy` records in `production-summary.json`/`STOP.json`, or
  drives a shared-card audit timeout/OOM to a recoverable STOP and recovery of the
  interrupted campaign+audit. The existing test
  `test_production_pd7_audit_co_tenancy_monitor_classifies_shared_resource_loss` covers
  `_MonitoredAuditRunner` directly; the 144-campaign test injects
  `default_gate_a_audit_runner`, bypassing the monitor.
- Recovery tests use a manager transport loss before dispatch of campaign k; none uses
  an audit interruption, and none covers a not-executed runner proposal (the B1
  timeline). Probes F/G/H below confirmed tampered prior `STOP.json`, ineligible prior
  STOP and duplicate-completed-campaign claims are refused by the current code, but
  those cases are not in the committed lane.
- Wrapper tests do not cover a catchable `TERM`/`HUP` signal release, a driver exit 0
  with a failed release (wrapper should exit 1), or the PID-reuse/identity-unavailable
  paths. The failed-release path is exercised only through the dead-port first-failure
  test (where the driver is killed → exit 143).

## What is verified good at `3a8a6e36b`

### Recovery run (coordinator item 1)

- `_validate_prior_attempts_data` (`:1585-1801`) verifies the prior-attempt receipt
  shape, ordered attempts, unique roots, hardware class, paper-commit ancestry, prior
  root seals, `production-summary.json`/`STOP.json` identity and pins, ordered roster
  prefixes, one admission per completed campaign, analysis-input schema/order/counts,
  provenance entries, and imported-campaign equality across attempts. Existing test
  `test_production_recovery_reruns_only_interrupted_campaign_and_keeps_completed_immutable`
  confirms campaign k reruns only, prior campaigns/audits and root seal stay
  byte-identical, and tampered campaign.json/audit.json STOP before the new root
  exists.
- My probes (using the test module's synthetic world; script
  `/private/tmp/pb-review-probes/probe_recovery.py`):
  - **Probe F:** one-byte change to prior `STOP.json` → refused
    `a production prior-attempt seal does not verify: D.3c sealed file differs: STOP.json`;
    new root absent.
  - **Probe G:** validly resealed prior STOP with `loss_type="nonfinite_or_failed_audit"`
    → refused `the prior STOP loss is not an allowlisted infrastructure loss; recovery refused`;
    new root absent.
  - **Probe H:** sealed attempt-2 terminal claiming a campaign already completed in
    attempt 1 (provenance `attempt=2`) → refused
    `a production prior attempt repeated a completed campaign`.
- New attempt requires a fresh root (`out.exists()` refusal), attempt 1 cannot import
  completed campaigns, all-144-completed and latest-summary cases are refused, and the
  final summary checks `done == expected_campaigns`, unique 144 provenance entries and
  144 ordered analysis rows. Interrupted audit loss (campaign completed search but
  failed audit) leaves `done`/`admissions` without that campaign, so it reruns the
  campaign+audit from scratch; shared-card audit loss is allowlisted. The only
  blocking issue in this area is B1 (non-executed runner timeline), and M1/m2/m4 above.

### Sharing flag reconciliation (coordinator item 2)

- Completed-campaign path (`:3431-3438`, `:3477-3496`) cross-checks monitor run IDs,
  factory `worker_intervals` IDs and the sealed ledger's executed worker runs, requires
  `runs_seen == len(ledger_ids)`, validates raw `foreign_samples` against summary
  `foreign_seen` (and rejects conflicting/malformed counts/peaks), rejects missing
  `co_tenancy_rows` (`None` or empty with flag true), rejects monitor errors, and STOPs
  with a conservative `False` row + reason on any mismatch. The four Writer probes,
  including clean-summary/foreign-sample and `runs_seen=0`/no-rows, pass through the
  ledger-aware path and never export exclusive.
- `apply_production_resource_classification` (`:2458-2523`) derives foreign presence
  from `raw_foreign or sample_foreign`, records a conflict marker when they disagree,
  and classifies timeout/OOM with any foreign sample as shared-card infrastructure
  loss, so a clean summary flag cannot turn a shared-card timeout/OOM into a proposal
  failure. Tests cover this and the existing A5 OOM rule.
- Remaining sharing issues are B1 (blocking), M1 (STOP failed_unit probe 1), and m3
  (duplicate worker interval IDs).

### Audit co-tenancy monitoring (coordinator item 3)

- `_MonitoredAuditRunner` (`:3028-3132`) wraps the audit `WorkingCopyRunner`, creates
  the worker-card monitor with `sidecar_pid=None`, takes a start observation before
  `monitor.start()`, stops the monitor and takes an end observation, stores
  `start_observation`/`end_observation` plus the monitor record (raw
  `foreign_samples`, errors, counts) in `audit_co_tenancy_records`, and raises:
  monitor errors → STOP (`C6 audit co-tenancy monitoring failed`); shared-card
  audit timeout/OOM → `ProductionStop` with `state["shared_resource_loss"]=True`
  (allowlisted `shared_card_resource_loss`, recoverable interrupted campaign+audit);
  exclusive-card audit failure → not converted, remains an evidence `C6 audit STOP`.
  `validate_production_audit_row` validates schema, identity, hashes, C9 audit seeds,
  GPU model, finite metrics and worker seconds; audit rows are included in
  summary/STOP, and `_default_audit_runner` wires the monitor with the audit arm/seed
  and shared state.
- `test_production_pd7_audit_co_tenancy_monitor_classifies_shared_resource_loss`
  covers shared timeout, shared OOM, exclusive timeout, successful shared audit and
  monitor errors. Gaps: no end-to-end summary/STOP audit-co-tenancy assertion or
  audit-loss recovery test (m5); recovery summary excludes prior audit co-tenancy
  records (m2).

### Integration and wrapper vs R5 §8.3 (coordinator item 4)

- One commit contains driver + exact watchdog/sender content from `8f137627` + wrapper;
  focused lane `PRODUCTION_FOCUSED_TESTS["watchdog"]` now names both
  `test_d3c_production_wrapper.py` and `test_d3c_proposer_release_watchdog.py`, and the
  62-test lane runs the real watchdog/heartbeat/wrapper subprocesses.
- **Exit-code preservation:** wrapper passes through driver rc (0, 7 tested; negative
  signal rc converted to 128+signum; driver rc preserved on failed release, rc 0 with
  failed release returns 1 by code inspection).
- **Authenticated release:** wrapper traps INT/TERM/HUP, forwards the signal to the
  driver, and its `finally` sends `POST /release` with `X-D3C-Release-Token`; driver
  `ReleaseGuard` requires `armed=true` before dispatch and sends release on success and
  exception. Failed release logs `release_failed` and nonzero wrapper exit when the
  driver did not already give a nonzero code.
- **First-failure monitoring independent of sender exit:** `_read_sender` sets
  `first_heartbeat_failure` on the first `HEARTBEAT_FAILED` line (max-failures 5 in the
  test still freezes), logs alerts and terminates the driver; sender's own
  `--max-failures` exit is separate and also freezes on exit.
- **Token mode 0600 / never logged:** `read_token` rejects group/other bits
  (test covers 0644 → rc 2); token is injected into the driver env under `--token-env`,
  never printed in wrapper/sender/watchdog logs, and tests assert absence from
  stderr. (Watchdog tool unchanged; its token file permission remains a launch-binding
  precondition on TASL-7.)
- **SIGKILL wrapper → sender stops → `heartbeat_timeout`:** real-subprocess tests pass
  for both the wrapper+watchdog test and the sender-stop test (release within 60 s,
  trigger `heartbeat_timeout`, lease lock free, target PIDs gone). Stalled-client test
  passes (threaded server + 5 s handler timeout; health/heartbeat/release remain
  servable). Driver loss (normal exit and SIGKILL → 137) requests `http_release`.
  Watchdog default timeout 20 s / max 20 s bound the worst-case release path to
  ~50.25 s before recording.
- **Remaining wrapper issues:** M2 (sender PID identity on every beat; wrapper
  identity fail-open), m1 (missing-status release response accepted), and m5 test gaps.

## Required changes before re-review (R11)

1. **Fix B1** (non-executed runner calls vs ledger/monitor/worker reconciliation) and
   add the real-timeline `executed: False` regression test.
2. **Fix M1** (STOP `failed_unit` resolver must cross-check ledger/worker or fail
   closed false) with STOP-path probes for the Writer cases.
3. **Fix M2** (sender verifies wrapper/driver identity on every beat; wrapper identity
   check fails closed on unreadable identity) or return a written justification that
   the bound integration covers PID reuse; add a test.
4. Fix or explicitly accept m1–m5 (at minimum m1 and the audit-recovery/non-executed
   test gaps).

## Residual caveats / follow-ups outside this commit

- This review ran the focused lane only (62 passed, 0 skipped); Local/coordinator must
  run the matched full `r1/tests` suite at the R11/rebound tip and report zero new
  FAILED/ERROR IDs and no required skip. The Darwin-only shim for the watchdog test
  was evaluated on macOS; Linux must exercise the real non-empty marker checks.
- R5 still has null `production_driver_commit`, `production_driver_tree`,
  `production_driver_sha256`, `runner_sha256` and `signed_by`, and its
  `watchdog_tests_sha256` is stale (`ce4c2fc7…` → `80ce7de1…`). R6/the launch binding
  must fill every field for the accepted tip, bind the new wrapper hash and exact
  wrapper/watchdog/heartbeat argv, update the two-file focused watchdog receipt, and
  regenerate the import-closure maps. The summary/STOP schemas gained required
  `campaign_provenance`, `recovery`, `audit_co_tenancy` and `audits` fields without a
  schema-string bump; only this driver's prior-attempt records validate.
- Host Gate A (R5 §8.3–8.5) has not been run: measured SIGKILL-wrapper/driver-loss/
  stalled-client/failed-release release ≤ 60 s with the 20 s default, >600 s reply
  under a simulated clock, attestation boundaries, sidecar call-80 peak, Breakout
  no-data/scope/fork-join, 3×4 stub rehearsal through C6, and fabricated-loss recovery
  through the new path. TASL-2/TASL-7 reachability and the R5 §6.2 sensitivity
  estimator/pre-signature items remain before signature and are outside this code
  commit review.
