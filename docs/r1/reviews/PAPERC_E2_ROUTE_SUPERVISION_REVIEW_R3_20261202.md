# Independent review R3 of the Paper C E2 a02 route watcher and Mac supervisor

Task `compute/20261202-02`. Candidate `c489b1365715bb99c1ae0a562f964f233d2d399f` on
`compute-20261202-02-e2-route-supervisor`, parent `2b1daf91d9ba7e7960bf10907af4d021a0d95a08`,
based on `5f518a9dce35750dcef2a9fd823739b42705f4b5`. This is the fix commit for the R2
findings B8-B10 and the B3 residual.

Code-Commit: c489b1365715bb99c1ae0a562f964f233d2d399f
Spec-SHA256: 3c6eebbb193099589f72637e9989af2f584329a7b2e02a68f3e142a0d35d5d88
Base: 5f518a9dce35750dcef2a9fd823739b42705f4b5
Verdict: NOT ACCEPTED

## Scope and method

I read the route-hardening design, the a02 authorization draft, my R1 and R2 reviews, the
runner contract (`check_watcher`, `runtime_guard`, `RecoverableRoute`, the route constants,
`ADMISSION_IDENTITY`), the a01 admission capture, and the full `2b1daf91d..c489b1365` diff
(`paperC/src/paperc/e2_route.py`, `paperC/scripts/e2_route_supervisor.py`,
`paperC/tests/test_e2_route.py`). I ran the requested suites and wrote independent
in-memory probes for every B8/B9/B10/B3-residual claim, plus the prior B1/B2 coverage
gaps. No implementation file was modified; this review record is the only file written.

The review worktree's implementation tree is exactly the candidate: the branch tip is
`ca62c20c0` and its code parent chain contains `c489b1365`; `git diff 2b1daf91d..c489b1365`
is the fix under review.

## Commands and results

Run from this worktree:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 32 passed in 0.07s

PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_pilot.py paperC/tests/test_e2_reissue.py -q -k 'not openai_transport_exception_keeps_its_classification'
# 23 passed, 8 skipped, 1 deselected in 1.04s

../../.venv/bin/python -m py_compile paperC/src/paperc/e2_route.py paperC/scripts/e2_route_watch.py paperC/scripts/e2_route_supervisor.py
# exit 0

git diff --check 5f518a9d..c489b1365
# exit 0
```

Environment-only limits (not defects): the 8 skips are `test_pinned_harness_guarded_root`
cases at `paperC/tests/test_e2_pilot.py:150` because `AR_HARNESS_ROOT` is unset and the
Paper C harness pin is absent; the deselected test is
`test_openai_transport_exception_keeps_its_classification` at
`paperC/tests/test_e2_reissue.py:216` because optional `httpx` and `openai` are absent
(verified `None`). `runtime_guard` cannot be executed here because `autoresearch` is also
absent; the suite's existing `runtime_guard` tests monkeypatch it. The machine has no
`/proc`, so the runner-side probe below patches `Path` exactly as the runner's
`check_watcher` reads it.

Independent probes, all in-memory fixtures only:

- B8: `start_ticks` normalised ints, `"526177566"`, and `" 526177566 "`; rejected
  `"x"`, `""`, `None`, and booleans. The real `_attest` with the **actual a01 admission
  capture** (string `server_process_started`, extra keys) and a fresh matching supervisor
  state PASSED; lease loss produced `RouteError` (resource), GPU/start changes and
  protocol/runtime-identity changes produced `ProtocolRouteError`, and a missing/restarting
  state produced `RouteError`. `resolve_supervisor_identity` accepted the canonical
  admission (extra keys retained, string start normalised to int, PID/lease/GGUF/server
  paths resolved), accepted overrides and the `server_start_ticks` alias, and rejected a
  missing PID, an unusable start tick, a non-object identity, and a `--remote-state`
  conflict. The supervisor CLI exited 2 for no `--identity`, a missing identity file, and
  a `--remote-state` conflict; a malformed `server_pid` list exited 1 with a TypeError
  (minor, below).
- B9: with a failing forward probe, a custom or the real `_attest` raising Paper B, a lost
  lease, or a start/PID change revoked immediately (Paper B/lease as `resource`,
  identity as `protocol`); a non-immediate `RouteError` ("route supervisor state is
  stale", "route supervisor is not ready", "route did not recover", "bound proposer is
  not running") kept the hold until the poll limit and then revoked `resource` with that
  reason.
- B10: a supervisor `identity_probe` `TimeoutError` returned
  `(False, "...probe failed...", resource)` and `run()` revoked `resource`; a successful
  probe with a changed start/PID/GPU/lease/runtime key returned `protocol`.
- B11 (new): a successful probe reporting a dead server (`server_state: "X"`,
  `server_process_started: None`) was classified `protocol` ("proposer
  server_process_started changed"), and a zombie/traced server (`server_state: "Z"`/`"T"`,
  matching start/PID/GPU/lease) was accepted as `ready`.
- B3 residual: the supervisor published `gguf_identity`/`server_identity`; the watcher
  compared them when the identity carried them (match PASS, mismatch `ProtocolRouteError`);
  a remote-state publish failure returned 3, wrote a revoked local state, and stopped both
  children; initial startup passed with a listener at 4 s and at 19 s (20 s deadline) and
  revoked at 20.5 s; `checked_unix` null/missing/non-numeric gave a resource failure (NaN
  is accepted as fresh; minor); zero-model, two-model and one-wrong-model bodies revoke
  `protocol`, while a malformed non-object body holds as `resource`.
- B1/B2: the watcher's field-22 value equals the runner's
  `state, *fields = ...; int(fields[18])`; a synthetic `check_watcher` accepted field 22
  and rejected field 21 and a wrong boot id; all `ADMISSION_IDENTITY` keys are present in
  the receipt; `RecoverableRoute` accepted the receipt. A brief loss with `iterations=3`
  kept heartbeating on generation 1 (three or more ready receipts).

## B8 disposition — FIXED

`start_ticks` (`paperC/src/paperc/e2_route.py:195-203`) normalises decimal strings and
ints (and rejects booleans/invalid strings), `_server_start` (`:206-208`) uses it,
`_attest`'s remote comparison normalises both sides (`:365-366`), and
`HopSupervisor.check_identity` normalises `server_process_started` (`:584-585`). The
supervisor resolver (`:217-251`) accepts the canonical admission with extra keys, resolves
PID/lease/GGUF/server paths and the state path, and rejects a missing PID, unusable start
ticks, a non-object identity and a state-path conflict. The supervisor CLI uses it
(`paperC/scripts/e2_route_supervisor.py:151-167`) and requires `--identity` unless
`--allow-no-identity` is given. My real-`_attest` probe with the actual a01 capture
(`"526177566"`) passed, and the prior protocol-revoke at the first heartbeat is gone.

One residual B3 binding point remains: the canonical a01 admission has **no**
`supervisor_state_path`; `resolve_supervisor_identity` returns `state=""` for it, the
supervisor then starts without a remote publish, and the watcher's `_attest` raises "no
supervisor state is bound" (resource). The a02 preflight must add `supervisor_state_path`
(or pass `--remote-state` and the same path to the watcher). The CLI accepts a "real"
`--identity` launch with no state path rather than refusing it. This is a required
preflight binding, not a failure of the canonical type normalisation.

## B9 disposition — FIXED for Paper B/lease/identity; two lost-server cases still hold

`_attest_during_hold` (`paperC/src/paperc/e2_route.py:399-425`) is now called at the start
of every hold poll (`:438`) and again before a recovery is declared (`:461`), independent
of the forward probe. `ProtocolRouteError` → protocol revoke; the listed resource reasons
(Paper B, lease, roster lock, affinity, load) → immediate resource revoke; other
`RouteError` keeps the hold and records `last_reason`. My probes with custom and the real
`_attest` confirmed immediate Paper B/lease/identity revocation even while the forward
probe failed, and the committed tests (`paperC/tests/test_e2_route.py:429-458`) cover the
same three cases.

Two lost-server cases still hold instead of revoking immediately: a **supervisor
`revoked` resource state** ("route did not recover"), and the local "bound proposer is not
running" reason, both revoked only at the poll limit (resource). The design's "lost server
... revoke immediately" and the a02 draft's immediate list make this a residual gap,
although the a02 "persistent loss ... within the bound" row is satisfied (15 s < 20 s).
This is a minor for this verdict; a typed immediate-resource error from `_supervisor_state`
for a `revoked` resource state and an immediate entry for "bound proposer is not running"
would close it.

## B10 disposition — FIXED for probe exceptions; a dead server is still misclassified (B11)

`HopSupervisor.check_identity` now returns `(ok, reason, kind)`
(`paperC/src/paperc/e2_route.py:564-588`); an `identity_probe` exception returns
`(False, ..., resource)`, and both `run` call sites publish that kind (`:643-647`,
`:664-668`). My `TimeoutError` probe confirmed `revocation_kind: resource`; a changed bound
key returned `protocol`. The committed
`test_supervisor_transient_identity_probe_failure_is_resource`
(`paperC/tests/test_e2_route.py:504-521`) covers the exception case.

## New blocking finding

### B11. A dead Ada proposer is published as `protocol`, and `server_state` is collected but never checked

The Ada probe already returns `server_state` (`paperC/scripts/e2_route_supervisor.py:78-81`)
and sets `server_process_started = None` when `/proc/<pid>/stat` cannot be read
(`:59-64`). `check_identity` only iterates `IDENTITY_COMPARE`
(`paperC/src/paperc/e2_route.py:558-562,580-587`): with a dead server the start tick is
`None`, so `start_ticks(None) != 526177566` yields
`(False, "proposer server_process_started changed", PROTOCOL)`; with a zombie/traced
`server_state` and a matching start/PID/GPU/lease, it returns `(True, None, None)`. The
a02 draft requires `protocol` only for a "confirmed change to a pin or identity" and
`resource` for "availability"; a missing/dead proposer is a lost server (availability),
not a changed start identity. My probe reproduced both behaviours. The supervisor state
also omits `server_state` (`:590-605`), so the watcher cannot compensate.

Required: in `check_identity`, before the field comparison, treat
`current.get("server_state") in ("X", "Z", "T", "t")` or
`start_ticks(current.get("server_process_started")) is None` as
`(False, "bound proposer is not running", RESOURCE)`; optionally publish `server_state`
and include it in the watcher's check. Add tests for a dead server
(`start None`/`state X`) and a zombie/traced state; the current suite has neither.

## B3 residual disposition

- The supervisor publishes `gguf_identity`/`server_identity`
  (`paperC/src/paperc/e2_route.py:590-605`), and the watcher compares them when the
  identity carries them (`:371-374`); my match/mismatch probes confirmed PASS/`protocol`.
  However, the canonical a01 admission carries `gguf_sha256`/`server_sha256`, not
  `gguf_identity`/`server_identity`; the resolver copies extra keys, so the a02 preflight
  must add the two identity dicts to the admission (or the watcher identity) for the
  runtime re-attestation to be actually bound. Otherwise the supervisor probes/publishes
  them but neither side compares them. This is a required preflight binding, not a code
  failure.
- A remote-state publish failure is handled: `publish` catches it, writes a local
  `revoked`/`resource` state, stops both children and sets `publish_failed`
  (`:608-621`); `run` checks and returns 3 (`:654-659`, `:679-680`, `:689-690`,
  `:696-697`). My raising `remote_publish` probe returned 3, state revoked, resource, no
  children. The except hard-codes `revocation_kind: RESOURCE`, so if the same publish was
  the protocol revocation of a confirmed identity change, the local record loses the
  protocol kind (minor error-path issue).
- Initial startup now uses `deadline_s` (`:648-653`); 4 s and 19 s listeners passed,
  20.5 s revoked at the 20 s limit. The restart path still uses `settle_s` via
  `verify_with_retry()` (fine; the outer `failure_started` deadline bounds it).
- `_supervisor_state` rejects a non-dict, null/missing/non-numeric `checked_unix`
  (`:318-334`); my probes got resource failures. A `checked_unix` of `"nan"` passes as
  fresh (`float("nan")` and `nan > 10` is False) — a minor malformed-state hole.
- Zero-model and multiple-model `/v1/models` bodies are `ProtocolRouteError`
  (`:107-112`); the watcher protocol-revokes without a hold. A malformed non-object body
  remains a `RouteError`/hold, which is correct for a transport/parse failure.

## B1/B2 coverage adequacy

- **B2 is adequate.** `test_brief_loss_keeps_heartbeating_after_recovery`
  (`paperC/tests/test_e2_route.py:411-427`) runs `iterations=3` and asserts at least three
  ready receipts on generation 1; the old early exit would fail it. My unbounded probe
  also confirmed continued heartbeats.
- **B1 is adequate for the field index, but not a full `check_watcher` receipt test.** The
  new `test_watcher_receipt_start_ticks_match_the_runner_parse`
  (`paperC/tests/test_e2_route.py:585-595`) re-implements the runner's
  `state, *fields = ...; int(fields[18])` and compares it to `pid_start_ticks`; the
  existing `test_stale_watcher_rejected` (`paperC/tests/test_e2_pilot.py:275-295`) exercises
  the runner's `check_watcher` on a synthetic stat. Together they cover the field-index
  defect and its rejection cases, but no test feeds a watcher receipt (with
  `ADMISSION_IDENTITY` keys) through `check_watcher`/`runtime_guard`; `runtime_guard` is
  monkeypatched in the suites. A monkeypatched `check_watcher(receipt)` test would close
  the remaining integration gap. This is a coverage minor, not a defect.

## Other findings and remaining minors

- `resolve_supervisor_identity` converts the PID with `int(pid)`
  (`paperC/src/paperc/e2_route.py:242`); a list/non-numeric-PID identity raises an
  uncaught `TypeError` (the CLI catches only `OSError`/`ValueError`), producing a
  traceback (rc 1) instead of a clean STOP. Validate/convert with a `ValueError` path.
- A `checked_unix` value of `"nan"` is treated as fresh (see B3 residual); use
  `math.isfinite` if the state file is considered untrusted.
- `publish`'s remote-failure handler overwrites a protocol `revocation_kind` with
  `RESOURCE` (`:615-619`); preserve the original kind when it is `protocol`.
- The supervisor's `ada_identity_probe` runs `flock -n <lease>` without the
  `path.exists()` guard that `e2_route.lease_held` uses (`paperC/scripts/e2_route_supervisor.py:74-75`);
  `flock` creates a missing lease file, a side effect the prior review asked the watcher
  to avoid. Check existence on Ada or add `--no-create` semantics.
- The supervisor's `check_identity` compares `lease_held` only if the expected identity
  contains that key (`paperC/src/paperc/e2_route.py:561-562,580-583`); the canonical
  resolver deliberately does not add it, so the supervisor's own state can say
  `lease_held: false` with `identity_ok: true`. The watcher does check it and resource-revokes
  (`:369-370`), so the combined behavior is safe, but the supervisor continues running
  after the pilot's lease is gone; consider making the supervisor revoke too. Do not add
  `lease_held` to `IDENTITY_COMPARE` as a `protocol` check: a lost lease is a resource
  event.
- Paper B detection remains a `/proc/<pid>/cmdline` substring scan on the worker only
  (`:139-152`), with the broad `p4_` token and no Ada-side Paper B/occupancy check. The
  Ada lease check covers GPU occupancy but not other Paper B demand.
- The resolver's `SUPERVISOR_DEFAULT_*` paths (`:210-214`) are still hard-coded Ada
  defaults when the identity has no `gguf_path`/`server_path`; the preflight must pass
  and pin the a02 paths explicitly.
- The bounded `max_checks` path now calls `stop_all()` before returning 0 (`:705`), closing
  the prior orphaned-children minor; the state file is left `ready` with no hops for a
  bounded test, which is only a test-mode artifact.
- `--allow-no-identity` still publishes `identity_ok: true` with no Ada identity
  (`:598`); the watcher's server_pid comparison normally fails closed against it. Keep
  this mode out of a real launch.

## Test coverage gaps

The R3 suite adds 12 tests (32 total) and covers the string admission type, extra keys,
the resolver, hold-time Paper B/lease/identity, transient identity-probe failure, a longer
initial startup, malformed state, zero/multiple models, and the watcher/runner start-tick
parse. It still does not cover:

- a dead proposer (`server_state: X`, `server_process_started: None`) or a zombie/traced
  state in `check_identity` (B11);
- the real `_attest` remote lease loss and runtime-identity mismatch through the full
  watcher (the lease-hold tests use a custom attest; the real-`_attest` test uses a healthy
  state);
- a remote-state publish failure in `HopSupervisor` (my probe only);
- an identity with no `supervisor_state_path`/`--remote-state` (the CLI accepts it; the
  watcher then cannot attest);
- the canonical admission carrying `gguf_identity`/`server_identity` (the runtime
  re-attestation binding);
- a true watcher-receipt `check_watcher`/`runtime_guard` integration (`runtime_guard` is
  monkeypatched; B1 is parse-level only);
- a malformed `server_pid` type and a `"nan"` `checked_unix`;
- a local "bound proposer is not running" and a supervisor `revoked` resource state during
  a hold (the lost-server immediate-revocation gap).

## Independence and data handling

I am a fresh reviewer and did not write the code under review. I read the published
design, a02 draft, R1/R2 reviews, runner contract, a01 admission capture, and the
candidate's three changed files. I ran only the unit suites and synthetic in-memory
fixtures described above; I made no manager call, no model or `/v1/models` call to a real
endpoint, no scheduler, host, roster, worker or sealed-data access. The only real
filesystem data read were published, unsealed repository files (the design, draft,
reviews, runner source, and the a01 admission capture used solely as a field-type
fixture). I did not modify any implementation file; this review record is the only file
written.

## Required before acceptance

1. Fix B11: classify a dead/missing or zombie/traced Ada proposer as
   `(False, "bound proposer is not running", RESOURCE)` before the identity comparison,
   using the probe's `server_state` and a missing start tick; add dead-server and
   zombie/traced tests; optionally publish `server_state` for the watcher.
2. Bind the remaining preflight inputs: add `supervisor_state_path` (matching the
   supervisor's `--remote-state`) and the Ada `gguf_identity`/`server_identity` dicts to
   the a02 admission/identity, or make the CLI refuse a real `--identity` launch without
   a state path; add a test for the missing-state-path case. Without these, the
   canonical a01 admission alone cannot produce a watcher-attestable route.
3. Add the missing coverage above (real `_attest` lease/runtime, remote publish failure,
   receipt/`check_watcher` integration, dead/zombie, malformed types/NaN) and re-run the
   focused suites, the pilot/reissue suite and `py_compile`, then re-review.
