# Independent review — Paper B compute task `compute/20261213-10` (D.3c release-watchdog follow-up)

Review date: 2026-12-15 (UTC). Review branch: `review-20261215-10-watchdog-fix`,
created from code tip `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c` in the clean
worktree `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-review-watchdog-fix-20261215`.

## Reviewer independence

I am a fresh independent reviewer for this change set. I did not write the
watchdog fix, the tests or the earlier release watchdog. I did not modify the
main worktree, its staged changes, the code branch or `main`, and I did not
push `main` or force-push anything. The only file committed on this review
branch is this `REVIEW.md`.

Remote work was on TASL-7 only: read-only inspection of the detached job
`d3c-watchdog-fix-suites-20261215b` root `/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215b`
(its logs/process list; nothing in that root or its processes was touched), and
my own focused test run + old-vs-new inherited-fd check in a separate new
unique root `/home/dowling/r1_tracks/d3c_watchdog_fix_review_20261215c`. No real
lease, GPU, model, proposer or production launch was used.

## Verdict

**ACCEPT (with minor findings)** on code/tests — no blocking defect found.

**Matched-suite condition (not yet available at review close).** The detached
job `d3c-watchdog-fix-suites-20261215b` passed its focused watchdog lane
(6 passed, 0 skips) and was still running the matched paper suite at review
close (see §3). Final acceptance remains conditioned on the matched paper
suite completing with **no new FAILED/ERROR test IDs** versus base
`origin/main` `97417f5e` (beyond any already-accepted exclusions). The
coordinator will supply the final suite result so this verdict can be updated
if needed.

## 1. Exact revisions, scope and hashes

- Base `origin/main`: `97417f5e7436b289a743199613d123ae86e6408b`
  - tree `e5182c1c807bea0e1b3142599ca591a2cc70c4bd`
- Code branch `compute-20261215-10-watchdog-fix` at tip
  `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c`
  - tree `1724f047fa9fd8aa165a7c407e7cdbebeed5e24c`
  - parent `92d794f7111d8a5ac09683d7ea5acc87e11067e9`
    (tree `933d5a19c5ab34db28f3c4e39c9fd4fdf3fb609e`)
  - `65e4f7b38` is **test-only**: one line in
    `r1/tests/test_d3c_proposer_release_watchdog.py` (`self.dir.mkdir()` →
    `self.dir.mkdir(parents=True, exist_ok=True)`); the watchdog file is
    unchanged from `92d794f71`.
- Diff scope base..tip: exactly two **new** files, 687 insertions, 0 deletions:
  - `A tools/d3c_proposer_release_watchdog.py` (405 lines)
  - `A r1/tests/test_d3c_proposer_release_watchdog.py` (282 lines)
- No existing file, pin, receipt, authorization or report is modified; the new
  paths do not appear in the base pins. `git diff --check` is clean.
- File SHA-256 at tip:
  - `tools/d3c_proposer_release_watchdog.py`:
    `3cbb56fdd1476ba48f1fa123390f34c3b47dd8f1a8ad73807c273ed6c3516c9f`
    (blob `ce7965f034dca08583ef43e57ffc32ce7dcef0c1`)
  - `r1/tests/test_d3c_proposer_release_watchdog.py`:
    `8bb971ce7e20be93e273f485b51decc051f844c660b6bd2700939a6001e747b6`
    (blob `b519be52bcd0ed4bf408b6ad753ddf9d1ee31d69`)
- Compared with the launch-08 old watchdog bound in addendum I
  (`747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209`), the
  change adds inherited-fd closure, `/heartbeat` + client liveness timeout,
  `trigger`/`heartbeat` record fields, and the new test file; the old
  `/health` and `/release` flow is preserved.

## 2. Correctness — all required points verified

### 2.1 Inherited-fd closure before the lease flock check — PASS

- `main()` calls `close_inherited_fds()` at line 306, after timeout CLI
  validation and **before** opening the token file, constructing the HTTP
  server or serving `/release`; `release()`'s `flock` check happens much later
  (line 257–264), so the inherited `gpu0.lock` descriptor (e.g. fd 9) cannot
  hold the lease when the watchdog checks it.
- `close_inherited_fds()` closes every descriptor above stderr, using
  `/proc/self/fd` (or `/dev/fd`, with an `RLIMIT_NOFILE` fallback), ignoring
  only 0/1/2 and already-closed descriptors.
- Independently confirmed on TASL-7 (new unique review root): old watchdog
  `747f7cc8` under the launch-08 inherited-lock condition returned HTTP 500,
  `status=FAILED`, `lease_lock_free=false`, `errors=[]`; new watchdog under the
  same condition returned HTTP 200, `status=RELEASED`, `lease_lock_free=true`,
  `trigger=http_release` (`tools/d3c_proposer_release_watchdog.py` in review
  root sha256 `3cbb56fd…`). The new focused test asserts these new outcomes, so
  it fails on the old behavior for the inherited-fd reason. (Running the new
  test file unmodified against the old file would fail earlier because the old
  CLI has no `--heartbeat-timeout-s`; the isolated old-argv check above confirms
  the inherited-fd failure itself.)

### 2.2 Heartbeat timeout, bounded release and 60 s requirement — PASS with M1

- Default `DEFAULT_HEARTBEAT_TIMEOUT_S = 30.0`; CLI validates
  `0 < timeout <= 60`. The HTTP server uses `timeout = 0.25` and polls
  `handle_request()` so heartbeat expiry is checked without an HTTP request.
- First heartbeat arms the check (`HeartbeatState.last_monotonic` starts
  `None`; `expired()` is false until `record()`); staging before the first
  heartbeat is therefore never auto-released. Tested explicitly.
- On expiry the watchdog calls `release(..., trigger="heartbeat_timeout")`:
  SIGTERM adapter + llama-server, bounded wait 15 s, SIGKILL remaining with
  bounded wait 5 s, wait up to 10 s for the wrapper's `gpu-lease.json`
  `ended_utc`, else write the fallback; then verify `gpu0.lock` flock free and
  write `release-record.json`.
- Timing: default 30 s timeout + typical release (SIGTERM honored, ~0.1–0.7 s
  measured in launch-08, plus 10 s lease fallback for a SIGKILLed wrapper) is
  ~40–41 s from wrapper death, comfortably inside 60 s with ~5 s heartbeat
  spacing. See M1 for the pathological worst-case bound and configurable max.

### 2.3 Heartbeat auth and endpoint behaviour — PASS

- `/heartbeat` and `/release` both require `X-D3C-Release-Token` equal to the
  token file; wrong/missing token returns HTTP 403 `{"status":"forbidden"}` and
  no release record is written. `/health` remains unauthenticated GET as before
  and now also reports `released` and the heartbeat snapshot.
- `/release` semantics are preserved (HTTP 200 iff `RELEASED`, else 500;
  errors recorded; `Handler.released` stops the server). Old `/health` fields
  (`status`, `pid`, `proposer_dir`, `lease_path`) are preserved.
- Token value is held only in memory: not written to `release-record.json`,
  responses, logs or the fallback lease, and `BaseHTTPRequestHandler` request
  logging is suppressed.

### 2.4 Auto-release record and destructive scope — PASS

- Heartbeat-triggered release writes `release-record.json` with
  `trigger: "heartbeat_timeout"` and a `heartbeat` snapshot (`armed`, `count`,
  `first_heartbeat_utc`, `last_heartbeat_utc`, `silence_s`, `timeout_s`);
  manual `/release` records `trigger: "http_release"`. Fallback lease writes
  `ended_utc`/`held_seconds` via atomic temp + `os.replace`.
- Only PID files `adapter.pid`/`server.pid` whose live `/proc/<pid>/cmdline`
  contains the pinned markers (`d3c_health_adapter.py` / `llama-server`) are
  targeted; the watchdog skips its own PID, does not scan or kill foreign
  processes, and records no wrapper/driver/foreign PID. Response/record contain
  no token or secret.
- Destructive actions are bounded to those two pinned processes plus
  `gpu-lease.json` fallback and `release-record.json` (and the fallback
  `.release.tmp`), matching the old behaviour; no other proposer file is
  modified.

## 3. Test quality and remote evidence

Test file has 6 tests, isolated via `tmp_path`, loopback free ports, dummy
`sleep` subprocesses with marker args, and a temporary `gpu0.lock` — no real
lease, GPU, model or host path. They use Linux `/proc` by design (run on
TASL-7, not macOS). Coverage:

- `test_default_heartbeat_timeout_is_bounded` — constants and `HeartbeatState(0)`.
- `test_health_heartbeat_and_release_require_token` — health snapshot, wrong
  token 403 on `/heartbeat` and `/release`, no record, valid heartbeat arms/counts.
- `test_release_with_inherited_lease_fd_closes_it_and_succeeds` — passes a
  locked lease fd via `pass_fds`, closes parent copy, expects 200 RELEASED,
  `lease_lock_free=true`, targets exactly adapter+server, both killed, watchdog
  exits 0; fails on old watchdog (verified independently above).
- `test_heartbeat_silence_releases_without_http_release_and_writes_fallback_lease`
  — no release while staged/unarmed for >timeout, heartbeat arms, silence
  triggers `heartbeat_timeout` release, fallback lease written, record fields
  and kills asserted, elapsed < 60 s.
- `test_heartbeats_keep_proposer_alive_until_they_stop` — regular heartbeats
  keep both processes alive; after stopping, release triggers with count=5,
  fallback not written when wrapper already ended lease.
- `test_heartbeat_timeout_cli_is_validated` — `60.5` rejected rc=2.

Remote job evidence (read-only): job `d3c-watchdog-fix-suites-20261215b` root
`/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215b`:
- checkouts PASS: paper_tip `65e4f7b38f…` tree `1724f047…`, paper_base
  `97417f5e…`, harness_tip `51c4a169…`;
- focused lane: `6 passed in 15.50s`, zero skips, `focused/compare.json`
  `all_pass=true`, `zero_skips=true`;
- matched suite: at review close `suite/paper-base.log` was still running
  (~26% of the base pass at `2026-12-15T06:14:06Z`); `suite/paper-compare.json`
  did not exist yet and job was still active. **This is the pending matched-suite
  condition in the Verdict.**

My independent run in the new unique review root
`/home/dowling/r1_tracks/d3c_watchdog_fix_review_20261215c` (files copied with
the same sha256 as the tip above): focused pytest **6 passed in 15.45s**; old
watchdog `747f7cc8` inherited-fd harness returned 500/FAILED/lock_free=false and
new watchdog returned 200/RELEASED/lock_free=true/http_release. I created no
tmux job, did not touch the running job root/processes, and left no test
processes running.

## 4. Production-readiness conditions for the next launch prep

Code + tests satisfy the coordinator's fix card at the watchdog/change-set
level (fd closure, heartbeat timeout with bounded release/fallback, tests,
independent review; coordinator records the tip/hash). The launch wrapper is
**not** part of this diff and must still implement, in the next launch prep:

1. **Heartbeat:** send `POST /heartbeat` with `X-D3C-Release-Token` to the
   watchdog's Tailscale address every ~5 s while the wrapper/driver is alive;
   send the first heartbeat as soon as the driver starts (staging before the
   first heartbeat is deliberately not auto-released; a wrapper SIGKILLed
   before its first heartbeat is not protected by the timeout). Treat
   heartbeat failures visibly in wrapper logs; do not print the token.
2. **Close fd 9 when launching the watchdog:** launch it with the lease
   descriptor closed (`9>&-` or equivalent `close_fds`), in addition to the
   watchdog's own `close_inherited_fds()` self-guard. The proposer helper owning
   the lease must keep the lease until release and close its descriptor / write
   `gpu-lease.json` end on exit so the watchdog's flock check is free.
3. **Release on exit:** keep the wrapper's `EXIT`/`INT`/`TERM`/`HUP` trap that
   POSTs `/release` on any driver exit, preserves the driver rc, keeps the
   token file mode `0600` and out of evidence, and binds the watchdog to the
   Tailscale interface (never `0.0.0.0`, never main).
4. **Gate A:** verify the watchdog is live and staged (`/health` shows
   `released=false`, `heartbeat.armed=false` before the first heartbeat), then
   verify heartbeats arm it (`armed=true`) once the wrapper/driver starts;
   retain the G8-2 per-round wrapper/driver PID check as a fallback.
5. **Do not restart/launch now:** no production launch, lease or proposer start
   is authorized; this review performed none.

## Findings

### Blocking

None.

### Major

None.

### Minor

- **M1 — 60 s bound is tight / max timeout leaves no release budget.** With
  default 30 s and the code's own bounded waits (15 s SIGTERM + 5 s SIGKILL
  wait + 10 s lease-end wait = 30 s), plus the 0.25 s accept poll and record
  writing, a pathological SIGKILL release can nominally reach ~60.25 s+ from
  wrapper death (if SIGKILL occurs immediately after a heartbeat and processes
  ignore SIGTERM for the full 15 s and SIGKILL reaping takes the full 5 s).
  Normal/SIGTERM-respecting release is ~40–41 s from wrapper death (10 s
  fallback), and the tests verify elapsed < 60 s with a 1 s timeout, so I do not
  consider this blocking. Also `--heartbeat-timeout-s` accepts up to 60 s,
  which alone breaks the 60 s requirement if used. Recommend capping
  `MAX_HEARTBEAT_TIMEOUT_S` to ≤25 s (or reducing the lease/SIGKILL waits) and
  pinning the default exactly at 30.0 s in a test.
- **M2 — test coverage nits.** `test_default_heartbeat_timeout_is_bounded`
  checks `<= 60` rather than `DEFAULT == 30.0` (and does not assert the
  timeout+release bound); the CLI validation test covers only 60.5, not 0 or a
  negative value; missing-header (not just wrong token) 403 is not asserted;
  the default-30 s expiry is not run end-to-end (tests use 1.0 s for speed).
  None affects isolation or the required coverage.
- **M3 — 404 keep-alive on single-threaded server.** `do_GET`/`do_POST`
  unknown-path 404 responses do not set `close_connection = True` (the known
  endpoints do). A persistent HTTP/1.1 client hitting a 404 could hold the
  single-threaded `HTTPServer` in `handle_request()` and delay heartbeat
  polling; low risk because only trusted clients use known paths, but setting
  `close_connection = True` on all responses would harden it.
- **M4 — auto-release failure is terminal with exit 0.** On a heartbeat-timeout
  release exception or failed status, the watchdog writes a FAILED record and
  sets `released=True`, exiting 0 without retry; the wrapper is expected dead in
  this path. Recorded for launch ops: keep the G8-2/manual `/release` fallback
  and check the record status.

## Key commands/results

```text
git rev-parse HEAD / HEAD^{tree}  -> 65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c / 1724f047fa9fd8aa165a7c407e7cdbebeed5e24c
git diff --name-status origin/main HEAD -> A r1/tests/test_d3c_proposer_release_watchdog.py; A tools/d3c_proposer_release_watchdog.py
shasum -a 256 tools/d3c_proposer_release_watchdog.py r1/tests/test_d3c_proposer_release_watchdog.py
  -> 3cbb56fdd1476ba48f1fa123390f34c3b47dd8f1a8ad73807c273ed6c3516c9f / 8bb971ce7e20be93e273f485b51decc051f844c660b6bd2700939a6001e747b6
python3 -m py_compile ...                              -> ok
TASL-7 job focused: 6 passed in 15.50s, 0 skips
TASL-7 review-root focused: 6 passed in 15.45s
TASL-7 old vs new inherited-fd: old -> 500 FAILED lease_lock_free=false; new -> 200 RELEASED lease_lock_free=true trigger=http_release
TASL-7 matched suite: still running at review close (paper-base ~26% at 06:14:06Z); paper-compare.json pending
```

**Verdict: ACCEPT (with minor findings M1–M4), subject to the pending matched
paper suite condition stated above.**
