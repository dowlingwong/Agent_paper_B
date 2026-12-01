# D.3a single analysis — run record (1 Dec 2026)

**Task.** `compute/20261201-04` — the coordinator's GO to run the D.3a analysis **exactly once**
(`main` `3db9df1ac`, GO card 1 Dec 06:30 CET). This record covers the run, its seal and the
captures; it is **not** a scientific verdict. The result is reported on `coord/compute` and the
coordinator relays it to the author.

**Result first.** `PROCESS PASS`: one invocation, rc `0`, no re-run, output written and sealed.
The run took **1 s** (05:42:15–05:42:16Z) on Ada. The sealed output is
`d3_analysis_20261201.json`, 51,425 bytes, sha256
`e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3`, schema `r1_d3_report/v2`.
`D.3b` is `not_run` with `reason: not_started`; `HPO-REF` is `not_run`; no `--d3b` or `--hpo-ref`
input was supplied, exactly as the card required.

## Base and pins

| Item | Value |
|---|---|
| GO card | `tasks/compute/20261201-04-d3a-analysis-go.md` (coordinator, 1 Dec 06:30 CET) |
| Task branch base | `origin/main` `3db9df1aca4f4ba90b2448c4000108cc40fadc11` |
| Code checkout (run) | clean detached `421559da246170f3dcc53a815f5151b58821d6fb` (the signed note's pin; `git status --porcelain` empty) |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` = signed `analysis_sha256` |
| Input table | `r1_d3_outcome_v2.json`, `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` (matches the G7 seal and the GO card) |
| Frozen pre-declaration | `D3_PREDECLARATION_DRAFT_20261129_R7.md`, `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Interpreter | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, Python 3.11.12 |
| Host | Ada `ucrtasl`, user `zli538` |

The output parent `g7_analysis_20261201/` existed and contained only the launcher
`run-analysis.sh`; the output file `d3_analysis_20261201.json` did not exist. The wrapper re-checked
the output path under `flock` and would have refused a run.

## Command

The **executed command string is identical** to the `command` field of
[`docs/r1/reports/d3a_g7_20261201/STEP2_ANALYSIS.json`](../d3a_g7_20261201/STEP2_ANALYSIS.json)
(the wrapper passed that 631-byte string to `bash -c` unchanged). [`command.txt`](command.txt)
records the same string with one trailing newline (632 bytes; the file-format newline only):

```
cd /data1/zli538/paperb_d3a_20261201/paper-g7-421559da && PYTHONPATH=/data1/zli538/paperb_d3a_20261201/paper-g7-421559da:/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /data1/zli538/paperb_d3a_20261129/venv/bin/python -m r1.c3.d3_analysis analyse --d3a /data1/zli538/paperb_d3a_20261201/g7_outcome_20261201/r1_d3_outcome_v2.json --d3b-not-run not_started --predeclaration docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md --out /data1/zli538/paperb_d3a_20261201/g7_analysis_20261201/d3_analysis_20261201.json
```

The command was run by one detached `tmux` session, stable name `d3a-analysis-20261201-a`
(recorded in [`SESSION.txt`](SESSION.txt)). Stdout and stderr were captured to
[`stdout.log`](stdout.log) and [`stderr.log`](stderr.log); both are empty.

## Run and captures

| Capture | Value |
|---|---|
| Session | `d3a-analysis-20261201-a` (Ada) |
| Run directory | `/data1/zli538/paperb_d3a_20261201/g7_analysis_20261201/run-20261201T054137Z` |
| Start / end (UTC) | `2026-12-01T05:42:15Z` / `2026-12-01T05:42:16Z` (1 s) |
| Exit status | `0` |
| Output | `d3_analysis_20261201.json`, 51,425 bytes |
| Output sha256 | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Remote seal | `SHA256SUMS.remote.txt` (`sha256sum -c` on Ada: 13/13 OK, including the output) |

The wrapper held a `flock` on the run directory and refused to start if the output already
existed, so a second launch would have exited before running the analysis. No second launch was
made and no other `d3_analysis` process was present on Ada at inspection before and after the run.

## Reported fields (no manuscript conclusion)

From the sealed output (schema `r1_d3_report/v2`):

- `D.3a` family status `analysed`, 8 contrasts, alpha `0.05`, two-sided, Holm step-down.
- No contrast has `reject_holm: true`; the smallest `p_holm` is `0.08535103787499841`
  (`FIXR3 - A0` and `EGATE - A0`); `A2 - A0` has `p_holm: 1.0`, estimate `-0.040175039657610954`.
- Declared readings: `rule_gain: "none"`, `gain_source: null`, `learned_gain: "not_run"`,
  `notes: []`. `headline_by_gate_verdict` carries a `row` per gate verdict with `headline: null`
  by the analysis's own rule (the legacy headline field is always null).
- `D.3b` family: `status: "not_run"`, `reason: "not_started"`; `reference_rows` (HPO-REF)
  `status: "not_run"`.
- The output's `inputs` echo `analysis_sha256 = e10118d3…`, `d3a_sha256 = 85c28272…`, and the
  pre-declaration path; `predeclaration_sha256` is `25960536…`.

This section reports the output's own fields only. It does not interpret the direction of any
estimate or draw a manuscript conclusion; that belongs to the coordinator and the author.

## What was not done

- The analysis was not re-run and will not be re-run on any outcome.
- `D.3b`, `HPO-REF` and any `A6` read were not run; `--d3b-not-run not_started` is the only
  family switch in the command.
- No signed file, table, note or test partition was edited.

## Seal of this record

[`SHA256SUMS`](SHA256SUMS) covers every file in this committed directory and verifies with
`sha256sum -c`. The remote run directory's own manifest (one absolute path for the output plus
basenames for the captures) is preserved verbatim as
[`SHA256SUMS.remote.txt`](SHA256SUMS.remote.txt); it is provenance, not a verification manifest
for this checkout. [`preflight.txt`](preflight.txt) records the clean
checkout, interpreter and host; [`input_sha256.txt`](input_sha256.txt) records the three input
digests; [`rc.txt`](rc.txt), [`start_utc.txt`](start_utc.txt), [`end_utc.txt`](end_utc.txt),
[`elapsed_seconds.txt`](elapsed_seconds.txt), [`output_sha256.txt`](output_sha256.txt) and
[`output_bytes.txt`](output_bytes.txt) are the machine captures.

## Decided alone

- Ran the one invocation in a detached `tmux` session rather than a scheduler, because this is a
  1 s CPU analysis on the host that holds the staged inputs; recorded the stable name
  `d3a-analysis-20261201-a` in the run directory and the Compute journal.
- Put the run captures in `run-20261201T054137Z/` and left the sealed output at the exact path
  named in `STEP2_ANALYSIS.json`; copied the complete evidence set into this branch.
- Regenerated `SHA256SUMS` for the committed copy (relative paths) and kept the remote manifest
  verbatim as `SHA256SUMS.remote.txt`.
- No retry, no resume, no second attempt.

## Review and next

Independent review of this record (process and captures, not the result's direction) is required
before the coordinator publishes it. After acceptance the coordinator publishes the record and
relays the result to the author; the next D.3b work waits for its own signed note and the arms
freeze. **No re-run of this analysis is authorised.**
