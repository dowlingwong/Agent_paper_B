# C1 unit 5 independent tier-E review — 10 December 2026

## Reviewed scope

- Task: `local/20261210-02-c1-unit5` (`origin/coord/coordinator:tasks/local/20261210-02-c1-unit5.md`, sha256 `e7e55808afb43c5591966df6b78c51bcfad84cef82176ebd3cd77667fd2e890d`).
- Base: `76533ec8866f54e401b30939d6b1781aa793debd` (`origin/main`).
- Reviewed implementation tip: `ffbf05ad9da14bdb7280b9b66f743066f50faedb` (`origin/local-20261210-02-c1-unit5`).
- Review worktree: `/Users/wongdowling/Documents/agent_paper_B-workers/local/.local-round/c1-review-20261210`.
- Review branch created at the reviewed tip: `review-20261210-02-c1-unit5`.
- Diff scope: exactly two added files, `r1/c3/c1_rates.py` and `r1/tests/test_c3_c1_rates.py`; no implementation files were edited by this review.
- Reviewed file sha256s:
  - `r1/c3/c1_rates.py`: `a5a866e8a48f1f02830be12f1b2333947155a23a6f20cd57fafaf7cb55f0faa6`
  - `r1/tests/test_c3_c1_rates.py`: `3d15f5918e6148e485bf4903ceef17beeb4bb0a5e0df830d9fcde963396576e2`
- Signed amendment reviewed: `docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md`, sha256 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`, especially A§7, A§8 unit 5, A§12 items 4–10 and 22, and A§13.
- PLAN rows reviewed: `R1-POSTFREEZE-READS-CHOICES`, `R1-STEP-ORDER`, and `R1-SUBMISSION-MIN`. `canon/README.md` and `canon/agents/local_worker/SOUL.md` were also read.

No test or evaluation label/value file was opened. Inspection used code, signed/planning documents, repository metadata, and synthetic fixtures only. No SSH, job submission, or `main` push was performed.

## Checks performed

1. Confirmed the base/tip diff contains only the two declared files and passes `git diff --check`.
2. Audited the four rate definitions, denominators, secondary δ_n readings, record-bias aggregation, wasted-run accounting, coverage fields, and full/partial instance selection against A§7.
3. Audited the chain-check exact-equality comparisons, campaign eligibility, values-free receipt schema, and receipt loader.
4. Audited full/partial release guards against the current `R1-STEP-ORDER`, including its replacement of the historical calendar fallback.
5. Audited sweep-1/sweep-2 replay dispatch, table/index/receipt bindings, ledger discovery, and ledger hashing against A§7.4.
6. Audited bootstrap generator, seed, node/instance ordering, shared draws, linear 95% intervals, and zero-denominator handling.
7. Audited CLI output schemas, `SHA256SUMS`, write-once directory behavior, and exit behavior.
8. Ran the focused suite once, serially, with the Anaconda Python, a fresh `TMPDIR`, bytecode/cache writes disabled, and LightGBM confirmed absent:

   ```text
   TMPDIR=/tmp/c1-unit5-review-20261210.ciyC5P PYTHONDONTWRITEBYTECODE=1 \
     /Users/wongdowling/anaconda3/bin/python -m pytest -q -p no:cacheprovider -rfE \
     r1/tests/test_c3_c1_rates.py
   ```

   Result: **36 passed in 1.07s**. `importlib.util.find_spec("lightgbm")` returned `None` before and after the run. The full `r1/tests` base-vs-tip suite was not run, as instructed; the parent is running it separately.
9. Ran independent synthetic probes for the findings below. No real ledger, label, evaluation, or evidence-value file was opened.

## Findings by severity

### MAJOR M1 — Partial-mode release guarding is fail-open and omits the current assembly condition

`release.test_released()` (`r1/c3/release.py:533-538`) converts **every** `ReleaseStop` into `False`, including a malformed or non-unique test row, an unpublished release-code commit, dirty committed authority, a changed arms-frozen record, or a HEAD change during the check. `run_analysis` (`r1/c3/c1_rates.py:1050-1055`) treats that `False` as permission to run partial mode.

A synthetic probe made `release.release_row` raise a `ReleaseStop` for a malformed/unpublished/dirty test row. `release.test_released("T0")` returned `False`, and partial mode proceeded to source loading instead of preserving the STOP. Full mode refuses in this situation, but it also misreports a validity STOP as simple row absence.

This is not the current fallback rule. `R1-STEP-ORDER (2)(d)` says the C1 fallback applies if the test release row does not exist **when the submission version is assembled**. The implementation has no assembly-context guard or authority record, so a clean but merely absent row also permits partial C1 immediately. The existing test `test_full_and_partial_release_guards_and_no_calendar_fallback` enshrines that premature partial path.

**Required change:** distinguish a proven absent row from every invalid/unpublished/dirty-row STOP and propagate the latter. Add an explicit, reviewable submission-assembly trigger for partial mode under `R1-STEP-ORDER`; refuse partial mode without it. Add synthetic tests for malformed, unpublished, dirty, absent-at-assembly, and absent-before-assembly cases.

### MAJOR M2 — The first kept proposal's incumbent is never checked against `r_c`

A§7.4 requires the campaign chain to start from `r_c`, the incumbent of the first table proposal. `chain_check_campaign` (`r1/c3/c1_rates.py:515-526`) checks pre-keep rows and consecutive kept rows, but it never compares the **first kept** proposal's `incumbent_hash` with `r_c` when earlier proposals were discarded.

A synthetic exact-binary campaign with a discarded first row followed by a kept row whose `incumbent_hash` was wrong returned `eligible: true` with no failures. Its Δ̂ identity and later-chain checks can all pass, so the campaign receives a `B_c` even though its audited increments telescope from the wrong starting incumbent. This can change the headline record-bias rate.

**Required change:** check the first kept proposal against `r_c` (and retain the existing pre-keep and consecutive-keep checks). Add a regression test with one or more discards before the first keep and a mismatched first-kept incumbent.

### MAJOR M3 — Sweep-1 ledger binding does not implement A§7.4

Two defects affect the signed sweep-1 ledger path:

1. `_active_ledger_paths` (`r1/c3/c1_rates.py:379-423`) uses the raw `sweeps[*].ledgers` paths from the index and never applies the sweep-1 classification's `old_dir` → `new_dir` mapping. The real frozen index points at `results/r1/pilot/.../provenance/ledgers/roots`; those directories are absent in the reviewed checkout, while A§7.4's `results/r1/evidence/.../provenance/ledgers/roots` directories are present. A synthetic probe with the same old-index/new-evidence layout refused with `ledger directory is missing`. The synthetic end-to-end test misses this because its index already uses evidence-style paths and its classification is a stub.
2. `load_source` (`r1/c3/c1_rates.py:492-496`) hashes the working ledger files into the receipt but never verifies that their bytes equal a committed blob at a named commit. A§7.4 explicitly says the sweep-1 ledgers are committed files bound by their commit. The replay binds the rebuilt proposal table, but it does not bind every ledger field used by wasted-run accounting (for example `worker_mode`/control fields), so a dirty sweep-1 ledger can alter WR without necessarily changing the replayed table.

**Required change:** resolve sweep-1 ledger locations through the same classification mapping used by `dataset.sweep_sources`, and bind every active sweep-1 ledger to a committed regular blob (named commit plus sha256, with working bytes equal to committed bytes) before reading any ledger row. Add synthetic tests for the old-index/new-evidence mapping and for a dirty WR-relevant ledger field.

### MAJOR M4 — The chain-receipt loader accepts tampered per-campaign status and counts

`_load_chain_receipt` (`r1/c3/c1_rates.py:616-665`) validates schema, hashes, aggregate counts, and status/failure consistency, but it does not compare each campaign's `proposal_count`/`kept_count` with the current label-free table rows and does not recompute campaign chain eligibility. In particular, `expected_counts["proposals"]` and `["kept_proposals"]` are summed from the receipt's own campaign items (`:644-649`), not independently from the bound tables.

A synthetic probe flipped a genuinely failed campaign to `status: "pass"`, removed its failure code, repaired the aggregate pass/fail counts, rebound the receipt hash in the binding, and `_load_chain_receipt` accepted it. Analysis would then include that campaign in RB despite its failed exact chain check. Per-campaign count redistribution is likewise invisible when totals are preserved.

**Required change:** validate every campaign's counts against the current bound table rows and validate every campaign's status/failures against the label-free chain check before using the receipt. This reads no audit value and preserves the requirement that the omission set be fixed before C1 statistics. Add tests for status flips, failure-code removal, and per-campaign count redistribution with unchanged totals.

## Checks that matched the signed unit

- FK/MK numerators and denominators, δ_n secondary readings, near-zero share, and other-decision handling match A§7.4 and the hand-computed synthetic fixtures.
- RB uses σ_node units, excludes chain-failed campaigns, includes eligible no-keep campaigns as zero, and reports the declared per-keep secondary reading.
- Wasted-run accounting uses `features.row_worker_runs`, includes all instances in both modes, and reports invalid zero-run rows.
- The chain receipt itself is values-free: campaign ids, counts, statuses, failure codes, and hashes only; no metric, increment, label, or evaluation value is emitted.
- Exact Δ̂ equality is implemented as exact numeric equality with no tolerance.
- Bootstrap uses `Generator(PCG64(20261108))`, 2,000 draws, sorted node/instance order, shared draws, linear quantiles, and counted zero-denominator drops.
- The CLI refuses an existing output directory and writes the declared JSON plus `SHA256SUMS`; input refusals write no receipt.
- Sweep-1 replay dispatch uses `sweep1_compat.rebuild_v2_table`; sweep-2 dispatch checks the receipt's builder bytes, verifies the batch, and then replays the table.

These passes do not offset the major findings above.

## Unit 3 / unit 4 status at the reviewed tip

- `r1/c3/descriptive_rows.py` (unit 3): absent; no reachable commit or independent review file found; no sha256 to report.
- `r1/c3/dispersion_estimate.py` (unit 4): absent; no reachable commit or independent review file found; no sha256 to report.

The coordinator therefore has no reviewed unit-3 or unit-4 bytes to bind at this tip.

## A§13 / release status

A§13 still has `c1_rates_sha256: <pending: unit 5>`. The sha256 above identifies the reviewed bytes only; it is **not** acceptable for binding because this review is not accepted. After correction, a new tip and a fresh tier-E review are required before the coordinator seeks the author's CONFIRM-type binding and before Compute runs the bound C1 analysis.

## Required changes before acceptance

1. Fix M1: tri-state release validation, preserve invalid-row STOPs, and require the current submission-assembly context for partial mode.
2. Fix M2: validate the first kept incumbent against `r_c`.
3. Fix M3: apply sweep-1 classification remapping and committed-ledger binding before ledger reads.
4. Fix M4: validate per-campaign chain-receipt counts and statuses against current label-free sources.
5. Add regression tests for each finding, rerun the focused suite, and provide the full `r1/tests` base-vs-tip comparison with zero new failures.
6. Submit the corrected tip for a new independent tier-E review.

FINAL VERDICT: NOT ACCEPTED
