# Gate-wrapper coordinator minors — synthetic evidence

Task: `local/20261213-10`. Base: `bc28e7230b702b65a851fe38c546a7e01ad27e2e`.
No real table, label, evaluation, prediction, receipt, gate statistic or C1 rate was opened.

## Code changes

- M1: `capture` refuses `dup_secondary`/`wdbc_sensitivity` unless `primary` is published.
- M2: `stage_inputs` accepts prediction-file paths, hashes their bytes and validates their schema/arm; `build.json.predictions` records those file hashes.
- M3: host receipt paths must be absolute, outside the code checkout and exactly `<release_root>/<source>/test/RECEIPT.json`; the committed copy must also exist and hash-match.
- M4: `stage_inputs` fetches origin and refuses an already-published step-5 path before the builder.
- M5: the execution plan now states that any refusal is a STOP, gives the commit/push/fetch/verify route without moving captures, an exclusive `ATTEMPT.json` create command, hash-only push checks, and the coordinator-reviewer-first rule for `gate_report.json`.

## Focused tests

- `test_d3_gate_output.py` + `test_gate_c1_read_prep.py`: **49 passed**. Log: `focused.log`.
- Release-parser refusal matrix: **29 passed, 31 deselected**. Log: `release-parser.log`.
- `git diff --check`: clean.

The matched full-suite base/tip capture is being run separately and will be added before delivery.
