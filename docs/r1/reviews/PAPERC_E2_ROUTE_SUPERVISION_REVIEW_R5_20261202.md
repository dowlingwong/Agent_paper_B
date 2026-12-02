# Independent review R5 of the Paper C E2 a02 route watcher and Mac supervisor

Task `compute/20261202-02`. Candidate tip `4e7b5c310` on
`compute-20261202-02-e2-route-supervisor`, parent `581a42f8f` (the R4 reviewed
tip). The task base is `5f518a9d`; the review branch is
`compute-20261202-02-e2-route-supervisor-review`.

Code-Commit: 4e7b5c310362ef673e2d3b0f0a46aa379debf979
Base: 5f518a9dce35750dcef2a9fd823739b42705f4b5
Verdict: ACCEPTED WITH MINORS

## Scope and method

I read the R4 review and its blocking B12, the R5 fix diff
(`581a42f8f..4e7b5c310`), the complete current
`paperC/scripts/e2_route_supervisor.py`, the two new tests, and the unchanged
watcher/supervisor library code. I merged the candidate normally (`git merge
--no-edit 4e7b5c310`, merge commit `53731fb2`) and re-ran the focused suites.
I reproduced B12 with the actual ssh command shape -- a real `subprocess.run`
of `ssh ... python3 - <quoted args>` through a fake `ssh` executable that joins
its command words and hands them to a shell with the program on stdin -- not
only by compiling the Python payload. No implementation file was modified;
this review record is the only file written.

The review worktree's code tree equals the candidate: before this record,
`git diff --stat 4e7b5c310 HEAD -- paperC` was empty, and
`git diff --name-status 4e7b5c310 HEAD` listed only the R1-R4 review
documents.

## Commands and results

Run from this worktree:

```sh
PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_route.py -q
# 40 passed in 0.23s

PYTHONPATH=paperC/src ../../.venv/bin/python -m pytest paperC/tests/test_e2_pilot.py paperC/tests/test_e2_reissue.py -q
# 23 passed, 9 skipped in 1.10s

../../.venv/bin/python -m py_compile paperC/src/paperc/e2_route.py paperC/scripts/e2_route_watch.py paperC/scripts/e2_route_supervisor.py
# exit 0

git diff --check origin/main..HEAD
# exit 0 (origin/main = d15d8306c)
```

The 9 skips are environment-only: 8 are
`test_pinned_harness_guarded_root` at `paperC/tests/test_e2_pilot.py:150`
because `AR_HARNESS_ROOT` is unset, and 1 is
`test_openai_transport_exception_keeps_its_classification` at
`paperC/tests/test_e2_reissue.py:217` because optional `openai` is absent. I
did not run the full `r1/tests` suite (it needs
`AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/harness9b` and is being
run separately by the writer); the two focused suites above are my evidence.

Independent probes, all local (no SSH, GPU, or external network):

- **B12, faithful ssh shape.** I put a fake `ssh` executable first on `PATH`.
  It skips the `-o` option pairs and the destination, joins the remaining
  command words with spaces exactly as OpenSSH does, and runs them through
  `bash -c`, with the program on stdin. The real `ada_identity_probe` then
  invoked the real `subprocess.run`. Captured argv:
  `ssh -o BatchMode=yes -o ConnectTimeout=5 user@host python3 - 999999
  '<lease path>' '<gguf path>' '<server path>'`; the program arrived on stdin
  and the result was valid JSON with `server_pid: 999999`, `server_state: "X"`,
  `server_process_started: null`, `lease_held: false`.
- **B12, hostile paths.** The same probe with paths containing spaces, a single
  quote, a double quote, a newline and a backslash returned the correct file
  sizes, so `shlex.quote` survives the remote shell.
- **B12, missing/held/absent lease.** A missing lease remained absent and
  reported `lease_held: false`; a fake `flock` returning 1 reported
  `lease_held: true`; a missing `flock` binary (OSError) reported
  `lease_held: false` instead of aborting the probe.
- **`remote_probe`.** The same fake-ssh harness plus a loopback
  `http.server` fixture returned normally for `gemma4_31b` and raised
  `CalledProcessError` (rc 1) for a wrong model. The ssh argv tail was
  `python3 - 51448 wrong_model`; the port and model were argv entries, not
  interpolated into the program.
- **Old B12 reproduction.** The previous multi-line `python3 -c` command and
  bare `shlex.quote` path interpolation are gone: the program compiles, the
  paths are absent from the program text, and the end-to-end probe succeeds.
- **Prior findings re-probed.** The B11 matrix (X/None, Z/T/t with matching
  start, S/healthy, S/changed start, S/lost lease), the B9 immediate hold
  reasons, NaN `checked_unix`, and malformed PID types all behave as in R4 (see
  dispositions below).

## B12 disposition -- FIXED

The two independent defects I reported in R4 are both removed:

- `ADA_IDENTITY_SCRIPT` and `REMOTE_PROBE_SCRIPT` are constants and use
  `sys.argv` (`paperC/scripts/e2_route_supervisor.py:42-89`); no identity path
  or model is interpolated into the program text.
- `_ssh_python` sends the program on ssh stdin as `python3 -` and passes every
  input as a separately `shlex.quote`d argv entry
  (`paperC/scripts/e2_route_supervisor.py:92-99`). This is the correct
  `ssh host python3 - <quoted args>` shape: the shell-quoted argv survives the
  remote shell, and the multi-line program never passes through shell quoting.
- `ada_identity_probe` and `remote_probe` use `_ssh_python`
  (`:102-113`); `flock` absence is caught as `OSError`
  (`:75-82`), keeping the probe testable off Ada.
- New committed tests load the supervisor module via importlib, capture the
  ssh argv/stdin, compile the program, simulate the remote shell with
  `bash -c`, run against paths with a space and a single quote, and parse the
  JSON (`paperC/tests/test_e2_route.py:704-749`); the `/v1/models` probe's
  argv shape is covered at `:751-772`.

My fake-ssh-binary probe (above) reproduces the real command shape rather than
only the payload, and confirms the B12 failure is gone. The missing-lease and
`flock`-OSError paths also work.

## B11 disposition -- FIXED (unchanged from R4)

`check_identity` still classifies a dead/zombie/stopped/traced proposer
(`server_state` X/Z/T/t) or an unusable start tick as
`(False, "bound proposer is not running", RESOURCE)` before comparing identity
(`paperC/src/paperc/e2_route.py:590-593`). My matrix probe reconfirmed that
Z/T/t with a *matching* start resource-revoke, and the committed test
`test_supervisor_dead_or_zombie_proposer_is_a_resource_stop`
(`paperC/tests/test_e2_route.py:609-630`) asserts the resource stop.

**MINOR (test isolation) remains:** that test still passes
`server_process_started: None` for every state, so the `server_state` branch at
`:590` is not exercised independently; the `start_ticks(...) is None` branch at
`:592` produces the result. A test with a matching non-None start and state
Z/T would lock the state check in. The implementation itself is correct.

`server_state` is still not published in the supervisor state
(`paperC/src/paperc/e2_route.py:607-623`). R3 marked this optional; the
supervisor revokes before publishing a bad state, so it is not a defect.

## B9 residual disposition -- FIXED for the reported cases; MINOR residual remains

`"bound proposer is not running"` and `"route did not recover"` are still in
`IMMEDIATE_RESOURCE_REASONS` (`paperC/src/paperc/e2_route.py:406-416`), and a
revoked supervisor resource state propagates its reason (`:342-345`). My
real-`_supervisor_state` probe returned `__revoked__` for both.

**MINOR residual (not blocking):** the fix matches reason substrings, not the
supervisor's terminal state. Four terminal supervisor reasons still hold until
the 20-second limit: `"initial route verification failed"`, `"route
verification did not recover"` (bounded `max_checks` test path), `"proposer
identity probe failed: TimeoutError"`, and `"supervisor stopped"`. All still
close admission within the bound (resource), so this is not a safety hole; a
typed immediate-resource error for any revoked supervisor resource state
(while keeping `"restarting"` as a hold) would remove the whitelist.

## B3 residual preflight bindings -- PREFLIGHT-ONLY, still open for a02

This remains a **later a02 bound-route preflight requirement, not a code
failure**, and is not blocking this unit. Verified again with the actual a01
admission capture:

- No `supervisor_state_path`: `resolve_supervisor_identity` returns `state=""`
  (`paperC/src/paperc/e2_route.py:253-256`), the supervisor starts without a
  remote publish, and the watcher fails closed with "no supervisor state is
  bound" (`:323-326`).
- No `gguf_identity`/`server_identity`: the admission carries
  `gguf_sha256`/`server_sha256`, so the supervisor probes/publishes the file
  identities but neither side compares them unless the preflight adds the two
  dicts (`:378-381`, `:620-621`).
- The CLI still accepts a real `--identity` launch with no state path rather
  than refusing it (`paperC/scripts/e2_route_supervisor.py:177-189`); the
  watcher fails closed. This is a defense-in-depth minor, not a code failure.
- `SUPERVISOR_DEFAULT_*` paths are still Ada defaults when the identity omits
  `gguf_path`/`server_path`; the preflight must pin the a02 paths.

## Previously carried minors -- dispositions

- **Malformed PID `TypeError` -- FIXED.** The resolver validates the PID with a
  `ValueError` path (`paperC/src/paperc/e2_route.py:241-244`); the committed
  test is `:652-656`. **MINOR residual:** `int(1.5)` and `int(True)` still
  coerce to 1; a JSON identity with a non-integral/bool PID is accepted. Not
  material.
- **NaN `checked_unix` -- FIXED.** `math.isfinite` rejects NaN/Infinity/missing
  (`paperC/src/paperc/e2_route.py:337-338`); the committed test at `:658-673`
  covers NaN; my probe also covered Infinity/missing.
- **Publish-failure kind -- FIXED.** `kind or RESOURCE`
  (`paperC/src/paperc/e2_route.py:634`); the committed test at `:675-692` and
  my probe preserve `protocol`. The remote copy can still be stale because the
  publish failed; that is inherent.
- **Supervisor lease check -- FIXED.** `check_identity` resource-revokes when
  the expected binding has a lease path and the probe reports
  `lease_held: false` (`paperC/src/paperc/e2_route.py:595-596`); the committed
  test at `:632-650` and my matrix probe confirm it.
- **`flock` side effect -- FIXED and now reachable.** The probe checks
  `os.path.exists(lease)` before `flock`
  (`paperC/scripts/e2_route_supervisor.py:75-82`). With B12 fixed this guard is
  effective: my missing-lease probe left the file absent. `flock` absence is
  caught as `OSError`.
- **Bounded `max_checks` state left `ready` with no hops -- MINOR, unchanged.**
  Test-mode artifact (`paperC/src/paperc/e2_route.py:718-723`).
- **Broad Paper B scan -- MINOR, unchanged.** `/proc/<pid>/cmdline` substring
  scan with `p4_` on the worker only (`:140-153`); no Ada-side Paper B check.
- **Hard-coded resolver defaults -- PREFLIGHT, unchanged** (see B3 above).
- **`--allow-no-identity` publishes `identity_ok: true` -- MINOR, unchanged.**
  Fixture mode only (`paperC/scripts/e2_route_supervisor.py:159-160`,
  `paperC/src/paperc/e2_route.py:615`); keep it out of a real launch.
- **Signal handler always publishes `kind=RESOURCE` -- MINOR, unchanged.**
  `paperC/scripts/e2_route_supervisor.py:216-221`; a signal can overwrite a
  protocol revocation on the stop path.
- **No true `check_watcher`/`runtime_guard` integration -- MINOR coverage gap,
  unchanged.** `runtime_guard` is monkeypatched; B1 remains parse-level.

## New minors found in R5

- **The new Ada test is not Linux-portable.** It uses PID 7 and asserts
  `server_state == "X"` / `server_process_started is None`
  (`paperC/tests/test_e2_route.py:724,745-746`). That holds on this macOS host
  (no `/proc`), but on Linux PID 7 normally exists, `/proc/7/stat` is readable,
  and the assertions fail. Use a PID above `pid_max` (for example
  `2**31 - 1`), or run the program against a synthetic proc root. Not blocking
  because the implementation is correct and the suite passes in this review
  environment, but it will fail if the route tests are run on the Linux
  deployment host.
- **The committed Ada test does not assert the lease path is absent from the
  program text** (`paperC/tests/test_e2_route.py:731-733` checks only gguf and
  server), and it exercises the missing-lease branch only. My fake-ssh probes
  covered the lease argv and the `flock` held/absent cases.
- **The `/v1/models` test does not execute the program**, only compiles it and
  checks argv (`paperC/tests/test_e2_route.py:751-772`); an argv-index mistake
  in `REMOTE_PROBE_SCRIPT` would not be caught. My loopback probe executed it.
- **`_ssh_python` hardcodes `ConnectTimeout=5`** and ignores the caller's
  `timeout` for the connect phase (`paperC/scripts/e2_route_supervisor.py:95`);
  behavior is unchanged for the default, but a caller passing a different
  timeout only changes the local subprocess budget. It also captures remote
  stderr and then drops it from the published failure reason (observability
  only; `CalledProcessError.stderr` is available).

## Remaining test coverage gaps

- the `server_state` branch in isolation (see B11 minor);
- a supervisor-revoked resource state during a hold, especially the four
  still-held terminal reasons;
- a real `_attest` remote lease loss / runtime-identity mismatch through the
  full watcher (the lease-hold test uses a custom attest);
- a remote-state publish failure inside `HopSupervisor.run` (my probe only);
- an identity with no `supervisor_state_path`/`--remote-state` (preflight);
- the canonical admission carrying `gguf_identity`/`server_identity`
  (preflight);
- a true watcher-receipt `check_watcher`/`runtime_guard` integration;
- a malformed `server_pid` type through the CLI (library test only);
- `checked_unix` Infinity (NaN is tested; Infinity is my probe only);
- `flock` absent/held paths for the embedded Ada program (my probe only).

## Independence and data handling

I am a fresh independent reviewer and did not write the code under review. I
read only published, unsealed repository files (the R4 review, the fix diff,
the supervisor/watcher sources, the new tests, and the a01 admission capture as
a field-type fixture). I ran only the unit suites and the local synthetic
probes above; I made no manager call, no model or `/v1/models` call to a real
endpoint, no SSH, no scheduler, host, roster, worker or sealed-data access. The
loopback HTTP fixture was in-process on `127.0.0.1` and used no external
network. I did not modify any implementation file; this review record is the
only file written.

## Required before acceptance

None. B12 is fixed and independently verified, and the earlier blocking B11
remains fixed. The items above are MINOR or PREFLIGHT-ONLY.

Recommended with the next touch:

1. Make the new Ada test portable (use a PID above `pid_max` or a synthetic
   `/proc`), and assert the lease path is absent from the program text.
2. Add a loopback execution test for `REMOTE_PROBE_SCRIPT`.
3. Make the B11 dead/zombie test use a matching non-None start so the
   `server_state` branch is exercised.
4. Consider typing a revoked supervisor resource state as an immediate
   resource error instead of the reason-substring list.

## Preflight requirements for the later a02 bound-route step (not code failures)

- Add `supervisor_state_path` to the a02 admission/identity (matching the
  supervisor's `--remote-state`) and bind the same path in the watcher.
- Add the Ada `gguf_identity` and `server_identity` dicts to the a02
  admission/identity (or an equivalent reviewed file-identity binding).
- Pin the a02 `gguf_path`/`server_path` explicitly rather than using the
  resolver defaults.
- Record the preflight evidence for the immediate-revocation rows, including
  the supervisor-revoked-state cases.

ACCEPTED WITH MINORS
