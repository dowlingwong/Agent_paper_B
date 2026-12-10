# C1 unit 5 independent tier-E review R6 addendum — 10 December 2026

## Reviewed scope and evidence

- Exact candidate tip reviewed: `987b3a09354926c3d57e19a11ce6f3884daf6ca5` (`local-20261210-02-c1-unit5`).
- Single C1 fix commit: `987b3a09354926c3d57e19a11ce6f3884daf6ca5` (`Align C1 row scan with canonical fence ordering`), parent `f2a5fcd0cae9e118c6e9ff16e152139131abde4c`.
- The R6 delta is only `r1/c3/c1_rates.py` and `r1/tests/test_c3_c1_rates.py`; `git diff --check` passes.
- The review worktree was merged with `git merge --no-edit local-20261210-02-c1-unit5`, producing review-branch merge commit `7aca70004dfba686c84d133efa8fcb5116921d02` with parents `249777b5a3ce29397f6438eda970f3c73366ce9c` and the exact candidate tip above. R4 and R5 reviews remain preserved.
- Reviewed file sha256s:
  - `r1/c3/c1_rates.py`: `9ca9dc66b62d57d24099f1e5dd410045f72b133e53812a9182805a954289acaf`
  - `r1/tests/test_c3_c1_rates.py`: `7ee1deca69c9d2e16740ca4285362da4a359364d1eac2cae65f5622d05d8ed9d`

No candidate code was edited. No real label, evaluation, ledger, credential or sealed-outcome file was opened. No SSH or job submission was performed.

## Focused test evidence

Ran once under the requested clean conditions:

```text
TMPDIR=/tmp/c1-unit5-r6-tests-20261210.VYjqvd PYTHONDONTWRITEBYTECODE=1 \
  /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_c3_c1_rates.py
```

`importlib.util.find_spec("lightgbm")` returned `None`. Result: **72 passed in 6.07s**. No other suite was run. Full base-vs-tip evidence remains outstanding.

## Prior findings disposition

| Prior finding | R6 disposition |
|---|---|
| M1-R4 — multiline comments joined physical lines | **Resolved** by the R5 line-preserving comment state machine, retained in R6. |
| M1-R5 — comment normalization preceded fence detection, and zero presence returned `absent` before canonical validation | **Resolved.** `_release_row_presence` now follows `release.author_rows` ordering: raw HTML/fence state, then per-line comment removal, indentation and HTML-tag handling (`c1_rates.py:1161-1201`). `_t0_test_release_state` now parses canonical candidates before the zero-presence return and explicitly refuses a canonical/presence mismatch (`c1_rates.py:1227-1237`). |
| M2 | **Resolved**, unchanged. |
| M3 | **Resolved**, unchanged. |
| M4 | **Resolved**, unchanged. |

The new regressions at `test_c3_c1_rates.py:480-498` cover a valid canonical row and a malformed conservative candidate after a comment-prefixed fence opener. Together with the R5 multiline valid/duplicate regressions (`:458-477`), they exercise both previously reported variants.

## Checks performed

1. Confirmed the exact tip, single-parent C1 fix, two-file delta, hashes, clean merge and `git diff --check`.
2. Compared the presence scanner's state-machine order with `release.author_rows`: HTML-block handling, raw fence opening/closing, per-line HTML-comment state, blank/indent handling, HTML-tag handling and first-cell normalization now match. The scanner remains deliberately whole-PLAN and conservative, so malformed, duplicate and out-of-section candidates still block partial mode.
3. Verified the explicit mismatch invariant: canonical candidates are computed before any `absent` return; `presence == 0` with a canonical candidate refuses, while `presence != 1` or non-unique canonical candidates also refuse. A single canonical candidate must still pass `release.release_row` and its exact binding checks.
4. Rechecked the previously accepted unit-5 behavior: FK/MK denominators and audited exclusions; other decisions; RB campaign/per-keep readings; WR accounting over all instances; seven-primary and all-eight pooled rows; node-stratified PCG64 bootstrap, linear 95% percentile intervals and zero-denominator coverage; full/partial guards and populations; values-free chain receipt; exact logged-value comparisons; sweep-1 remap and committed-blob binding; sweep-2 builder binding; write-once output path; and synthetic end-to-end coverage.

## Findings by severity

### MINOR T1 — no direct regression forces the defensive mismatch-refusal branch

The mismatch-refusal code is explicit and the scanner now mirrors canonical structural ordering, so this is not a blocking defect. However, no test directly forces `_release_row_presence` to zero while `release.author_rows` returns a candidate. A small monkeypatched regression would protect the invariant against future scanner drift. This is a test-coverage improvement only.

No blocking finding remains.

## Unit 3 / unit 4 status

Unit 3 (`r1/c3/descriptive_rows.py`) and unit 4 (`r1/c3/dispersion_estimate.py`) remain absent, with no reachable path commits, independent reviews or sha256s. A§13 still has all three unit 3-5 sha256 fields pending, and no PLAN row binds the reviewed unit-5 sha256. Under A§12 item 22, each unit must be bound by an author CONFIRM-type row before the test release row or listed as an omission.

## Required changes and acceptance condition

There are no required blocking code changes. The coordinator may route the final full `r1/tests` base-vs-tip comparison; it must show zero new failures. The T1 regression is recommended, not acceptance-blocking. After the full-suite evidence is accepted, the author's CONFIRM-type row must bind the final unit-5 sha256 before the test release row, and the chain-check receipt must be regenerated if any code byte changes.

**Final acceptance is conditional on the forthcoming full base-vs-tip suite evidence; the focused suite evidence above has passed.**

FINAL VERDICT: ACCEPTED WITH MINORS
