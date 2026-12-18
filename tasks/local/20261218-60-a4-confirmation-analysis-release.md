# local/20261218-60 — P0 · §4A confirmation: single-use analysis release wrapper (tier 2, code)

for: local · written 05:27 CET 18 Dec · Science REVISE v1 point 1 (`reports/20261218-4a-confirmation-stage-v1/SCIENCE_RULING.md`). You are the one implementer of this point; Compute does point 2 in parallel (-61) and checks your wrapper on Linux after you deliver.

Build one wrapper (new file, e.g. `r1/c3/a4_confirmation_release.py`, plus the deployed-side call if needed) around the frozen `a4_confirmation_analysis.py`, **without changing the estimator**. Before it opens any sealed record it must, in this order:

1. **Match the published seal to the actual inputs mechanically:** fetch the seal from `origin/coord/coordinator` at a given `COMMIT:PATH` (as `_read_published_audit_seal` does), and check that audit records, `SHA256SUMS`, audit plan, constants, roster, forecast digests on the root have exactly the seal's digests.
2. **Verify the release:** PLAN row `R1-B-4A-CONFIRMATION` on main, the stage's identities (roster digest, pins digests, root), spend within the pins limits, and that no analysis has been consumed.
3. **Consume durably before reading:** write a consumption record (job id, seal digest, time, boot id) to the run root and to the copy root, fsync both, and fail closed if the copy write fails. Any later call refuses if either root holds a consumption record, **whatever the job id, and also when started from the copy root**. A crash after consumption leaves the allowance consumed (no N, a question to Science), never a second read.
4. Run the analysis once with `--receipt`; then run the **three export producers** (accounting, switch, exposure) bound to the same release: permitted inputs listed, output schemas and digests written into one release receipt that the publication list checks.

Tests (plant each): seal digest differs from an input; PLAN row missing; spend over limit; second call with another job id; second call from the copy root; crash (kill) after consumption and before the receipt → refusal afterwards; copy-root write fails → no read; normal path → receipt binds analysis and three exports. Use synthetic fixtures (the -56 walkthrough), no real root. Remote task branch, affected tests, report on `coord/local`. No full suite; I run one on the final candidate.
