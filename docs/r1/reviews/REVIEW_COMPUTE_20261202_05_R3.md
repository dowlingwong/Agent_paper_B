# Independent review of the Paper C E2 route recovery fix (compute/20261202-05), round 3

Reviewer identity: a fresh independent reviewer (`e2-review-r3`) who did not write this change.
Task `compute/20261202-05` (E2 route recovery fix). This round reviews the delta added after the
round-2 ACCEPTED WITH MINORS verdict; it also checks that the delta does not invalidate the earlier fix.

- **Fix branch under review:** `compute-20261202-05-e2-recovery-fix`
- **Reviewed tip:** `b5a9634158cfd0841cb0dc702685db85be57a61c`
  (`compute/20261202-05: record preflight round 2 and the live reverse-hop fix (5047f1ed5)`)
- **Delta:** `028819b72..b5a963415`
  - `5047f1ed5` — `paperC/src/paperc/e2_route.py` and `paperC/tests/test_e2_route.py`
  - `b5a963415` — `docs/r1/reports/e2_route_recovery_20261202/E2_ROUTE_RECOVERY_FIX_20261202.md`
- **Immediate parent:** `028819b72` (already accepted at R2). Round-2 review:
  `compute-20261202-05-e2-recovery-fix-review-r2` @ `ab7e95180`, **ACCEPTED WITH MINORS @ `028819b72`**.
- **Review worktree/branch:** `.worktrees/e2-review-r3` on
  `compute-20261202-05-e2-recovery-fix-review-r3`; the fix branch was not modified.

**Scope.** The new `local_restart_grace_until` logic, the new test, the record update, and the
interaction with the earlier watcher/supervisor fixes. The review used only local source, local tests,
and in-process fake-clock probes. It accessed no label value, audit value, sealed data, model endpoint,
scheduler, GPU, or remote host.

## Verdict

**VERDICT: NOT ACCEPTED**

One blocking finding (B1): the new grace is too short to be consulted in the failure path it is meant
to fix, so the round-2 failure (a live reverse `-R` hop torn down after a local `-L` restart) is not
addressed. The new test passes on the immediate parent and does not exercise the grace branch.

## Commands and exact results

Run from `.worktrees/e2-fix-20261202` (fix tip):

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 49 passed in 0.35s
```

Full suite on the same tip:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests -q
# 4 failed, 411 passed, 10 skipped in 139.45s
```

The four failures are the known environment/base failures in files this delta does not touch:
`test_eint_batches.py::test_modified_manifest_is_refused_before_opening_tokenizer`,
`test_learners_p8.py::test_fqi_backs_up_delayed_reward_with_gamma_one`,
`test_ope_p7.py::test_fqe_known_terminal_only_problem[lightgbm]`, and
`test_realloop_skeleton.py::test_special_files_are_refused_without_opening_them[socket]`
(`AF_UNIX path too long`). No E2 test failed.

Parent-source comparisons (the same test file copied over the parent source):

```sh
# immediate parent 028819b72
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 49 passed in 0.23s

# older base 4e7b5c310
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 9 failed, 40 passed in 0.38s
```

`git diff --check 028819b72..b5a963415` exit 0; `py_compile` of the changed source and test files
exit 0.

## Findings

### B1 (blocking) — the grace is not active at the post-restart remote-restart decision

`HopSupervisor.restart_target()` suppresses a remote restart only while
`self.monotonic() < self.local_restart_grace_until` (`paperC/src/paperc/e2_route.py:723`). The grace is
set after a local restart to `now + max(4.0, settle_s + check_interval_s)` (`:793-796`). With the
production defaults used by `paperC/scripts/e2_route_supervisor.py` (`restart_delay_s=1`,
`check_interval_s=2`, `settle_s=2`, `verify_attempts=3`, `deadline_s=20`; the preflight start script
passes `--restart-delay 1 --check-interval 2 --deadline 20` and leaves `settle` at 2), the grace is
**4 s**.

Immediately after restarting the local leg, `run()` calls
`verify_with_retry(deadline_s=window)` with `window = max(0.1, min(8.0, remaining))` (`:797-799`).
That retries both probes for up to 8 s. Only when it returns false does the loop sleep
`check_interval_s` (2 s) and reach `leg_status()`/`restart_target()` again. The first post-restart
`restart_target()` call is therefore about **10–11 s after the local restart**. The grace expired at
about 5 s (absolute clock), roughly 6 s before that decision. A live-but-failing reverse hop is
therefore restarted exactly as at `028819b72`.

Consequently, the branch that the fix relies on is reachable only in a different case: the route
becomes ready immediately after the local restart (so `verify_with_retry` returns true and
`restart_target` is not called), and then the reverse probe fails within the following 4 s. That is
not the observed round-2 path ("the reverse probe fails while the restored local listener comes
back"; the failure persists through the first verification slice and into the next restart decision).

Evidence with production parameters, in-process fake clock (no network):

- local forward fails once, then the local listener returns; remote probe keeps failing;
- `restart_target` calls:
  - `t=0.0, {local: False, remote: False}, grace_until=0.0 -> ["local"]`
  - `t=11.0, {local: True, remote: False}, grace_until=5.0 -> ["remote"]` (grace expired)
- spawn order: `local, remote, local, remote` — the live reverse hop is torn down.

A direct probe of the predicate in isolation shows the logic itself is correct: an alive remote inside
the grace returns `[]`, an alive remote after the grace returns `["remote"]`, and a dead remote inside
the grace returns `["remote"]`. The defect is the **duration/placement**, not the predicate.

The new test does not catch this because its reverse probe fails only twice, and both failures are
consumed inside the pre-existing `verify_with_retry`. A strengthened variant of the same test with the
reverse probe failing five times fails on this tip:

```text
assert ['local', 'remote', 'local', 'remote'] == ['local', 'remote', 'local']
```

Suggested direction: make the grace cover the post-restart verification slice plus the settle/check
interval (at least ~10 s at the production defaults), or gate the reverse restart on a stable local
probe/elapsed time that includes that slice, or reorder the restart decision so a live reverse hop is
not restarted while the local hop was recently restarted. Any longer grace must still leave enough of
the 20 s window to rebind, and must keep the existing escape hatch for a reverse child that has exited.

### M1 (minor) — the new test does not exercise the new branch

`test_local_restart_does_not_tear_down_a_live_reverse_hop` passes on the **immediate parent**
`028819b72` (49 passed, same test file) and on the fix tip (49 passed). It fails on the older base
`4e7b5c310` (9 failed/40 passed) only because that base restarted both hops; on the immediate parent the
targeted-restart behavior already exists. Its two reverse failures are consumed by
`verify_with_retry`; `restart_target` is called only once, at `t=0`, with `local=False`, so the grace
predicate is never evaluated. The test's own `assert state["remote_failures"] == 2` confirms it is a
retry-path test, not a grace test.

A test that actually exercises the fix should let the reverse probe fail past the first verification
slice and assert that the next `restart_target` returns `[]`, or unit-test `restart_target` directly
with a synthetic `local_restart_grace_until`. As a concrete check, changing the test's failure count
from 2 to 5 (and the expected count) makes it fail on the current tip with the remote in the spawn
order, which is the B1 behavior.

### M2 (minor) — the record overstates the fix and its test evidence

The record says `restart_target` "does not restart it; the loop retries the remote probe". The retry is
the pre-existing `verify_with_retry`; the grace only gates the next restart decision after that retry.
The record also presents the new test as one that "exercises a fixed path". The 9/40 comparison against
`4e7b5c310` is numerically accurate, but it does not isolate the new test: the test fails there for the
older both-hop behavior, and passes on the immediate parent `028819b72`. It is not a regression test
for `local_restart_grace_until`.

### M3 (minor) — the full-suite count in the record is stale

The record says "Full `paperC/tests` suite after the review fixes: **410 passed, 4 failed, 10
skipped**." With the new test (49 focused tests, up from 48) the full suite is **411 passed, 4 failed,
10 skipped**. The four failures match; the pass count needs updating.

### M4 (minor) — the record does not give the new code blob

The main fix section still cites `paperC/src/paperc/e2_route.py` blob
`f7e015327c829265f8590d485ae8779e663ae6d6`, which is the `028819b72` blob. The tip blob is
`70aa186110a86f68d4fd40ecaaf250eb685dcfa4`. The new section gives the test blob
`29f944d849d37bdcabea3f20ab3724150556cf03` but not the new code blob. Record-accuracy residual (the
same family as R2 M6).

### N1 (nit) — grace constant can exceed the deadline for a caller with a large check interval

`max(4.0, settle_s + check_interval_s)` grows with `check_interval_s`. A caller whose
`settle_s + check_interval_s` exceeds 20 s would set a grace longer than the deadline, so a
live-but-failed reverse child would not be restarted before revocation. The production defaults (2 s) do not trigger
this; it is a robustness note for future parameter changes, not a current defect.

### N2 (nit) — the R2 M2 persistent-loss overshoot remains

The new post-`leg_status()` deadline check closes R2 M2's "slow all-healthy probe can publish `ready`
late" residual: `paperC/src/paperc/e2_route.py:765-771` now re-checks the absolute deadline before the
all-healthy branch. The other R2 M2 residual — sleeps and the verification slice are not clamped to
the remaining deadline, so a persistent-loss `revoked` can be published a little after 20 s — remains.
It is pre-existing, not introduced by this delta, and not blocking; the watcher's independent 20 s hold
is the admission authority. The record's narrower claim that "slow probes cannot publish a late
`ready`" is accurate for the all-healthy branch.

## Earlier fix preserved (delta does not invalidate it)

- **Watcher untouched.** `RouteWatcher` is not in the delta. The three recovery polls at 5 s, the
  one-second final-window attests/heartbeats, the immediate Paper B/lease/protocol revocations, and the
  20 s watcher hold are unchanged; the tests covering them still pass.
- **20 s window unchanged.** `deadline_s` remains 20 and the new check only causes an earlier/at-deadline
  revocation, never a later one. No widening.
- **Persistent loss still ends the attempt.** There is no new clearing path; the supervisor still
  publishes `revoked` with the resource reason when the deadline is reached.
- **A dead reverse child is still restarted.** `restart_target` checks `alive("remote")`; an exited
  child bypasses the grace (`:723`), confirmed by a direct probe.
- **No late `ready`.** The new post-`leg_status()` check covers the slow-probe corner; the restart
  branch's existing check remains.
- **No tight spin.** When `restart_target` returns `[]`, the loop still sleeps `restart_delay_s`,
  runs `verify_with_retry` (which sleeps between attempts), and sleeps `check_interval_s`; there is no
  path that returns to `restart_target` without a sleep.
- **No label values.** The delta adds no print and reads no label; the record uses metadata only
  (pids, paths, hashes, fixture sizes).

## What the next preflight must still prove

The unit should not proceed to the next label-free preflight until B1 is corrected. When it is, the
preflight must show, on the bound inert route:

1. **Brief loss recovers on the same generation with the reverse hop untouched.** Kill only the Mac
   `-L` hop; the watcher must hold and then clear on the same `route_generation`; the remote `-R` pid
   must be unchanged across the recovery, and the supervisor's spawn order/trace must show a local
   restart only. This is the observation the current fix is meant to produce and does not yet
   guarantee.
2. **Persistent loss STOPs cleanly at the 20 s bound.** The watcher closes admission with a resource
   reason, no late `ready`, and no admission after the bound.
3. **The R2 M3 condition remains stated.** The ~10 s effective watcher clear window must be recorded in
   the preflight note; a late-recovery STOP must not be presented as a pass.
4. **Immediate revocations still hold.** Paper B demand, lease loss, proposer identity change, and a
   protocol change during a hold must still revoke with no grace.

A preflight run on the current tip is expected to reproduce the round-2 remote teardown for a brief
loss whose reverse probe outlasts the first verification slice; it should not be treated as evidence
that the fix works.

## Data handling

This review used only local source, tests, commit data, and documentation. The fake-clock probes were
in-process and synthetic; the parent comparisons used local git worktrees. No remote host, GPU,
scheduler, model endpoint, manager call, sealed data, audit value, or label value was accessed. The fix
branch, `main`, and the `coord/*` branches were not modified.
