# local/20261218-60 — P0 · §4A confirmation: single-use analysis release wrapper (tier 2, code)

for: local · written 05:27 CET 18 Dec · Science REVISE v1 point 1 (`reports/20261218-4a-confirmation-stage-v1/SCIENCE_RULING.md`). You are the one implementer of this point; Compute does point 2 in parallel (-61) and checks your wrapper on Linux after you deliver.

Build one wrapper (new file, e.g. `r1/c3/a4_confirmation_release.py`, plus the deployed-side call if needed) around the frozen `a4_confirmation_analysis.py`, **without changing the estimator**. Before it opens any sealed record it must, in this order:

1. **Match the published seal to the actual inputs mechanically:** fetch the seal from `origin/coord/coordinator` at a given `COMMIT:PATH` (as `_read_published_audit_seal` does), and check that audit records, `SHA256SUMS`, audit plan, constants, roster, forecast digests on the root have exactly the seal's digests.
2. **Verify the release:** PLAN row `R1-B-4A-CONFIRMATION` on main, the stage's identities (roster digest, pins digests, root), spend within the pins limits, and that no analysis has been consumed.
3. **Consume durably before reading:** write a consumption record (job id, seal digest, time, boot id) to the run root and to the copy root, fsync both, and fail closed if the copy write fails. Any later call refuses if either root holds a consumption record, **whatever the job id, and also when started from the copy root**. A crash after consumption leaves the allowance consumed (no N, a question to Science), never a second read.
4. Run the analysis once with `--receipt`; then run the **three export producers** (accounting, switch, exposure) bound to the same release: permitted inputs listed, output schemas and digests written into one release receipt that the publication list checks.

Tests (plant each): seal digest differs from an input; PLAN row missing; spend over limit; second call with another job id; second call from the copy root; crash (kill) after consumption and before the receipt → refusal afterwards; copy-root write fails → no read; normal path → receipt binds analysis and three exports. Use synthetic fixtures (the -56 walkthrough), no real root. Remote task branch, affected tests, report on `coord/local`. No full suite; I run one on the final candidate.

## Addendum 1 · 06:27 CET · report 2a6c452cc and Compute's two-host check (a00d1727c) accepted; one change so an NFS hang cannot burn the single analysis

Compute showed: the run-root record is written first, then the copy-root record over `/work` NFS (hard mount, known to hang on deepthought2). An error or a hang there leaves the run-root record, so the one analysis is spent with nothing read.

**Change, nothing else:**
1. Before any record: a bounded probe of the copy-root directory (create, write, fsync, unlink one probe file, in a child with a timeout, e.g. 30 s). Fail or timeout → refuse `release_copy_probe_failed`, **no record written anywhere**, nothing read; a later call may try again.
2. Write each record atomically: temp file in the same directory, full write, fsync, then `os.link` to the final name (fails if it exists), fsync the directory, unlink the temp. A process killed before the link leaves no final record.
3. Order: **copy root first, then run root.** Copy write fails or times out (bounded the same way) → refuse `release_copy_write_failed`, nothing consumed, nothing read. Run-root write fails after the copy record exists → consumed, refuse, no read (local disk; rare).
4. Reading starts only when both final records exist. Any final record on either root → `release_already_consumed`, whatever job id or root. A stale temp file alone is not consumption.

Tests: probe timeout (planted hang) → no record, second call allowed; copy write fails → no record on either root, second call allowed; kill between copy link and run link → consumed; kill after both → consumed; all earlier tests still pass. Same branch, new commit; affected tests; short addendum report. Compute rechecks only the changed fixtures on Linux.
