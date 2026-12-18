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

## Addendum 2 · 07:46 CET · Science REVISE v2 (`reports/20261218-4a-confirmation-stage-v2/SCIENCE_RULING.md`): two changes in the wrapper, nothing else

1. **A linked record is never removed.** Drop the branch that removes this attempt's copy record after a post-link timeout. Once `link` to the final name has succeeded on either root, the allowance is consumed: any later failure (directory fsync stall or error, run-root write failure, timeout, kill) ends in a refusal and every later call refuses `release_already_consumed`. Only a failure **before** the first final link (probe, temp write, temp fsync, the copy `link` itself returning an error) leaves nothing and may be retried. If a timeout leaves it unclear whether the link happened, treat it as consumed (check for the final name; if it can't be checked, refuse as consumed).
2. **Before consumption, check the finalized campaign ledger and the prediction.**
   - Ledger: every one of the 987 admitted ids has its final attempt (retries included) with a terminal, and that set equals what the audit prepared: bind to the audit plan's per-campaign entries (attempt number, terminal or final-configuration digests, whatever the plan already carries; if it carries enough, reuse it, else bind `batch-result.json` / terminal digests to the seal-bound plan). A missing, extra or changed terminal or attempt after audit preparation refuses **before any record** (new code, e.g. `release_ledger_mismatch`).
   - Prediction: fetch `reports/20261218-4a-confirmation-stage-v2/prediction.json` at commit `1bbee0283460019945cc895eeb10e99774976af1` from `origin/coord/coordinator` and require sha256 `43072b059d8dd20cfc4fba04992dd0a2677cbc02e20e4e3039bf2737b603750b`; same for `analysis-config.json` (`87d2db99…`) against the root's config; both digests go into the release receipt. A difference refuses before any record.

Tests: stall/fsync error after the copy link → consumed, refused from both roots and another job id; failure before the link → no record, retry allowed; terminal removed, attempt changed, extra campaign, terminal bytes changed after audit preparation → refusal before any record; prediction or config digest differs → refusal before any record; normal path receipt carries both digests. Same branch, new commit; affected tests; short report. Compute retests only these on Linux.
