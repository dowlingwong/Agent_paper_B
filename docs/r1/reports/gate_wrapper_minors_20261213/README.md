# Gate-wrapper coordinator minors — synthetic evidence

Task: `local/20261213-10`. Base: `bc28e7230b702b65a851fe38c546a7e01ad27e2e`.
No real table, label, evaluation, prediction, receipt, gate statistic or C1 rate was opened.

## Code changes

- M1: `capture` refuses `dup_secondary`/`wdbc_sensitivity` unless `primary` is published.
- M2: `stage_inputs` accepts prediction-file paths, hashes their bytes and validates the documented schemas: A3 has `{schema, arm, predictions}`; A5 predict-only has `{schema, predictions}`. `build.json.predictions` records those file hashes.
- M3: host receipt paths must be absolute, outside the code checkout and exactly `<release_root>/<source>/test/RECEIPT.json`; the committed copy must also exist and hash-match.
- M4: `stage_inputs` fetches origin and refuses an already-published step-5 path before the builder.
- M5: the execution plan now states that any refusal is a STOP, gives the commit/push/fetch/verify route without moving captures, an exclusive `ATTEMPT.json` create command, hash-only push checks, and the coordinator-reviewer-first rule for `gate_report.json`.

## Focused tests

- `test_d3_gate_output.py` + `test_gate_c1_read_prep.py`: **50 passed**. Log: `focused.log`.
- Release-parser refusal matrix: **29 passed, 31 deselected**. Log: `release-parser.log`.
- `git diff --check`: clean.

Fresh independent review: **FINAL VERDICT: ACCEPTED** at code tip `62c3ef44ce27c1f4e072d9dc76d6eeac6bd1afe7`, review branch `review-20261213-10-gate-wrapper-minors` @ `4bfbbe5c2a02f5bf2776be84a28693ac04d37800`; review record SHA-256 `fa73c32294a3c97552f9641be3cafeea01499511ad62177d0ec365793a511247`. The reviewer reproduced 50 focused tests, the 29-test parser matrix and the 5-case schema matrix, and confirmed all 11 pinned files unchanged.

The matched full-suite base/tip capture is being run separately and will be added before delivery.
