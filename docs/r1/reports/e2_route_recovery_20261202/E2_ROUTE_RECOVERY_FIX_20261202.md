# E2 route recovery fix — compute/20261202-05

**Task.** `tasks/compute/20261202-05-e2-recovery-fix.md`. **Base.** `compute-20261202-02-e2-route-supervisor`
at `4e7b5c310` (reviewed R5 ACCEPTED WITH MINORS at `c3eede451`), itself on `origin/main` `d15d8306c`.
**Branch.** `compute-20261202-05-e2-recovery-fix`. **Fix commits.** `714548ce7` (leg-targeted restart), `75aee88c0` (keep the designed three-poll cadence), `d6165a521` (review B1/M1/M2/M5), `5047f1ed5` (round-2 preflight: keep the live reverse hop through a local restart).

## Signal

The label-free E2 failure-injection preflight (the first brief-loss case) stopped on 2 Dec 04:29Z:

| UTC | Event (metadata only) |
|---|---|
| 04:28:26 | watcher receipt `admission_b.json` `route_state=ready`; supervisor pid 13501 `ready` |
| 04:28:44 | deliberate brief loss: the Mac local `-L` hop pid 13503 killed |
| 04:28:54 | supervisor publishes `restarting`; its local hop is a new pid |
| 04:29:02 | watcher publishes `revoked`, `revocation_kind=resource`, reason `route recovery did not attest` |
| 04:29:16 | supervisor publishes `revoked`, reason `route did not recover within 20 s`; final hops 23731/23732 |

No E2 job, request or charge ran; only inert 19/21-byte fixtures were involved. This is an engineering
defect in the recovery path, not an E2 result.

## Root causes (parent commit `4e7b5c310`)

1. **Watcher ends the hold before the 20 s window.** `RouteWatcher.hold_and_recover` used
   `for _poll in range(3)` with `RECOVERY_POLL_INTERVAL_S = 5.0`, so the last probe is at ~15 s and the
   revocation is issued then; the remaining 5 s of the declared 20 s window were never used. The three-poll
   budget itself is kept by the fix; only the early revocation is removed. The same function now also
   distinguishes a final `revoked` supervisor from a `restarting` one. It also had no
   notion of a supervisor that is legitimately `restarting`: any non-ready supervisor state reached
   `_attest`, and a `revoked` state was reported under the generic `route supervisor is not ready` reason.
2. **Supervisor restarts both hops when the route is only not-yet-ready.** In `HopSupervisor.run`, the
   branch `for hop in bad or list(self.commands)` restarts *both* ssh children whenever `bad` is empty but
   `route_ok` is false. After the local kill, that tears down the healthy reverse leg too; the replacement
   `-R` child then has to rebind `127.0.0.1:18095` on deepthought2 against a listener that its own peer
   has not released, and the short `settle_s` verification gives it little chance. The supervisor spent
   its window restarting both hops and revoked at 04:29:16Z with the new pair still unverified.
3. **No leg-level diagnosis.** The supervisor probed both legs only through `verify_both` and had no way
   to restart just the leg whose forward was stale.

## Fix (commits `714548ce7`, `75aee88c0`, `d6165a521`, `5047f1ed5`, `0091ddda5`)

`paperC/src/paperc/e2_route.py` (reviewed tip blob `97f0a441ef760e25cdde9269dbe13a416722b99b`; the first three commits carried `f7e015327c829265f8590d485ae8779e663ae6d6`):

- `HopSupervisor.leg_status()` probes each loopback leg independently; a dead ssh child is reported without
  waiting for the remote probe timeout, and the remote leg is probed only when the local leg answers.
- `HopSupervisor.restart_target()` restarts only the failing leg, local before remote. A healthy hop is
  never torn down to repair the other one.
- After a restart the supervisor verifies inside a bounded slice of the remaining 20 s (`max(2, min(8,
  remaining))`) instead of a fixed 2 s settle. The 20 s deadline itself is unchanged.
- `RouteWatcher._supervisor_state()` distinguishes a supervisor `revoked` state (final: revoke with that
  reason) from `restarting` (recoverable: keep holding). The designed three recovery polls, five seconds
  apart, are kept; after they are spent the watcher waits out the remaining part of the 20 s window in 1 s
  slices, attesting and refreshing the hold heartbeat each slice, before revoking resource. A Paper B,
  lease, proposer or protocol change in that final slice still revokes immediately. Two consecutive
  successful forwarded probes plus a fresh attestation are still required to clear the hold.
  `recovery_polls` was removed as a constructor knob so the bound stays the module's constant.
- A visible `restarting`/stale supervisor state with a healthy forward probe enters the hold path instead of
  revoking at once (review M1). The supervisor's 20 s deadline is absolute from the first failure: a late
  healthy sample, or a verification slice that overruns the deadline, cannot publish `ready` (review M2).

`paperC/tests/test_e2_route.py` (blob `06f7e97953c1fc6ab56f9e5efc1fa3ababb42137`) adds:

- `test_supervisor_restarts_only_the_stale_local_leg` — both children alive, local forward stale; spawn order
  is `local, remote, local`, never a remote restart.
- `test_supervisor_restarts_only_the_stale_remote_leg` — spawn order is `local, remote, remote`.
- `test_hold_survives_a_restarting_supervisor` — a transient `restarting` attestation does not revoke.
- `test_restarting_supervisor_with_a_healthy_probe_holds` — the visible `restarting` reason is recoverable,
  not an immediate resource stop.
- `test_restarting_supervisor_state_is_not_a_revocation` — `restarting` holds, final `revoked` revokes.
- `test_final_window_still_revokes_a_protocol_change` and
  `test_final_window_still_revokes_paper_b_demand` — review B1: the last window slice still attests.
- `test_supervisor_deadline_blocks_a_late_healthy_sample` — review M2: no late `ready`.
- `test_supervisor_revokes_after_the_bounded_window` — the persistent-loss scenario keeps its own name
  (review M5).

## Preflight round 2 (2 Dec 05:45Z): a live reverse hop was torn down

Review round 2 accepted `028819b72`, so the label-free preflight was rerun on the bound inert route. The
unbroken path admitted after a startup hold (receipt generation 2). At **05:45:16Z** the Mac `-L` hop pid
`77539` was killed. The watcher held (`route_generation` 7) and revoked at **05:45:37Z**, 20 s after the
first failed probe. The supervisor published `restarting` at 05:45:18Z, then replaced the **remote** `-R`
hop (`77540` → `79824`) even though only the local hop had died; it replaced the local hop again
(`79933`) and revoked at **05:45:43Z**, 26 s after the failure. Both loopback probes then failed. No E2
job, call or charge ran.

Evidence (metadata only): final supervisor state `hops={local:79933, remote:79824}`; supervisor log
`connect_to 127.0.0.1 port 18095: failed.` (reverse-hop channel failures); watcher receipt
`route_state=revoked`, `revocation_kind=resource`, reason `route recovery exceeded 20 s`.

**Control (same fixtures, port 18096).** With the local `-L` and remote `-R` started manually, killing only
`-L` made the remote probe fail; starting a new `-L` restored **both** local and remote probes in under
5 s **without touching `-R`**. The reverse hop survives a local restart, so restarting it is the defect.

**Cause.** After the local restart, `verify_with_retry` probes both legs immediately. The remote probe can
fail while the restored local listener comes back; `leg_status` then reports the live remote hop as bad
and `restart_target` restarts it. The replacement `-R` must rebind the remote listener against the old
peer, and the recovery window is spent.

**Fix (`5047f1ed5`, completed by `0091ddda5`).** `HopSupervisor` records
`local_restart_grace_until` after restarting the local leg. While the reverse child is alive and the
grace has not expired, `restart_target` does not restart it. Round 3 found the first grace (at least 4 s)
too short: the next restart decision comes after the verification slice, one settle/check interval and
the probes, roughly 10–11 s at the production defaults, so the grace had already expired. `0091ddda5`
sets the grace to `verification window + settle_s + check_interval_s`, capped so it leaves part of the
remaining window for a rebind or for the deadline to revoke a persistent loss. A reverse child that has
exited is still restarted. The supervisor also re-checks the absolute 20 s deadline immediately after
`leg_status()`, so slow probes cannot publish a late `ready`.

`paperC/tests/test_e2_route.py` (blob `f622b486ff5e6508931567c415610e999dfc3e28`) adds
`test_local_restart_does_not_tear_down_a_live_reverse_hop` (the local forward goes stale once, the live
reverse probe fails five times — past the first verification slice — and the supervisor still reaches
`ready` with spawn order `local, remote, local`) and
`test_restart_target_holds_a_live_reverse_hop_only_inside_the_grace` (the predicate: hold a live child
inside the grace, restart it after the grace, and restart an exited child inside the grace).

## Review round 3 (B1) and its fix

Review R3 (`compute-20261202-05-e2-recovery-fix-review-r3` @ `3aa542b9`) returned **NOT ACCEPTED** on
`b5a963415`. B1: the 4 s grace had expired by the first post-restart `restart_target()`, about 10–11 s
after the local restart, so the live reverse hop was still torn down; the new test failed the reverse
probe only twice, inside the pre-existing `verify_with_retry`, so it passed on the parent `028819b72`.
M1–M4: the test did not exercise the branch, the record overstated it, the full-suite count was stale,
and the new code blob was not cited.

`0091ddda5` fixes B1 by making the grace cover `window + settle_s + check_interval_s`; the window is
computed before the grace and the grace is capped to leave part of the remaining window inside the 20 s
deadline. The strengthened end-to-end test uses the production defaults (`restart_delay_s=1`,
`check_interval_s=2`, `settle_s=2`) and five reverse-probe failures, and a direct predicate test covers
live-inside-grace, live-after-grace and exited-child. On the immediate parent `028819b72` the strengthened
test fails with spawn order `local, remote, local, remote` (the B1 behavior); on the fix tip it passes
with `local, remote, local`.

## Tests

```
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
50 passed
```

Against the parent source `4e7b5c310` (same test file, parent code) **10 failed, 40 passed**. The failures are
`test_hold_never_restarts_its_deadline`, the two final-window tests, the two restarting-supervisor tests,
both targeted-restart tests, the new live-reverse-hop test, the deadline test and the direct predicate
test (`local_restart_grace_until` does not exist there); each exercises a fixed path. `test_hold_survives_a_restarting_supervisor` still passes on the parent (review M4: it is a
transient-recovery check, not the restarting/revoked distinction) —
`test_restarting_supervisor_with_a_healthy_probe_holds` is the test that distinguishes it.

On the immediate parent `028819b72`, the strengthened `test_local_restart_does_not_tear_down_a_live_reverse_hop`
fails with `['local', 'remote', 'local', 'remote'] != ['local', 'remote', 'local']`; the direct predicate test
fails there because `local_restart_grace_until` does not exist. The fix tip passes both.

Full `paperC/tests` suite after the round-3 fix: **412 passed, 4 failed, 10 skipped**. The four failures are environment/base
failures in files this diff does not touch: `test_eint_batches.py`
(`test_modified_manifest_is_refused_before_opening_tokenizer`), `test_learners_p8.py`
(`test_fqi_backs_up_delayed_reward_with_gamma_one`), `test_ope_p7.py` (lightgbm variant) and
`test_realloop_skeleton.py` (`AF_UNIX path too long`). No E2 test failed.

## Scope and next

- No signed note, spec, pin, claim, budget or the 20 s window changed. No audit or label value was read or
  printed. No remote job was launched for this fix.
- Review round 1 (`compute-20261202-05-e2-recovery-fix-review` `4faf8b6a3`) returned **NOT ACCEPTED @
  `75aee88c0`** with one blocking finding B1 (the final window was a blind sleep) and non-blocking
  M1/M2/M4/M5; `d6165a521` was the response. Review round 2
  (`compute-20261202-05-e2-recovery-fix-review-r2` `ab7e95180`) returned **ACCEPTED WITH MINORS @
  `028819b72`**. Review round 3
  (`compute-20261202-05-e2-recovery-fix-review-r3` `3aa542b9`) returned **NOT ACCEPTED @ `b5a963415`**:
  B1, the grace expired before the post-restart decision; `0091ddda5` is the response. R2's M3 condition
  still stands: the ~10 s effective clear window must be stated in the preflight note; a late-recovery STOP
  is not a pass.
- The round-2 preflight still failed (the live reverse hop was torn down). `0091ddda5` needs an independent
  re-review of the delta and another label-free preflight: brief loss must recover on the same generation
  with the reverse hop untouched; persistent loss must STOP cleanly at the 20 s bound. Only after both may
  the E2 reissue note go to the author. Paper B G.5 remains first call.
