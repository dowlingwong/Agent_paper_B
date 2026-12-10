# C1 unit 5 independent tier-E review — delta re-review 10 December 2026

## Reviewed scope

- Task: `local/20261210-02-c1-unit5` (`origin/coord/coordinator:tasks/local/20261210-02-c1-unit5.md`, sha256 `e7e55808afb43c5591966df6b78c51bcfad84cef82176ebd3cd77667fd2e890d`).
- Base: `76533ec8866f54e401b30939d6b1781aa793debd` (`origin/main`).
- Initial reviewed implementation tip: `ffbf05ad9da14bdb7280b9b66f743066f50faedb`; initial review commit `187f8b80a1227e591237c90541ea91108600cb88` on `review-20261210-02-c1-unit5`.
- Corrected implementation tip reviewed here: `7989083816f79354dd5624377dfd4eb7a3cacd91`, whose parent is `ffbf05ad9da14bdb7280b9b66f743066f50faedb`.
- Delta scope: only `r1/c3/c1_rates.py` and `r1/tests/test_c3_c1_rates.py` changed.
- Delta-review worktree: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-review-20261210-r2` (detached at the corrected tip).
- Review branch remains `review-20261210-02-c1-unit5`; this update is a new non-force commit on that branch.
- Corrected file sha256s:
  - `r1/c3/c1_rates.py`: `135ebe979a183edcccad9e864c49fa9c6468c42f12558456695f32df9898df57`
  - `r1/tests/test_c3_c1_rates.py`: `3c466803faa31415364d052b82033ab2f3ee2b93b5de709bdd36d44d888a38f6`
- Authorities re-checked: the signed post-freeze amendment (sha256 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`), A§7/A§8 unit 5/A§12/A§13, and PLAN `R1-STEP-ORDER`, `R1-POSTFREEZE-READS-CHOICES`, and `R1-SUBMISSION-MIN`.

No test or evaluation label/value file was opened. The re-review used code, documents, repository metadata, and synthetic fixtures only. No implementation file was edited; no SSH, job submission, or `main` push was performed.

## Checks performed

1. Confirmed the corrected commit has the intended single parent and changes only the two unit-5 files; `git diff --check` passes.
2. Re-checked M1–M4 and the committed-ledger addendum against the prior review.
3. Ran the corrected focused suite once, serially, with Anaconda Python, a fresh `TMPDIR`, bytecode/cache writes disabled, and LightGBM absent:

   ```text
   TMPDIR=/tmp/c1-unit5-r2-tests-20261210.332uM4 PYTHONDONTWRITEBYTECODE=1 \
     /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE \
     r1/tests/test_c3_c1_rates.py
   ```

   Result: **55 passed in 5.66s**. `importlib.util.find_spec("lightgbm")` returned `None`. The full `r1/tests` base-vs-tip comparisons were not run; the parent is running them separately.
4. Ran synthetic probes for the prior failures and for formatted release-row ids. Also applied the new sweep-1 classification remap to the real frozen index/classification metadata and enumerated the resulting ledger paths without opening ledger rows: 288 active ledgers across the two memory modes were found under the evidence roots.

## Findings by severity

### MAJOR M1 — Still open: a present-but-invalid release row can be misclassified as absent

The corrected code replaces `release.test_released()` with `_t0_test_release_state`, preserves invalid-row STOPs for the row forms its presence regex recognizes, and adds the required explicit `--assembly-fallback` context for partial mode. However, the presence test at `r1/c3/c1_rates.py:1165` is a raw regex over the exact unformatted id. It does not apply the table-cell normalization used by `release.author_rows`, which strips Markdown emphasis and backticks from the first cell (`r1/c3/release.py:265`).

A synthetic committed PLAN author table containing:

```text
| **R1-S2-LABELS-TEST-RELEASE** | synthetic malformed release row |
```

was returned by `release.author_rows` as a present row, but `_t0_test_release_state` returned `absent`. Partial mode with an assembly-fallback string then reached source loading. The malformed row would have failed `release.release_row`, but that validator is never called because the raw presence regex misses the row. Backticked or comment-wrapped ids can create the same fail-open class. The new tests cover plain malformed/duplicate rows but not formatted ids.

This remains a blocker: a present-but-invalid test row must never authorize the partial fallback.

**Required change:** determine row presence with the same table-cell normalization/parser as `release.author_rows`, or an equivalently robust fail-closed scan. If any candidate row is present but is not exactly one valid `release.release_row` result, refuse. Add regression tests for bold, backticked, and comment-wrapped ids, including duplicates and malformed decisions.

### MAJOR M2 — Resolved: first kept incumbent is now checked

`chain_check_campaign` now compares the first kept proposal's `incumbent_hash` with `r_c` and records `first_keep_incumbent_mismatch` (`r1/c3/c1_rates.py:613-617`). The prior synthetic wrong-first-kept-incumbent campaign now returns `eligible: false` with that failure code, and the test suite includes the regression case.

### MAJOR M3 — Resolved: sweep-1 classification remap and committed-ledger binding are implemented

- `_apply_sweep1_classification_remap` applies the `old_dir` → `new_dir` mapping for `out`, `manifest`, and `ledgers` (`r1/c3/c1_rates.py:356-392`).
- `load_source` remaps before ledger discovery and binds the ledgers before replay or row parsing (`:574-586`).
- `_bind_sweep1_ledger_blobs` requires each active ledger to be a clean regular committed blob, records the HEAD commit, blob sha1, and ledger sha256, and refuses dirty bytes before `_ledger_rows` (`:395-437`).
- `_source_bindings_match` permits a later HEAD only when the committed blob sha1 and ledger sha256 are unchanged (`:686-706`).
- Metadata-only application to the real frozen sweep-1 index/classification found all 288 expected active ledgers under the evidence roots. Synthetic tests cover remapping, HEAD advance with identical bytes, and refusal of a dirty WR-relevant ledger before row reads.

### MAJOR M4 — Resolved: chain-receipt campaign items are recomputed

`_load_chain_receipt` now rebuilds the expected label-free receipt from the current bound table rows and requires exact equality of every campaign item, the pass field, and all counts (`r1/c3/c1_rates.py:754-772`). The prior status-flip tamper is refused with `chain-check campaign items disagree with recomputed counts, statuses or failures`. Tests cover status flips, failure-code removal, and per-campaign count redistribution with unchanged totals.

## Other re-checked behavior

- Partial mode now requires a non-empty assembly-fallback context, full mode rejects it, and the context is recorded in the output. This supplies an explicit caller attestation under `R1-STEP-ORDER`; it does not cure M1's row-presence bypass.
- The chain receipt remains values-free, and exact Δ̂ equality remains exact with no tolerance.
- FK/MK denominators, δ_n readings, near-zero share, RB eligibility, wasted-run accounting, bootstrap draw order, intervals, coverage, and write-once CLI behavior remain consistent with the signed unit and the prior passing checks.
- Sweep-1 replay still dispatches through `sweep1_compat.rebuild_v2_table`; sweep-2 still checks the receipt builder bytes, verifies the batch, and replays the table.

## Unit 3 / unit 4 status at the corrected tip

- `r1/c3/descriptive_rows.py` (unit 3): absent; no reachable commit or independent review file found; no sha256 to report.
- `r1/c3/dispersion_estimate.py` (unit 4): absent; no reachable commit or independent review file found; no sha256 to report.

## A§13 / release status

A§13 still has `c1_rates_sha256: <pending: unit 5>`. The corrected sha256 above identifies the bytes reviewed here, but they are **not** acceptable for binding while M1 remains open. A further corrected tip and fresh tier-E review are required before the coordinator seeks the author's CONFIRM-type binding and before Compute runs the bound C1 analysis.

## Required changes before acceptance

1. Fix M1 with normalized, fail-closed release-row presence detection; add formatted-id and duplicate/malformed regression tests.
2. Re-run the focused suite and provide the full `r1/tests` base-vs-tip comparison with zero new failures.
3. Submit the next corrected tip for another independent tier-E delta review. M2–M4 require no further changes from this review.

FINAL VERDICT: NOT ACCEPTED
