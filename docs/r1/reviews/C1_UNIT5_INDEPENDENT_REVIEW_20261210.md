# C1 unit 5 independent tier-E review — final-tip delta re-review 10 December 2026

## Reviewed scope

- Task: `local/20261210-02-c1-unit5` (`origin/coord/coordinator:tasks/local/20261210-02-c1-unit5.md`, sha256 `e7e55808afb43c5591966df6b78c51bcfad84cef82176ebd3cd77667fd2e890d`).
- Base: `76533ec8866f54e401b30939d6b1781aa793debd` (`origin/main`).
- Initial reviewed tip: `ffbf05ad9da14bdb7280b9b66f743066f50faedb`.
- Second reviewed tip: `7989083816f79354dd5624377dfd4eb7a3cacd91`.
- Final tip reviewed here: `419fa77140ab36230f2efa58c07dcbf4dee3755c`, whose parent is `7989083816f79354dd5624377dfd4eb7a3cacd91`.
- Final delta scope: only `r1/c3/c1_rates.py` and `r1/tests/test_c3_c1_rates.py` changed.
- Final-review worktree: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-review-20261210-r3` (detached at the final tip).
- Review branch remains `review-20261210-02-c1-unit5`; this update is a new non-force commit on that branch.
- Final file sha256s:
  - `r1/c3/c1_rates.py`: `804f07b52e14d7e5618515dc092be1bfa7e726a438565239d88346cbf613194c`
  - `r1/tests/test_c3_c1_rates.py`: `e1cb60a0de91b2c91a0172999d6d34363aad9442502243afdb21f6c1ffa8b324`
- Authorities re-checked: the signed post-freeze amendment (sha256 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`), A§7/A§8 unit 5/A§12/A§13, and PLAN `R1-STEP-ORDER`, `R1-POSTFREEZE-READS-CHOICES`, and `R1-SUBMISSION-MIN`.

No test or evaluation label/value file was opened. This re-review used code, documents, repository metadata, and synthetic fixtures only. No implementation file was edited; no SSH, job submission, or `main` push was performed.

## Checks performed

1. Confirmed the final commit has the intended single parent and changes only the two unit-5 files; `git diff --check` passes.
2. Re-checked M1 normalization and confirmed M2–M4 and the committed-ledger addendum remain intact.
3. Ran the final focused suite once, serially, with Anaconda Python, a fresh `TMPDIR`, bytecode/cache writes disabled, and LightGBM absent:

   ```text
   TMPDIR=/tmp/c1-unit5-r3-tests-20261210.FVxpHH PYTHONDONTWRITEBYTECODE=1 \
     /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE \
     r1/tests/test_c3_c1_rates.py
   ```

   Result: **59 passed in 5.80s**. `importlib.util.find_spec("lightgbm")` returned `None`. The full `r1/tests` base-vs-tip comparisons were not run; the parent is running them separately.
4. Ran synthetic release-row probes for bold, backticked, comment-prefixed, and comment-suffixed ids. No real ledger, label, evaluation, or evidence-value file was opened.

## Findings by severity

### MAJOR M1 — Still open: comment-wrapped row ids are misclassified as absent

The final fix correctly normalizes Markdown emphasis and backticks in the first table cell, and the new bold/backtick tests pass. However, `_t0_test_release_state` still does not apply the HTML-comment removal performed by `release.author_rows` (`r1/c3/release.py:229-239`). Its presence scan at `r1/c3/c1_rates.py:1167-1177` only strips whitespace, `*`, and backticks.

Two synthetic committed PLAN author-table rows demonstrate the remaining fail-open path:

```text
| <!-- note -->R1-S2-LABELS-TEST-RELEASE | synthetic malformed release row |
| R1-S2-LABELS-TEST-RELEASE<!-- note --> | synthetic malformed release row |
```

For both, `release.author_rows` returns `R1-S2-LABELS-TEST-RELEASE`, but `_t0_test_release_state` returns `absent`. Partial mode with an assembly-fallback context can therefore proceed on a present-but-invalid row, and `release.release_row` is never called. This is the same M1 blocker previously reported, with HTML comments replacing Markdown emphasis as the missed normalization.

**Required change:** apply the same comment stripping as `release.author_rows` before the presence scan (for example via the existing `release._strip_comments`), or otherwise use a shared normalized table-cell parser. Add regression tests for comment-prefixed and comment-suffixed ids, including malformed decisions and duplicates. Any present candidate that is not exactly one valid release row must refuse.

### MAJOR M2 — Resolved: first kept incumbent is checked

The first kept proposal's `incumbent_hash` is compared with `r_c`, with `first_keep_incumbent_mismatch` recorded. The prior synthetic failure is refused and the regression test remains present.

### MAJOR M3 — Resolved: sweep-1 remap and committed-ledger binding remain correct

The classification `old_dir` → `new_dir` remap, pre-read committed-blob binding, recorded commit/blob/sha256 values, dirty-ledger refusal, and identical-byte HEAD-advance handling remain intact. The earlier metadata-only remap check found all 288 expected sweep-1 ledgers.

### MAJOR M4 — Resolved: chain-receipt campaign items remain recomputed

The loader still rebuilds the expected label-free receipt and requires exact equality of every campaign item, the pass field, and all counts. The prior status-flip and count-redistribution tampers remain refused.

## Other re-checked behavior

- Partial mode still requires an explicit assembly-fallback context, full mode rejects it, and the context is recorded.
- The chain receipt remains values-free; exact Δ̂ equality remains exact.
- Rates, denominators, RB eligibility, wasted-run accounting, bootstrap reproducibility, intervals, coverage, and write-once CLI behavior remain consistent with the signed unit and prior passing checks.
- Sweep-1 compatibility replay and sweep-2 batch/builder replay dispatch remain unchanged.

## Unit 3 / unit 4 status at the final tip

- `r1/c3/descriptive_rows.py` (unit 3): absent; no reachable commit or independent review file found; no sha256 to report.
- `r1/c3/dispersion_estimate.py` (unit 4): absent; no reachable commit or independent review file found; no sha256 to report.

## A§13 / release status

A§13 still has `c1_rates_sha256: <pending: unit 5>`. The final-tip sha256 above identifies the bytes reviewed here, but they are **not** acceptable for binding while M1 remains open. Another corrected tip and fresh tier-E review are required before the coordinator seeks the author's CONFIRM-type binding and before Compute runs the bound C1 analysis.

## Required changes before acceptance

1. Fix M1 by applying the canonical HTML-comment normalization before release-row presence detection; add comment-prefixed/suffixed malformed and duplicate tests.
2. Re-run the focused suite and provide the full `r1/tests` base-vs-tip comparison with zero new failures.
3. Submit the next corrected tip for another independent tier-E delta review. M2–M4 require no further changes from this review.

FINAL VERDICT: NOT ACCEPTED
