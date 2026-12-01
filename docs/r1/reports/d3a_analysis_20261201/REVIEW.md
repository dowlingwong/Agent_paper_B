# Independent review — D.3a single analysis run (`compute/20261201-04`)

**Reviewer role:** independent reviewer; I did not author or run this deliverable.
**Review time:** 2026-12-01 05:44–05:50 UTC.
**Reviewed branch:** `compute-20261201-04-d3a-analysis`, tip
`7312f62cba804def703d27e48c5b7ab1a273f349` (parent `3db9df1ac`, `origin/main`).
**Review branch:** `compute-20261201-04-d3a-analysis-review` (this file is its
only change on top of the reviewed tip).

I did **not** run `python -m r1.c3.d3_analysis analyse` or any equivalent. The
only remote actions were read-only `sha256sum`, `stat`, `ls` and `sha256sum -c`
on Ada; no job was started, stopped, edited or re-run.

## Checks run and exact results

| ID | Check | Result |
|---|---|---|
| C1 | `sha256sum -c SHA256SUMS` in `docs/r1/reports/d3a_analysis_20261201/` | 16/16 entries `OK`, rc 0. `d3_analysis_20261201.json` is 51,425 bytes and sha256 `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3`. |
| C2 | `command.txt` vs the `command` field of `docs/r1/reports/d3a_g7_20261201/STEP2_ANALYSIS.json` | **Not byte-identical**: `command.txt` is 632 bytes (sha256 `e061f5024736d7e93d8ff5177039919fa470ab3a0360e55bf6ae721f383dd26b`); the JSON field is 631 bytes (sha256 `74c1d2d631ec2a93d28fa78b11384857fd300b2e74ab4899f002e71503099670`). The two byte strings are identical through the final `…d3_analysis_20261201.json`; `command.txt` alone has a terminating LF (`printf '%s\n'` in the wrapper). `diff` exits 1 and prints `\ No newline at end of file`. See F1. |
| C3 | Pins | Table `r1_d3_outcome_v2.json` = `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0`; `git show 421559da246170f3dcc53a815f5151b58821d6fb:r1/c3/d3_analysis.py` = `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` (working tree same); pre-declaration `D3_PREDECLARATION_DRAFT_20261129_R7.md` = `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`. All match the record. |
| C4 | Exit, timestamps, logs | `rc.txt` = `0`; `start_utc.txt` = `2026-12-01T05:42:15Z`; `end_utc.txt` = `2026-12-01T05:42:16Z`; `elapsed_seconds.txt` = `1`. `stdout.log` and `stderr.log` are both 0 bytes (sha256 `e3b0c442…b855`). |
| C5 | Single-invocation evidence | One output file, one run directory, one `SESSION.txt` value (`d3a-analysis-20261201-a`). The wrapper (`run-analysis.sh`, sha256 `f671506a3c93046a9db86c0fd4779d9674fc9f43305a7185200d6e0880752fc0`) holds `flock -n` on `.run.lock` and refuses to start if `$OUT` exists (exit 99), and refuses if any pin drifts (exit 97). No `refuse.txt`, no `rc.txt` 97/99, no second output or run directory, and the record makes no retry claim. |
| C6 | Output JSON | Parses. `schema` is exactly `r1_d3_report/v2`; `predeclaration_sha256` is `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af`; `inputs.analysis_sha256` = `e10118d3…`; `inputs.d3a_sha256` = `85c28272…`; `families.D.3b.status` = `not_run` with `reason` = `not_started`; `reference_rows.status` = `not_run`. Its `inputs.d3b_sha256` and `inputs.hpo_ref_sha256` are `null`. |
| C7 | Record's reported fields | Independently matched: D.3a `analysed`, 8 contrasts, alpha `0.05`, two-sided, Holm; no `reject_holm: true`; minimum `p_holm` `0.08535103787499841` on `FIXR3 - A0` and `EGATE - A0`; `A2 - A0` `p_holm` `1.0`, estimate `-0.040175039657610954`; `rule_gain` `none`, `gain_source` `null`, `learned_gain` `not_run`, `notes` `[]`; `headline_by_gate_verdict` rows 5/5/5 with `headline: null`. The record reports fields only and draws no manuscript conclusion. |
| C8 | Commit scope | `git diff --name-status 3db9df1ac 7312f62c` shows 17 additions, all under `docs/r1/reports/d3a_analysis_20261201/` (2,465 insertions); no signed file, table, note, test or evaluation partition is touched. `SHA256SUMS.remote.txt` is hash `2a6bc352109f9b49d916edbe46d4506c321e649a0f5b77b6180843c86f21a304`. |
| C9 | Ada remote, read-only | Host `ucrtasl`, user `zli538`. `/data1/zli538/paperb_d3a_20261201/g7_analysis_20261201/d3_analysis_20261201.json` is 51,425 bytes, sha256 `e4218377…62b3`; `sha256sum -c SHA256SUMS` in `run-20261201T054137Z/` gives 13/13 `OK`, rc 0. The directory contains exactly one output and one run directory. Remote `SHA256SUMS` hash `2a6bc352…` matches the committed `SHA256SUMS.remote.txt`; remote wrapper hash matches the staged copy. Exact mtimes (-0800) are `.run.lock`/`SESSION.txt`/`command.txt` 21:42:15.180, `start_utc.txt` 21:42:15.184, `preflight.txt` 21:42:15.304, `input_sha256.txt` 21:42:15.312, output 21:42:16.080, `end_utc.txt` 21:42:16.140, `DONE.txt` 21:42:16.148 — one coherent run, no second artifact. |

## Findings

- **F1 — minor — `command.txt` is not byte-identical to the `STEP2_ANALYSIS.json` `command` field.** `command.txt` is the exact field text plus one terminating LF (632 vs 631 bytes; `e061f502…` vs `74c1d2d6…`); `diff` exits 1. The record's statement that it is "**byte-identical** … (verified with `diff` after the run)" (`RECORD.md:33-35`) is therefore inaccurate under a byte comparison. The command text and every argument are otherwise identical, so the executed command is unambiguous; the defect is in the record wording / file terminator, not in the run. Fix the claim (e.g. "identical apart from the terminating newline") or store the command without the trailing LF.

No blocking finding. The run, output hash/size, pins, single-invocation evidence and commit scope all pass.

### Precision notes (not counted as findings)

- **N1 — "empty immediately before the run" is not reproducible as stated.** `RECORD.md:28-29` says the output parent had no entries except `.`/`..` immediately before the run. The same parent contains `run-analysis.sh` with mtime 21:42:10.932 (-0800), before the 21:42:15.184 start, so the literal `ls -la` cannot have been taken after the wrapper was copied. The substantive fact — the output file did not exist at launch — is independently enforced by the wrapper's output-existence guard and is not in doubt.
- **N2 — "absolute paths on Ada" overstates the remote manifest.** `RECORD.md:89-90` describes `SHA256SUMS.remote.txt` as having "absolute paths on Ada"; only the output line is absolute, while the 12 capture lines are basenames relative to the remote run directory. The record already says it is not a checkout verification manifest, so this is wording only.

## Verdict

The deliverable's process record and captures verify. One minor wording/capture defect (F1) should be corrected before the record is published; it does not affect the run's validity, the sealed output, or the one-invocation evidence.

FINAL VERDICT: ACCEPTED WITH MINORS @ 7312f62cba804def703d27e48c5b7ab1a273f349
