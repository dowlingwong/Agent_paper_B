# Independent review R2 of the Paper C E2 a02 route watcher and Mac supervisor

Task `compute/20261202-02`. Candidate `2b1daf91d9ba7e7960bf10907af4d021a0d95a08` on
`compute-20261202-02-e2-route-supervisor`, based on `5f518a9dce35750dcef2a9fd823739b42705f4b5`.
This is the fix commit for the seven blocking findings of the prior independent review
(`docs/r1/reviews/PAPERC_E2_ROUTE_SUPERVISION_REVIEW_20261202.md`).

Code-Commit: 2b1daf91d9ba7e7960bf10907af4d021a0d95a08
Spec-SHA256: 3c6eebbb193099589f72637e9989af2f584329a7b2e02a68f3e142a0d35d5d88
Base: 5f518a9dce35750dcef2a9fd823739b42705f4b5
Verdict: NOT ACCEPTED

## Scope and method

I read the route-hardening design
(`docs/r1/proposals/PAPERC_DIGITS_E2_ROUTE_HARDENING_20261201.md`), the a02 authorization
draft (`docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_REISSUE_AUTHORIZATION_DRAFT_20261202.md`),
the prior R1 review in this worktree, the runner contract and constants in
`paperC/src/paperc/e2_pilot_run.py` (`check_watcher`, `runtime_guard`, `RecoverableRoute`,
`ROUTE_HEARTBEAT_NS`, `ROUTE_HOLD_NS`, `ADMISSION_IDENTITY`), the a01 admission capture,
and the four files changed by the fix commit (`git show 2b1daf91d`). I then ran the
requested suites and wrote independent in-memory probes for the contract paths the
committed tests do not reach. No implementation file was modified; this review record
is the only file written.

The fix commit's own tree is identical to this worktree's implementation:
`git diff --stat 2b1daf91d HEAD` shows only the prior review record.

## Commands and results

Run from this worktree:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 20 passed in 0.08s

PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_pilot.py paperC/tests/test_e2_reissue.py -q -k 'not openai_transport_exception_keeps_its_classification'
# 23 passed, 8 skipped, 1 deselected in 1.87s

../../.venv/bin/python -m py_compile paperC/src/paperc/e2_route.py paperC/scripts/e2_route_watch.py paperC/scripts/e2_route_supervisor.py
# exit 0

git diff --check 5f518a9d..2b1daf91d
# exit 0
```

Environment-only skips and deselection (not defects):

- The 8 skips are `test_pinned_harness_guarded_root` cases skipped at
  `paperC/tests/test_e2_pilot.py:150` because `AR_HARNESS_ROOT` is unset and the Paper C
  harness pin is not present on this Mac.
- The deselected test is `test_openai_transport_exception_keeps_its_classification`
  (`paperC/tests/test_e2_reissue.py:216`); it needs optional `httpx` and `openai`, both
  absent from the Mac venv (verified with `find_spec`; both `None`).
- `runtime_guard` itself cannot be executed here because it imports `autoresearch` via
  `autoresearch.llm.providers.llamacpp_cache_prompt`, and `autoresearch` is absent; its
  receipt/key contract was inspected directly instead (see B1 disposition). This machine
  has no `/proc`, so the runner's `check_watcher` was exercised through a synthetic
  `Path` patch that returns the same stat/boot-id data the runner reads on Linux.

Independent probes (in-memory fixtures only; no network, model, scheduler, host or sealed
data) produced:

- proc(5): watcher `pid_start_ticks` returned field 22 (4321) on a stat whose field 21 was
  121; the runner's exact `state, *fields = ...; int(fields[18])` returned 4321; a
  synthetic `check_watcher` accepted that value and rejected the field-21 value and a
  wrong boot id.
- brief loss/recovery with `iterations=None`: receipts `hold(gen 1) ... ready(gen 1)`
  continued to further ready heartbeats; generation stayed 1; `checked_utc` matched real
  UTC within 0.0 s.
- malformed `/v1/models` bodies `[]`, `"x"`, `5`, `null`, `{"data": {}}` raised
  `RouteError` (hold, not crash); a single different model raised `ProtocolRouteError`
  (protocol revoke, no hold).
- supervisor startup retry with two failed probes then success returned 0; persistent
  post-start probe failure with both children alive was retried and revoked at the 20 s
  deadline; a transient restart recovered after a retry and both hops were restarted.
- real `_attest` with a fresh supervisor state: PID change, GPU change, lease loss, stale
  state and state revocations were detected with the expected typed classification; the
  a01-style admission identity (**string** `server_process_started`) raised
  `ProtocolRouteError` against an otherwise valid int supervisor state (B8).
- Paper B demand injected during a hold with failing forward probes: zero `attest` calls
  and a resource revoke "route recovery did not attest" after the poll limit (B9).
- transient Ada identity-probe failure (`TimeoutError`): supervisor published
  `revocation_kind: protocol` (B10).
- supervisor remote-state publish failure: the exception escaped `publish`, leaving the
  local state file `ready` and both children tracked/running (minor).
- watcher CLI with an a01 identity exited 2 with the attempt-id STOP message.

## Point-by-point disposition of B1-B7

### B1. proc(5) start-tick field — FIXED, but integration coverage is still missing

`paperC/src/paperc/e2_route.py:119-123` now consumes the state token
(`state, *fields = raw.rsplit(")", 1)[1].split()`) and returns `fields[18]`, i.e. field 22
(`starttime`), matching `paperC/src/paperc/e2_pilot_run.py:307-311`. My synthetic stat
with field 21 = 121 and field 22 = 4321 returned 4321 from the watcher helper, the
runner's own unpacking returned the same value, and `check_watcher` accepted a window
built from it while rejecting the field-21 value and a wrong boot id. `ADMISSION_IDENTITY`
keys (`compute_job_id`, `server_pid`, `server_process_started`, `watcher_pid`,
`watcher_start_ticks`, `watcher_boot_id`) are all present in a watcher receipt, and
`RecoverableRoute` accepted both the ready and hold receipts.

The remaining gap is coverage, not behaviour: the repo still has no test that feeds the
watcher's actual `watcher_start_ticks` to the runner's `check_watcher`
(`paperC/tests/test_e2_pilot.py:275-295` only drives the runner side with a synthetic
stat). The committed `test_pid_start_ticks_is_proc_field_22`
(`paperC/tests/test_e2_route.py:199-205`) is unit-only. Add the cross-component test.

### B2. Watcher exits after a recovered hold — FIXED in code, still not tested as unbounded

`paperC/src/paperc/e2_route.py:369-380` now does `continue` after a successful
`hold_and_recover()` instead of returning. My `iterations=None` probe with one failed
probe then successes produced hold receipts on generation 1 followed by multiple ready
heartbeats on generation 1. That is the required behaviour.

The committed brief-loss test still calls `run(iterations=1)`
(`paperC/tests/test_e2_route.py:108`), which returns after the first post-recovery
heartbeat; it cannot distinguish the old early exit from the fix. Add an unbounded or
multi-beat assertion.

### B3. Ada-side proposer identity/lease/GPU/runtime re-attestation — PARTIALLY FIXED; binding is not launchable (B8)

The fix adds a real supervisor state path: `HopSupervisor` can run an Ada-side
`ada_identity_probe` (`paperC/scripts/e2_route_supervisor.py:50-86`) that reads PID,
field-22 start ticks, GPU UUID via `nvidia-smi`, lease via `flock`, and runtime file
metadata; it publishes `server_pid`, `server_process_started`, `gpu_uuid`, `lease_held`
and `identity_ok` (`paperC/src/paperc/e2_route.py:466-483`), and the watcher checks those
against the bound identity (`paperC/src/paperc/e2_route.py:260-306`). My probes with an
**int** `server_process_started` confirmed PID/GPU/lease changes are detected with the
right typed classification, and a missing/stale supervisor state fails closed.

However:

- The canonical admission uses a **string** `server_process_started`
  (`docs/r1/reports/paperc_digits_e2_pilot_20261201/captures/admission.json:1`:
  `"server_process_started":"526177566"`), and the a02 draft says to use the a01
  admission fields with the a02 attempt id. `_server_start`
  (`paperC/src/paperc/e2_route.py:191-193`) accepts only `int`, so the watcher's
  `_attest` compares `None` against the supervisor's int and protocol-revokes (B8).
  The supervisor's expected-identity comparison has the mirror issue.
- The supervisor's `--identity` contract is not the admission contract. `check_identity`
  (`paperC/src/paperc/e2_route.py:452-464`) iterates **every** expected key, so the full
  admission (which has `attempt_id`, `affinity`, `gguf_sha256`, `lease_path`, …) can never
  match the probe output; a hand-crafted minimal file is required, but no reviewed
  template or launch note creates it.
- `ada_identity_probe` reads the PID from `args.server_pid`
  (`paperC/scripts/e2_route_supervisor.py:57`), not from the `--identity` JSON. The CLI
  makes `--server-pid` default 0 and only overrides the expected pid when the flag is
  truthy (`:145-149`), despite the `--identity` help saying it includes `server_pid`
  (`:118-119`). The lease/GGUF/server paths likewise come from `--lease-path`,
  `--gguf-path`, `--server-path` (`:122-127`), not from the identity file.
- The watcher requires `supervisor_state_path` for a remote proposer
  (`paperC/src/paperc/e2_route.py:260-263`), but that field is not in the a01 admission
  or the a02 draft's field list; the supervisor's `--remote-state` path
  (`paperC/scripts/e2_route_supervisor.py:120-121,151-154`) must be the same path. No
  launch/preflight document pins that binding.
- Runtime re-attestation is only a supervisor-side file-stat check when the operator
  supplies `gguf_identity`/`server_identity` in the expected file; the probe's values are
  **not published** (`publish` at `paperC/src/paperc/e2_route.py:466-480` omits them), so
  the watcher cannot inspect them, and the admission's `gguf_sha256`/`server_sha256` are
  static values, not re-read from Ada. `_attest`'s own `gguf_path`/`server_path` check
  (`:320-324`) runs on the **worker** host and is the wrong host for the Ada runtime.
  Either bind and publish the runtime identities from the admission-derived expected file,
  or state the residual responsibility honestly and remove the implicit claim.

B4 is fixed as a crash: with no `server_host` and a remote `server_pid`, `_attest` takes
the supervisor branch and fails closed (`RouteError`) instead of reading the Ada PID out
of the worker's `/proc`. The local branch also wraps `OSError`/`ValueError`/`IndexError`
(`:283-288`). The remaining B4-type concern is only the type/identity binding above.

### B5. Confirmed pinned-model change — FIXED for the single-wrong-model case

`check_model` now raises `ProtocolRouteError` on a model mismatch
(`paperC/src/paperc/e2_route.py:112-116`), and `run` catches `ProtocolRouteError` before
treating a probe failure as a hold (`:373-380`). My probe with
`{"data":[{"id":"other"}]}` produced one `revoked` protocol receipt and no hold. Residual
minor: a body with zero valid models (`{"data":[]}`, `{"data":[1,"x"]}`) still raises a
generic `RouteError` (`:100-108`) and is held as `resource`; if the pinned model has
disappeared that is a pin loss, not a transient forward failure. Distinguish "model
absent" (protocol) from "forward unavailable" (hold), and add a test.

### B6. Malformed non-object `/v1/models` body — FIXED

`probe_models` now checks `isinstance(body, dict)` and `isinstance(data, list)` inside the
function and raises `RouteError` (`paperC/src/paperc/e2_route.py:100-104`). My probes with
`[]`, `"x"`, `5`, `null` and `{"data":{}}` all raised `RouteError`; the watcher published
hold receipts and revoked as resource rather than crashing. The committed test covers only
`[]`; extend it to the non-list `data` and scalar/object cases.

### B7. Supervisor settle/retry after start and restart — FIXED for the tested cases; initial start still uses only `settle_s`

`verify_with_retry` (`paperC/src/paperc/e2_route.py:489-498`) retries both legs over
`settle_s`; the restart branch (`:524-547`) now retries, sets `route_ok = False` on a
failed post-restart verification, and retries on the next loop until `deadline_s`. My
probes confirmed: two failed startup probes then success returns 0; persistent
post-start failure with both children alive is retried and revoked `resource` at the
bounded deadline (no 0/`restarting` return); a transient restart recovers and restarts both
hops. That closes the prior B7.

Residual: the **initial** startup path calls `verify_with_retry` once and revokes on
failure (`:508-511`); it is bounded by `settle_s` (default 2 s), not by the 20 s deadline.
A listener that takes 2.5 s is revoked at 2.0 s even though the design's recovery window
is 20 s (my probe). Either drive the initial verification from `deadline_s` or document
that `--settle` must cover listener setup and test a startup longer than `settle_s`.

## New blocking findings

### B8. The Ada-side start-identity binding rejects the actual admission type and the canonical admission file

`_server_start` (`paperC/src/paperc/e2_route.py:191-193`) returns the value only when it
is an `int`. The admitted a01/a02 identity writes `server_process_started` as a decimal
**string** (`docs/r1/reports/paperc_digits_e2_pilot_20261201/captures/admission.json:1`).
With a fresh, correct supervisor state and an otherwise valid identity, my real-`_attest`
probe produced `ProtocolRouteError: proposer start identity changed` for the string
identity (and PASS for the int identity). `_attest` compares the two start ticks at
`paperC/src/paperc/e2_route.py:301-302`; `HopSupervisor.check_identity` independently
compares the raw expected value and also fails on the string
(`paperC/src/paperc/e2_route.py:452-464`). The committed tests use ints
(`paperC/tests/test_e2_route.py:211,226,230,399-400`), and the "fresh supervisor state"
test bypasses `_attest` entirely with `got.attest = lambda: got._supervisor_state()`
(`:235`), so none of them catches this.

This is launch-blocking: the watcher publishes `revocation_kind: protocol`, the runner's
`runtime_guard` turns that into `ProtocolMismatch`, and a02 seals as a protocol STOP at
the first heartbeat. The supervisor cannot use the canonical admission as its `--identity`
file either: the full admission has extra keys that `check_identity` compares against the
probe and rejects (my probe returned `proposer attempt_id changed`), and the identity's
`server_pid` is ignored unless `--server-pid` is also passed
(`paperC/scripts/e2_route_supervisor.py:57,145-149`).

Required: normalise decimal-string start ticks to int in one helper used by both the
watcher and the supervisor comparison; use the identity's `server_pid` (or require and
validate `--server-pid`); define the reviewed supervisor identity-file schema (or derive
the expected values from the admission and compare only the probe's fields); add a test
using the actual admission field types and extra keys.

### B9. Paper B, identity, lease and runtime are not checked while a hold has failing probes

The design says "While the route is held, the watcher continues its Paper B and identity
checks", and the a02 draft requires immediate revocation for Paper B demand, uncertain
occupancy, identity changes, unavailable leases and bad pins; the design table adds
"Paper B demand during recovery, lease loss or a change to the watcher or proposer PID or
start identity | Immediate revocation, with no grace." `hold_and_recover`
(`paperC/src/paperc/e2_route.py:330-367`) only calls `self.attest()` after **two
consecutive successful probes** (`:346-357`). While the forwarded probe fails, it only
refreshes the hold heartbeat and sleeps; it never scans Paper B or re-reads the supervisor
identity/lease/runtime.

My probe injected an `attest` that raises `RouteError("Paper B needs the slot")` and a
probe that always fails: `run` made **0** attest calls, published four hold receipts and
then revoked `resource` with "route recovery did not attest" after the poll limit. A
Paper B demand, lease loss or PID/start change during a real route outage is therefore
not detected until the hold expires, and an identity change is reported as `resource`, not
`protocol`. This fails the a02 preflight's "Paper B demand during recovery" case.

Required: run the Paper B/occupancy and identity/lease/runtime checks on every hold poll
(or at least before each sleep), independent of the forward-probe result; revoke
immediately with `protocol` for a confirmed identity/pin/lease change and `resource` for
Paper B/availability; add a test with a failing probe plus each of those conditions during
the hold.

### B10. A transient Ada identity-probe transport failure is published as `protocol`

`HopSupervisor.check_identity` returns `(False, "proposer identity probe failed: ...")`
for **any** exception from `identity_probe` (`paperC/src/paperc/e2_route.py:452-459`), and
both call sites publish `kind=PROTOCOL` for any `not ok`
(`:503-507`, `:518-522`). A timeout or failed ssh to Ada is an availability failure, not a
confirmed identity change. My probe with `identity_probe` raising `TimeoutError` produced
`rc 3`, `state: revoked`, `revocation_kind: protocol`, reason "proposer identity probe
failed: ssh ... timed out". The watcher then sees a protocol revocation
(`paperC/src/paperc/e2_route.py:271-274`) and the runner seals a protocol STOP. This
contradicts the a02 draft's "`protocol` for a confirmed change to a pin or identity, or
`resource` for availability and Paper B demand" and the design's "A **confirmed** identity
mismatch is reported as a protocol STOP."

Required: distinguish a probe exception (retry within the supervisor window or publish
`resource`) from a successful probe that returns a mismatched bound key (publish
`protocol`); add tests for both, including a transient ssh failure that later recovers.

## Other findings and remaining minors

- `checked_utc` is now real wall time (`utc()` at `paperC/src/paperc/e2_route.py:68-69`
  uses `time.time()`), and my probe matched actual UTC to 0.0 s. Fixed.
- Stale volatile fields are stripped (`VOLATILE` at `:56-57`; `receipt` at `:230-246`), so
  a reloaded revoked/hold receipt cannot leak `revocation_kind` or
  `route_hold_started_monotonic_ns` into a ready receipt; my probe confirmed the keys are
  absent. Fixed. The ready heartbeat is now timestamped after probe+attest (`:387-388`).
- The watcher CLI attempt-id guard (`paperC/scripts/e2_route_watch.py:48-51`) rejects an
  a01 identity with exit 2; verified. The SIGTERM/SIGINT handler publishes a revoked
  receipt (`:63-68`). Fixed.
- `_attest` now checks the roster lock when `roster_lock_path` is bound
  (`paperC/src/paperc/e2_route.py:317-319`), but the a02 admission does not carry that
  field; the runner still holds the lock. Fine, but the watcher's roster check is
  optional and unbound in the current identity.
- `_supervisor_state` does `float(value.get("checked_unix", 0))` outside its
  `OSError/ValueError` handler (`paperC/src/paperc/e2_route.py:268`); `checked_unix: null`
  raises an uncaught `TypeError` (my probe) instead of a resource revocation. Treat a
  malformed state as unavailable.
- `HopSupervisor.publish` calls `remote_publish` after the local atomic write
  (`paperC/src/paperc/e2_route.py:481-483`); an ssh failure in
  `remote_state_publish` (`paperC/scripts/e2_route_supervisor.py:89-97`) escapes `run`,
  leaving the local state file at its previous value (`ready`) and the two children
  tracked/running (my probe). Catch the remote-publish failure, publish/stop locally, and
  revoke; do not leave an unowned forward behind.
- Paper B detection is still a `/proc/<pid>/cmdline` substring scan on the worker only
  (`paperC/src/paperc/e2_route.py:135-148`, tokens at `:47`); there is no Ada-side
  Paper B/occupancy check and the broad `p4_` token can false-positive. The Ada lease check
  covers GPU use but not a CPU/other Paper B demand on Ada. The published reason is
  generic and omits the matched PIDs.
- The supervisor's `max_checks` path can return 0 healthy while leaving the ssh children
  running (the loop ends without `stop_all`); production uses `max_checks=None`, and the
  signal handler stops them, but the bounded API is unsafe for a real launch.
- The supervisor's `identity_ok` is `True` when `identity_probe is None`
  (`paperC/src/paperc/e2_route.py:474`) even though no Ada identity was checked. The
  watcher's server_pid comparison normally blocks that, but it is an implicit trust
  assumption; require `--identity` for a real launch.
- The supervisor's `verify_with_retry` sleeps after its last failed attempt
  (`:492-497`), adding one `settle/attempts` step to the deadline; harmless but imprecise.
- The watcher's `_attest` local runtime check (`:320-324`) is on the worker's
  `gguf_path`/`server_path`; the Ada files are on Ada, so binding those paths into the
  worker identity would fail closed. See B3.
- `paperC/scripts/e2_route_supervisor.py` still defaults `--gguf-path`, `--server-path` and
  `--lease-path` to hard-coded Ada paths; these are not read from the pinned spec/admission
  and can diverge from the a02 pins without a code change. The preflight must pass them
  explicitly and pin them.

## Test-coverage gaps that remain

`paperC/tests/test_e2_route.py` now has 20 passing tests (up from 12) and adds useful unit
coverage for field 22, malformed bodies, protocol model change, stale volatile fields, the
no-supervisor-state fail-closed path, supervisor settle and identity mismatch. It still
does not cover, and therefore does not catch, the following:

- Feeding the watcher's actual receipt and `watcher_start_ticks` to the runner's
  `check_watcher`/`runtime_guard` (B1 integration; prior gap still open).
- A brief loss with `iterations=None` (or more than one post-recovery beat), so B2's
  continue behaviour is asserted (`paperC/tests/test_e2_route.py:108` still uses 1).
- The real `_attest` with the actual admission field types (string
  `server_process_started`) and extra keys; the fresh-supervisor test bypasses `_attest`
  at `:235` (B8).
- Paper B demand, lease loss or an identity change **during** a hold with failing probes
  (B9); the existing Paper B test uses a healthy probe (`:140-148`).
- A transient `identity_probe` transport failure versus a confirmed mismatch (B10).
- The supervisor `--identity`/`--server-pid`/`--lease-path`/`--gguf-path`/`--server-path`
  CLI contract, and the `supervisor_state_path` ↔ `--remote-state` binding.
- Startup longer than `settle_s`, `checked_utc` wall time, `checked_unix` malformed state,
  a remote-state publish failure, and a zero-model/lost-pin classification.
- The supervisor's runtime file-identity check and its omission from the published state.

## Independence and data handling

I am a fresh reviewer and did not write the code under review. I read the published design,
a02 draft, prior R1 review, runner contract, a01 admission capture, and the fix commit's
four files. I ran only the unit suites and synthetic in-memory fixtures described above; I
made no manager call, no model or `/v1/models` call to a real endpoint, no scheduler, host,
roster, worker or sealed-data access. The only real filesystem data read were published,
unsealed repository files (the design, draft, review, runner source and the a01 admission
capture used solely as a field-type fixture). I did not modify any implementation file;
this review record is the only file written.

## Required before acceptance

1. Fix B8: normalise the admitted `server_process_started`/`server_start_ticks` decimal
   string to int for both the watcher and the supervisor comparison; make the supervisor
   identity file usable with the canonical admission (or define and document a reviewed
   schema) and use its `server_pid`; add the cross-component test with the actual admission
   type and the runner's `check_watcher`.
2. Fix B9: check Paper B/occupancy, the proposer PID/start, lease and runtime on every hold
   poll, independent of the forward-probe result; revoke immediately with the correct
   `protocol`/`resource` kind; test a failing probe with Paper B, lease loss and identity
   change during the hold.
3. Fix B10: classify only a successful probe with a mismatched bound key as `protocol`;
   retry a transient identity-probe failure within the supervisor's bounded window or
   publish it as `resource`; test both.
4. Close the B3 binding: bind `supervisor_state_path` and the `--remote-state` path in the
   a02 launch/preflight, pass and pin the server PID/lease/GGUF/server paths, and either
   publish/recheck the Ada runtime identities or state the residual responsibility
   explicitly. Add the corresponding contract test.
5. Add the remaining coverage listed above; re-run the focused suites, the pilot/reissue
   suites and `py_compile`, and re-review the fix.
