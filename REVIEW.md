# Independent review — Paper B compute task `compute/20261213-10` (D.3c engineering smoke)

Review date: 2026-12-15 (local); remote job timestamps below are UTC (TASL-2).
Review branch: `review-20261215-10-foreign-share` (based on `origin/compute-20261214-10-foreign-share`).

## Reviewer independence

I am a fresh independent reviewer for this change set. I did not write the change
set, the proposer auto-release watchdog, or its dummy-driver-exit evidence.
I worked from a separate clean worktree (`.roundwork/review-foreign-share`), did
not modify the code branch or the main worktree, and did not push `main`.
The only remote access was read-only inspection of TASL-2 (`ssh tasl2`) to read
suite-job logs/status; I did not modify, kill, or resubmit anything on TASL-2.
The only file I committed on the review branch is this `REVIEW.md`.

## Exact revisions and hashes

- Base: `c4a3a538d4accf47fe0251a0c954635ed9ed3747`
  - tree: `3845db60fc0dcf433b713527497ee025a2c3b497`
- Final reviewed tip: `4e023faf137e3ca1904e14f2b6714bc34e4a4b20`
  - tree: `4661f1794054883892e3ae458dbd5d5f8e077c9a`
  - intermediate commit: `925461d64dcb2b77015b948992e6e6f0c8b46e03`
    (tree `3b19524bcf42dfaa96bc7a5edceb41ec914decdc`)
  - `4e023faf1` is a **test-only** child of `925461d64` (two added lines in
    `r1/tests/test_d3c_smoke.py` patching `P.Request.from_mapping` and
    `P.Observation.from_mapping` in the new admission-foreign test). Driver
    `r1/c3/d3c_smoke.py` bytes are unchanged between `925461d64` and `4e023faf1`.
- Diff scope base..tip: only `r1/c3/d3c_smoke.py` and `r1/tests/test_d3c_smoke.py`
  (`46` code lines changed; `94` test lines changed; `129` insertions, `11` deletions).

File SHA-256 (base -> tip):

- `r1/c3/d3c_smoke.py`:
  - base `a222895740dd6f5c8a111a6e29c60c247e3665262ec4c2d9b0009add9cb44015`
  - tip  `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5`
- `r1/tests/test_d3c_smoke.py`:
  - base `15f15838f58f4bf54796827454a3581c20bafcc22efcd8a3924c99fa3d0c3713`
  - tip  `dc4505539de8c46cce46caf5392fd09ddf8432999f971277766eafd1fa3947cc`

Launch-08 evidence artifacts inspected (`.roundwork/launch08-release-evidence/`):

- `d3c_proposer_release_watchdog.py`:
  `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209`
  (matches `watchdog_sha256` recorded in `evidence-b/run.log`)
- `test_release_dummy_20261215a.sh`:
  `5a718feb2284d7f0ce7d322d70174e6fda1bea259cc1e27d49335d9b3592e4ac`
- `foreign_share_suites_20261215a.sh` (failed job a script):
  `6e6cc3b7963b55e4f8c3928c390b204cd448faa270c91d36e513aac0811acfc6`
- `foreign_share_suites_20261215b.sh` **local copy**:
  `6e6cc3b7963b55e4f8c3928c390b204cd448faa270c91d36e513aac0811acfc6`
  (see Minor M-6: this local copy is byte-identical to the job-a script; the
  remote script actually running job b has SHA-256
  `a4e4deb8e1d069b2a0a4fce0e475a685759aa0c924d0547c01f140c7d438c6dd` and
  correctly pins `PAPER_TIP=4e023faf...` / `PAPER_TIP_TREE=4661f179...`)
- `evidence-b/SHA256SUMS`:
  `7941223d5d42726b95aa8c05ed31fcde58b36731ee38edc0dd7581842a9a36a3`
- `evidence-b/zero/RESULT.json`:
  `66fe274b503542b06c96d005e472fea3bb5fadaa0bb6cde6019ddb1c3f70d9c6`
- `evidence-b/nonzero/RESULT.json`:
  `35ad14587ae64a9eabb90af14c30118252fe4542b67c5a29ba80f9a47336faff`

## Checks performed

### 1. Ruling trace — foreign-process rule (`r1/c3/d3c_smoke.py`)

- **Monitor keeps sampling after a foreign sample.** `_CoTenancyMonitor._run`
  now breaks only on `self.errors` (not on `self.foreign_seen`). A successful
  foreign sample no longer stops the sampling thread; sampling continues at
  `interval_s` until stopped or until a sample exhausts retries/raises an error.
- **Foreign samples record count/memory/times.** Each successful sample with
  `summary["count"] > 0` appends to `foreign_samples`:
  `sample` index, `time_s` (monotonic offset from monitor start), `time_utc`
  (`%Y-%m-%dT%H:%M:%SZ`), `count`, `memory_mib`, `unknown_memory_count`.
  `record()` exposes `foreign_samples` and `foreign_sample_times_s`.
  Only summary fields are persisted; no foreign PID is stored
  (`foreign_summary` has count/used_memory_mib/unknown_memory_count only, and
  malformed-row errors still do not echo row contents).
- **Per-run `card_to_itself`.** Monitor `record()` sets
  `card_to_itself = not foreign_seen`. `_stop_or_reclassify_co_tenancy` sets it
  on both the co-tenancy record and `result.record` for both the shared-card
  reclassification branch (`False`) and the normal branch
  (`not monitor.foreign_seen`).
- **Campaign `card_to_itself`.** `_campaign_card_to_itself(co_tenancy)` returns
  `False` if any record in the campaign slice has `foreign_seen` truthy.
  `_run_campaigns` slices `factory.co_tenancy_records` from before the campaign
  and passes the result into `validate_smoke_campaign(..., card_to_itself=...)`,
  which sets both `campaign["card_to_itself"]` and
  `campaign["smoke_validation"]["card_to_itself"]` in the smoke-summary campaign
  entries.
- **Admission unchanged (0 foreign).** `R.admit_worker_card` still defaults to
  `max_foreign_processes=0` and fails on any foreign process / unknown memory;
  `_admissions` still raises `SmokeStop` when worker or placement fails. No
  admission code was loosened.
- **Shared-card timeout/OOM reclassification and STOP path unchanged.**
  `_apply_shared_resource_reclassification` still requires `foreign_seen` and
  (`timed_out` or OOM in `run.log`), produces
  `infrastructure_failure/shared_card_resource_loss`, sets
  `state["shared_resource_loss"]` and causes the campaign/whole-smoke STOP.
  Mid-run foreign process alone no longer raises `SmokeStop`.
- **3 failed monitor samples still STOP.** `sample()` retries with delays
  `(0.5, 1.0, 2.0)` (4 attempts total) and appends to `errors` on exhaustion;
  `_CoTenancyMonitor._run` breaks, and `_stop_or_reclassify_co_tenancy` raises
  `SmokeStop("co-tenancy monitoring failed ...")`. Test confirms 4 calls,
  `[0.5, 1.0, 2.0]` sleeps, `retry_count=3`, and STOP.
- **No foreign-PID leakage into sealed records.** `foreign_samples` contains
  only count/memory/time; existing no-PID test was kept and extended to assert
  no `999999` in the serialized co-tenancy record, including the new fields.
- **C7 exact-key/schema compatibility.** `O.CAMPAIGN_KEYS` / `O.SUMMARY_KEYS`
  are untouched; `build_campaign_record` still produces the exact 16-key
  `r1_d3c_campaign_input/v1` campaign record and
  `trackg_v2_diff_campaign_summary/v1` summary. `validate_smoke_campaign` calls
  `O._account_campaign` on the parsed sealed campaign **before** adding the
  driver-local `smoke_validation` / `card_to_itself` keys, so C7 validation is
  not fed extra top-level keys. `card_to_itself` added to `result.record` flows
  into ledger run rows via harness `manager_view`; C7 does not exact-key-check
  ledger run rows and `_check_verify` accepts the extra field (regression tests
  pass). Sealed `campaign.json` / `run_record.json` keep their existing schemas.
  (See Minor M-4 for the resulting location of the flags.)

### 2. Tests actually run locally (final tip `4e023faf1`)

- `AR_HARNESS_ROOT=/Users/wongdowling/.paperb-coordinator/rev-harness-51c4a169 PYTHONPATH=. pytest -q r1/tests/test_d3c_smoke.py`
  -> **70 passed, 1 skipped** locally on macOS; the only skip is the existing
  `@pytest.mark.skipif(not Path("/proc").is_dir(), reason="Linux process metadata only")`
  test `test_own_pid_relatives_include_driver_and_parent` (not a new test).
  On TASL-2 Linux, job b's focused `smoke-driver.log` reports
  **71 passed in 14.05s, 0 skipped** at `4e023faf1`.
- C7/runner regression: `pytest -q r1/tests/test_d3c_outcome.py r1/tests/test_d3c_runner.py`
  -> **62 passed, 1 skipped** (local macOS platform skip), no schema failures.
- New tests reviewed and found meaningful:
  - `test_co_tenancy_record_contains_no_foreign_pids` — asserts new
    `foreign_samples` fields, times, `card_to_itself=False`, and no PID leak.
  - `test_co_tenancy_foreign_process_on_retry_continues_and_marks_false` —
    failed sample then foreign on retry: records retry/foreign sample, sets
    both record and result record flags false, returns `state == {}` (continue,
    no shared-loss STOP).
  - `test_co_tenancy_monitor_keeps_sampling_after_foreign` — first sample
    foreign, subsequent own-PID samples; `_run()` continues for >=3 samples,
    no errors, one recorded foreign sample, flag false.
  - `test_co_tenancy_foreign_with_oom_still_stops` — foreign + OOM still
    reclassifies to `shared_card_resource_loss`, sets `shared_resource_loss`,
    and marks flags false.
  - `test_campaign_card_to_itself_flag_and_admission_with_foreign_stops` —
    helper truth table plus `_admissions` with a foreign PID raises `SmokeStop`.
  - Existing `test_co_tenancy_three_failed_retries_stop` and
    `test_shared_card_timeout_is_reclassified_as_infrastructure` remain and
    pass (OOM/timeout STOP paths unchanged).

### 3. Focused/matched suite evidence status (read-only inspection)

- **Job a** `d3c-foreign-share-suites-20261215a` (at old tip `925461d64`):
  **terminal STOP** (exit `1`). Focused `smoke-driver` failed one test
  (`test_campaign_card_to_itself_flag_and_admission_with_foreign_stops`) because
  the test called `S._admissions` with `observation={}` and `P.Observation.from_mapping`
  raised `D3CPlacementError` before the expected `SmokeStop`. This was a
  **test-only bug**, fixed in `4e023faf1` by stubbing
  `P.Request.from_mapping` / `P.Observation.from_mapping`; driver bytes unchanged.
  Job a's focused `compare.json` exists and lists `smoke-driver` failed; its
  `suite/` directory is empty (matched suite never started). Preserved as
  directed.
- **Job b** `d3c-foreign-share-suites-20261215b` (at final tip `4e023faf1`,
  remote script sha `a4e4deb8...`, root
  `/home/dowling/r1_tracks/d3c_foreign_share_suites_20261215b`):
  **still running at the time this review was written** (UTC 23:47). Observed
  focused lanes green: fixture-static 5, fixture-launch-new 1,
  fixture-launch-old 1, final-fixture-new 8, final-fixture-old 8,
  feature-bytes 18, audit-readiness 12, **smoke-driver 71 passed / 0 skipped**,
  smoke-runner 20, launcher 27; harness-c1 / harness-integration / noise-floor /
  t0-identity and the paper matched suite were still in progress or not yet
  started. No `suite/paper-compare.json` existed yet, so **no matched-suite PASS
  is claimed here**. Final acceptance remains conditional on job b's terminal
  evidence: focused 14 lanes all pass with **0 skips**, and
  `suite/paper-compare.json` showing **0 new FAILED/ERROR ids** after excluding
  only `r1/tests/test_c4_a4_run.py::test_proc_reader_reads_live_linux_process`
  (`R1-D3C-M9-RACE-EXCLUSION`) with matching base/tip failure-count assertions.

### 4. Proposer auto-release implementation and evidence

- Watchdog (`d3c_proposer_release_watchdog.py`):
  - Reads `adapter.pid` / `server.pid` from proposer dir, rejects malformed PID
    files, own PID, dead PIDs, and PID/cmdline marker mismatches
    (`d3c_health_adapter.py` / `llama-server`).
  - Sends `SIGTERM` to adapter and llama-server; bounded wait 15 s; then
    `SIGKILL` remaining PIDs and 5 s bounded wait (`sigkill_pids` recorded).
  - Waits up to 10 s for the proposer wrapper to write `ended_utc` /
    `held_seconds` to `proposer_dir/gpu-lease.json`; otherwise writes an atomic
    fallback (`gpu-lease.json.release.tmp` -> `os.replace`) to
    `proposer/gpu-lease.json` only. It never writes lease metadata into
    `gpu0.lock`; `gpu0.lock` is only opened to probe `flock(LOCK_EX|LOCK_NB)`
    and unlocked. `lease_lock_free` is verified and included in status/pass.
  - Writes `release-record.json` with status `RELEASED` only if no errors,
    lock free, and no target alive; total timeout budget ~30 s + lock probe
    (< 60 s). Response HTTP 200 on RELEASED, 500 otherwise.
  - Token-protected `POST /release` via `X-D3C-Release-Token`; `/health` GET.
- Dummy-driver-exit test evidence (`test_release_dummy_20261215a.sh` and
  `evidence-b/`):
  - Both cases passed: `zero` rc=0 and `nonzero` rc=7.
  - `RESULT.json`: `driver_rc_preserved=true`, wrapper exit rc equals driver rc
    (0 / 7), `release_elapsed_s=0.1` each, `wrapper_elapsed_ms=135` / `132`,
    adapter_alive=false, server_alive=false, `lease_lock_free=true`,
    `lease_fallback_written=false`, `ended_utc`/`held_seconds` present in
    `gpu-lease.json`, errors empty, `remaining_pids=[]`, `sigkill_pids=[]`.
  - `watchdog_sha256` in `run.log` matches the reviewed watchdog file.
  - `sha256sum -c evidence-b/SHA256SUMS`: all 40 files verify OK **except**
    `./run.log` (see Minor M-2).

## Findings

### Blocking

**None.** No blocking code defect, ruling violation, PID leak, C7 schema break,
or auto-release functional failure was found in the reviewed code/watchdog/
dummy evidence. The failed focused test in job a was a verified test-only stub
bug fixed at `4e023faf1`, with driver bytes unchanged. (Final tier-E acceptance
is still conditional on job b's terminal matched-suite/focused evidence per M-1.)

### Minor

- **M-1 (evidence still pending — gating item, not a code defect).**
  Job b (`d3c-foreign-share-suites-20261215b`) was still running at review time;
  the paper matched suite had not started/terminated. Do not record suite PASS
  or proceed on suite evidence until terminal `focused/compare.json` shows all
  lanes pass with 0 skips and `suite/paper-compare.json` shows 0 new FAILED/ERROR
  ids with only the documented M9 exclusion. Job a is terminal STOP (test bug
  only; no matched suite run) and is preserved.
- **M-2 (evidence manifest hygiene).** `evidence-b/SHA256SUMS` records
  `run.log` as `b3b2b0f63d0ffb53e743a027a809175c2571e2200e5e37ce3e0cddde4f3a238f`,
  but the delivered `run.log` hashes to
  `37862639c93ec0589b2abd93476927fd888af1feefd66be498110fabe77cdf79`.
  The only difference is the final line `D3C_RELEASE_WATCHDOG_TEST_DONE ...`
  appended by `tee` after `SHA256SUMS` was generated; hashing `run.log` without
  that last line reproduces the recorded hash, and all other 40 listed files
  verify. Fix the script to hash after output is closed (or exclude/mark
  `run.log`) for future evidence bundles. Likely applies to job scripts too
  (their `SHA256SUMS` is written before the final `D3C_*_DONE` echo).
- **M-3 (listener/security/operability of auto-release).** The watchdog binds
  whatever `--bind`/`--port` the caller passes and has no internal bind
  restriction; the dummy evidence only exercises `127.0.0.1:18097/18098` on
  TASL-2, not the real TASL-2→TASL-7 tailnet call. Before launch-08, ensure the
  real launch wrapper starts the watchdog on TASL-7 bound to the Tailscale IP
  (not `0.0.0.0`/public), uses a random token file mode `0600` (not copied into
  evidence), health-checks `/health` before starting the driver, preserves the
  driver exit status through the EXIT trap, and has a bounded retry/fallback if
  the release POST fails. Additional minor observations: token comparison is
  plain `!=` rather than constant-time; unauthenticated `GET /health` returns
  `proposer_dir`, `lease_path`, and pid; the HTTP server is single-shot and
  exits after one `/release` request even if release returned 500 (no retry
  after a transient lock/marker failure); the fallback-write and SIGKILL
  escalation branches are implemented but not exercised by the dummy evidence.
  These are operability/defense-in-depth items, not blockers for the normal
  tested path.
- **M-4 (where `card_to_itself` is persisted — confirm intended record of truth).**
  `card_to_itself=false` is present in: (a) per-run `co_tenancy` records in
  `smoke-summary.json`, (b) smoke-summary campaign entries and
  `smoke_validation`, and (c) ledger run rows via `result.record` mutation
  (harness `manager_view`). It is **not** in the sealed per-campaign
  `campaign.json` top level (which must keep exact C7
  `CAMPAIGN_KEYS`), nor in sealed per-run `run_record.json` / snapshot metadata
  (written before `TimedRunner.run` returns). This preserves the exact-key C7
  schema as required; confirm downstream R1-G1B-TIMEOUT/budget consumers read
  the smoke-summary campaign/co_tenancy values, not sealed `campaign.json`.
- **M-5 (minor test-coverage gap).** New tests cover monitor continuation,
  retry/foreign flagging, shared-card OOM STOP, admission-foreign STOP, and the
  `_campaign_card_to_itself` helper directly, but there is no direct test of
  `_run_campaigns` propagating a foreign co-tenancy record into
  `validate_smoke_campaign(..., card_to_itself=False)` or asserting
  `validate_smoke_campaign(..., card_to_itself=False)` writes both campaign
  fields. Code inspection confirms the wiring is correct; an extra test would
  close the integration gap.
- **M-6 (evidence copy/naming nit).**
  `.roundwork/launch08-release-evidence/foreign_share_suites_20261215b.sh` is
  currently byte-identical to the job-a script (ROOT `...20261215a`,
  `PAPER_TIP=925461d64...`), while the actual remote job b script
  (`a4e4deb8...`) correctly pins ROOT `...20261215b`, `PAPER_TIP=4e023faf1...`,
  and tree `4661f179...`. Replace the local b copy with the executed one for a
  consistent evidence bundle. Also `test_release_dummy_20261215a.sh` writes to
  remote root `d3c_release_watchdog_test_20261215b` (run.log says `...b`), so
  filename/root naming is inconsistent (content and results are clear).

## Verdict

**ACCEPT WITH MINORS**

Rationale: the `r1/c3/d3c_smoke.py` change correctly implements the coordinator's
15 Dec ~00:15 launch-07 STOP disposition: mid-run foreign processes are recorded
(count/memory/sample times in co-tenancy, per-run and campaign
`card_to_itself=false`) and no longer STOP; admission remains 0-foreign STOP;
shared-card timeout/OOM reclassification/STOP and 3-failed-sample STOP are
unchanged; no PIDs leak; C7 exact-key validation remains compatible. The new
tests are meaningful and the focused smoke-driver lane is green with 0 skips on
Linux at the final tip `4e023faf1` (71 passed). The proposer auto-release
watchdog correctly SIGTERMs adapter+llama-server with bounded SIGKILL
escalation, frees/verifies `gpu0.lock`, writes only `gpu-lease.json` on fallback,
and evidence-b passes both driver rc=0 and rc=7 cases well inside 60 s with
driver rc preserved. The minors are evidence-manifest/listener-operability/
record-persistence clarity items, not blockers to tier-E on the code branch.
**Condition:** final tier-E/launch-08 approval must confirm job b's terminal
evidence (focused 0 skips; `suite/paper-compare.json` 0 new FAILED/ERROR ids with
only M9 excluded, and confirm intended `card_to_itself` record of truth). This
review did not assume or claim that matched suite PASS while job b was running.
