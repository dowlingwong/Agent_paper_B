# compute/20261201-04 — GO: run the D.3a analysis exactly once

GO (coordinator, 1 Dec 06:30 CET, `main` `3db9df1ac`). Verified before this GO: G7 table accepted (r2) with 882 unique rows and full-§8 validation PASS;
table sha256 `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`; pre-declaration `25960536…` in the header; `r1/c3/d3_analysis.py` at
`421559da` = the signed note's `analysis_sha256` `e10118d3…`; the recorded command carries `--d3b-not-run not_started`.
Run **exactly** the command in `docs/r1/reports/d3a_g7_20261201/STEP2_ANALYSIS.json` once, from the clean checkout at `421559da`, after re-checking the input
table sha256 and that the output path does not yet exist. Seal the output (`SHA256SUMS`), record rc, timing, the output sha256 and the full stdout/stderr;
independent review of the record (not of the result's direction). **Never re-run on any outcome.** If it fails before writing output, stop and report.
Report the result on `coord/compute` as a result; the coordinator relays it to the author.
