# Independent review — Paper B compute task `compute/20261213-10` (D.3c release-watchdog hardening)

Review date: 2026-12-15 (UTC). Review branch: `review-20261215-10-watchdog-hardened`
(designated name; this worktree is detached at the code tip and I made no
branch/commit change). Worktree:
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-review-watchdog-hardened-20261215`.

## Reviewer independence

I am a fresh independent reviewer for this change set. I did not write the
watchdog, heartbeat sender, tests or earlier watchdog revision. I did not
modify code, the production worktree, `main`, the code branch or any remote
host; the only file I wrote is this `REVIEW.md`. I started no remote job,
lease, GPU, model, proposer or production launch. I only read local files and
locally copied TASL-7 job evidence, and ran local syntax/import checks
(`py_compile` of the three files). Remote test results below are cited from the
copied job-c evidence, not claimed as tests I ran.

## Verdict

**ACCEPT WITH MINORS** — no blocking defect found; requirements 1–5 met.
Findings M1–M5 are minor. Final launch readiness still depends on the launch
wrapper implementing §6.

## 1. Exact revisions, scope and hashes

- Base `origin/main`: `97417f5e7436b289a743199613d123ae86e6408b`
  (tree `e5182c1c807bea0e1b3142599ca591a2cc70c4bd`)
- Parent: `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c`
  (tree `1724f047fa9fd8aa165a7c407e7cdbebeed5e24c`; includes accepted
  watchdog/tests `92d794f71` and fixture fix)
- Code tip: `8f137627efdddde2d6cda92ee493057310930830`
  (tree `5c49550835c5a79c3a4966623e60822f8f0bef47`)
- Diff scope `base..tip`: exactly three files, all new relative to base (931
  insertions); `parent..tip`: 291 insertions / 47 deletions across the same
  three: `tools/d3c_proposer_release_watchdog.py` (modified, 432 lines),
  `tools/d3c_proposer_heartbeat.py` (new, 129 lines),
  `r1/tests/test_d3c_proposer_release_watchdog.py` (modified, 370 lines).
  No other file/pin/report touched; `git diff --check` clean.
- File SHA-256 at tip:
  - `tools/d3c_proposer_release_watchdog.py`:
    `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05`
    (blob `1ff04b0991f80427ab8045b9c5d98ad63b5d3882`)
  - `tools/d3c_proposer_heartbeat.py`:
    `a0192dc408fd0225a8275b2308cb47a8f0e76469d78d800e4805459e8bd1568b`
    (blob `95d84831e69971ad0c8d8981fba8216ca06bce57`)
  - `r1/tests/test_d3c_proposer_release_watchdog.py`:
    `ce4c2fc737ea146fb1521fa1fa421821d9732314c4a40db45b7f9d05273943e7`
    (blob `c779f256315a14cdb730486e29f2b6a4f91a0994`)

## 2. Per-requirement correctness

### 2.1 Heartbeat timeout bounded (<=20 s), worst-case release <=60 s — PASS

- `DEFAULT_HEARTBEAT_TIMEOUT_S = 20.0`, `MAX_HEARTBEAT_TIMEOUT_S = 20.0`;
  CLI rejects outside `(0, 20]` (`20.5` → rc=2, tested); `HeartbeatState(0)`
  raises. First heartbeat arms the timeout; prior to arming no auto-release.
- Worst case from last accepted heartbeat: 20 s silence + 0.25 s poll + 15 s
  SIGTERM wait + 5 s SIGKILL wait + 10 s lease-end wait + record write
  ≈ 50.25 s (<60 s). With sender defaults (5 s interval/timeout), detection
  adds ≤~5 s → ≈55.25 s. See M3/M4 for configurable sender values and test
  coverage. Expiry calls `trigger_release("heartbeat_timeout")` and records
  `trigger` + heartbeat snapshot.

### 2.2 Non-blocking HTTP / per-request timeout <=20 s; stalled-client test — PASS

- `ThreadingHTTPServer` with `Handler.timeout = HANDLER_TIMEOUT_S = 5.0`
  (≤20 s); main thread keeps 0.25 s `handle_request()` polling, so a stalled
  client cannot delay expiry/release. Unknown/known replies set
  `close_connection = True` (closing the prior 404 keep-alive nit).
- `test_stalled_client_does_not_block_health_or_release` holds a partial
  `GET /health` socket open and verifies concurrent `/health`, `/heartbeat`,
  `/release` all succeed.

### 2.3 Sender tied to wrapper and driver PIDs; token safety; failure mode — PASS with M1/M2

- `tools/d3c_proposer_heartbeat.py` checks both `--wrapper-pid` and
  `--driver-pid` before every POST and during sleep via `os.kill(pid, 0)` plus
  `/proc/<pid>/stat` state != `Z` (zombie = gone). If either dies it logs
  `HEARTBEAT_STOPPED ... reason=wrapper_gone|driver_gone` and exits 0; the
  watchdog then releases by `heartbeat_timeout`. Not a shell loop.
- Token is read from `--token-file`, sent only in `X-D3C-Release-Token`, and
  never printed/logged (failure lines log only code/error type/count); test
  asserts token absent from stderr.
- Failed heartbeats: logged each failure, retried next interval; after
  `--max-failures` (default 3) prints `HEARTBEAT_FATAL` and exits 1; `--once`
  returns 0/1. Wrapper alert + G8-2/release fallback is a launch obligation
  (§6).
- Test `test_heartbeat_sender_stops_when_wrapper_is_killed_and_watchdog_releases`
  SIGKILLs only the wrapper (driver alive), asserts count stops growing, sender
  exits 0, `trigger == "heartbeat_timeout"`, status `RELEASED`, adapter/server
  reaped, elapsed <60 s. M1: `process_alive()` checks liveness/zombie but not
  identity (no start-time/cmdline), and watchdog ignores PIDs in `/heartbeat`
  body; PID-reuse window is theoretical. M2: driver-loss path implemented but
  not directly tested (only wrapper SIGKILL + failed POST are).

### 2.4 fd closure, auth, record, release semantics/scope — PASS

- `close_inherited_fds()` runs at `main()` line 321, after timeout validation
  and **before** reading token (324), constructing server (408), serving
  endpoints, and before the lease `flock` check in `release()` (272). It closes
  every fd >2 via `/proc/self/fd` or `/dev/fd` with `RLIMIT_NOFILE` fallback.
- `/heartbeat` and `/release` require `X-D3C-Release-Token`; wrong or missing
  token → 403 `forbidden`, no record. `/health` is unauthenticated and reports
  `released` + heartbeat snapshot; unknown routes 404. Tested.
- `release-record.json` includes `trigger` (`heartbeat_timeout` /
  `http_release`) and heartbeat snapshot (`armed`, `count`, first/last UTC,
  `silence_s`, `timeout_s`). `HeartbeatState` is lock-protected under the
  threaded server; one `release_lock` serializes releases.
- `release()` signals only PIDs from `adapter.pid`/`server.pid` whose live
  `/proc/<pid>/cmdline` contains the pinned markers, skips its own PID, and
  writes only `gpu-lease.json` fallback (atomic temp + `os.replace`) and
  `release-record.json`. Failed releases recorded with `status: FAILED` /
  `errors` in both `release()` and exception path; response 200 only for
  `RELEASED`, else 500. No token/secret in record/response/logs.

## 3. Evidence / tests verification (local copies of TASL-7 job c)

Evidence root:
`/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-r3-compute-items-20261215/reports/20261215-10-r3-compute-items/evidence/job-c-pass/`
(job `d3c-watchdog-fix-suites-20261215c`, TASL-7, `DONE 2026-12-15T07:29:25Z`).
Local hashes match `evidence/SHA256SUMS`; test artifacts match
`job-c-pass/SHA256SUMS`:

- `run.log` local `ff02b984…` (job-c remote entry `f9156bb3…` equals local
  `run.log` minus final `DONE` line — checksum taken before final append;
  parent `evidence/SHA256SUMS` matches local). Checkout line confirms
  paper_tip `8f137627…` tree `5c495508…`, base `97417f5e…`, harness
  `51c4a169…`.
- `focused/compare.json`
  `9dd4d388486554214aec4d77a29f2b244f979b3fb97bb981f2e374018da9b38b`:
  `all_pass=true`, `zero_skips=true`, watchdog `passed=9`, `skipped=false`,
  `"9 passed in 18.34s"`. `focused/watchdog.log`
  `8e9dfc2cef763d358b5180b1046d89bd0b3b0798e34a3bd1ef3b286edfbff722`:
  `9 passed in 18.34s`.
- `suite/paper-compare.json`
  `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865`:
  base (97417f5e) 97 failed / 6573 passed / 123 skipped / 11 errors; tip
  (8f137627) 97 failed / 6582 passed / 123 skipped / 11 errors (exactly +9
  passed); `new_failure_error_ids=[]`, `missing_failure_error_ids=[]`,
  `excluded_ids=[]`, both 108-ID failure/error sets equal,
  `zero_new_failures=true`, skipped equal (123).
- `suite/paper-base.log` `d58fcb66…` and `suite/paper-tip.log` `cfa4a596…`
  summaries match.
- Focused lane by inspection covers: timeout/handler constants, token/404,
  inherited lease fd closure, silence release + fallback lease, keep-alive,
  CLI validation, stalled client, SIGKILL wrapper + timeout release, failed-POST
  nonzero exit without token.
- `job-b-failed` (old tip `65e4f7b38`, focused 6 passed 0 skipped) stopped its
  matched suite on 13 "new" IDs in `test_trackp_cli.py`, `test_trackp_e0_v2.py`,
  `test_trackp_model.py` etc. All 13 are in the hardened job-c **base**
  failure set (job-b base also had 3 extra IDs absent from job-c base under
  `test_trackp_sft.py` / `test_trackp_trainer.py`), i.e. environment-sensitive
  heavy tests, not caused by the watchdog diff. Job-c reran base and tip
  symmetrically with zero new IDs, so job-b does not bear on the hardened tip.

## 4. Findings

### Blocking

None.

### Minor

- **M1 — PID identity not checked, only liveness.** `process_alive()` uses
  `kill(pid, 0)` + zombie state, without start-time/cmdline identity; watchdog
  ignores PIDs in `/heartbeat` body. PID reuse during a beat interval is an
  unlikely edge; start-ticks/cmdline identity at sender start would close it.
- **M2 — Driver-loss test missing.** Sender handles driver death
  (`reason=driver_gone`) but only wrapper SIGKILL and failed-POST are tested.
  Add SIGKILL-driver-while-wrapper-alive test (sender exits 0, watchdog
  releases via `heartbeat_timeout`) and cover in Gate A.
- **M3 — Sender allows cadence/timeout values that can break the 60 s bound.**
  Defaults (`--interval 5`, `--timeout 5`, `--max-failures 3`) are safe, but
  `--interval` accepts up to 60 s (exceeding watchdog 20 s timeout → release of
  a live proposer) and `--timeout` up to 20 s (hung POST + 20 s timeout +
  30.25 s release can exceed 60 s). Launch must use defaults / interval ~5 s,
  timeout ≤5 s; optionally narrow CLI bounds.
- **M4 — Bound/stall test coverage partial.** Tests pin constants and assert
  elapsed <60 s for prompt release and 10 s lease fallback, but no test makes
  SIGTERM-ignoring adapter/server consume full 15 s + 5 s waits, and stalled-test
  checks concurrent responsiveness/explicit `/release` rather than expiry with
  stalled socket still open. Structural bound (~50.25 s, ≤~55.25 s with defaults)
  is clear.
- **M5 — Cosmetic race/dead parameter.** If expiry fires during an in-flight
  HTTP `/release`, main loop waits on `release_lock`, returns existing
  `http_release` record and still prints a `..._HEARTBEAT_TIMEOUT` line with
  the HTTP elapsed time. `trigger_release(..., record_trigger=...)` unused.
  No effect on release outcome.

## 5. Key commands/results

```text
git rev-parse HEAD / HEAD^{tree} -> 8f137627efdddde2d6cda92ee493057310930830 / 5c49550835c5a79c3a4966623e60822f8f0bef47
git rev-parse 97417f5e^{tree} -> e5182c1c807bea0e1b3142599ca591a2cc70c4bd
git rev-parse 65e4f7b38^{tree} -> 1724f047fa9fd8aa165a7c407e7cdbebeed5e24c
git diff --name-status 97417f5e..8f137627e -> 3 new files (watchdog, heartbeat, tests)
git diff --check 97417f5e..8f137627e -> clean
sha256sum <3 files> -> 9f76088f… / a0192dc4… / ce4c2fc7… (see §1)
python3 -m py_compile <3 files> -> OK
job-c focused -> 9 passed in 18.34s, 0 skipped, all_pass=true
job-c matched suite -> 0 new FAILED/ERROR IDs; skipped 123 both; passed 6573 -> 6582 (+9)
```

## 6. Launch-wrapper requirements carried forward

Launch wrapper is not in this diff; next launch prep must implement (no
launch/lease authorized by this review):

1. **Pass real PIDs to sender.** Start `tools/d3c_proposer_heartbeat.py` with
   `--wrapper-pid <original wrapper PID>` and `--driver-pid <driver PID>`
   (long-lived processes, not a subshell/shell loop), `--token-file <0600>`,
   defaults / `--interval 5`, `--timeout 5`, `--max-failures 3` (keep beat ~5 s,
   timeout ≤5 s). Do not use a separate sleep loop that keeps beating after
   wrapper exit.
2. **Failed heartbeat handling.** Treat sender exit 1 / `HEARTBEAT_FATAL`
   visibly in wrapper logs (never token), alert/release via wrapper trap and
   rely on G8-2; sender exit 0 on `wrapper_gone`/`driver_gone` is expected and
   lets watchdog release by timeout.
3. **Watchdog launch hardening.** Bind to Tailscale only (never `0.0.0.0`/main);
   start with lease descriptor closed (`9>&-` or equivalent) in addition to
   `close_inherited_fds()`; token file mode `0600`, out of evidence, not logged.
4. **Gate A runtime tests.** `/health` staged (`released=false`,
   `heartbeat.armed=false`) then armed after beats; SIGKILL wrapper alone →
   sender stops, `heartbeat_timeout` release <60 s, adapter/server gone,
   `release-record.json` has trigger + heartbeat snapshot +
   `lease_lock_free=true`, sender exit 0; repeat for SIGKILL driver alone;
   verify wrapper trap `/release` and failed-POST nonzero exit without token.
5. **Fallback/observability.** Keep G8-2 wrapper/driver checks and manual
   `/release`; check record `status` and record any failed release.

**Verdict: ACCEPT WITH MINORS (M1–M5); no blocking issue.**
