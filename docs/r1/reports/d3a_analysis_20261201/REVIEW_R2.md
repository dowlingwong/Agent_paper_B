# Independent review r2 — D.3a single analysis (`compute/20261201-04`)

**Reviewer role:** independent reviewer; I did not author or run this deliverable.
**Review time:** 2026-12-01 05:52–05:56 UTC.
**Reviewed branch:** `compute-20261201-04-d3a-analysis`, new tip
`2ab1e929a618f3421533032c4845525c6c0a8300` (fix commit; parent and previously
reviewed tip `7312f62cba804def703d27e48c5b7ab1a273f349`).
**Review branch:** `compute-20261201-04-d3a-analysis-review-r2` (this file is
its only change on top of the reviewed tip).

I did **not** run `python -m r1.c3.d3_analysis analyse` or any equivalent, and I
did not modify the deliverable branch. This r2 re-checks only the F1/N1/N2
wording fix and its manifest.

## Scope of the fix commit

`git diff --name-status 7312f62 2ab1e929` shows exactly two changes:

```text
M  docs/r1/reports/d3a_analysis_20261201/RECORD.md
M  docs/r1/reports/d3a_analysis_20261201/SHA256SUMS
```

`git diff --stat 7312f62 2ab1e929` = 2 files changed, 11 insertions, 8
deletions. Every other file in the report directory is byte-identical between
the two tips (checked with `git show <tip>:<file> | sha256sum` for all 15
capture/evidence files), including `command.txt`, the output JSON,
`SHA256SUMS.remote.txt`, `SESSION.txt`, `DONE.txt`, `preflight.txt`,
`input_sha256.txt`, `rc.txt`, the timestamps, `output_sha256.txt`,
`output_bytes.txt` and both logs. No output, command or evidence file changed.

## Re-check of F1 / N1 / N2

| ID | New wording | Independent result |
|---|---|---|
| F1 | `RECORD.md:34-38`: the executed command string is identical to `STEP2_ANALYSIS.json`; the wrapper passed the 631-byte string to `bash -c` unchanged; `command.txt` records the same string with one trailing newline (632 bytes, file-format newline only). | **RESOLVED.** The JSON field is 631 bytes, sha256 `74c1d2d631ec2a93d28fa78b11384857fd300b2e74ab4899f002e71503099670`; `command.txt` is 632 bytes, sha256 `e061f5024736d7e93d8ff5177039919fa470ab3a0360e55bf6ae721f383dd26b`; `command.txt == field + b"\n"` exactly, and the stripped text equals the field. The new wording is accurate and no longer claims byte-identity. |
| N1 | `RECORD.md:28-30`: the output parent contained only the launcher `run-analysis.sh`; the output file did not exist; the wrapper re-checked the output path under `flock` and would have refused a run. | **RESOLVED.** The launcher is in that parent with remote mtime `2026-11-30 21:42:10.932 -0800` (= `2026-12-01T05:42:10.932Z`), before the captured start `05:42:15.184Z`; the output was created at `05:42:16.080Z`. The wrapper's `flock -n` plus `if [ -e "$OUT" ] … exit 99` guard is present. The literal "empty parent" claim is gone. |
| N2 | `RECORD.md:90-92`: the remote manifest has one absolute path for the output plus basenames for the captures. | **RESOLVED.** `SHA256SUMS.remote.txt` has exactly that structure: the output line is absolute on Ada; the 12 capture lines are basenames. The record still correctly labels it provenance rather than a checkout verification manifest. |

## Manifest and output

- `sha256sum -c SHA256SUMS` from `docs/r1/reports/d3a_analysis_20261201/`:
  **16/16 entries `OK`, rc 0**, including the updated `RECORD.md`
  (`1f0b26014e48f36cb2e73388a4c4147ab33dd4fb1ee5583f3861b68e7f0e4d3d`).
- Output unchanged: `d3_analysis_20261201.json`, **51,425 bytes**, sha256
  **`e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3`**.
- The output JSON still parses with schema `r1_d3_report/v2`;
  `predeclaration_sha256` starts `25960536…`; `inputs.analysis_sha256` is
  `e10118d3…`; `inputs.d3a_sha256` is `85c28272…`; `families.D.3b` is
  `not_run`/`not_started`; `reference_rows.status` is `not_run`.
- `SHA256SUMS.remote.txt` is unchanged (`2a6bc352…`); `command.txt` is
  unchanged (`e061f502…`).
- The earlier Ada read-only check (output hash, 13/13 remote manifest, one run
  directory) remains applicable because every remote-derived evidence file in
  this commit is byte-identical to the reviewed tip; the fix touches only
  `RECORD.md` and `SHA256SUMS`. I did not start, stop, edit or re-run anything.

## Findings

No blocking or minor findings remain. F1, N1 and N2 are resolved by the new
wording, and the change set is confined to `RECORD.md` and `SHA256SUMS`; the
sealed output and all captures are unchanged.

FINAL VERDICT: ACCEPTED @ 2ab1e929a618f3421533032c4845525c6c0a8300
