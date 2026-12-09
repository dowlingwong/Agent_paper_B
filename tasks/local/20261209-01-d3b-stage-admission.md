# local/20261209-01 — D.3b stage-admission receipt + audit pre-steps (prepare now; for when chunk 14 seals)

The D.3b terminal audit (R1-D3B-TERMINAL-AUDIT; audit commit 052aa576; review `D3B_TERMINAL_AUDIT_REVIEW_20261209…` at the gate path) needs a
stage-admission receipt the audit side reads (`audit_launcher._admission`-style: `section_10_verdict`, per-chunk `seal_sha256`,
`charged_runs`, `worker_failures`; checks `failed ≤ 18.53 % × charged`). Prepare, for review:
1. A builder that assembles the receipt from the sealed chunk records across attempt roots a03 (01–07), a04 (08), a05 (09–14) — seals from
   the expected-seal allowlist and the a05 seals as they land — using Compute's per-chunk **exception-class** classification (count the
   pre-admitted YAML `ParserError` mis-tagged `runtime_error` as `invalid_config`, with a disclosure line listing each occurrence: chunks
   03, 06, 07, 08, 10 so far), excluding pre-execution `proposal_precondition_failed` from the denominator as the records do, and stating
   §10 PASS only if no non-admitted runtime_error class exists and the pooled rate ≤ 18.53 %. Exact schema per the D.3b audit code at 052aa576.
2. The audit pre-steps from the audit review: m2 fix `FINAL_OUT` before `finish`; m3 reproduce the D.3a-only report
   (`--d3b-not-run not_started`) in the deepthought interpreter and confirm exact equality before `finish`; m4 the D.3b vs D.3a
   start-configuration seed comparison table (to be filled after the audit).
3. A draft of the results table the author asked for (A3 and A5 vs D.3a A0 and A2: final gain + interval, training runs, LLM calls, prompt
   tokens, completion tokens, skipped runs, keeps, distinct configurations, Kev sidecar GPU time — observed only / `unmeasured`), as an
   empty template bound to the frozen analysis output fields.
No outcome value is read. Tests for the builder; the coordinator routes review.
