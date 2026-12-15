# Independent review round 17 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local-20261215-02-d3c-production-driver`
- **Target tip:** `a280d6dc2414bff076d57c044485df57c86dd6b9`
- **Target tree:** `060e693c673e4302475fce234f4137a6f57720ca` (verified)
- **Parent:** `4d9c7a8a12dd65f8db559c4b27b0ef72f2e9ef30` (R16-reviewed tip; tree `f019264df44ff4f9b3c1edd2d80ca41c915c537e`)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (code base `3ab5a3be680971647a19a05becb8754b35161139`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r17` at
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-20261215-02-d3c-production-driver-r17`
  (started at `a280d6dc2`; this review adds only this document)
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** coordinator card `tasks/local/20261215-02-d3c-production-driver.md` (latest section
  15 Dec ~19:40); writer/20261215-01 R7 receipts `reports/20261215-01-r7-receipts.md` and
  `reports/20261215-01-r7-dispatch.md`; R16 review at `94dfc05bdc655a94c8daf8a7232999a35d24c088`
  (`D3C_PRODUCTION_DRIVER_REVIEW_R16_20261215.md`); full delta `4d9c7a8a1..a280d6dc2`.
  **No production code was edited; no launch, lease, model call, credential, protected/partition path,
  remote experiment or main push was performed.** Temporary probe files were in throwaway temp directories only.

> Both bases are stated explicitly above: published **base main `25c9355c9`** and **code base
> `3ab5a3be`**. Writer's R7 receipts note the matched-suite base was still being agreed (`3ab5a3be`
> is the merge base of the driver and published main; `97417f5e` is a different ancestor and
> `25c9355c` is not an ancestor). This review ran the focused lane and targeted probes; the full
> matched `r1/tests` suite was **not** rerun here and must be run against the coordinator-named base.

## Scope check

`git diff 4d9c7a8a1..a280d6dc2 --name-status` shows exactly the five intended files:

- `r1/c3/d3c_production.py` (+79/−31)
- `r1/c3/d3c_tree.py` (+6/−1)
- `tools/d3c_production_wrapper.py` (+51/−41)
- `r1/tests/test_d3c_production.py` (+411)
- `r1/tests/test_d3c_production_wrapper.py` (+59)

`git diff --check` is clean. No 40/64-hex commit or digest literal was added by the diff
(`git diff | grep '^+'` over contiguous 40/64-hex literals: none). No launch/runtime JSON,
authorization document, config or report file changed.

The other pinned and baseline files are byte-identical to `4d9c7a8a1` (blob ids compared):
`r1/c3/d3c_runner.py` (`6ca8b0db…`), `r1/c3/d3c_smoke.py` (`5fdb5744…`),
`r1/c3/d3c_audit.py` (`dc7493f2…`), `r1/c3/d3c_control.py`, `r1/c3/d3c_outcome.py`,
`r1/c3/d3c_placement.py`, `r1/c3/d3c_namespaces.py`, `r1/c3/d3c_sidecar.py`,
`r1/c3/d3c_features.py`, `r1/c3/d3_sidecar.py`, `r1/c3/prior_model.py`,
`r1/c3/d3/adapter.py`, `r1/c3/d3/learned.py`, `r1/c3/train/serialize.py`,
`r1/c3/control.py`, `tools/d3c_proposer_heartbeat.py` (`2a525c21…`),
`tools/d3c_proposer_release_watchdog.py` (`9f76088f…`) and
`r1/tests/test_d3c_proposer_release_watchdog.py` (`80ce7de1…`).

**Pinned-paper note:** `r1/c3/d3c_tree.py` is itself listed in `REQUIRED_PAPER_PINS`
(`d3c_production.py:123-129`). Its change is the requested R16 m4 `T.seal` symlink guard
(`863bb247…` → `85581ef1…`), not scope creep, but any launch runtime/binding
`paper_file_pins`/`paper_file_pins_sha256` and predeclaration import-map pins must be
regenerated/rebound before a launch; the writer's R7 draft currently still carries the old
hash. No launch artifact was regenerated in this delta.

## Files and SHA-256 at the target tip

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `d593d855460f745f6992c5a86ffb4e3c7335454f96efec5f328f2baad912b145` |
| `r1/c3/d3c_tree.py` | `85581ef16391516b03242b7be5960f2b1c93af197b7eecd43cae52e29f62551d` |
| `tools/d3c_production_wrapper.py` | `9177031e389538d56baeacee47f760132f8cec37bbe309ce9aa3db6a1a646522` |
| `r1/tests/test_d3c_production.py` | `1344f1c6afdfd9ece7e32b489b19cffd890eb0478d14ea7ae18498505c16b1bf` |
| `r1/tests/test_d3c_production_wrapper.py` | `8ab70a1dd229083e08fce36cdbf0b5d5884429dea812f5166b292c1c84e780ec` |
| `r1/c3/d3c_runner.py` (unchanged) | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/c3/d3c_smoke.py` (unchanged) | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` |
| `r1/c3/d3c_audit.py` (unchanged) | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `tools/d3c_proposer_heartbeat.py` (unchanged) | `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862` |
| `tools/d3c_proposer_release_watchdog.py` (unchanged) | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| `r1/tests/test_d3c_proposer_release_watchdog.py` (unchanged) | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |

## Focused test lane

Ran exactly the specified command in the clean review worktree:

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
TMPDIR=$(mktemp -d) \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q \
-p no:cacheprovider -rs r1/tests/test_d3c_production.py \
r1/tests/test_d3c_production_wrapper.py r1/tests/test_d3c_proposer_release_watchdog.py
```

→ **82 passed, 0 skipped, 0 failed in 213.16 s (exit 0)** (R16 was 77; this delta adds 5 test
functions). Supplemental read-only probes, because `d3c_tree.py` changed:

- `r1/tests/test_d3c_tree.py r1/tests/test_d3c_audit.py` → **15 passed in 5.77 s (exit 0)**.
- `r1/tests/test_d3c_smoke.py` → **70 passed, 1 skipped in 30.92 s (exit 0)**; the one skip is
  the existing `Linux process metadata only` test.

One read-only timing probe of the new gate (temp directory, target code unmodified) found the
minor m1 below: a dangling-symlink freeze marker makes `wait_ready` busy-loop (~20k events/s,
100% CPU, no sleep) rather than raising `ProductionStop`; dispatch remains blocked until the
symlink is removed, so it is fail-closed but not a clean error. Full matched `r1/tests`, host
Gate A and TASL-7 live checks were **not** run by this review.

## Verification table

| Requirement | Result | Evidence / notes |
|---|---|---|
| One dispatch choke point `_DispatchGate.wait_ready` immediately before every launch path | **PASS** | Gate now loops (`d3c_production.py:360-369`). Worker + verification runs call it inside the real `TimedRunner.run` immediately before `super().run` (`:3837-3855`, with monitor setup before it); each audit seed calls it inside `_MonitoredAuditRunner.run` after monitor `sample`/`start` and immediately before `base_runner.run` (`:4227-4243`); manager LLM calls go through `timed_chat` which calls it before `chat(payload)` outside the timed interval (`:3755-3769`). The outer campaign/audit gates (`:4810`, `:4914`) remain. No other production launch site exists (`_default_audit_runner` wraps each seed; `run_production_audit` uses it when live). |
| Freeze marker re-read after blocking health check / preceding blocking setup | **PASS** | `wait_ready` order is `_wait_for_heartbeat_resume` → `check_health(require_armed=True)` → re-read marker; if marker present it loops, waits for resume, and performs a fresh health check (`:360-369`). Tests: `test_production_r7_dispatch_gate_freeze_resume_owner_loss_and_health` `FreezeDuringHealthGuard` asserts `calls == 2`, completion after clear, and one freeze/resume pair (`test_d3c_production.py:3839-3864`). Worker/audit monitor-start tests cover setup blocking. |
| In-flight work finishes | **PASS** | Gate is only immediately before launch; none inside the base runner/loop. New worker test freezes inside in-flight `worker-1` and proves it returns while verification waits (`:3944-4117`); audit test freezes inside in-flight `audit-0` and proves `audit-0` completes while `audit-1` waits (`:3867-3941`). |
| Fresh identity/health on resume; no marker-present launch; one launch per resumed dispatch | **PASS** | Loop re-runs health after resume and returns once; tests assert marker is absent at every launch entry (manager, worker, verification, audit seed), each entry occurs exactly once, and timestamps are after the corresponding clear (`:3867-3941`, `:3944-4117`). Existing health identity failure test remains. |
| Tests exercise worker, verification, consecutive audit seeds, manager call, freeze during health check, freeze during monitor.start, in-flight freeze | **PASS** | Worker + verification: real factory/`TimedRunner` test `:3944-4117` (worker freeze in `monitor.start` and in-flight worker; verification waits). Consecutive audit seeds: `:3867-3941` (first monitor start freeze + in-flight seed 0 freeze; seed 1 waits; two freeze/resume pairs). Manager: real `timed_chat` wired through fake `V2DiffManager` in `:3944-4117` with freeze before first call. Health check: gate test `:3839-3864`. |
| R16 m1: reconciliation positive tests with ancestor note / harness chain | **PASS** | Killed-root test now performs sealed positive reconciliations for an ancestor paper note (`HEAD~1`, distinct from spec tip) and a recorded harness supersession chain, asserting `loss_type`, `campaigns_done`, file creation and `T.verify_seal` (`:3655-3703`). Negative cases for wrong-from, gapped and bad-ancestry chains added at `:4443-4476`. Minor m2 notes ancestry test depth. |
| R16 m2: unconditional harness chain check + optional `harness_root` ancestry | **PASS** | `reconcile_attempt_root` now validates `pin_supersessions` unconditionally, then rejects a note/spec harness mismatch even when note harness equals spec but a chain starts elsewhere, and calls `S.effective_harness_commit(..., harness_root=...)` when `harness_root` is supplied (`:2391-2413`); `reconcile_production_attempt` and CLI accept `--harness-root` (`:2613-2630`, `:5250-5266`). |
| R16 m3: wrapper force-stop run-loop integration test; docstring/log wording; sticky force-stop documented | **PASS** | `_watch_driver` extracted (`tools/d3c_production_wrapper.py:352-387`); `test_wrapper_force_stop_run_loop_terminates_driver` starts a real subprocess driver, forces marker-write failure and marker-clear failure, runs `_watch_driver`, and asserts SIGTERM termination and `freeze_reason == force_stop_reason` (`test_d3c_production_wrapper.py:624-679`). `_activate_freeze` logs `freeze_new_dispatch` only when the marker write succeeds (`:222-236`), with test assertions before/after (`:621`, `:659-661`). Module docstring documents marker write/clear force-stop and sticky reason (`:8-24`). |
| Carried R15 minors: symlinked `allowed_top`; `T.seal` symlink guard; orphan progress temp / torn `SHA256SUMS` / unexpected entry tests; real `TimedRunner` wiring test; pre-`try` signal window moved; redundant `argv_file_pins` double hash removed | **PASS** | Reconciliation rejects any symlink at the attempt root and type-checks allowed dirs/files (`d3c_production.py:2440-2458`), with test `:4479-4512`; `T.seal` rejects symlinked/non-regular `SHA256SUMS` before writing (`d3c_tree.py:248-253`), with test `:3775-3784`; torn seal + orphan progress temp + unexpected entry are exercised in `:4479-4512`; real factory/`TimedRunner`/`timed_chat` wiring test `:3944-4117`; `out.mkdir` + signal-handler install moved adjacent immediately before `try` (`d3c_production.py:4694-4696`); `walk_production_paths` no longer re-hashes `argv_file_pins` (`:2947-2951`) because `_validate_argv_arguments` already verifies each file-kind argument by absolute path, existence and digest and refuses unreferenced pins (`:2811-2824`, `:2905-2908`). |
| Scope / diff check / pinned files / no hex literals | **PASS** | Exactly the five intended files; `git diff --check` clean; no 40/64-hex literal added; all other required paper pins, harness pins, smoke/runner/audit/watchdog/sender files unchanged by blob id. `d3c_tree.py` pin change is intentional and flagged above for downstream rebind. |

## Findings

### Blocking findings

None.

### Major findings

None. The R7 worker-dispatch freeze gap is closed for worker runs, verification runs, each audit
seed and manager calls at the single `_DispatchGate.wait_ready` choke point; all R16 minors listed
in the coordinator card are folded in.

### Minor findings (non-blocking)

**m1 — Dangling-symlink freeze marker busy-loops instead of failing closed cleanly.**
`_wait_for_heartbeat_resume` treats `marker.exists() or marker.is_symlink()` as frozen
(`d3c_production.py:324,328`), but `_read_freeze_marker_owner` maps a dangling symlink's
`FileNotFoundError` to `break` as if the marker had been cleared (`:329-332`). The new
`wait_ready` loop then re-reads the still-present symlink and repeats with no sleep
(`:360-369`), appending `heartbeat_freeze`/`heartbeat_resume` events indefinitely. My temp probe
observed ~20,000 events in 1 s with the thread staying alive until the symlink was removed.
Dispatch never launches while the symlink exists (fail-closed), and the wrapper only writes
regular markers via atomic `os.replace`, so this is a robustness edge rather than a launch
defect; a `marker.is_symlink()` check that raises `ProductionStop` would match the stated
"malformed marker fails closed" contract.

**m2 — Optional `harness_root` ancestry check has only a negative test through the wrong repository.**
The new ancestry case passes `harness_root=REPO` (the paper repository) with synthetic
`old_harness = "d" * 40` (`test_d3c_production.py:4470-4476`), so it passes because the commit is
absent from the paper repo rather than because a real harness-checkout non-ancestor was tested,
and there is no positive `harness_root` reconciliation test with a real ancestry chain. The code
path in `reconcile_attempt_root` mirrors `S.effective_harness_commit`, so this is test depth only.

**m3 — Fresh-health-on-resume and custom-factory wiring test depth.**
The freeze-during-health test is gate-level (`:3839-3864`); the worker/verification/manager and
audit path tests construct `_DispatchGate` with `release_guard=None`, so the fresh health/identity
call after resume is not exercised through those wiring tests. Also note a synthetic
`campaign_factory` built earlier via `build_production_campaign_factory(dispatch_gate=None)` would
not have launch-time gating enabled by the `campaign_factory.dispatch_gate = dispatch_gate`
attribute assignment at `d3c_production.py:4776-4780` because the nested `timed_chat`/
`TimedRunner.run` closures capture the constructor argument; the live path passes the gate at
construction time (`:4773-4775`), so production is unaffected. Worth keeping in mind for future
rehearsal harnesses.

**m4 — Release-checklist residuals outside the delta.**
`r1/c3/d3c_tree.py` is in `REQUIRED_PAPER_PINS`; its intentional hash change requires regenerating
the launch runtime/binding `paper_file_pins` and the writer's predeclaration import-map pins before
any launch (writer rebind pending). The full matched `r1/tests` suite against the
coordinator-named base was not run by this review; both candidate bases are stated in the header,
and writer's R7 receipts record that the base must still be agreed with the coordinator.

## Disposition

- **R7 worker-dispatch gap (freeze must gate every new dispatch at one choke point checked
  immediately before launch; in-flight work finishes):** **closed** — `_DispatchGate.wait_ready`
  loops marker → health → marker re-read; worker/verification (`TimedRunner.run`), each audit seed
  (`_MonitoredAuditRunner.run`) and manager LLM calls (`timed_chat`) all call it immediately before
  launch; tests cover every named path plus health-check, monitor-start and in-flight freezes.
- **R16 m1 (positive reconciliation tests):** **closed** — sealed positive ancestor-note and
  harness-chain reconciliations with seal verification; negative cases retained (m2 test depth).
- **R16 m2 (unconditional harness chain + optional ancestry):** **closed** — unconditional
  `pin_supersessions` validation and optional `harness_root` ancestry/effective-commit check.
- **R16 m3 (wrapper force-stop run-loop test / wording / sticky reason):** **closed** — extracted
  `_watch_driver` with real-subprocess integration test; docstring and logging updated; sticky
  force-stop documented.
- **Carried R15 minors:** **closed** — symlinked root entries rejected, `T.seal` symlink guard and
  test, torn seal / orphan progress temp / unexpected entry tests, real `TimedRunner` wiring test,
  pre-`try` signal window moved, redundant `argv_file_pins` double hash removed.
- Scope: exactly the five intended files; diff clean; no hex commit/digest literal added; all other
  pinned/smoke/runner/audit/watchdog/sender files byte-identical (`d3c_tree.py` pin change is the
  intended R16 m4 guard and needs downstream rebind).
- Focused lane: **82 passed, 0 skipped, 0 failed** in 213.16 s (exit 0); supplemental probes
  15 passed (`d3c_tree` + `d3c_audit`) and 70 passed / 1 skipped (`d3c_smoke`).

**Verdict: `ACCEPTED WITH MINORS`** — the dispatch-freeze requirement and all requested R16 minors
are implemented and independently verified; only non-blocking minors m1–m4 remain.
