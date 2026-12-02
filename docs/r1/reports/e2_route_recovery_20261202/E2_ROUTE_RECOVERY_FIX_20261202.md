# E2 route recovery fix — compute/20261202-05

**Task.** `tasks/compute/20261202-05-e2-recovery-fix.md`. **Base.** `compute-20261202-02-e2-route-supervisor`
at `4e7b5c310` (reviewed R5 ACCEPTED WITH MINORS at `c3eede451`), itself on `origin/main` `d15d8306c`.
**Branch.** `compute-20261202-05-e2-recovery-fix`. **Fix commit.** `714548ce7`.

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
   budget itself is kept by the fix; only the early revocation is removed. It also had no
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

## Fix (commit `714548ce7`)

`paperC/src/paperc/e2_route.py` (blob `12584fb64d4205ba519e5440bf7675adc288670d`):

- `HopSupervisor.leg_status()` probes each loopback leg independently; a dead ssh child is reported without
  waiting for the remote probe timeout, and the remote leg is probed only when the local leg answers.
- `HopSupervisor.restart_target()` restarts only the failing leg, local before remote. A healthy hop is
  never torn down to repair the other one.
- After a restart the supervisor verifies inside a bounded slice of the remaining 20 s (`max(2, min(8,
  remaining))`) instead of a fixed 2 s settle. The 20 s deadline itself is unchanged.
- `RouteWatcher._supervisor_state()` distinguishes a supervisor `revoked` state (final: revoke with that
  reason) from `restarting` (recoverable: keep holding). The designed three recovery polls, five seconds
  apart, are kept; after they are spent the watcher waits out the remaining part of the 20 s window before
  revoking, instead of revoking at ~15 s. Two consecutive successful forwarded probes plus a fresh
  attestation are still required to clear the hold. `recovery_polls` was removed as a constructor knob so the
  bound stays the module's constant.

`paperC/tests/test_e2_route.py` (blob `13e4e9b6e8c151908ad6a037f40aaf47fcb2c2cd`) adds:

- `test_supervisor_restarts_only_the_stale_local_leg` — both children alive, local forward stale; spawn order
  is `local, remote, local`, never a remote restart.
- `test_supervisor_restarts_only_the_stale_remote_leg` — spawn order is `local, remote, remote`.
- `test_hold_survives_a_restarting_supervisor` — a `restarting` attestation does not revoke; the hold
  recovers on the same generation.
- `test_restarting_supervisor_state_is_not_a_revocation` — `restarting` holds, final `revoked` revokes.

## Tests

```
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
43 passed
```

The four new tests exercise paths that the parent commit does not take: on `4e7b5c310` the stale-local
case restarts both hops and the restarting-supervisor case revokes before the window ends. The full
`paperC/tests` suite is run separately; its result is recorded in the round report.

## Scope and next

- No signed note, spec, pin, claim, budget or the 20 s window changed. No audit or label value was read or
  printed. No remote job was launched for this fix.
- Next: independent review of `714548ce7` (fresh reviewer), then the label-free failure-injection preflight
  again from the fixed branch: brief loss must recover on the same generation; persistent loss must STOP
  cleanly. Only after both may the E2 reissue note go to the author. Paper B G.5 remains first call.
