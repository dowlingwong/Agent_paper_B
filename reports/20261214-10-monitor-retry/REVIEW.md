# Independent review — Paper B compute/20261213-10 (D.3c smoke) co-tenancy monitor retry

> **Review status:** Round 1 reviewed `d50ef40e..fc80a7525` on branch
> `review-20261214-10-monitor-retry` (tip `315fdb3ec`), verdict ACCEPT WITH MINORS.
> This updated review (Round 2) re-reviews the delta `fc80a7525..c4a3a538d` on the
> fresh branch `review-20261214-10-monitor-retry-r2` based on the new tip; the prior
> review branch is preserved. The final verdict remains **ACCEPT WITH MINORS**; the two
> actionable minors from Round 1 were fixed in the delta, and the remaining note
> (foreign STOP vs shared-card timeout/OOM reclassification ordering) is reported as a
> non-blocking caveat for the coordinator to confirm.

## Task

Review the bounded co-tenancy monitor retry change for the D.3c engineering smoke,
implemented under the coordinator ruling in
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`, last section
"14 Dec ~20:15 — launch-06 STOP disposition (coordinator): bounded monitor retry before
any attempt 7" (item 2). The ruling requires: retry a failed co-tenancy sample (non-zero
exit, signal, timeout, unparsable output) up to 3 times with short backoff (0.5 s, 1 s,
2 s); record each retry (count, error) in `co_tenancy`; continue only if a retry succeeds
and shows no foreign process, otherwise STOP as before; a foreign process seen in any
sample still STOPs immediately; if the cause were a self-imposed kill timeout, raise that
timeout to a justified value; add tests for transient failure then success, 3 failures ->
STOP, and foreign on retry -> STOP; keep the diff minimal, only `r1/c3/d3c_smoke.py`
changed among pinned files, and no harness change.

## Reviewer independence

I am a fresh independent reviewer for this task and did not write this change. Round 1
was done from a clean, separate worktree
(`.worktrees/review-20261214-10-monitor-retry`) on branch
`review-20261214-10-monitor-retry` (tip `315fdb3ec`). Round 2 re-review of the delta
was done from a second clean, separate worktree
(`.worktrees/review-20261214-10-monitor-retry-r2`) on the new branch
`review-20261214-10-monitor-retry-r2`, created at `c4a3a538d`. I did not modify the code
branch `compute-20261214-10-monitor-retry` or the main worktree, and I preserved the
prior review branch. I inspected the remote TASL-2 job roots read-only (`ssh tasl2`,
only `ls`/`cat`/`stat`/`ps`); I did not submit, stop, or edit anything on TASL-2.

## Target commits and hashes

- Repository: `/Users/wongdowling/Documents/agent_paper_B-workers/compute` (fetched origin first).
- Base: `d50ef40e1d9d2dd39d7559a68fbf8d7e24f3059e`.
- Round 1 code tip: `fc80a7525279bb4c69af4d0de0413a765805610c` (sole parent = base).
- Round 2/final code tip: `c4a3a538d4accf47fe0251a0c954635ed9ed3747`
  (tree `3845db60fc0dcf433b713527497ee025a2c3b497`, sole parent = `fc80a7525`).
- `r1/c3/d3c_smoke.py`:
  - old sha256 `c03b6dd9ce2473a9304b33432557c50d93eb1649d0db2c9c01a22d6ccca80687` (base)
  - Round 1 sha256 `7aa153ba641fe6e779e100fea8098df53906ed62e2db628099ba72c4b29a0f5b`
  - final sha256 `a222895740dd6f5c8a111a6e29c60c247e3665262ec4c2d9b0009add9cb44015`
- `r1/tests/test_d3c_smoke.py`:
  - Round 1 sha256 `3d0bd219ba9d7e2d83c4f34ab54ea2963df5ddb3ee7fc831c9d0eeedf2a8a108`
  - final sha256 `15f15838f58f4bf54796827454a3581c20bafcc22efcd8a3924c99fa3d0c3713`
- Diff stat base -> Round 1: only `r1/c3/d3c_smoke.py` (+76/-33) and
  `r1/tests/test_d3c_smoke.py` (+93/-0). Round 1 -> Round 2 delta: only those same two
  files (`r1/c3/d3c_smoke.py` +3/-2, `r1/tests/test_d3c_smoke.py` +2/-1). No other
  files, no harness files in either round.

## What I checked and reproduced

- Read the governing ruling section verbatim and the full base->tip diff of both files.
- Verified the old/new file sha256 values and that the target commit is a single child of
  base.
- Inspected the base implementation for any pre-existing self-imposed timeout/kill wrapper
  around the sample and searched `r1/c3`, `r1/scripts`, and `tools` for `timeout -s`,
  `SIGKILL`, and `nvidia-smi` invocations.
- Reviewed `_CoTenancyMonitor`, `_stop_or_reclassify_co_tenancy`,
  `_apply_shared_resource_reclassification`, and the `build_campaign_factory` call site.
- Ran the focused co-tenancy/shared-card tests locally (with local harness root):
  `6 passed, 62 deselected`.
- Ran the full `r1/tests/test_d3c_smoke.py` locally on macOS/Python 3.11:
  `67 passed, 1 skipped` (the skip is the Linux-only `/proc` test at line 1623; not
  related to this diff).
- Exercised the malformed-row retry path directly with a unit-level snippet (see Minor 1).
- Read the remote focused logs read-only from TASL-2 job root
  `/home/dowling/r1_tracks/d3c_monitor_retry_suites_20261214a`:
  - `focused/smoke-driver.log`: `68 passed in 14.20s`
  - `focused/smoke-runner.log`: `20 passed in 7.42s`
  - `focused/launcher.log`: `27 passed in 0.19s`
  - `focused/feature-bytes.log`: `18 passed in 0.55s`
  - `focused/audit-readiness.log`: `12 passed in 4.86s`
  - `focused/fixture-static.log`: `5 passed in 6.70s`
  - `focused/fixture-launch-new.log`: `1 passed in 5.80s`
  - `focused/fixture-launch-old.log`: `1 passed in 5.64s`
  - `focused/harness-c1.log`: `68 passed in 58.89s` (summarized in `run.log` at
    `2026-12-14T19:26:57Z`)
  - In job `...suites_20261214a`, `focused/final-fixture-new.log` and
    `focused/final-fixture-old.log` showed 2 collection errors each because
    `D3C_LAUNCH_HARNESS` was bound to the checkout path rather than a harness commit
    (`bound launch harness is /home/.../harness_tip; found 51c4a169...`). The separate
    focused correction job `/home/dowling/r1_tracks/d3c_monitor_retry_focused_20261214b`
    re-ran those two lanes with the proper binding: `final-fixture-new.log`: `8 passed in
    15.80s`; `final-fixture-old.log`: `8 passed in 15.68s` (its `DONE` is
    `D3C_MONITOR_RETRY_FOCUSED_DONE 2026-12-14T19:26:36Z`).
  - The matched full suite was still pending at my final read-only check: `suite/` was
    empty and the job was still running harness integration tests
    (`tests/trackg/test_trackg_d3c_c123_integration.py` and
    `tests/trackg/test_trackg_d3c_verify_seed_provider.py`) at `2026-12-14T19:26:57Z`;
    I did not wait for it.
- **Round 2 delta checks (`fc80a7525 -> c4a3a538d`):** verified the new commit/tree,
  file hashes, and that the only delta hunks are: a one-line timeout-rationale comment
  in `_CoTenancyMonitor`; generic malformed-row / non-integer-PID `ValueError` messages
  (no raw row or PID); and an extended unparsable-output test using a 4-field row
  containing PID `999999` with `assert "999999" not in json.dumps(record)`. Re-ran local
  focused co-tenancy/shared-card tests: `6 passed, 62 deselected`; full
  `test_d3c_smoke.py`: `67 passed, 1 skipped` (Linux-only `/proc` skip). Directly
  re-tested malformed 4-field and non-integer-PID paths: both recorded retry error
  messages without the PID (`PID_IN_RECORD False`).
- Read-only check of final-tip remote job `d3c-monitor-retry-suites-20261214b` at
  `2026-12-14T19:30:47Z`: checkouts PASS (`paper_tip c4a3a538d…`, tree
  `3845db60…`); focused logs then complete: `fixture-static`: `5 passed in 6.67s`,
  `fixture-launch-new`: `1 passed in 5.70s`, `fixture-launch-old`: `1 passed in 5.79s`,
  `final-fixture-new`: `8 passed in 15.32s`, `final-fixture-old`: `8 passed in 15.16s`,
  `feature-bytes`: `18 passed in 0.58s`; `audit-readiness.log` was empty/in progress and
  `suite/` was empty (matched suite still pending, job running `r1/tests/test_d3c_audit.py`).
  Did not wait for the long suite.

## Findings by requirement

1. **Failed sample retried up to 3 times with 0.5/1/2 s backoff — PASS.**
   `_CoTenancyMonitor.SAMPLE_TIMEOUT_S = 5.0` and
   `RETRY_DELAYS_S = (0.5, 1.0, 2.0)`. `sample()` catches `(OSError,
   subprocess.SubprocessError, ValueError)`, which covers missing executable, non-zero
   exit and signal (`CalledProcessError`), timeout (`TimeoutExpired` is a
   `SubprocessError`), and unparsable output (`ValueError` from `_parse_sample_rows`).
   The loop performs at most 3 retries after the initial failure, sleeping 0.5, 1.0,
   and 2.0 s respectively.

2. **Each retry recorded (count, error) in `co_tenancy`; continue only if retry succeeds
   and no foreign process, otherwise STOP — PASS.**
   Each retry increments `retry_count` and appends the error text to `retry_errors`;
   `record()` includes both fields in every `co_tenancy` entry. After exhaustion, the
   final error is appended to `errors` and `_stop_or_reclassify_co_tenancy()` raises
   `SmokeStop` ("co-tenancy monitoring failed"). On success after retry, `errors` stays
   empty (unless there is an independent warning) and `samples` counts the successful
   sample.

3. **Foreign process in any sample STOPs immediately — PASS (with ordering caveat in
   Requirement 7).**
   `_parse_sample_rows` sets `foreign_seen` on any foreign row; `_run()` breaks out of
   the sampling loop on `foreign_seen` or `errors`; and
   `_stop_or_reclassify_co_tenancy()` raises `SmokeStop` on `monitor.foreign_seen`
   when not reclassified. Note the base at `d50ef40e` did **not** raise a foreign STOP
   in `build_campaign_factory` at all (it only recorded `foreign_seen` and applied the
   shared-card reclassification); the writer therefore added the required foreign STOP,
   which matches the ruling but is a behavioral change beyond the retry loop itself.
   This is appropriate given the ruling's explicit requirement.

4. **Cause hunt: no self-imposed kill timeout in the driver; added subprocess timeout
   justified — PASS (Round 1 minor resolved in Round 2).**
   I verified at code level that the base `sample()` called `subprocess.check_output([
   "nvidia-smi", ...], text=True)` with no timeout, and the monitor runs in a thread in
   the driver process; no `timeout -s KILL`/kill wrapper around the sample exists in
   `r1/c3/d3c_smoke.py` or the launch paths I searched. Thus there was no self-imposed
   kill timeout to raise, consistent with the cause-hunt finding that the SIGKILL source
   is unprovable. The new 5.0 s `timeout=` is a sensible bounded hang guard (normal
   `nvidia-smi` queries are sub-second; worst-case added latency with 3 retries is
   ~5*4 + 3.5 s). See Minor 3 for the documentation/justification minor.
   **Round 2 update:** the delta adds the comment `# nvidia-smi normally returns in
   ~16 ms on TASL-2; bound a hung child to 5 s.` above `SAMPLE_TIMEOUT_S = 5.0`,
   resolving Minor 3.

5. **Tests: transient failure -> success; 3 failures -> STOP; foreign on retry -> STOP;
   unparsable/timeout coverage; existing privacy test — PASS (Round 1 minor resolved in
   Round 2).**
   - `test_co_tenancy_transient_failure_then_success_continues_and_records`: raises
     `CalledProcessError(-9, ...)` once (signal/non-zero exit), then succeeds; verifies
     one retry recorded, 0.5 s sleep, clean `errors`, 1 sample, timeout passed.
   - `test_co_tenancy_three_failed_retries_stop`: always raises `TimeoutExpired`;
     verifies 4 total calls (initial + 3 retries), sleeps `[0.5, 1.0, 2.0]`,
     `retry_count == 3`, `retry_errors` length 3, and `_stop_or_reclassify_co_tenancy`
     raises `SmokeStop` matching "co-tenancy monitoring failed".
   - `test_co_tenancy_unparsable_output_is_retried`: first response is a 4-field row
     (raises `ValueError`), second is empty output (valid no-apps result); verifies
     retry recorded and 0.5 s sleep.
   - `test_co_tenancy_foreign_process_on_retry_stops`: first call fails
     `CalledProcessError`, second returns own row plus foreign PID 999999/200 MiB;
     verifies retry recorded, `foreign_seen`, peak count/memory, absence of the PID in
     JSON, and `SmokeStop` matching "foreign compute process observed".
   - Existing `test_co_tenancy_record_contains_no_foreign_pids` still passes and still
     makes sense: valid-row privacy is preserved (`_parse_sample_rows` returns only
     counts/memory through `P.foreign_summary`), and the new valid-row retry test also
     asserts no PID in the record. However, malformed-row error strings leaked the raw
     row/PID into `retry_errors`/`errors` in Round 1 — see Minor 1. **Round 2 update:**
     the delta replaces both malformed-row and non-integer-PID messages with generic
     structural errors (`unparsable compute-app row: expected 3 comma-separated fields`,
     `non-integer compute-app PID`) and extends the unparsable-output test to a 4-field
     row containing `999999` with an absence assertion; direct re-test confirms
     `PID_IN_RECORD False`, resolving Minor 1.

6. **Minimal diff; only pinned `r1/c3/d3c_smoke.py` changed among pinned files; no
   harness change — PASS.**
   Diff touches only `r1/c3/d3c_smoke.py` (a pinned driver; runtime
   `paper_file_pins` requires it) and `r1/tests/test_d3c_smoke.py` (not in the signed
   authorization pin table or runtime `paper_file_pins`). No other file or harness file
   changed.

7. **Ordering of foreign STOP vs shared-card timeout/OOM reclassification — defensible
   with caveat.**
   `_stop_or_reclassify_co_tenancy()` checks `monitor.errors` first (STOP), then calls
   the preserved `_apply_shared_resource_reclassification` (if `foreign_seen` and the
   run timed out or logged OOM, return a `shared_card_resource_loss`
   infrastructure-failure replacement and continue), then raises the foreign STOP only
   if not reclassified. This preserves the pre-existing
   `test_shared_card_timeout_is_reclassified_as_infrastructure` behavior and the policy
   that a shared-card timeout/OOM is infrastructure, never a proposal outcome. It is
   therefore defensible as "STOP as now" and avoids breaking existing semantics, but it
   is not literally compliant with the ruling sentence "A foreign process seen in ANY
   sample still STOPs immediately" in the corner where a foreign process coincides with
   a timed-out/OOM worker: that case is reclassified and does not immediately STOP
   (overall smoke verdict still becomes STOP via `stop_reasons`, but the campaign is not
   aborted at that sample). The writer disclosed this exception in the commit message.
   Coordinator may want to confirm that this preservation of the existing shared-card
   reclassification is intended. **Round 2 update:** ordering is unchanged; the lead
   reports that the attempt still stops and will flag this caveat to the coordinator.
   I judge this acceptable as a reported non-blocking caveat (it preserves existing
   reviewed behavior and does not leave a foreign-process episode as a proposal outcome),
   not blocking.

## Minors

1. **Privacy leak in malformed-row error text — RESOLVED in Round 2.**
   `_parse_sample_rows` previously raised `ValueError(f"unparsable compute-app row:
   {line!r}")` and `ValueError(f"non-integer compute-app PID: {pid_text!r}")`, which
   could copy a foreign PID into sealed `retry_errors`/`errors`. The delta replaces
   both with generic structural messages (`unparsable compute-app row: expected 3
   comma-separated fields`, `non-integer compute-app PID`) and extends the
   unparsable-output test to a 4-field row containing PID `999999` asserting
   `"999999" not in json.dumps(record)`. I reproduced the prior leak in Round 1 and
   confirmed `PID_IN_RECORD False` on both malformed and non-integer-PID paths at the
   new tip.

2. **Ruling wording vs preserved shared-card reclassification — reported caveat,
   non-blocking.** As noted in Requirement 7, foreign + worker timeout/OOM is
   reclassified rather than immediately STOPping. This is pre-existing reviewed behavior
   and likely intended; the lead will flag it to the coordinator. I do not judge it
   blocking because the campaign/attempt still stops and the outcome is not accepted as
   a proposal outcome; record the coordinator's confirmation.

3. **Added 5.0 s timeout lacked inline justification — RESOLVED in Round 2.**
   The delta adds `# nvidia-smi normally returns in ~16 ms on TASL-2; bound a hung
   child to 5 s.` above `SAMPLE_TIMEOUT_S = 5.0`. The rationale is now explicit and the
   timeout remains bounded with 3 retries (worst-case ~5*4 + 3.5 s).

4. **Retry-count semantics vs "3 failures" wording — clarification only.** The
   implementation retries 3 times after the initial failure, so "3 failed retries ->
   STOP" means 4 total `nvidia-smi` attempts, with the 3 retry failures in
   `retry_errors` and the final failure in `errors`. This matches "retried up to 3
   times" and the three backoff values `(0.5, 1.0, 2.0)`, and the test asserts 4 calls,
   so it is consistent; just note the ruling's "3 failures -> STOP" shorthand is
   implemented as 3 failed retries after the initial failure.

5. **Remote job bookkeeping note (not a code defect).** Round 1 job
   `d3c-monitor-retry-suites-20261214a` had `final-fixture-new/old` collection errors
   from a binding environment issue in the wrapper invocation; focused correction job
   `d3c-monitor-retry-focused-20261214b` passed both (8 passed each). The final-tip job
   `d3c-monitor-retry-suites-20261214b` was in progress at my last read-only check
   (`2026-12-14T19:30:47Z`): checkouts PASS; focused `fixture-static` 5 passed,
   `fixture-launch-new/old` 1 passed each, `final-fixture-new/old` 8 passed each,
   `feature-bytes` 18 passed; `audit-readiness` and the later focused lanes and matched
   full suite were still pending. Its focused/matched results must be recorded by the
   coordinator before tier-E/launch-07; I did not wait for the long suite.

## Verdict

**ACCEPT WITH MINORS (Round 2; retained after re-review of
`fc80a7525..c4a3a538d`).**

The core requirements — bounded 3-retry monitor sampling with 0.5/1/2 s backoff,
retry count/error recording in `co_tenancy`, STOP on exhaustion, foreign-process STOP,
justified added timeout, required tests, minimal pinned-file-only diff, no harness
change — are met. The two actionable Round 1 minors are fixed in the delta: malformed
and non-integer-PID error messages no longer leak raw row/PID text (test extended and
directly re-verified), and the 5 s timeout rationale comment is added. Local focused
co-tenancy/shared-card tests pass (`6 passed, 62 deselected`); full
`r1/tests/test_d3c_smoke.py` is `67 passed, 1 skipped` (Linux-only `/proc` skip). The
foreign STOP vs shared-card timeout/OOM reclassification ordering remains unchanged and
is explicitly reported by the lead to the coordinator; I judge that acceptable as a
non-blocking caveat because the attempt still stops and the behavior preserves the
existing reviewed shared-card policy. Remaining notes (Minor 2 caveat confirmation,
Minor 4 retry-count wording, Minor 5 remote final-tip suite pending) are clarification/
bookkeeping, not blockers. No change to the code branch was made by this review, and
the prior review branch `review-20261214-10-monitor-retry` is preserved.
