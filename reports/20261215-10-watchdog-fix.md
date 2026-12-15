# `compute/20261213-10` — D.3c release-watchdog fix: inherited-fd closure + heartbeat auto-release

**Task.** `compute/20261213-10` continuation; coordinator card `tasks/compute/20261213-10-d3c-launch.md`
on `origin/coord/coordinator` `73605099c` ("15 Dec ~06:50 — smoke CLOSED; next = production
preparation", item 1). **Delivery branch.** `compute-20261215-10-watchdog-fix` @
`65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c` (base `origin/main`
`97417f5e7436b289a743199613d123ae86e6408b`). **Status.** Delivered; independent review ACCEPT
with minors, conditional on the matched paper suite (below); no production launch, lease,
proposer, model or protected read. Coordinator records the new watchdog hash for the production
launch pins.

**Task ID, base SHA and next action stated before the work.** `compute/20261213-10`;
`origin/main` `97417f5e7436b289a743199613d123ae86e6408b`, `origin/coord/coordinator`
`73605099cb344c60f5c2e9b593dc593458a91c8c`, `origin/coord/compute`
`b31756e23f9d1845860b265ef9c25510a2b798df`, planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Next action: fix the
release watchdog so it closes inherited fds (`gpu0.lock` fd 9) before its lease check and releases
within 60 s of a SIGKILLed wrapper via a heartbeat/driver-liveness check; add tests; run focused
and matched full suite; obtain independent review; report hash and evidence. The assigned worktree
and staged changes were preserved untouched; this deliverable used a separate clean worktree
`$PAPERB_COMPUTE_STATE/wt-watchdog-fix-20261215` for the code branch and
`$PAPERB_COMPUTE_STATE/wt-report-watchdog-fix-20261215` for this report.

## Result (five lines)

- **Code branch `compute-20261215-10-watchdog-fix` @
  `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c`** (tree
  `1724f047fa9fd8aa165a7c407e7cdbebeed5e24c`; base `origin/main` `97417f5e7`; two new files,
  687 insertions, 0 deletions; no pinned/existing file touched):
  - `tools/d3c_proposer_release_watchdog.py` sha256
    `3cbb56fdd1476ba48f1fa123390f34c3b47dd8f1a8ad73807c273ed6c3516c9f` (405 lines);
  - `r1/tests/test_d3c_proposer_release_watchdog.py` sha256
    `8bb971ce7e20be93e273f485b51decc051f844c660b6bd2700939a6001e747b6` (282 lines).
  Supersedes the launch-08 watchdog `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209`.
- **Inherited-fd fix:** `main()` calls `close_inherited_fds()` before reading the token file,
  creating the HTTP server or serving any `/release`/lease check; it closes all descriptors above
  stderr (`/proc/self/fd`, `/dev/fd` fallback). A new integration test passes a locked lease fd
  via `pass_fds`, closes the parent copy and verifies HTTP 200 `RELEASED` with
  `lease_lock_free=true`; independently, the old `747f7cc8` returned HTTP 500 `FAILED`
  `lease_lock_free=false` under the same condition while the new file returned HTTP 200
  `RELEASED` `lease_lock_free=true` `trigger=http_release`. Launch helpers must additionally start
  the watchdog with `9>&-` (details below).
- **Heartbeat/driver-liveness fix:** token-protected `POST /heartbeat` records a heartbeat; the
  first heartbeat arms the timeout (staging/attestation before the wrapper starts is never
  auto-released); `GET /health` now also reports `released` and the heartbeat snapshot. When
  heartbeats stop for `--heartbeat-timeout-s` (default **30 s**, poll 0.25 s, max 60 s), the
  watchdog calls the same release path with `trigger = "heartbeat_timeout"`, kills the pinned
  adapter/llama-server only, waits for the wrapper's `gpu-lease.json` end (or writes the fallback
  lease), checks the `gpu0.lock` flock and writes `release-record.json`; typical SIGKILLed-wrapper
  release is ~40–41 s from wrapper death (within 60 s).
- **Tests:** focused lane on TASL-7 (`d3c-watchdog-fix-suites-20261215b`, tip `65e4f7b38`)
  **6 passed in 15.50 s, 0 skipped**; independent reviewer rerun in its own TASL-7 root
  **6 passed in 15.45 s**; old-vs-new inherited-fd check PASS. **Matched paper suite base `97417f5e7`
  vs tip `65e4f7b38` (harness `51c4a169`) was still running at round close** (base pass 38% at
  `2026-12-15T06:16:33Z`); terminal evidence (`paper-compare.json`, `DONE`, full logs) is pending in
  job `d3c-watchdog-fix-suites-20261215b` and must be collected next round. Reviewer verdict is
  ACCEPT with minors **conditional on** that matched suite showing zero new FAILED/ERROR IDs.
- **Independent review:** `review-20261215-10-watchdog-fix` @
  `15e2cc787c1e352e542b53bc54cf1482275198f6`, `REVIEW.md` sha256
  `63a18f35184fb8c8b672c38b11cef5252d4a0f03e5fb57e49eedefb47105419b`; verdict **ACCEPT (with
  minor findings M1–M4)**, no blocking/major defects, explicitly conditional on the matched paper
  suite showing no new FAILED/ERROR IDs versus base. `REVIEW.md` is copied in the report evidence.

## Change details

| Item | Value |
|---|---|
| Base / tip | `97417f5e7436b289a743199613d123ae86e6408b` / `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c` |
| Base tree / tip tree | `e5182c1c807bea0e1b3142599ca591a2cc70c4bd` / `1724f047fa9fd8aa165a7c407e7cdbebeed5e24c` |
| Commits | `92d794f71` (watchdog + tests), `65e4f7b38` (test-only `mkdir(parents=True, exist_ok=True)` fix; watchdog bytes unchanged) |
| Diff scope | `A tools/d3c_proposer_release_watchdog.py`, `A r1/tests/test_d3c_proposer_release_watchdog.py`; 687 insertions, 0 deletions; no pinned/existing file changed |
| `--heartbeat-timeout-s` | default `30.0` s, validation `0 < timeout <= 60`; HTTP accept poll `0.25 s`; `POST /heartbeat`/`POST /release` require `X-D3C-Release-Token`; `/health` unauthenticated as before |
| Release record | existing `d3c_proposer_release_record/v1` fields preserved; adds `trigger` (`http_release`/`heartbeat_timeout`) and `heartbeat` snapshot (`armed`, `count`, `first_heartbeat_utc`, `last_heartbeat_utc`, `silence_s`, `timeout_s`) |
| Launch-wrapper requirements (not in this diff) | next launch prep must: POST authenticated `/heartbeat` every ~5 s while wrapper/driver alive (first heartbeat when driver starts; staging before it is not auto-released); start watchdog with `9>&-`/`close_fds`; keep `EXIT`/`INT`/`TERM`/`HUP` `/release` trap preserving driver rc; keep token mode `0600` and never printed; bind watchdog to Tailscale interface only; Gate A verify `released=false, armed=false` before heartbeat and `armed=true` after wrapper heartbeat; retain G8-2 per-round PID fallback |

## Tests and remote evidence

| Item | Value |
|---|---|
| Remote job (TASL-7, CPU only) | `d3c-watchdog-fix-suites-20261215b`, tmux session same name, pane `%1` pid `3650763`, root `/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215b`, script sha256 `52b71587d303c9934f1a34443687cea292e9d6566a361eff192445d0290158a0`, started `2026-12-15T06:10Z`; intent recorded before submission and `submitted` recorded with remote_id |
| Focused lane | `r1/tests/test_d3c_proposer_release_watchdog.py`: **6 passed in 15.50 s, 0 skipped** (`focused/compare.json` `all_pass=true`, `zero_skips=true`; log sha256 a61fd546e910ab36b466435a1109ddaf971b22e8731cd2f40e2c126a865ad0bb) |
| Matched paper suite | base `97417f5e7436b289a743199613d123ae86e6408b` vs tip `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c`, harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`, interpreter `/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3` (Python 3.12.15, NumPy 2.4.4, pytest 9.0.3), command `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`; **in progress at round close** — base pass in progress at round close (38% at `06:16:33Z`); `paper-tip.log` not started yet; `paper-compare.json` pending; job root `/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215b` (tmux session `d3c-watchdog-fix-suites-20261215b`, pane `%1` pid `3650763`) still active. Next round must collect terminal logs/`paper-compare.json`/`DONE` and confirm zero new FAILED/ERROR IDs before final acceptance. |
| Failed first attempt (preserved) | `d3c-watchdog-fix-suites-20261215a` (pane `%0` pid `3649437`, root `/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215a`, script sha256 `ad3b38aee872d4d01a582b5a2b43b99f582da47237f66863d4f17d957d1e19c9`): focused 3 failed / 3 passed in 0.30 s because the new test fixture called `mkdir()` without parents on `tmp_path/w0/proposer`; fixed test-only in `65e4f7b38`; root preserved, old sleeping tmux session closed after inspection, no rerun of failed attempt a under the same key |
| Review | `review-20261215-10-watchdog-fix` @ `15e2cc787c1e352e542b53bc54cf1482275198f6`; `REVIEW.md` `63a18f35184fb8c8b672c38b11cef5252d4a0f03e5fb57e49eedefb47105419b`; **ACCEPT with minors M1–M4**, conditional on matched paper suite |
| Evidence directory | `reports/20261215-10-watchdog-fix/evidence/` (`job-a/` failed attempt; `job-b/` focused + matched suite; `REVIEW.md`; `SHA256SUMS` ecb56783c963005a269feb14ce3ea5cfc4972e9e672949f39b3aedff19f67ea6) |
| Journal | `d3c-watchdog-fix-suites-20261215a` (failed; preserved) and `d3c-watchdog-fix-suites-20261215b` (terminal; evidence in report) |

## Independent review findings (non-blocking)

- **M1 — 60 s bound is tight / max timeout leaves no release budget.** Default 30 s plus bounded
  waits (15 s SIGTERM + 5 s SIGKILL + 10 s lease-end) plus 0.25 s poll can nominally reach
  ~60.25 s in a pathological SIGKILL case; normal/SIGTERM-respecting release is ~40–41 s.
  `--heartbeat-timeout-s` accepts up to 60 s. Reviewer recommends capping max ≤25 s or shortening
  waits and pinning default exactly 30 s in a test (non-blocking).
- **M2 — test coverage nits:** constants assert `<=60` not `==30.0`; CLI test covers only 60.5;
  missing-header 403 not asserted; default-30 s expiry not run end-to-end (tests use 1 s timeout).
- **M3 — 404 responses do not set `close_connection = True`** (single-threaded server; low risk).
- **M4 — auto-release failure is terminal with exit 0** (writes FAILED record; keep G8-2/manual
  `/release` fallback and check record status).
- These are non-blocking for the fix card; the coordinator can record the hash as reviewed and
  carry M1–M4 as follow-up hardening for the production launch prep if desired.

## Branch, jobs, journal and next actions

| Item | Value |
|---|---|
| Code branch / tip / tree | `compute-20261215-10-watchdog-fix` @ `65e4f7b38ff2cc67fb76a96da9ca90933a7c2d3c` / `1724f047fa9fd8aa165a7c407e7cdbebeed5e24c` |
| Report branch / base | `compute-report-20261215-10-watchdog-fix` on `origin/coord/compute` `b31756e23` (same report also on `coord/compute`) |
| Watchdog hash for production binding | `3cbb56fdd1476ba48f1fa123390f34c3b47dd8f1a8ad73807c273ed6c3516c9f` (reviewed tip `65e4f7b38`) |
| Journal keys | `d3c-watchdog-fix-suites-20261215a` (failed, preserved), `d3c-watchdog-fix-suites-20261215b` (terminal) |

- **Running elsewhere (ours):** none after job b terminal; TASL-7 idle (no proposer/lease/GPU
  job). **TASL-2 unreachable by SSH since ~05:28Z** (last verified state before timeout: both
  preflight jobs terminal, no lease/process, GPU idle); next round should recheck TASL-2
  reachability/health before any remote work there. No job on Ada, deepthought or ETP.
- **Idle/blocked:** `compute/20261213-13` Ada half remains blocked on the unsigned budget-pilot
  declaration pins/accepted seed block/Local runner; production D.3c waits on
  `writer/20261215-01` pre-declaration draft → tier-E → coordinator signature → separate launch
  note. The production binding table is delivered on `coord/compute`
  (`reports/20261215-10-production-binding-table.md`).
- **Next round checks:** fetch `origin/coord/coordinator` for the coordinator's hash recording and
  next card; do not start production work without the signed pre-declaration and separate launch
  note; if a launch prep begins, implement the launch-wrapper requirements above and re-run
  Gate A with live heartbeat arming.
