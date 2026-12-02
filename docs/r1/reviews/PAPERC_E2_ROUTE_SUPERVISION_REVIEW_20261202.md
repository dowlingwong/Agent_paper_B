# Independent review of the Paper C E2 a02 route watcher and Mac supervisor

Task `compute/20261202-02`. Candidate `05c9d7be157b69a5d0fe9e26d262b885111e4dfa` on
`compute-20261202-02-e2-route-supervisor`, based on `5f518a9dce35750dcef2a9fd823739b42705f4b5`.

Code-Commit: 05c9d7be157b69a5d0fe9e26d262b885111e4dfa
Spec-SHA256: 3c6eebbb193099589f72637e9989af2f584329a7b2e02a68f3e142a0d35d5d88
Base: 5f518a9dce35750dcef2a9fd823739b42705f4b5
Verdict: NOT ACCEPTED

## Scope and method

I read the route-hardening proposal, the a02 authorization draft, the prior
reissue implementation review, the runner contract and constants in
`paperC/src/paperc/e2_pilot_run.py` (`check_watcher`, `RecoverableRoute`,
`runtime_guard`, `ROUTE_HEARTBEAT_NS`, `ROUTE_HOLD_NS`), and the
`paperC/tests/test_e2_reissue.py` fixture contract. I then reviewed the four
candidate files and ran the requested commands. I also used small synthetic
in-memory probes to exercise paths the committed tests do not reach. No
implementation file was modified.

## Commands and results

Run from the worktree:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 12 passed in 0.04s

PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_pilot.py paperC/tests/test_e2_reissue.py -q -k 'not openai_transport_exception_keeps_its_classification'
# 23 passed, 8 skipped, 1 deselected in 0.99s

../../.venv/bin/python -m py_compile paperC/src/paperc/e2_route.py paperC/scripts/e2_route_watch.py paperC/scripts/e2_route_supervisor.py
# exit 0

git diff --check 5f518a9d..05c9d7be1
# exit 0
```

The 8 skips are `test_pinned_harness_guarded_root` cases skipped at
`paperC/tests/test_e2_pilot.py:150` because `AR_HARNESS_ROOT` is unset and the
Paper C harness pin is not present on this Mac. The deselected test is
`test_openai_transport_exception_keeps_its_classification`
(`paperC/tests/test_e2_reissue.py:216`); it needs optional `httpx` and `openai`,
both absent from the Mac venv. I verified both modules are absent. These are
environment limitations, not code defects. All other collected tests passed.

## Blocking findings

### B1. `watcher_start_ticks` is proc(5) field 21; the runner verifies field 22

`paperC/src/paperc/e2_route.py:104-108` splits `/proc/<pid>/stat` after the
parenthesized `comm` and returns `fields[18]` **without** consuming the state
token. That is field 21 (`itrealvalue`), not field 22 (`starttime`) as the
docstring claims.

`paperC/src/paperc/e2_pilot_run.py:307-311` does `state, *fields =
stat_fields()` and then reads `fields[18]`; because the state token has been
unpacked, this is field 22.

`paperC/scripts/e2_route_watch.py:45-48` publishes the former as
`watcher_start_ticks`, so `check_watcher` compares field 21 against field 22.
On a normal Linux process field 21 is 0 and field 22 is a nonzero start tick,
so every watcher receipt is refused as a stale/inactive watcher before any
admission. My synthetic stat with field 21 = 121 and field 22 = 22 returned
121 from `pid_start_ticks`; the runner's unpacked `fields[18]` is 22. The
existing contract test `paperC/tests/test_e2_pilot.py:275-288` encodes the
field-22 convention (`["S", *(["0"] * 18), "4321"]`), but no test runs the
watcher's `pid_start_ticks` against it. This is a blocker: the a02 runner
cannot admit the watcher's receipt.

### B2. The watcher exits after a successful hold recovery

`paperC/src/paperc/e2_route.py:337-339` returns `hold_and_recover()` on any
probe `RouteError`. When recovery succeeds, `hold_and_recover` publishes a
`ready` receipt (`e2_route.py:324-328`) and returns 0, and `run` then returns
0 as well. With the CLI default `iterations=None`
(`paperC/scripts/e2_route_watch.py:55`), the watcher stops heartbeating after
the first brief loss. The runner continues at the next boundary, then sees
`checked_monotonic_ns` age past `ROUTE_HEARTBEAT_NS` (10 s) and seals with
`WindowClosed` at the following boundary. A brief loss that recovers under the
same bound identity therefore does **not** continue the attempt.

My probe with a probe that fails once and then succeeds, `run(iterations=None)`,
returned 0 after receipts `[hold, hold, hold, ready]` at clock 2.0 with no
further heartbeats. The committed brief-loss test
(`paperC/tests/test_e2_route.py:97-119`) calls `run(iterations=1)`, which masks
the exit.

### B3. Ada-side proposer identity, GPU, lease and pinned runtime are never re-attested

`paperC/src/paperc/e2_route.py:246-257` only checks proposer PID/start ticks,
GPU UUID and the lease when
`identity.get("server_host") in (None, os.uname().nodename)`. The actual
proposer runs on `ucrtasl`. A standard a01-style admission receipt has
`proposer_host: ucrtasl` and no `server_host`
(see `docs/r1/reports/paperc_digits_e2_pilot_20261201/captures/admission.json`).
With no `server_host` the code takes `local_server = True` and checks the Ada
PID against the worker's `/proc`; with `server_host: ucrtasl` it skips the
checks entirely.

The Mac supervisor does not fill the gap. Its only Ada-side probe is
`remote_probe` (`paperC/scripts/e2_route_supervisor.py:36-45`), which runs
`GET /v1/models` on deepthought2 and checks the model id. It does not check the
Ada PID, start identity, GPU UUID, lease, server settings or pinned runtime,
despite the `_attest` docstring at `e2_route.py:240-244` saying the supervisor
owns those checks. A lost Ada lease, Paper B occupancy on Ada, or a restarted
proposer serving the same model would not revoke.

The runner's `ADMISSION_IDENTITY` check (`e2_pilot_run.py:41-42,581-583`) only
compares later receipts to the first admitted receipt; the watcher republishes
the static `server_pid` and `server_process_started` from its identity, so a
live Ada change is not visible there either. This fails the route design's
"proposer PID and start identity, GPU UUID and lease" re-attestation and the
a02 requirement to revoke on a lost lease or identity/pin change.

### B4. A standard admission identity crashes the watcher instead of revoking

With no `server_host` (the a01 receipt case), `_attest` calls
`pid_state`/`pid_start_ticks` on the Ada `server_pid` against the worker's
`/proc` (`e2_route.py:249-252`). `FileNotFoundError` and `ValueError` are not
caught; `ready_once`, `run` and `hold_and_recover` catch only `RouteError`
(`e2_route.py:285,319,342`). My probe with `server_pid: 3885947` and an empty fake
proc root raised `FileNotFoundError` out of `run(iterations=1)` instead of
publishing a revocation.

The same block compares against `identity.get("server_start_ticks")` at
`e2_route.py:252`, but the admission field is `server_process_started`
(`e2_pilot_run.py:41`). Even with the server on the same host, a correct
`server_process_started` would not match, and the start-ticks index is B1's
field 21 rather than field 22.

### B5. A confirmed pinned-model change is held and then revoked as `resource`, not `protocol`

`check_model` raises `RouteError("pinned model changed: ...")`
(`paperC/src/paperc/e2_route.py:97-101`). `run` treats every probe `RouteError`
as a transient forward loss (`e2_route.py:337-339`), and after three failed
polls `hold_and_recover` revokes with `RESOURCE`
(`e2_route.py:329`). My probe with a permanent pinned-model error returned
rc 3, `revocation_kind == "resource"`, reason "route recovery did not attest".

The a02 draft requires `revocation_kind: protocol` for a confirmed change to a
pin or identity. The committed protocol test
(`paperC/tests/test_e2_route.py:150-156`) only drives a custom `attest` that
raises "proposer start identity changed"; it does not exercise a live model
mismatch.

### B6. A malformed non-object `/v1/models` body crashes instead of holding

`probe_models` wraps only the HTTP open and JSON read in its `try`
(`paperC/src/paperc/e2_route.py:85-89`). The `body.get("data", [])` extraction
is outside (`e2_route.py:90-94`). A body that is a JSON list, string or number
raises `AttributeError`, not `RouteError`, so `run`/`hold_and_recover` do not
catch it. My probe returned `AttributeError` for `[]`, `"x"` and `5`. The
draft requires a malformed forwarded `/v1/models` response to hold immediately;
this path terminates the watcher instead.

### B7. The Mac supervisor has no settle/retry after starting or restarting the hops

`HopSupervisor.run` (`paperC/src/paperc/e2_route.py:418-427`) starts both
children with `spawn` (`e2_route.py:380-384`) and immediately calls
`verify_both`. `subprocess.Popen` returns before the ssh `-L`/`-R` listeners
exist, so the first probe commonly fails and the supervisor publishes
`revoked`, stops both children and exits 3. My probe with a 0.5 s connection
delay and an immediate first verification returned rc 3, state `revoked`,
reason "initial route verification failed: connection refused".

The restart path has the same problem plus a lost failure. After a restart,
`verify_both` failure at `e2_route.py:446-450` only `continue`s. On the next
loop both children are alive, so `bad` is empty, `failure_started` is cleared
at `e2_route.py:453-455`, and the supervisor returns 0 while the state file is
left at `restarting`. My probe returned rc 0, state `restarting`, with both
children alive: no retry and no revocation. This violates "re-verifies both
loopback legs after a restart" and "revokes/exits on a persistent failure".

## Other findings and minors

- `checked_utc` is derived from the monotonic clock:
  `e2_route.py:217` calls `utc(now_ns / 1e9)`, but `now_ns` is
  `time.monotonic_ns()`, not wall time. My probe at monotonic 1,000,000 s
  produced `checked_utc: 1970-01-12T13:46:40Z`. The a02 draft requires a real
  UTC value in addition to `checked_monotonic_ns`. The runner only checks that
  the field is truthy (`e2_pilot_run.py:359-360`), so admission succeeds with a
  wrong audit timestamp.
- A ready heartbeat is timestamped before the probe and attestation:
  `e2_route.py:335-347` captures `now` first, then probes and attests, then
  publishes `now`. A slow attest can therefore publish an already-stale ready
  receipt against the runner's 10 s bound. The hold path timestamps after the
  sleep/probe (`e2_route.py:307`), so the gap is mainly in normal heartbeats.
- `receipt()` copies the whole identity and only overrides some fields
  (`e2_route.py:211-229`). The CLI can load an existing receipt as the identity
  (`e2_route_watch.py:37-40`). A previous `revocation_kind` survives into a
  `ready`/`hold` receipt and is then rejected by the runner as inconsistent
  (`e2_pilot_run.py:355-356`); a stale `route_hold_started_monotonic_ns` also
  survives. This is fail-closed but contradicts "omit revocation_kind in ready
  or hold receipts".
- The watcher CLI has no `--attempt-id`, `--proposer-host` or `--affinity`
  input; it republishes whichever identity it is given
  (`e2_route_watch.py:37-50`). Using the default existing a01 receipt would
  publish the a01 attempt id and be rejected by the a02 runner. The code does
  not check that the identity is the a02 one.
- `_attest` does not recheck the roster lock (`e2_route.py:237-272`), although
  the design asks for it as part of hold recovery. The runner holds the lock;
  the watcher does not probe it.
- Paper B detection is a `/proc/<pid>/cmdline` substring scan on the worker
  only (`e2_route.py:120-133`, tokens at `e2_route.py:43`). There is no Ada
  Paper B/occupancy check, and the broad `p4_` token can false-positive. The
  published reason is the generic "Paper B needs the slot", without the
  matched processes.
- Protocol/resource classification is by substring matching
  (`e2_route.py:287-288,321-322,344-345`). A new identity failure reason not
  containing one of the four protocol phrases silently becomes `resource`.
- `pid_start_ticks`' docstring says field 22 while the code reads field 21
  (`e2_route.py:104-108`); `server_start_ticks` does not match the receipt's
  `server_process_started` key (`e2_route.py:252`). These are the B1/B4
  defects seen from the identity side.
- `ready_once` (`e2_route.py:279-291`) is unused and duplicates the
  classification logic in `run`/`hold_and_recover`; it is dead code that can
  drift.
- `e2_route_supervisor.py:25` imports `urllib.request` but does not use it
  directly; minor lint.
- `HopSupervisor` with a bounded `max_checks` can return 0 while a hop is
  still bad (`e2_route.py:430,455-456`). Production uses `None`, but the API is
  unsafe for a bounded run. The supervisor's deadline only tracks dead
  children, not a failed probe with live children (B7).
- The watcher has no SIGTERM/exit handler that publishes a revoked receipt;
  an operator kill leaves the runner to fail closed on the 10 s staleness
  bound. This is safe but not an immediate revocation, and the exact reason is
  only in the receipt, not a separate watcher log.
- `_attest` checks the watcher's own affinity and load (`e2_route.py:259-262`),
  not the runner's/worker's. The watcher must be launched under the same
  admitted affinity (no `--cpuset`/taskset in the CLI), or it revokes at the
  first heartbeat. The preflight must pin the watcher's own affinity too.

## Test coverage

`paperC/tests/test_e2_route.py` has 12 passing tests and covers the canonical
atomic write, single-model probe extraction, ready/hold receipt basics, brief
loss/recovery on one generation, exhausted recovery as resource, non-restarting
hold deadline, Paper B and protocol revocation through a custom `attest`, the
metadata-only process scan, supervisor restart/deadline behavior, and the
loopback ssh command construction. It makes no network or model call.

It does not cover the following, which is why the blocking findings above pass:

- No test feeds the watcher's actual receipt to the runner's `check_watcher` /
  `runtime_guard`. B1 would fail immediately.
- The brief-loss test uses `iterations=1` (`test_e2_route.py:108`), so B2 is
  invisible.
- The watcher fixture uses `server_host: "ucrtasl"` (`test_e2_route.py:36`), a
  field not in the a01 admission contract, and passes a no-op `attest`
  (`test_e2_route.py:27,40`). It never exercises the real `_attest` PID/lease/
  GPU path (B3/B4).
- No test distinguishes a single wrong pinned-model response from a transient
  forward failure (B5), and no test uses a non-object `/v1/models` body (B6).
- The supervisor tests use immediate fake probes and dead `poll()` children
  (`test_e2_route.py:170-273`). They do not model ssh connection setup or a
  failed post-restart verification with live children (B7).
- No assertion on `checked_utc`; the ready test only checks the type of
  `checked_monotonic_ns` (`test_e2_route.py:92`).

## Independence and data handling

I read the published proposal, authorization draft, prior reissue review,
runner contract and reissue fixture contract. I ran only unit and synthetic
in-memory fixtures; no network endpoint, model server, scheduler, worker, or
roster was called. No sealed partition and no sealed value was opened or read.
I did not modify the implementation; this review record is the only file
written.

## Required before acceptance

At minimum: fix B1's proc(5) field index (or have the runner consume the
watcher's value consistently, with a contract test), keep the watcher running
after a recovered hold (B2), implement Ada-side identity/lease/GPU/runtime
re-attestation or remove the false claim and bind a component that does it
(B3/B4), classify a confirmed model/pin change as `protocol` (B5), wrap
malformed response extraction as a route failure (B6), and give the supervisor
a settle/retry window after start/restart plus a retry-or-revoke rule when a
post-restart verification fails while the children stay alive (B7). Re-run the
focused suites and add the missing integration, pin-change, malformed-body,
real-identity and supervisor-startup tests before a further review.
