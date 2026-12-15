# Independent review round 15 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `728a846ceb6a3e340e8eea084d545ce41b60903d`
- **Target tree:** `a312a0fb4075b511f3422514c0ebeb7430d982bc` (verified)
- **Parent:** `575d3036837558a128de63529154231bbd5226c6` (round R14 target; tree `cba323f3cf5a1d010d8b078ffb75b5533ee2b841`)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (code base `3ab5a3be`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r15` at
  `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/review-20261215-02-d3c-production-driver-r15`
  (started at `728a846ce`; this review adds only this document)
- **Review date:** 2026-12-15
- **Verdict:** **REVISE**
- **Reviewed inputs:** R14 review `D3C_PRODUCTION_DRIVER_REVIEW_R14_20261215.md`; coordinator card
  `tasks/local/20261215-02-d3c-production-driver.md` (15 Dec ~17:25 items 1–5); R7 draft
  `D3C_PREDECLARATION_DRAFT_20261215_R7.md` (in particular §3.3–3.4, §8.3–8.5, §9);
  writer/20261215-01 R7 report (18:06, item 2); full delta `575d30368..728a846ce`.
  **No production code was edited; no launch, lease, host, credential or protected path was touched.**

## Scope check

`git diff 575d30368..728a846ce --name-status` shows exactly the two permitted files:

- `r1/c3/d3c_production.py` (+211/−77)
- `r1/tests/test_d3c_production.py` (+384/−13)

`git diff --check` is clean. No 40/64-hex commit or digest literal was added by the diff. The
pinned/smoke/audit/watchdog/tools files are byte-identical to `575d30368`:
`r1/c3/d3c_runner.py`, `r1/c3/d3c_smoke.py`, `r1/c3/d3c_audit.py`,
`tools/d3c_production_wrapper.py`, `tools/d3c_proposer_heartbeat.py`,
`tools/d3c_proposer_release_watchdog.py`, `r1/tests/test_d3c_production_wrapper.py`,
`r1/tests/test_d3c_proposer_release_watchdog.py` (git blob ids equal).

## Files and SHA-256 at the target tip

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `53b46beac1269b410092ce884c51153364b92cc4d33194e0ee628d7adaab10e9` |
| `r1/tests/test_d3c_production.py` | `3f81e6a2fb84d09d75536277e31b714cfaa0d155a4e217e2a2fd71516e0aaecf` |
| `r1/c3/d3c_runner.py` (unchanged) | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/c3/d3c_smoke.py` (unchanged) | `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5` |
| `r1/c3/d3c_audit.py` (unchanged) | `dc7493f26c53187a95248d14e0afed90bf1f7004bfd86f18481498c5c479825e` |
| `tools/d3c_production_wrapper.py` (unchanged) | `edfded1dde47edb815d7cd6d01402789822a845b8c7edd70c272ee1fdbc6807d` |
| `tools/d3c_proposer_heartbeat.py` (unchanged) | `2a525c21009d3cbcef767ed7fdab7ee5ade1e1f0f7f5c38ea6ae5815670ac862` |
| `tools/d3c_proposer_release_watchdog.py` (unchanged) | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` |
| `r1/tests/test_d3c_production_wrapper.py` (unchanged) | `b00f7a8412c5ff992e3787491b1c59b9e99f0ae419258fd03c27e57008d64095` |
| `r1/tests/test_d3c_proposer_release_watchdog.py` (unchanged) | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |

## Focused test lane

Ran exactly the specified command in the clean review worktree:

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q \
-p no:cacheprovider -rs r1/tests/test_d3c_production.py \
r1/tests/test_d3c_production_wrapper.py r1/tests/test_d3c_proposer_release_watchdog.py
```

→ **75 passed, 0 skipped, 0 failed in 223.23 s (exit 0)**. The full matched `r1/tests` suite, host
Gate A and TASL-7 live checks were **not** run by this review.

## Verification table

| Requirement | Result | Evidence / notes |
|---|---|---|
| M1 heartbeat freeze + live `/health` gate every campaign/run | **PASS on inspection and driver/audit tests** | `_DispatchGate` (`d3c_production.py:343-355`) waits on the marker and calls `check_health(require_armed=True)`. Gated at the campaign loop (`:4749`), every harness worker run in `TimedRunner.run` (`:3785-3787`), every C6 audit run in `_MonitoredAuditRunner.run` (`:4172-4174`), wired through `_default_audit_runner` (`:4277-4291`), plus the pre-audit call (`:4853`). Release guard is attached at `:4710`. Driver-level test `test_production_r7_marker_freeze_mid_campaign_blocks_run_and_records_resume` creates the marker mid-campaign, proves the next run waits ≥0.2 s until cleared and records freeze/resume in `STOP.json`; `test_production_r7_audit_runner_calls_dispatch_gate_before_run` proves gate-before-run ordering. Minor test gap: the mid-campaign test uses an injected fake factory that calls `dispatch_gate.wait_ready()` itself, so the real `TimedRunner.run` wiring is verified by inspection rather than a live factory test (m3). |
| M2 target root bound to signed `launch_id_and_fresh_attempt_root`; unrelated roots rejected | **PASS for root binding; FAIL for signed-note commit semantics** | `reconcile_attempt_root` now requires the signed note/binding/spec digests, matches `root_path.resolve()` to `binding["launch_id_and_fresh_attempt_root"]` (`:2373-2390`), restricts top-level entries to attempt structure (`:2399-2410`), tolerates orphan progress temp files (`:2418`), and replaces a torn `SHA256SUMS`. Negative tests reject an unrelated root with `important.txt` before any write/seal (`test_d3c_production.py:3619-3635`). **However**, see major M2-R1: the added `note.paper_commit == spec.paper_commit` / `note.harness_commit == spec.harness_commit` checks (`:2370-2371`) contradict the launch path's ancestor/supersession semantics and reject legitimate signed notes. |
| M2 negative tests / avoid sealing unrelated files | **PARTIAL** | Unrelated-root negative test passes and leaves `important.txt` untouched. No test for the `allowed_top` rejection branch, orphan temp tolerance, torn `SHA256SUMS` replacement, or the CLI `reconcile_production_attempt`/`main --reconcile-root` path. `allowed_top` skips allowed names without rejecting a symlink (m1). |
| R14 m1 signal handlers installed immediately after root creation | **CLOSED** | `_install_driver_signal_handlers()` at `:4595`, immediately after `out.mkdir` (`:4594`) and before the prior-progress import loop (`:4636`), restored in `finally` (`:5187`). Tiny pre-`try` setup window (`:4595-4635`) remains (m4). |
| R14 m2 orphan progress temp / torn SHA256SUMS | **CLOSED in code (tests absent)** | Regex skip at `:2418`; `SHA256SUMS` in `allowed_top` so a torn seal is replaced by `T.seal`. Unjournaled sealed pair beyond the verified prefix is still refused. Partial terminal files still fail closed with no tool path; document operator handling (m2). |
| R14 m3 wrapper-gone-while-frozen liveness | **CLOSED in driver** | `_read_freeze_marker_owner`/`_process_alive` (`:292-318`); `_wait_for_heartbeat_resume` raises `StructuredDriverLoss(SIGNAL_LOSS_TYPE, ... wrapper_gone_during_freeze)` when the marker's wrapper PID is dead (`:321-341`), so the driver seals a STOP and releases its lease instead of waiting forever. Wrapper clear-failure liveness remains (major M1-R1). |
| R14 m4 real two-STOP escalation gate end-to-end test | **CLOSED** | `test_production_r7_real_two_stop_escalation_gate_end_to_end` creates two real sealed STOP attempts, binds them in real `prior-attempts.json`, proves attempt 3 without escalation is refused before root creation, and with a bound escalation record dispatches the failed campaign and records the escalation digest. No monkeypatch of `_validate_prior_attempts_data`. |
| R14 m5 driver freeze/resume + dispatch-time health failure tests | **PARTIAL** | Freeze/resume driver test and `_DispatchGate` health guard failure test added (`test_d3c_production.py:3725-3776`). Health failure is unit-level only; no sealed driver-path test that an armed `/health` identity/count mismatch at dispatch stops and seals the STOP (m3). |
| R14 m6 private-token exclusion / remote TASL-7 paths | **CLOSED** | `walk_production_paths` now calls `_validate_argv_arguments` before the `argv_file_pins` hash loop (`:2886-2906`), and the test proves a private-token pin is rejected without `_sha_file` ever seeing the token path. Remote TASL-7 path test uses a matching attestation with a locally absent remote directory and accepts it (not local-checked), closing the R6 §8.3 test gap. |
| Scope / no hard-coded commits / pinned files / diff check | **PASS** | Exactly two files changed; all pinned/tool/test files unchanged; no hex literal added; `diff --check` clean; compile/import exercised by the passing test lane. |

## Findings

### Major findings (blocking acceptance)

**M2-R1 — Operator reconciliation rejects legitimate signed production notes because it requires
`note.paper_commit == spec.paper_commit` and `note.harness_commit == spec.harness_commit`.**

`reconcile_attempt_root` (`r1/c3/d3c_production.py:2368-2371`) added:

```python
if note.get("launch_spec_sha256") not in {"<pin>", launch_spec_sha256} or \
        note.get("paper_commit") != spec.paper_commit or \
        note.get("harness_commit") != spec.harness_commit:
    raise ProductionStop("the reconciliation note does not bind this launch spec or its commits")
```

This is inconsistent with the production launch path that the same note/binding/spec must pass:

- `validate_production_launch` accepts an ancestor `note.paper_commit`:
  `S._git_ancestor(note["paper_commit"], spec.paper_commit)` (`:2594`).
- `_validate_production_matched_suite` explicitly binds `receipt["base_commit"] ==
  note["paper_commit"]` and `receipt["tip_commit"] == spec.paper_commit` (`:1703-1704`). R7 §9.1
  discusses choosing the matched-suite base (an ancestor, e.g. `97417f5e` or `25c9355c`) against the
  integrated launch tip; the smoke authorization/addendum use the same model (signed note retains
  the base `paper_commit`, addendum binds the later launch commit).
- The harness commit is resolved through `S.effective_harness_commit(note, binding, ...)` using
  `pin_supersessions` (`:2596`), so a signed note's `harness_commit` may legitimately differ from
  `spec.harness_commit` as well.

Independent probe (clean worktree, temp directory): a synthetic world with the signed note's
`paper_commit` set to `HEAD~1` and the matched-suite receipt `base_commit` set to `HEAD~1`
(consistent with `tip_commit == spec.paper_commit == HEAD`) **passed**
`validate_production_launch` (`PASS` on all four keys), and then `reconcile_attempt_root` on the
declared attempt root **refused** with:

```
SmokeStop: the reconciliation note does not bind this launch spec or its commits
```

Effect: in the normal signed-note flow (note signed at the matched-suite base, launch spec at the
integrated tip), the operator kill -9 / reboot reconciliation tool required by F1 and coordinator
card item 1 would refuse every legitimate attempt. This is a functional regression introduced by
the M2 fix, not merely a test gap.

Recommendation: mirror `validate_production_launch` semantics in `reconcile_attempt_root`:
`S._git_ancestor(note["paper_commit"], spec.paper_commit)`, `S.effective_harness_commit(note,
binding, harness_root=...) == spec.harness_commit`, plus the existing `spec.notes` declaration
check; and add positive/negative tests where the note's base commit differs from the launch spec
tip and where a harness supersession applies.

**M1-R1 (carried R7 gap, already reported by writer/20261215-01 R7 report item 2) — Wrapper
freeze-marker write and clear failures still defeat freeze/liveness; `tools/` is unchanged.**

The delta correctly moves driver-side checks, but `tools/d3c_production_wrapper.py` is unchanged
(`edfded1d…`) and still has both failure modes under R7 §8.3 ("If the marker cannot be written or
read reliably, hold dispatch and escalate") and coordinator card item 2:

- `_write_freeze_marker` catches `OSError`, logs `freeze_marker_write_failed`, and returns
  (`tools/d3c_production_wrapper.py:166-190`); `_activate_freeze` still sets `freeze_active = True`
  and logs `freeze_new_dispatch` (`:197-217`). No marker exists, so the driver's
  `_wait_for_heartbeat_resume` sees nothing and proceeds; a fresh armed `/health` also passes, so
  new dispatches occur while the wrapper says dispatch is frozen.
- `_clear_freeze_marker` catches `OSError` (`:192-203`); `_clear_freeze` still sets
  `freeze_active = False` (`:207-217`). The marker remains on disk with a live wrapper PID, so the
  driver's wait loop (`d3c_production.py:321-341`) keeps waiting indefinitely (holding the lease),
  since `_process_alive(wrapper_pid)` stays true and no escalation occurs.

Independent probe (read-only, temp directory, existing wrapper class): monkeypatching `os.replace`
to raise during `_activate_freeze("HEARTBEAT_FAILED ...")` gave `freeze_active=True`,
`marker_exists=False`; `PX._wait_for_heartbeat_resume(out, events)` returned immediately with
`events == []`. A second probe (failing `Path.unlink` on clear) left `freeze_active=False`,
`marker_still_exists=True`, with the wrapper alive.

This is not introduced by this two-file delta (scope required tools unchanged), but it remains an
open R7 requirement and an unresolved item Local was asked to close in the writer R7 report, so it
must not be accepted silently. Recommendation: a persistent/retried marker write with a
driver-visible hold on write failure (or a marker/health signal the driver can confirm), and
escalation/STOP (or a bounded wait) on clear failure; add wrapper tests for both failed write and
failed clear.

### Minor findings (non-blocking)

**m1 — `allowed_top` skips allowed root entries without checking their type/symlink status; a
symlinked `SHA256SUMS` is followed by `T.seal`.**
In `reconcile_attempt_root` (`d3c_production.py:2399-2410`), `if name in allowed_top: continue`
does not verify whether the entry is a regular file/directory or a symlink. `T.seal` writes
`(root_path / sums_name).write_text(...)`, which follows a symlinked `SHA256SUMS` and would overwrite
its target outside the attempt root. The previous code refused `SHA256SUMS` existence/symlink
outright. Recommend rejecting symlinked allowed entries and validating expected directory/file
types (and optionally distinguishing a torn seal from a complete pre-existing seal).

**m2 — Reconciliation edge behavior added without tests; partial terminal remains un-reconcilable.**
The new code paths for orphan progress temp tolerance (`:2418`), torn `SHA256SUMS` replacement, and
the `allowed_top` unexpected-entry refusal have no tests. `reconcile_production_attempt` and the
`main --reconcile-root` argument gate (`:2563-2580`, `:5195-5207`) are not exercised by the test
lane (tests call `reconcile_attempt_root` directly with preloaded note/binding/spec). A partially
written `STOP.json`/`production-summary.json` still fails closed with no tool path; document the
operator handling as R14 m2 requested.

**m3 — Dispatch-time health failure and real runner wiring are only unit-tested.**
`test_production_r7_dispatch_gate_freeze_resume_owner_loss_and_health` verifies a FailingGuard
raises through `_DispatchGate.wait_ready()` (`test_d3c_production.py:3764-3776`), but there is no
sealed-driver test that an armed `/health` identity/count mismatch at dispatch stops the run and
writes `STOP.json`. Likewise, the mid-campaign marker test uses an injected fake factory that calls
`dispatch_gate.wait_ready()` itself; the real `TimedRunner.run` gate call (`:3785-3787`) and the
per-audit-seed invocation of `_MonitoredAuditRunner.run` (`:4172-4174`, via `HarnessTreeRunner` at
`d3c_audit.py:395-403`) are verified by inspection and a unit test, not a direct factory test.

**m4 — Tiny pre-`try` signal window remains.**
Signal handlers are installed at `d3c_production.py:4595`, before the `try:` at `:4635`. The
intervening ~40 lines are in-memory setup, so the R14 m1 requirement is met for the imported
progress loop (`:4636`), but a signal or exception in `:4595-4635` would still exit without sealing
or restoring handlers. Wrapping the installation and setup in the try/finally (or moving the try
above installation) would close the last window.

**m5 — Carried R13/R6 §8.3 minors unchanged.**
Complete-vector/extra-positional token enforcement, per-flag placeholder mapping, and audit
`errors`/`run_id` strictness remain as carried from R14 m6 (outside this two-file delta).
`walk_production_paths` now hashes each `argv_file_pins` file twice when validation succeeds
(`_validate_argv_arguments` at `:2886` and the pin loop at `:2907`); harmless but redundant.

## Disposition

- **M1 (heartbeat freeze + live `/health` per campaign/run):** **closed** in driver code and
  driver/audit tests (`_DispatchGate` wired into campaign loop, `TimedRunner.run`,
  `_MonitoredAuditRunner.run`; driver-level mid-campaign freeze/resume test passes). Minor test
  coverage gaps remain (m3).
- **M2 (signed-root reconciliation):** root binding, unrelated-root refusal and negative tests
  **closed**, but the new signed-note commit equality check **fails** for valid production notes
  whose `paper_commit` is the matched-suite base / whose harness commit is superseded — **major
  regression M2-R1**, probe-confirmed.
- **R14 minors:** m1, m2, m3, m4, m6 closed (m2/m3 with test gaps noted); wrapper marker
  write/clear failure remains a carried R7 gap (M1-R1, writer-reported).
- Focused lane: **75 passed, 0 skipped, 0 failed** in 223.23 s.

**Verdict: `REVISE`** — fix M2-R1 (align reconciliation commit/harness checks with
`validate_production_launch` semantics and add base≠tip/supersession tests); close or explicitly
route the wrapper marker write/clear failure (M1-R1). Minor items m1–m5 are non-blocking but
should be addressed or carried with disposition.
