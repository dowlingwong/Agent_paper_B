# Independent review R4 of the Paper C E2 a02 route watcher and Mac supervisor

Task `compute/20261202-02`. Candidate tip `581a42f8f` on
`compute-20261202-02-e2-route-supervisor`, a merge of the R3 fix `a7d12320d`
(parent `c489b1365`, the R3 reviewed commit) with `origin/main` `d15d8306c`.
The task base is `5f518a9d`; the R3 review branch is
`af31f805f` (`compute-20261202-02-e2-route-supervisor-review`).

Code-Commit: 581a42f8f (merge of `a7d12320d` and `d15d8306c`)
Base: 5f518a9dce35750dcef2a9fd823739b42705f4b5
Verdict: NOT ACCEPTED

## Scope and method

I read the route-hardening design, the a02 authorization draft, the R1/R2/R3
reviews, the runner contract, the a01 admission capture, the full candidate
sources (`paperC/src/paperc/e2_route.py`, `paperC/scripts/e2_route_watch.py`,
`paperC/scripts/e2_route_supervisor.py`, `paperC/tests/test_e2_route.py`), and
the `c489b1365..a7d12320d` fix diff. I ran the requested focused suites and
wrote in-memory probes for every claim below, including a shell-faithful probe
of the supervisor's live Ada identity command. No implementation file was
modified; this review record is the only file written.

The review worktree was merged with the candidate normally (`git merge
--no-edit 581a42f8f`, merge commit `313bce76c`) and contains the candidate tree
exactly: before this record, `git diff --name-status 581a42f8f HEAD` listed
only the R1/R2/R3 review documents already committed on the review branch.
No code file differs from `581a42f8f`.

## Commands and results

Run from this worktree:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 38 passed in 0.11s

PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_pilot.py paperC/tests/test_e2_reissue.py -q
# 23 passed, 9 skipped in 1.06s

../../.venv/bin/python -m py_compile paperC/src/paperc/e2_route.py paperC/scripts/e2_route_watch.py paperC/scripts/e2_route_supervisor.py
# exit 0

git diff --check origin/main..HEAD
# exit 0 (origin/main = d15d8306c)
```

The 9 skips are environment-only and not defects: 8 are
`test_pinned_harness_guarded_root` cases at `paperC/tests/test_e2_pilot.py:150`
because `AR_HARNESS_ROOT` is unset, and 1 is
`test_openai_transport_exception_keeps_its_classification` at
`paperC/tests/test_e2_reissue.py:217` because optional `openai` is absent. I did
not run the full `r1/tests` suite (it needs
`AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b` and is being
run separately by the writer); the targeted suites above are my evidence.

Independent probes, all in-memory fixtures or local shell only (no SSH, GPU, or
network):

- **B11 class matrix.** `HopSupervisor.check_identity` with `server_state` X and
  start `None`; Z, T, t with a *matching non-None* start; S with start `None`;
  S/healthy; S with a changed start; S with `lease_held: false`; and S with no
  lease key. Results: X/None, Z, T, t and S/None all returned
  `(False, "bound proposer is not running", "resource")`; healthy returned
  `(True, None, None)`; a changed start and a lease loss returned
  `protocol`/`resource` respectively.
- **B11 end-to-end.** A supervisor with a zombie proposer (`server_state: "Z"`,
  matching start/PID/GPU/lease) returned 3 and published
  `state: revoked`, `revocation_kind: resource`,
  `reason: bound proposer is not running`.
- **B9 hold classification.** Using the real `_supervisor_state` path (a
  revoked supervisor JSON with a current `checked_unix`), these reasons
  returned `__revoked__` (immediate resource revoke): `"route did not recover
  within 20 s"`, `"bound proposer is not running"`, `"proposer GPU lease is not
  held"`, `"supervisor state publish failed: TimeoutError"`, `"route
  supervisor is not ready"`, a missing reason, and the protocol kind. These
  returned a non-immediate reason (held): `"initial route verification failed"`,
  `"route verification did not recover"`, `"proposer identity probe failed:
  TimeoutError"`, `"supervisor stopped"`; a non-ready `"restarting"` state with
  `"route verification failed"` was held (correct).
- **Minors.** `checked_unix` NaN, Infinity and missing all raised
  `RouteError("route supervisor state is malformed")`; the CLI returned 2 with
  `STOP: server_pid is not an integer` for list/dict/string PIDs; a publish
  failure with `kind=PROTOCOL` left a local `revocation_kind: protocol`; a
  zombie test using a non-None start exercised the `server_state` branch.
- **B3 preflight.** The a01 admission capture
  (`docs/r1/reports/paperc_digits_e2_binding_20261201/captures/admission.json`)
  has no `supervisor_state_path`, `gguf_identity` or `server_identity`.
  `resolve_supervisor_identity` returns `state=""`, and the watcher's
  `_supervisor_state` raises `RouteError("no supervisor state is bound for the
  remote proposer")`. A patched CLI accepts a real `--identity` with no state
  path (`remote_publish is None`), as R3 reported.
- **Live Ada probe (new finding B12).** I captured the exact ssh argument from
  `ada_identity_probe`, ran its `python3 -c ...` payload through a local
  `bash -c` exactly as the remote shell would, and compiled the raw script.
  Both fail; see B12 below for the two independent syntax errors and the
  end-to-end supervisor result.

## B11 disposition — FIXED in the library

`HopSupervisor.check_identity` now treats a dead/zombie/stopped/traced
`server_state` (`"X"`, `"Z"`, `"T"`, `"t"`) or an unusable start tick as
`(False, "bound proposer is not running", RESOURCE)` before the identity
comparison (`paperC/src/paperc/e2_route.py:590-593`). My matrix probe covered
the previously missed case: Z/T/t with a *matching* start now resource-revokes
instead of being accepted as ready, and X with a missing start still
resource-revokes. The new test
`test_supervisor_dead_or_zombie_proposer_is_a_resource_stop`
(`paperC/tests/test_e2_route.py:609-630`) asserts the resource stop.

Two qualifications:

- **MINOR test isolation.** That test sets `server_process_started: None` for
  all three states, so the `server_state` branch at `:590` is not exercised:
  the `start_ticks(...) is None` branch at `:592` produces the result by
  itself. A test with `server_process_started: 525041780` and state Z/T would
  lock the state check in. The implementation itself is correct (independent
  probe above).
- **Reachability.** The fix is not reachable through a real `--identity`
  launch until B12 is fixed, because the live Ada probe never returns.

`server_state` is still not published in the supervisor state
(`paperC/src/paperc/e2_route.py:607-623`). R3 marked that optional; the
supervisor now revokes before publishing a bad state, so the watcher does not
need it. Not a defect for this verdict.

## B9 residual — FIXED for the two reported cases; MINOR residual remains

The two lost-server cases R3 named now revoke immediately during a hold:
`"bound proposer is not running"` and `"route did not recover"` are in
`IMMEDIATE_RESOURCE_REASONS` (`paperC/src/paperc/e2_route.py:406-416`), and
`_supervisor_state` propagates a revoked resource state's reason
(`:342-345`). My real-`_supervisor_state` probe returned `__revoked__` for
both. The committed test
`test_dead_proposer_during_a_failing_hold_revokes_immediately`
(`paperC/tests/test_e2_route.py:451-460`) covers the local reason; the
supervisor-revoked-state path is covered only by my probe.

**MINOR residual (not blocking).** The fix closes the class by matching reason
substrings, not by typing a supervisor `state == revoked` resource as an
immediate resource error. Four terminal supervisor reasons still hold until
the 20-second poll limit: `"initial route verification failed"`, `"route
verification did not recover"` (the bounded `max_checks` test path),
`"proposer identity probe failed: TimeoutError"`, and `"supervisor stopped"`.
All still close admission within the bound (resource), so this is not a safety
hole; but the design's "lost server ... revoke immediately" is not fully
uniform. A typed immediate-resource error for any revoked supervisor resource
state (while keeping `"restarting"` as a hold) would remove the string
whitelist and cover these variants; if retained, add the four reasons and a
test.

## B3 residual preflight bindings — PREFLIGHT-ONLY, still open for a02

This is a **later a02 bound-route preflight requirement, not a code failure**
for this unit, and I do not count it as blocking.

- The canonical a01 admission has no `supervisor_state_path`; the resolver
  returns `state=""` (`paperC/src/paperc/e2_route.py:253-256`), so the
  supervisor starts with no remote publish and the watcher fails closed with
  "no supervisor state is bound" (`:323-326`). Confirmed with the actual a01
  capture.
- The canonical admission carries `gguf_sha256`/`server_sha256`, not the
  `gguf_identity`/`server_identity` dicts the supervisor publishes
  (`:378-381`, `:620-621`); the extra keys are copied but absent, so the
  runtime re-attestation is not actually bound. The preflight must add both
  dicts (or an equivalent file-identity binding) to the a02 admission.
- The CLI still accepts a real `--identity` launch with no state path rather
  than refusing it (`paperC/scripts/e2_route_supervisor.py:153-165`); my
  patched-CLI probe got `rc 0`, `remote_publish is None`. R3's alternative was
  to refuse this launch. This is a defense-in-depth minor; the watcher still
  fails closed, so it is not a code failure here.
- The resolver's `SUPERVISOR_DEFAULT_*` paths remain Ada defaults when the
  identity omits `gguf_path`/`server_path`; the preflight must pin the a02
  paths explicitly.

## Other R3 minors — dispositions

- **Malformed PID `TypeError` — FIXED.** `resolve_supervisor_identity`
  validates the PID with a `ValueError` path
  (`paperC/src/paperc/e2_route.py:241-244`), and the CLI catches `TypeError`
  (`paperC/scripts/e2_route_supervisor.py:160`). The committed
  `test_resolver_rejects_a_malformed_pid_type`
  (`paperC/tests/test_e2_route.py:652-656`) covers the list case; my CLI probe
  returned 2 with a clean `STOP:` for list/dict/string PIDs. Residual MINOR:
  `int(1.5)` and `int(True)` still coerce to 1; a JSON identity with a
  non-integral/bool PID is accepted. Not material.
- **NaN `checked_unix` — FIXED.** `math.isfinite` rejects NaN/Infinity/missing
  (`paperC/src/paperc/e2_route.py:337-338`); the committed
  `test_supervisor_nan_checked_unix_is_a_resource_failure`
  (`paperC/tests/test_e2_route.py:658-673`) covers NaN, and my probe added
  Infinity/missing.
- **Publish-failure kind — FIXED.** The handler now preserves
  `kind or RESOURCE` (`paperC/src/paperc/e2_route.py:634`); the committed
  `test_publish_failure_preserves_a_protocol_revocation`
  (`paperC/tests/test_e2_route.py:675-692`) and my probe confirm the local
  record keeps `protocol`. (The remote copy can still be stale because the
  publish failed; that is inherent and unchanged.)
- **Supervisor lease check — FIXED.** `check_identity` now resource-revokes
  when the expected binding has a lease path and the probe reports
  `lease_held: false` (`paperC/src/paperc/e2_route.py:595-596`); the committed
  `test_supervisor_lease_loss_is_a_resource_stop`
  (`paperC/tests/test_e2_route.py:632-650`) and my matrix probe confirm it.
  The check is a resource event, not a protocol identity change, as R3 asked.
- **`flock` side effect — FIXED in source, not yet effective.** The Ada probe
  now checks `os.path.exists(lease)` before running `flock`
  (`paperC/scripts/e2_route_supervisor.py:74-77`), so a missing lease is not
  created. However, this line is inside the generated script that cannot parse
  (B12), so the guard is unreachable in a real launch until B12 is fixed. I
  could not execute the embedded script end to end for the same reason.

## New blocking finding

### B12. The live Ada identity probe command is not valid Python/ shell input, so every real `--identity` launch fails before it can read the proposer

Severity: **blocking**. File/lines:
`paperC/scripts/e2_route_supervisor.py:53-55`, `:75-77`, `:81-83`,
`:85-88`.

`ada_identity_probe` builds a multi-line Python script and sends it as
`"python3 -c " + json.dumps(script)` over ssh (`:85-88`). The remote shell
receives the JSON string, not a shell-quoted command: JSON's `\n` escapes are
literal backslash-n characters to the shell, so Python sees one line beginning
`\nimport json...` and raises:

```
SyntaxError: unexpected character after line continuation character
```

Independently, the paths are prepared with `shlex.quote` (`:53-55`) and then
interpolated into Python *expressions* (`os.path.exists({lease})`,
`ident({gguf})`, `ident({server})`). For normal paths `shlex.quote` returns the
bare path (no quotes), so even a correctly shell-quoted script would be invalid
Python:

```
if os.path.exists(/data1/zli538/r1_locks/gpu2.lock):
SyntaxError: invalid decimal literal
```

(at the `ident(/data1/...)` line for the default paths). `shlex.quote` is
right for the shell command in `remote_state_publish` (`:96`) but wrong for a
Python literal here; `json.dumps` is right for the JSON body but wrong for the
shell command carrying a multi-line script.

Evidence (all local, no SSH): I captured the exact ssh argv, ran its last
element through `bash -c` as the remote shell would, and compiled the raw
script. The shell run failed at line 1 with the line-continuation
`SyntaxError`; compiling the raw script failed at the `ident(...)` line with
`invalid decimal literal`. A shell-faithful end-to-end supervisor run with a
fake ssh returned `rc 3`, `state: revoked`, `revocation_kind: resource`,
`reason: proposer identity probe failed: ... SyntaxError ...`.

Impact: `ada_identity_probe` raises `CalledProcessError` on every call;
`check_identity` catches it as a resource failure
(`paperC/src/paperc/e2_route.py:584-588`); `run()` publishes revoked/resource
and returns 3 (`:660-664`). A real `--identity` launch can therefore never
become ready, and the B11 dead/zombie check, the lease-loss check, and the
lease-existence guard are all unreachable through the CLI. The unit tests miss
this because no test imports `paperC/scripts/e2_route_supervisor.py` or
executes `ada_identity_probe`; the R3 review also read this code without
running it.

Required fix: shell-quote the multi-line script (for example
`shlex.quote(script)`, or pass it via a file/stdin) and use Python literal
quoting such as `json.dumps(str(path))`/`repr()` for `lease`, `gguf` and
`server` inside the script. Preferred: pass the three paths as separate argv
after the `-c` script and read `sys.argv`, so no path is interpolated into
source. Add a test that captures the ssh argv and either runs the `python3 -c`
payload through a shell (local `bash -c`, temp gguf/server files and a missing
lease) and parses the JSON, or factors the script into a helper and
`compile()`s it. The test must exercise the full command, not just the
helper, because the JSON-newline bug is in the outer ssh argument.

## Test coverage gaps

The R3 fix adds 6 tests (38 total). Still not covered by committed tests:

- the live `ada_identity_probe` command (B12);
- the `server_state` branch in isolation (the Z/T test passes start `None`);
- a supervisor-revoked resource state during a hold, including the four
  still-held terminal reasons;
- a real `_attest` remote lease loss / runtime-identity mismatch through the
  full watcher (the lease-hold test uses a custom attest);
- a remote-state publish failure inside `HopSupervisor.run` (the committed
  test calls `publish` directly; my probe only);
- an identity with no `supervisor_state_path`/`--remote-state` (preflight);
- the canonical admission carrying `gguf_identity`/`server_identity`
  (preflight);
- a true watcher-receipt `check_watcher`/`runtime_guard` integration
  (`runtime_guard` is monkeypatched; B1 is parse-level only);
- a malformed `server_pid` type through the CLI (my probe only; the resolver
  test covers the library);
- `checked_unix` Infinity (my probe only; the test covers NaN).

## Carried minors (unchanged, not blocking)

- Paper B detection remains a `/proc/<pid>/cmdline` substring scan on the
  worker only (`paperC/src/paperc/e2_route.py:140-153`), with the broad `p4_`
  token and no Ada-side Paper B/occupancy check; the Ada lease covers GPU
  occupancy only.
- `SUPERVISOR_DEFAULT_*` paths are still Ada defaults when the identity omits
  `gguf_path`/`server_path` (`:211-215`); the a02 preflight must pin them.
- `--allow-no-identity` still publishes `identity_ok: true` with no Ada
  identity (`paperC/scripts/e2_route_supervisor.py:135-136`,
  `paperC/src/paperc/e2_route.py:615`); keep this fixture mode out of a real
  launch.
- The bounded `max_checks` test-mode path stops the children but leaves the
  state file `ready` with no hops (`:718-723`); test artifact only.
- The supervisor signal handler always publishes `kind=RESOURCE` on
  `"supervisor stopped"` (`paperC/scripts/e2_route_supervisor.py:192-197`);
  it is a separate stop path, but it can overwrite a protocol revocation if a
  signal races one.

## Independence and data handling

I am a fresh independent reviewer and did not write the code under review. I
read only published, unsealed repository files (design, a02 draft, prior
reviews, runner source, the a01 admission capture as a field-type fixture, and
the candidate sources). I ran only the unit suites and synthetic in-memory or
local-shell probes above; I made no manager call, no model or `/v1/models` call
to a real endpoint, no SSH, no scheduler, host, roster, worker or sealed-data
access. I did not modify any implementation file; this review record is the
only file written.

## Required before acceptance

1. **Fix B12**: make the generated Ada probe command valid Python and valid
   shell input (shell-quote the multi-line script; use Python literal quoting
   or argv for `lease`/`gguf`/`server`), and add a test that runs the actual
   generated command through a shell or compiles the generated script. Until
   then a real `--identity` launch always exits 3 with a resource revocation
   and can never reach ready.

Optional (recommended with the fix, not blocking): make the dead/zombie test
use a matching non-None start so the `server_state` branch is exercised; add a
test for a supervisor-revoked resource state during a hold; classify every
revoked supervisor resource state as immediate rather than by reason
substring.

## Preflight requirements for the later a02 bound-route step (not code failures)

- Add `supervisor_state_path` to the a02 admission/identity (matching the
  supervisor's `--remote-state`) and bind the same path in the watcher.
- Add the Ada `gguf_identity` and `server_identity` dicts to the a02
  admission/identity (or an equivalent reviewed file-identity binding).
- Pin the a02 `gguf_path`/`server_path` explicitly rather than using the
  resolver defaults.
- Record the preflight evidence for the immediate-revocation rows, including
  the supervisor-revoked-state cases.

NOT ACCEPTED
