# Independent review of the Paper C E2 route recovery fix (compute/20261202-05), round 4

Reviewer identity: a fresh independent reviewer (`e2-review-r4`) who did not write this change.
Task `compute/20261202-05` (E2 route recovery fix). This round reviews the delta added after the
round-3 NOT ACCEPTED verdict and re-verifies the round-3 blocking finding from the implementation and
tests, not from the record.

- **Fix branch under review:** `compute-20261202-05-e2-recovery-fix`
- **Reviewed tip:** `a54df696d27338700318e869823ee171fc8cdfc8`
  (`compute/20261202-05: record the R3 B1 fix, strengthened tests and 412/4/10 full suite`)
- **Delta:** `b5a963415..a54df696d`
  - `0091ddda5` — `paperC/src/paperc/e2_route.py` and `paperC/tests/test_e2_route.py`
  - `a54df696d` — `docs/r1/reports/e2_route_recovery_20261202/E2_ROUTE_RECOVERY_FIX_20261202.md`
- **Immediate parent:** `028819b72` (already accepted at R2).
- **Round-3 review:** `compute-20261202-05-e2-recovery-fix-review-r3` @ `3aa542b9`, **NOT ACCEPTED @
  `b5a963415`**, B1: the 4 s grace expired before the first post-restart `restart_target()`.
- **Base of the branch:** `4e7b5c310` on `origin/main` `d15d8306c`.
- **Review worktree/branch:** `.worktrees/e2-review-r4` on
  `compute-20261202-05-e2-recovery-fix-review-r4`; the fix branch was not modified. Its tip is the same
  `a54df696d`.

**Scope.** The `local_restart_grace_until` implementation, the strengthened end-to-end test and the new
predicate test, the record update, and the interaction with the earlier watcher/supervisor fixes. The
review used only local source, local tests, in-process fake-clock probes, and local archives of the
parent/base commits. It accessed no label value, audit value, sealed data, model endpoint, scheduler,
GPU, manager call, or remote host.

## Verdict

**VERDICT: ACCEPTED WITH MINORS**

R3's B1 is fixed on the measured production-default path: the grace is now
`window + settle_s + check_interval_s` (12 s at the production defaults) and the first post-restart
`restart_target()` is at ~11 s with a live reverse child held (`[]`), instead of the 4 s grace expiring
first. The strengthened end-to-end test exercises the branch (five reverse-probe failures), fails on the
immediate parent `028819b72`, and passes on the tip. An exited reverse child is still restarted, and the
20 s deadline / persistent-loss revocation is not weakened (persistent loss revokes at the same fake-clock
time on the tip and the parent).

No blocking finding. M1 is a residual latency-sensitivity risk in the grace margin (the decision path
also includes the `check_identity()` ssh probe and leg-probe time, which the 2 s `settle_s` term does not
bound); it does not reproduce with the fast probes used by the test and the measured production path, but
the next label-free preflight should confirm the real decision time. M2–M4 are record-accuracy residuals.

## B1 re-verification (independent)

`HopSupervisor.restart_target()` holds a live reverse child only while
`self.monotonic() < self.local_restart_grace_until`; an exited child bypasses the grace and is restarted
(`paperC/src/paperc/e2_route.py:709-727`). The grace is now set after the local restart to
`window + settle_s + check_interval_s`, capped to `remaining - max(1.0, check_interval_s)` so it does not
consume the rest of the 20 s window (`:793-806`).

An independent fake-clock probe with the production defaults (`restart_delay_s=1`, `check_interval_s=2`,
`settle_s=2`, `deadline_s=20`), a local forward that goes stale once, and a live reverse child whose probe
fails past the first verification slice:

```text
TIP a54df696d
  restart_target t=0.000  status={'local': False, 'remote': False} -> ['local']
  restart_target t=11.000 status={'local': True,  'remote': False}
               grace_until=13.0 alive_remote=True -> []          # live reverse held
  spawned = ['local', 'remote', 'local']; state = ready

PARENT 028819b72 (same probe)
  restart_target t=11.000 status={'local': True,  'remote': False} -> ['remote']
  spawned = ['local', 'remote', 'local', 'remote']                # R3 B1 behavior
```

The direct predicate is correct: an alive remote inside the grace returns `[]`, an alive remote after
the grace returns `["remote"]`, and a dead/exited remote inside the grace returns `["remote"]` (the new
`test_restart_target_holds_a_live_reverse_hop_only_inside_the_grace` passes on the tip and fails on
`028819b72`).

Persistent-loss probe (remote probe keeps failing after the local restart, same fake clock):

```text
TIP    a54df696d: rc=3, revoked at t=22.0, reason 'route did not recover within 20 s',
                  spawned ['local', 'remote', 'local']
PARENT 028819b72: rc=3, revoked at t=22.0, reason 'route did not recover within 20 s',
                  spawned ['local', 'remote', 'local', 'remote']
```

The revocation time is unchanged and the tip does not restart the live reverse child in that path; the
post-`leg_status()` and post-`verify_with_retry()` deadline checks are unchanged in the delta, so a slow
sample still cannot publish `ready` after the bound.

## Commands and exact results

Run from `.worktrees/e2-review-r4` on the fix tip:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 50 passed in 0.24s
```

The two new/changed tests on the tip:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q \
  -k "local_restart_does_not_tear_down_a_live_reverse_hop or restart_target_holds_a_live_reverse_hop_only_inside_the_grace" -v
# 2 passed, 48 deselected in 0.03s
```

Full `paperC/tests` suite on the tip:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests -q
# 4 failed, 412 passed, 10 skipped in 137.93s
```

The four failures are exactly the known environment/base failures in files this delta does not touch:
`test_eint_batches.py::test_modified_manifest_is_refused_before_opening_tokenizer`,
`test_learners_p8.py::test_fqi_backs_up_delayed_reward_with_gamma_one`,
`test_ope_p7.py::test_fqe_known_terminal_only_problem[lightgbm]`, and
`test_realloop_skeleton.py::test_special_files_are_refused_without_opening_them[socket]`
(`AF_UNIX path too long`). No new failure, and no E2 test failed.

Parent/base comparisons (the current 50-test file copied over the parent/base source in scratch archives):

```sh
# immediate parent 028819b72
PYTHONPATH=paperC/src .../python -m pytest paperC/tests/test_e2_route.py -q
# 2 failed, 48 passed in 0.20s
#   test_local_restart_does_not_tear_down_a_live_reverse_hop
#     AssertionError: assert ['local', 'remote', 'local', 'remote'] == ['local', 'remote', 'local']
#   test_restart_target_holds_a_live_reverse_hop_only_inside_the_grace
#     AssertionError: assert ['remote'] == []

# older base 4e7b5c310
PYTHONPATH=paperC/src .../python -m pytest paperC/tests/test_e2_route.py -q
# 10 failed, 40 passed in 0.35s
```

`git diff --check 4e7b5c310..a54df696d` exit 0; `git diff --check b5a963415..a54df696d` exit 0;
`git diff --check 028819b72..a54df696d` exit 0. `py_compile` of `paperC/src/paperc/e2_route.py` and
`paperC/tests/test_e2_route.py` exit 0.

Blob identities: code `97f0a441ef760e25cdde9269dbe13a416722b99b`, test
`f622b486ff5e6508931567c415610e999dfc3e28`.

## Findings

### M1 (minor, residual latency sensitivity) — the 2 s `settle_s` margin does not bound the decision path

The grace is `window + settle_s + check_interval_s`, i.e. it exceeds the next decision at
`window + check_interval_s + probes` by exactly `settle_s` (2 s at the production defaults). The
post-restart decision path also includes one `check_identity()` call (an ssh probe with a 15 s budget when
`--identity` is used) and the two leg probes (`PROBE_TIMEOUT_S=3.0` for the local probe; the remote probe
is an `ssh`/remote `urllib` call with a 3 s remote timeout and a 10 s ssh budget). `settle_s` is not a
bound on those probes, so a slow probe can still place the first post-restart `restart_target()` after
`grace_until`.

Independent failing probe (production defaults, no identity probe; the remote probe is fast while the
route is healthy and takes 3.0 s only while the broken channel is being restored, matching the remote
probe's own 3 s `urllib` timeout; the restored listener is usable at t=12 s, and the live reverse child is
never killed):

```text
T_restore=12s, probe_delay=3.0s -> rc=0, spawned ['local', 'remote', 'local', 'remote'], state=ready
  restart_target t=0.00  status={'local': False, 'remote': False} -> ['local']
  restart_target t=14.67 status={'local': True,  'remote': False}
               grace_until=13.0 alive_remote=True -> ['remote']   # live reverse hop torn down
```

With `T_restore=11 s` and the same 3 s probe the tip holds the reverse child (`['local','remote','local']`),
so the failure is a narrow timing edge; it is reproducible exactly at the boundary the grace is meant to
cover, and the strengthened test uses instant probes so it does not pin it. This is not a reason to reject
the delta — the measured production-default path (fast probes) is covered — but the next label-free
preflight must measure the real first-decision time (or the review should widen the grace to include the
probe/identity budget, e.g. size it from the probe timeouts or from the observed elapsed path). A real
preflight that tears down the reverse hop again would make this blocking.

### M2 (minor) — R3 M4 was not applied: the new code blob is still not cited

The record still cites `paperC/src/paperc/e2_route.py` (blob
`f7e015327c829265f8590d485ae8779e663ae6d6`) in the main fix section, which is the `028819b72` blob. The tip
code blob is `97f0a441ef760e25cdde9269dbe13a416722b99b`; it is not cited anywhere, although R3 M4
explicitly asked for it and the new record section repeats the finding. The test blob
`f622b486ff5e6508931567c415610e999dfc3e28` is cited correctly.

### M3 (minor) — the base comparison in the record is stale

The record says "Against the parent source `4e7b5c310` (same test file, parent code) **9 failed, 40
passed**." With the current 50-test file on `4e7b5c310` the result is **10 failed, 40 passed**: the new
predicate test is also a failure there. The record's failure list names nine tests and omits
`test_restart_target_holds_a_live_reverse_hop_only_inside_the_grace`.

### M4 (nit) — the parent predicate-test failure is mis-described

The record says the direct predicate test "fails there because `local_restart_grace_until` does not
exist." The parent constructor does not initialise the attribute, but the test sets it on the instance;
the test fails because the parent `restart_target()` ignores it (`assert ['remote'] == []`), not because
the assignment raises. The record's substantive point (the parent has no grace predicate) is correct.

## Earlier fix preserved (delta does not invalidate it)

- **Watcher untouched.** `RouteWatcher` is not in the delta. The three recovery polls, the one-second
  final-window attests/heartbeats, the immediate Paper B/lease/protocol revocations, and the 20 s watcher
  hold are unchanged.
- **20 s supervisor window unchanged.** `deadline_s` remains 20 and the delta adds no clearing path; the
  persistent-loss probe revokes at the same fake-clock time on the tip and the parent.
- **No late `ready`.** The post-`leg_status()` and post-`verify_with_retry()` deadline checks remain; the
  delta only moves the grace assignment below the `remaining`/`window` computation.
- **No tight spin.** A held reverse child (`restart_target` returns `[]`) still goes through
  `restart_delay_s`, `verify_with_retry()` (which sleeps between attempts), and `check_interval_s`.
- **No label values.** The delta adds no print and reads no label; the record uses metadata only.

## What the next preflight must still prove

1. **Brief loss recovers on the same generation with the reverse hop untouched.** Kill only the Mac `-L`
   hop; the watcher must hold and clear on the same `route_generation`; the remote `-R` pid must be
   unchanged across the recovery, and the supervisor spawn order/trace must show a local restart only.
   The preflight should record the real time of the first post-restart `restart_target()` relative to
   `local_restart_grace_until` so M1 is settled with data, not estimates.
2. **Persistent loss STOPs cleanly at the 20 s bound.** The watcher closes admission with a resource
   reason, no late `ready`, and no admission after the bound.
3. **The R2 M3 condition remains stated.** The ~10 s effective watcher clear window must be recorded in
   the preflight note; a late-recovery STOP must not be presented as a pass.
4. **Immediate revocations still hold.** Paper B demand, lease loss, proposer identity change, and a
   protocol change during a hold must still revoke with no grace.

## Data handling

This review used only local source, tests, commit data, and documentation. The fake-clock probes were
in-process and synthetic; the parent comparisons used local `git archive` copies in scratch directories.
No remote host, GPU, scheduler, model endpoint, manager call, sealed data, audit value, or label value was
accessed. The fix branch, `main`, and the `coord/*` branches were not modified.
