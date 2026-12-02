# Independent re-review of the Paper C E2 route recovery fix (compute/20261202-05), round 2

Reviewer identity: a fresh independent reviewer (`e2-review-r2`) who did not write
this change. Task `compute/20261202-05` (E2 route recovery fix); branch under
review `compute-20261202-05-e2-recovery-fix`.

- Reviewed tip: `028819b723aea2861474a31bcc6bd567605542a2`
  (`compute/20261202-05: record full-suite count after the review fixes`).
- Parent: `4e7b5c310362ef673e2d3b0f0a46aa379debf979` (the reviewed R5 tip of
  `compute-20261202-02-e2-route-supervisor`).
- First review round: branch `compute-20261202-05-e2-recovery-fix-review` at
  `4faf8b6a3d84bb4b80cb92bf9dfcd1af9c6dbc9b`, **NOT ACCEPTED @ `75aee88c0`**
  (blocking B1; minors M1-M6). Read with
  `git show 4faf8b6a3:docs/r1/reports/e2_route_recovery_20261202/REVIEW_COMPUTE_20261202_05.md`.
- Fix commits after that review: `d6165a521` (source/tests), `57fb9621d` (record),
  `028819b72` (record count).
- Files reviewed: `paperC/src/paperc/e2_route.py`,
  `paperC/tests/test_e2_route.py`, `paperC/scripts/e2_route_watch.py`,
  `paperC/scripts/e2_route_supervisor.py`, the committed fix record
  `docs/r1/reports/e2_route_recovery_20261202/E2_ROUTE_RECOVERY_FIX_20261202.md`,
  the task card, and the hardening design
  `docs/r1/proposals/PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md`.
- **Verdict: ACCEPTED WITH MINORS. No blocking finding remains. B1 is fixed.**
  M1/M4/M5 are resolved; M2 is substantially but not completely closed; M3 is
  accepted for the label-free preflight as a conservative, design-conforming
  choice but is not stated in the fix record; M6 has residual record-staleness.

## Independence and method

I did not write or modify the code under review, and I did not touch the branch
under review, `main`, or any `coord/*` branch. I reviewed the complete diff
`4e7b5c310..028819b72` and the full current source, not only the last patch. I
ran only local unit tests, a local `git archive` parent-source comparison, and
in-process fake-clock probes; I made no manager, model, `/v1/models`, SSH,
scheduler, GPU, remote-job, audit, label or sealed-data access.

The reviewed diff is limited to three paths (`git diff --name-status`):
`paperC/src/paperc/e2_route.py` (M), `paperC/tests/test_e2_route.py` (M), and
the new fix record (A). The two operator scripts are unchanged from the parent
and were read as context.

## Commands and results

Run from the review worktree
`.worktrees/e2-fix-20261202-review-r2`:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 48 passed in 0.27s

PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests -q
# 410 passed, 4 failed, 10 skipped in 140.62s

git diff --check 4e7b5c310..028819b72
# exit 0

../../.venv/bin/python -m py_compile paperC/src/paperc/e2_route.py \
    paperC/scripts/e2_route_watch.py paperC/scripts/e2_route_supervisor.py
# exit 0
```

The four full-suite failures are the known environment/base failures in files
this diff does not touch, and they recurred exactly:

- `paperC/tests/test_eint_batches.py::test_modified_manifest_is_refused_before_opening_tokenizer`
  — `ModuleNotFoundError: No module named 'pyarrow'`.
- `paperC/tests/test_learners_p8.py::test_fqi_backs_up_delayed_reward_with_gamma_one`
  — `ModuleNotFoundError: No module named 'lightgbm'`.
- `paperC/tests/test_ope_p7.py::test_fqe_known_terminal_only_problem[lightgbm]`
  — same missing `lightgbm`.
- `paperC/tests/test_realloop_skeleton.py::test_special_files_are_refused_without_opening_them[socket]`
  — `OSError: AF_UNIX path too long` on this macOS pytest temp path.

No E2 test failed. The focused count, full-suite count, and the four failures
match the committed fix record exactly.

### Parent-source comparison

I extracted `4e7b5c310` into a throw-away directory with
`git archive 4e7b5c310 paperC/src paperC/scripts paperC/tests/test_e2_route.py`,
copied the reviewed test file over the parent test file, and ran the focused
suite. Result: **8 failed, 40 passed in 0.50s**. The eight failures are exactly:

- `test_hold_never_restarts_its_deadline`
- `test_final_window_still_revokes_a_protocol_change`
- `test_final_window_still_revokes_paper_b_demand`
- `test_restarting_supervisor_with_a_healthy_probe_holds`
- `test_restarting_supervisor_state_is_not_a_revocation`
- `test_supervisor_restarts_only_the_stale_local_leg`
- `test_supervisor_restarts_only_the_stale_remote_leg`
- `test_supervisor_deadline_blocks_a_late_healthy_sample`

`test_hold_survives_a_restarting_supervisor` **passes on the parent** (it is a
transient-recovery check, not the restarting/revoked distinction), exactly as
the corrected record now states. The record's 8/40 parent-failure claim is
accurate.

### Independent fake-clock probes

All probes were in-process against the reviewed module with a synthetic clock
and no network:

- **B1, protocol in the final window.** Failing probe; `attest` raises
  `ProtocolRouteError("proposer start identity changed")` at `t >= 16`.
  Result: rc 3 at `t = 16.0`, `revocation_kind = protocol`, reason
  `proposer start identity changed`. `attest` call times were
  `[0, 5, 10, 15, 16]`.
- **B1, Paper B/lease/dead-proposer/roster/affinity/load in the final window.**
  Each injected `RouteError` at `t >= 16` revoked at `t = 16.0` with
  `revocation_kind = resource` and the injected reason (`Paper B needs the
  slot`, `proposer GPU lease is not held`, `bound proposer is not running`,
  etc.), not the 20 s timeout reason.
- **B1, hold heartbeat.** Persistent failing probe: hold receipts at
  `t = 0, 5, 10, 15, 16, 17, 18, 19, 20`, with the constant
  `route_hold_started_monotonic_ns = 0`; final-window gaps were 1.0 s. The last
  receipt is the 20.0 `revoked` resource receipt.
- **Persistent loss.** Same probe: rc 3 at `t = 20.0`, reason
  `route recovery exceeded 20 s`, kind `resource`.
- **M3, effective clear window.** Failing probe until the route is healthy at:
  `t >= 10.0` → rc 0 (clears at 15.0); `t >= 10.5` → rc 3 at 20.0; `t >= 15.0`
  → rc 3 at 20.0. So the latest first-success that can clear is the second poll
  at ~10 s; a third-poll-only recovery is not probed a fourth time and STOPs at
  20 s.
- **M2, late ready with a slow all-healthy probe.** A failure at `t = 0`, a
  restart at `19.5 s`, a failed verification, then a successful `leg_status`
  whose local probe itself takes 0.3 s produces `state = ready` at
  `t = 20.7` with `deadline_s = 20`. The top-of-loop deadline check ran at
  `19.8` (before the blocking probe), and the all-healthy branch does not
  re-check the deadline after `leg_status`.
- **M2, persistent-loss deadline overshoot.** Re-running the committed
  `test_supervisor_revokes_after_the_bounded_window` scenario with its own
  `restart_delay_s = 5`, `check_interval_s = 5` parameters and instrumenting
  the clock gives rc 3 at `t = 28.1`, not 20. With the production defaults
  (restart 1 s, check 2 s, verify window ≤ 8 s) the same structure still lets
  the supervisor revoke roughly 2 s after its 20 s deadline. The committed test
  asserts only the state and the `20 s` reason, not the time.

## Findings

### B1 (was blocking) — resolved

The final slice after the third recovery poll is no longer a blind sleep.
`hold_and_recover` now sleeps in `min(1.0, remaining)` slices, emits a fresh
`HOLD` receipt each slice, and attests (`_attest_during_hold`) at the top of
every slice; it revokes immediately on `__revoked__`. This is the minimal shape
the first review asked for: it keeps the three designed recovery polls and the
20 s bound and adds no fourth probe.

The probes above confirm the required behavior in the previously blind interval:
a protocol change at 16 s is recorded as `protocol` at 16 s (not as a resource
20 s timeout), Paper B demand and lease/dead-proposer/roster/affinity/load
failures act at 16 s with their own reasons, and the hold heartbeat is refreshed
every second through 20 s. The regression tests
`test_final_window_still_revokes_a_protocol_change` and
`test_final_window_still_revokes_paper_b_demand` fail on the parent source and
pass on the tip, so they actually exercise the fix. **B1 is fixed.**

### M1 — resolved

In the healthy-forward-probe path, `run()` now recognises the dedicated
`"route supervisor is restarting"` and `"route supervisor state is stale"`
reasons and enters `hold_and_recover()` instead of revoking at once. The full
hold path then attests and re-probes within the same 20 s window. The new test
`test_restarting_supervisor_with_a_healthy_probe_holds` fails on the parent
(immediate revoke) and passes on the tip (hold, then ready on generation 1), so
it distinguishes the fix. A *sustained* `restarting` state still ends in a
resource STOP at the 20 s bound rather than an unbounded hold, which is the
intended bounded behavior.

Residual cosmetic note only: the M1 path enters `hold_and_recover()` with the
initial reason `forwarded probe failed` even though the forward probe had just
succeeded; the supervisor was the recoverable condition. This is misleading in
the hold receipt but not a correctness or admission issue.

### M2 — substantially addressed, residual minor

The two concrete first-review M2 scenarios are closed:

- a failure detected near 19 s can no longer publish `ready` after the restart
  verification because the restart branch re-checks the deadline before
  `publish(READY)` and revokes instead; and
- a healthy sample seen at the top of a later all-healthy iteration after 20 s
  is caught by the new top-of-loop deadline check before `leg_status`.

`test_supervisor_deadline_blocks_a_late_healthy_sample` fails on the parent and
passes on the tip, so that scenario is genuinely exercised.

The requirement "no ready after the 20 s supervisor deadline" is nevertheless
not absolute, and the record's wording ("a late healthy sample, or a
verification slice that overruns the deadline, cannot publish `ready`") is
overbroad:

1. **Late ready through a slow healthy probe.** The top-of-loop deadline check
   runs *before* the blocking `leg_status()` probes. If the iteration starts at
   19.8 s and the successful local probe returns at 20.1 s, the all-healthy
   branch publishes `READY` at 20.1 s without a post-probe deadline check. The
   first review explicitly suggested re-checking the deadline before `READY` in
   *both* branches; only the restart-verification branch does so. A real
   `check_model` probe can take up to its 3 s timeout, so this is a reachable
   corner, not only a synthetic clock artifact.
2. **Persistent-loss overshoot.** On a persistent failure the supervisor can
   exceed its own 20 s deadline before publishing `revoked` (instrumented
   committed test: 28.1 s with its 5 s delays; production defaults: about 2 s
   over). The restart-delay sleep and the post-verification
   `check_interval_s` sleep are not clamped to the remaining deadline, and
   `window = max(0.1, min(8.0, remaining))` still performs a verification slice
   when `remaining` is zero or negative.

This is **not a false-admission hole**: the watcher's independent 20 s hold is
the admission authority, and the watcher does not clear from supervisor state
alone (it needs two of its own successful forward probes and never probes in the
final window). A late supervisor `ready` cannot reopen a revoked watcher
receipt. It is a supervisor-contract/record-accuracy defect, so it is a minor,
not blocking. Suggested minimal follow-up: when `remaining <= 0`, publish
`revoked` immediately; clamp any sleep/verification slice to
`max(0.05, remaining)`; and re-check the deadline after `leg_status()` before
publishing `READY` in the all-healthy branch.

### M3 — accepted for the label-free preflight; record/preflight note must state it

The effective clear window is unchanged at about **10 s**, not 20 s. With the
designed three polls at 5 s, 10 s, 15 s and the two-consecutive-success rule, a
recovery first observed at the 10 s poll can pair with the 15 s poll and clear;
a recovery first observed at the 15 s poll has only one success, no fourth probe
runs, and the hold revokes at 20 s. The measured boundary above is exact:
healthy at 10.0 s clears; healthy at 10.5 s STOPs at 20.0 s.

I decide this **is acceptable for the label-free failure-injection preflight**,
not a required fix for this round, because:

- it preserves the reviewed design's explicit "at most three recovery poll
  rounds" and the 20 s window; a fourth probe would be a design change, not the
  minimal watcher fix;
- the code still **STOPs cleanly on persistent loss** — rc 3 at exactly 20.0 s,
  `resource`, `route recovery exceeded 20 s`, with `paper_b_clear: false`;
- the targeted-restart fix is aimed at a route ready well inside the first two
  polls (restart only the stale leg, 1 s default restart delay, bounded verify),
  so the observed brief-loss case has a realistic chance of clearing on the
  same generation; and
- a late recovery that misses the pair is conservatively treated as a resource
  STOP, which is safe and does not weaken "persistent loss ends the attempt".

This acceptance is conditional on the preflight record stating the ~10 s
effective clear window and on the preflight actually observing brief loss
recover by the second poll. A brief-loss run that only recovers after the second
poll will STOP; that STOP must not be presented as a pass, and the next step
would be an explicit design decision (for example a fourth probe) rather than a
silent signature. The committed fix record does **not** currently state this
consequence; it says only that the three-poll budget is kept.

### M4 — resolved

The first review's M4 objected that `test_hold_survives_a_restarting_supervisor`
does not exercise a sustained restart and passes on the parent, and that the
record falsely implied it failed on the parent. The current record now states
explicitly that this test still passes on the parent and that
`test_restarting_supervisor_with_a_healthy_probe_holds` is the distinguishing
test. I verified both: the transient test passes on `4e7b5c310`, and the new
healthy-probe test fails there. The record's parent-failure summary is now
accurate. M4 is resolved as a test-clarity/documentation issue.

### M5 — resolved

`test_supervisor_revokes_after_the_bounded_window` is a separate test again
(`paperC/tests/test_e2_route.py:474-509`), not the tail of the stale-remote
test. The stale-remote test now ends after its own spawn-order/ready
assertions, so a failure in those assertions cannot silently skip the
persistent-loss checks. M5 is resolved.

### M6 — partially resolved; residual minor

Fixed: the record's tip blob hashes are the reviewed tip's hashes
(`paperC/src/paperc/e2_route.py` =
`f7e015327c829265f8590d485ae8779e663ae6d6`, test file =
`06f7e97953c1fc6ab56f9e5efc1fa3ababb42137`), the 8/40 parent comparison is
exact, the 410/4/10 full-suite result is exact, and the false claim that the
transient restarting test fails on the parent has been removed.

Residual: the section heading `## Fix (commit 714548ce7)` still attributes the
current-tip blobs and the `d6165a521` changes (M1/M2, final-window tests,
deadline test) to `714548ce7`; at `714548ce7` the blobs were
`12584fb64...`/`13e4e9b6e...`, and the final-window/deadline behavior did not
exist there. The round-1 summary also says the first review returned
"non-blocking M1/M2/M4/M5", omitting M3 and M6. These are record-accuracy
minors; the substantive hashes and counts are correct.

## Other non-blocking observations (pre-existing, not introduced here)

- `HopSupervisor.leg_status()` catches every probe exception, including
  `ProtocolRouteError` from the local `/v1/models` probe, and turns it into a
  leg failure/restart. The watcher's own forward probe remains the protocol
  authority and classifies a live model change as `protocol` when it is up; if
  the watcher's forward path is down at the same time, a live model change
  observed only by the supervisor's leg probe could be recorded as a resource
  timeout. This is a pre-existing structure (the first review recorded the same
  observation), not introduced by this diff, and not blocking for this fix.
- A supervisor state `stopped` (the operator SIGTERM path) is a non-`REVOKED`,
  non-`READY` state and therefore maps to `"route supervisor is restarting"`;
  the watcher holds it for the 20 s bound rather than revoking at once. Safe
  (the hold closes), but not literally "immediate" for an intentional stop.
- The `run()` M1 path's first hold receipt reason is `forwarded probe failed`
  even though the forward probe was healthy; cosmetic only.

## Resolution summary

| Item | Status | Evidence |
| --- | --- | --- |
| B1: final-window attestation/heartbeat, immediate Paper B/lease/protocol, protocol kind | **Resolved** | Attest at 0/5/10/15/16 s; protocol at 16 s; Paper B/lease/dead at 16 s; hold receipts at 15/16/17/18/19/20 s; persistent STOP at 20.0 s |
| M1: restarting state with healthy probe | **Resolved** | Healthy-probe test fails on parent, holds/clears on tip; sustained restart still STOPs at the 20 s bound |
| M2: no ready after the 20 s supervisor deadline | **Partially resolved (minor)** | Top-of-loop and post-verify checks close the first-review cases; slow all-healthy probe can still publish READY at 20.7 s, and persistent-loss revoke can overshoot (28.1 s in the committed test's own timing) |
| M3: effective clear window / no fourth probe | **Accepted for the label-free preflight (documentation minor)** | Healthy at 10.0 s clears at 15.0 s; healthy at 10.5 s STOPs at 20.0 s; persistent loss STOPs cleanly at 20.0 s; record does not state the ~10 s effective window |
| M4: test clarity / parent-failure claim | **Resolved** | Transient test verified passing on parent; distinguishing healthy-probe test fails on parent; record corrected |
| M5: separate persistent-loss test | **Resolved** | `test_supervisor_revokes_after_the_bounded_window` restored as its own test |
| M6: record accuracy/hashes | **Mostly resolved (minor)** | Tip blobs/counts exact; stale `Fix (commit 714548ce7)` heading and incomplete round-1 M-list remain |

## Data handling

This review used only local source, tests and documentation. The fake-clock
probes were in-process and synthetic; the parent extraction used local
`git archive`. I did not access any remote host, GPU, scheduler, model endpoint,
manager call, sealed data, audit value or label value, and I did not modify the
branch under review or `main`.

## Preflight recommendation

The label-free failure-injection preflight **may proceed** on this tip. It must
demonstrate (a) brief loss recovers on the same generation and (b) persistent
loss STOPs cleanly at the 20 s bound, and the preflight note should record the
~10 s effective clear window and the two residual supervisor-deadline minors.
If the observed brief-loss case does not recover by the second recovery poll,
the run will STOP conservatively; do not treat that as a pass and do not sign
the reissue note without an explicit design decision on a fourth probe or an
equivalent late-clear mechanism.

FINAL VERDICT: ACCEPTED WITH MINORS
