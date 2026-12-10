# C1 unit 5 independent tier-E review R4 — 10 December 2026

## Reviewed scope

- Task: `local/20261210-02-c1-unit5`, read from `origin/coord/coordinator:tasks/local/20261210-02-c1-unit5.md` at coordinator ref `fb8211c6e3ff84187f9fc491194970ba816832f6`; task-card sha256 `e7e55808afb43c5591966df6b78c51bcfad84cef82176ebd3cd77667fd2e890d`.
- Exact candidate tip reviewed: `c09f22c59f1d95043d914a1f62a69950fd751be3`, on `local-20261210-02-c1-unit5` / review worktree `review-20261210-02-c1-unit5-final`.
- The tip merges `origin/main` at `346562a0ab2d632ec1134f906b848732b2ada9e6`. That HPO-REF merge is outside this C1 review.
- C1 fix commit: `383eb214e67026139fbcec4d0288cf7f0ab9cd5c` (`Detect malformed C1 test-release row candidates`), parent `dbce272388405e883aaf8b97e211ee9fe84f7589`. The prior reviewed C1 tip `419fa77140ab36230f2efa58c07dcbf4dee3755c` is an ancestor of that parent. The C1 delta from the prior reviewed tip is only `r1/c3/c1_rates.py` and `r1/tests/test_c3_c1_rates.py`; `git diff --check` passes.
- Reviewed file sha256s:
  - `r1/c3/c1_rates.py`: `6eb461daf0e729a007a2e91be12ced4255f36b27b66b60551cbff8b816d7fd85`
  - `r1/tests/test_c3_c1_rates.py`: `b371539f00a9d3c33f2a6a574f6cc44fd5352e69f1a59cf5d6c289017bd61eab`
- Authorities re-read: signed post-freeze amendment sha256 `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51`, especially A§7.4(3), A§8 unit 5, A§12 item 22 and A§13; PLAN `R1-SUBMISSION-MIN`, `R1-POSTFREEZE-READS-CHOICES` and `R1-STEP-ORDER`; and the prior independent review at `origin/review-20261210-02-c1-unit5` (`297b56d7c7511bc752dbc1d7d5dc1af5aacf59f0`), review-file sha256 `5bf3c74a2224942932c08912d62b94d3c711dbafc4b32f2229a2a88551fe0407`. The prior review is preserved unchanged.

No real label, evaluation, audit, ledger or sealed-outcome file was opened. No pytest was run in this review turn, as instructed. No SSH or job submission was performed. No candidate file was edited.

## Prior findings disposition

| Prior finding | R4 disposition |
|---|---|
| M1 — comment-wrapped row ids misclassified as absent | **Not fully resolved.** Same-line comment prefixes/suffixes are now detected, but the new global comment stripping is not equivalent to the canonical parser for multiline comments and can still return `absent` for a row that `release.author_rows` accepts. See the major finding below. |
| M2 — first kept incumbent not checked | **Resolved.** `chain_check_campaign` compares the first keep's `incumbent_hash` with the first table proposal's reference and records `first_keep_incumbent_mismatch` (`c1_rates.py:608-617`); the regression remains at `test_c3_c1_rates.py:161-164`. |
| M3 — sweep-1 remap / committed-ledger binding | **Resolved.** The `old_dir` → `new_dir` remap, pre-read clean regular-blob binding at HEAD, recorded commit/blob/sha256 values, dirty-ledger refusal, and identical-byte HEAD-advance handling remain intact (`c1_rates.py:356-437`, `559-590`, `686-706`). |
| M4 — chain-receipt campaign items not recomputed | **Resolved.** The loader rebuilds the expected receipt and compares every campaign item, the pass field and all counts exactly (`c1_rates.py:709-773`); status-flip, removed-failure and count-redistribution regressions remain (`test_c3_c1_rates.py:879-911`). |

## Checks performed

1. Confirmed the exact tip, parents, isolated C1 delta, file hashes and clean pre-review worktree.
2. Statically traced release-row presence detection against `release.author_rows`, `release.release_row`, `release._committed`, `release.open_partition` and the raw/evidence-path guards.
3. Rechecked the unit-5 formulas and implementation: FK/MK denominators, audited-population exclusions, other decisions, RB campaign and per-keep readings, WR run accounting, seven-primary/all-eight pooled rows, node-stratified PCG64 bootstrap, linear 95% percentile intervals, zero-denominator drops, and audit/ledger/instance coverage.
4. Rechecked full/partial guards and populations: full requires a valid T0 test row and reads train/dev plus test labels and evaluation rows; partial requires provable absence plus explicit assembly-fallback context and reads train/dev label rows only; WR uses all instances in both modes. No calendar date is consulted, consistent with `R1-STEP-ORDER` withdrawing the historical dated fallback.
5. Rechecked the label-free chain receipt schema and CLI path: campaign ids, counts, statuses, failure codes and hashes only; no label/evaluation/metric/increment value is emitted. Exact logged-value comparisons remain exact.
6. Rechecked sweep-1 compatibility replay dispatch, sweep-2 batch verification and receipt-release-code builder binding, table/index/classification pins, and sweep-1 ledger blob binding before ledger rows are read.
7. Rechecked write-once output behavior (`_write_outputs` refuses an existing output directory before writing) and the synthetic end-to-end test, which exercises the real binding parser, source loader, chain check, audit-row validation, rates, bootstrap, receipt verifier and writer while stubbing authority/replay/partition boundaries.
8. Confirmed unit 3/4 status and A§13 placeholders; found no PLAN row binding the reviewed unit-5 sha256.

## Findings by severity

### MAJOR M1-R4 — still open: multiline HTML comments can make a canonical release row invisible to presence detection

The direct prior cases are fixed: `_release_row_presence` now strips comments and counts malformed/no-leading-pipe, wrong-width, duplicate and out-of-section candidates; the new tests cover same-line comment prefixes/suffixes and a malformed row after a fenced fake §10 heading (`test_c3_c1_rates.py:372-455`). Fully commented rows and rows actually inside fenced code are correctly treated as non-candidates.

However, `c1_rates.py:1159` applies `release._strip_comments` to the whole document before scanning. That helper deletes the newline inside a multiline HTML comment (`release.py:269-281`). It is therefore **not equivalent** to the canonical line-by-line comment state machine in `release.author_rows` (`release.py:217-265`), which preserves physical line boundaries.

A static counterexample, inside an otherwise valid dated PLAN §10 author table, is:

```text
| ID | Decision |
|---|---|<!--
-->| R1-S2-LABELS-TEST-RELEASE | <exact valid release decision> |
```

Canonical parsing sees the separator as `|---|---|`, sets the two-column table active, then sees the next physical line as `| R1-S2-LABELS-TEST-RELEASE | <exact valid release decision> |` and appends exactly one release-row candidate. In contrast, `_strip_comments` joins the two physical lines into:

```text
|---|---|| R1-S2-LABELS-TEST-RELEASE | <exact valid release decision> |
```

The conservative scan's first cell is then `---`, so `_release_row_presence` returns zero. `_t0_test_release_state` immediately returns `absent` at `c1_rates.py:1209-1211`, without calling `release.author_rows` or `release.release_row`.

This violates the required invariant that every canonical present candidate must resolve to exactly one valid release row. It is fail-open for partial mode: with an assembly-fallback string, `run_analysis` accepts the false `absent` state and can compute a partial C1 from train/dev partitions even though a valid full-release row exists. That is signed-scope drift under A§7.2/A§12 and `R1-STEP-ORDER` (the full result replaces the partial result once the row exists). It also falsely rejects full mode for the same valid authority.

**Required change:** use a line-preserving normalization identical to `release.author_rows`, preferably by factoring one shared normalized-line/table parser used by both authority parsing and conservative presence detection. Multiline comments must not join physical lines. Add regressions for a valid row immediately after a separator whose line ends with a multiline comment, plus malformed and duplicate variants; a canonical-candidate/presence-scan mismatch must refuse, never return `absent`.

### Additional findings

No further blocking defect was found in the declared rates, denominators, intervals, coverage, partial/full populations, values-free receipt, sweep-1 remap/blob binding, exact comparisons, write-once code path or synthetic end-to-end coverage. The absence of a dedicated existing-output-directory regression is a non-blocking test-coverage observation; the implementation itself refuses before writing.

## Unit 3 / unit 4 status

- Unit 3, `r1/c3/descriptive_rows.py`: absent at the reviewed tip; no commit for that path in reachable refs and no independent review file found. No sha256 exists to report.
- Unit 4, `r1/c3/dispersion_estimate.py`: absent at the reviewed tip; no commit for that path in reachable refs and no independent review file found. No sha256 exists to report.
- A§13 still has `descriptive_rows_sha256: <pending: unit 3>`, `dispersion_estimate_sha256: <pending: unit 4>` and `c1_rates_sha256: <pending: unit 5>`. Under A§12 item 22, units 3-5 must be bound by an author CONFIRM-type row before the test release row or listed as omissions. The coordinator must not describe units 3/4 as implemented or reviewed.

## Required changes before acceptance

1. Fix M1-R4 with canonical, line-preserving comment normalization and the regressions described above.
2. Re-run the focused C1 suite and provide the full `r1/tests` base-vs-tip comparison with zero new failures. No such test evidence was produced in this turn.
3. Submit the corrected tip for another independent tier-E delta review. Regenerate the chain-check receipt after the final code bytes, because the receipt binds `c1_rates.py` and its dependency hashes exactly.
4. Only after acceptance, obtain the author's CONFIRM-type row binding the final unit-5 sha256 before the test release row. The sha256 `6eb461da…d7fd85` reviewed here is not acceptable for binding while M1-R4 remains open.

FINAL VERDICT: NOT ACCEPTED
