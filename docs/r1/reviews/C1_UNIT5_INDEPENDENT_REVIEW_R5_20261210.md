# C1 unit 5 independent tier-E review R5 addendum — 10 December 2026

## Reviewed scope and evidence

- Candidate tip reviewed: `f2a5fcd0cae9e118c6e9ff16e152139131abde4c` (`local-20261210-02-c1-unit5`).
- C1 fix commit: `422fcdc5654cea5ecb71e302766cacb9b1c2a683` (`Preserve line boundaries in C1 release-row scan`), parent `c09f22c59f1d95043d914a1f62a69950fd751be3`.
- The candidate then merges `origin/main` at `f09d73f19b1470de4467d15b4cf90609a0993201`; that HPO-REF/A4 merge is outside the C1 delta.
- The review worktree was merged with `git merge --no-edit local-20261210-02-c1-unit5`, producing review-branch merge commit `abcd400ba3965c3eb31e37fb668c05b873e6c007` with parents `527bb3824831014385c35db50da7a6b2d060d26e` and the exact candidate tip above. The R4 review remains preserved.
- C1 delta from the R4 tip is only `r1/c3/c1_rates.py` and `r1/tests/test_c3_c1_rates.py`; `git diff --check` passes.
- Reviewed file sha256s:
  - `r1/c3/c1_rates.py`: `74050ef3aa3db740709373da10ac65869d49ecc018d9837ba4f7d5ca8e101f38`
  - `r1/tests/test_c3_c1_rates.py`: `6757ba7c3c686f9f56bb23269b1d98197843aa2be53783c64863b5eec01f5b68`

No candidate code was edited. No real label, evaluation, ledger, credential or sealed-outcome file was opened. No SSH or job submission was performed.

## Focused test evidence

Ran once, as requested, with a fresh temporary directory, Anaconda Python, bytecode/cache writes disabled and LightGBM confirmed absent:

```text
TMPDIR=/tmp/c1-unit5-r5-tests-20261210.sRw5gE PYTHONDONTWRITEBYTECODE=1 \
  /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_c3_c1_rates.py
```

`importlib.util.find_spec("lightgbm")` returned `None`. Result: **70 passed in 6.67s**. No other suite was run. Full base-vs-tip evidence remains outstanding.

## Prior findings disposition

| Prior finding | R5 disposition |
|---|---|
| M1-R4 — multiline comments joined physical lines | **The reported newline-joining variant is fixed.** `_strip_comments_preserving_lines` reproduces the canonical per-line comment state machine, and the new valid-row and duplicate regressions pass. |
| M1-R4 required mismatch-refuses invariant | **Still open.** `_t0_test_release_state` still returns `absent` immediately when the conservative count is zero, without checking whether the canonical parser found a candidate. The new helper also runs comment normalization before fence detection, whereas `release.author_rows` detects fences on raw lines first. A residual canonical/presence mismatch therefore remains possible; see below. |
| M2 | **Resolved**, unchanged. |
| M3 | **Resolved**, unchanged. |
| M4 | **Resolved**, unchanged. |

The new regressions at `test_c3_c1_rates.py:458-477` correctly cover (i) a valid canonical row after a separator ending in a multiline comment and (ii) a valid row plus a malformed duplicate introduced after a multiline comment. They do not cover the mismatch-refuses invariant or fence/comment ordering.

## Findings by severity

### MAJOR M1-R5 — still open: a comment-prefixed fence opener can still hide a canonical release row

`release.author_rows` checks for a Markdown fence on the **raw** physical line before stripping HTML comments (`release.py:218-239`). The new C1 path instead strips comments first and only then scans for fences (`c1_rates.py:1153-1169`, `1185-1201`). Those orders are not equivalent.

Static counterexample in an otherwise valid dated PLAN §10 author section:

````text
<!-- -->```text
| ID | Decision |
|---|---|
| R1-S2-LABELS-TEST-RELEASE | <exact valid release decision> |
````

Canonical `release.author_rows` does not open a fence on the first line, because the raw line begins with `<!--`, not a fence marker. After comment removal that line is ordinary non-table text; the following header, separator and release row are parsed normally, yielding exactly one canonical candidate.

`_strip_comments_preserving_lines` instead produces a first normalized line containing only the triple-backtick `text` fence opener, so `_release_row_presence` opens a fence and ignores the rest of the document. With no closing fence, the count is zero. `_t0_test_release_state` then returns `absent` at `c1_rates.py:1234-1236` without calling `release.author_rows` or `release.release_row`.

This is the same fail-open consequence as R4: partial mode can proceed with an assembly-fallback context despite a valid full-release row, and full mode falsely rejects the valid authority. The focused suite passes because no regression exercises fence/comment ordering or asserts the required mismatch-refuses invariant.

**Required change:** make the presence scan's structural ordering identical to `release.author_rows` (including raw-line fence detection before comment stripping), and explicitly enforce the invariant that a canonical candidate with a zero conservative count is a refusal, never `absent`. Add regressions for a comment-prefixed fence opener followed by a valid canonical row, plus malformed and duplicate variants.

### Additional findings

No further blocking defect was found in the declared rates, denominators, RB/WR accounting, intervals, coverage, full/partial populations, values-free chain receipt, exact comparisons, sweep-1 remap/blob binding, sweep-2 builder binding, write-once code path or synthetic end-to-end coverage. M2-M4 remain resolved.

## Unit 3 / unit 4 status

Unit 3 (`r1/c3/descriptive_rows.py`) and unit 4 (`r1/c3/dispersion_estimate.py`) remain absent, with no reachable path commits, independent reviews or sha256s. A§13 still has all three unit 3-5 sha256 fields pending. Under A§12 item 22, each must be bound by an author CONFIRM-type row before the test release row or listed as an omission.

## Required changes before acceptance

1. Fix M1-R5 and add the fence/comment-order and mismatch-refusal regressions above.
2. Re-run the focused suite and provide the full `r1/tests` base-vs-tip comparison with zero new failures.
3. Submit the corrected tip for another independent tier-E delta review; regenerate the chain-check receipt after the final code bytes.
4. Only after acceptance, obtain the author's CONFIRM-type row binding the final unit-5 sha256 before the test release row. The sha256 `74050ef3…101f38` reviewed here is not acceptable for binding while M1-R5 remains open.

FINAL VERDICT: NOT ACCEPTED
