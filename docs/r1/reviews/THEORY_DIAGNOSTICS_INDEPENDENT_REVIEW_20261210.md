# Tier-E independent review: Paper B P1/P2 theory diagnostics

**Candidate:** `local-20261210-04-theory-diagnostics` @ `3223dc85b76946a289650ee0392d13acbca0a648`  
**Base:** `origin/main` @ `f09d73f19b1470de4467d15b4cf90609a0993201`  
**Review branch:** `review-20261210-04-theory-diagnostics`  
**Verdict:** **NOT ACCEPTED — revisions required**

The candidate adds exactly three files on the stated base: `r1/c3/theory_diagnostics.py`,
`r1/tests/test_c3_theory_diagnostics.py`, and
`docs/r1/reports/theory_diagnostics_20261210/PREFLIGHT.md` (2,987 inserted lines). I reviewed that exact diff. The
only commit after the local lead's tested `aa4896e1a` is the preflight document, so the focused test evidence applies
to the candidate code bytes.

## Scope and method

I read the task card, the diagnostics inventory and its accepted-with-conditions review, `canon/README.md`, the design
and local-worker SOULs, the candidate implementation/tests/preflight, the receipted reader and partition schema, the P3
split code, and the relevant authority metadata. I also verified the published SHA-256 values of both train/dev
receipts, the sweep-1 index, and the sweep-1 classification sidecar; all match the candidate constants.

I did **not** run real `run` mode or real preflight mode, open any real label/test/evaluation/sealed data, repeat the
broad ledger inventory, use SSH, or read credentials. The only executed suite was the permitted synthetic focused test:

```text
TMPDIR=<fresh> PYTHONDONTWRITEBYTECODE=1 python -m pytest -q -p no:cacheprovider -rfE \
  r1/tests/test_c3_theory_diagnostics.py
```

Result: **14 passed in 2.07s** on Python 3.11.5, with LightGBM asserted absent. No full suite was run; the lead
retains that separate check.

## Coordinator conditions 1–7

| # | Condition | Assessment |
|---|---|---|
| 1 | P3-instance resampling, both modes and all rows/pairs/spells together; no cross-sweep interval | **PASS.** P1 balances rows by instance before resampling; P2 uses the same node-stratified instance draws for both modes and both pair groups, clones every pair/spell, and counts duplicate draws as distinct roots. Sweeps remain separate outputs. |
| 2 | P1 three-fold instance-grouped cross-fit over nine train+dev instances, train→dev sensitivity; P2 train+dev | **PASS.** Folds are keyed by instance, both modes share a fold, and train→dev is separately labelled. A deterministic check of the pinned split found all three folds nonempty for all eight T0 nodes (fold sizes range from 1/3/5 to 2/5/2). P2 uses the train+dev assignment. |
| 3 | One equal-node primary estimand over the seven primary nodes per sweep, with fixed reading rules | **FAIL for P2.** P1 is equal-node and uses lower 95% bound > 0. P2 instead averages supported **node/mode cells**, so nodes with two supported modes receive twice the weight of nodes with one. See F1. |
| 4 | Pinned table/index/classification/receipt, sigma equality, label-free preflight, fixed fallback, receipted labels only | **PARTIAL.** Pins, exact sigma equality, preflight ordering, and the receipted train/dev reader are correct. Chronology corruption is not fail-closed (F2), and the mixed proposal table is read in full for its pin (F4). |
| 5 | Attempt ordinal, explicit token templates, explicit standardization | **PASS.** Raw-ledger position is the 1-based attempt ordinal; token templates and the two standardized continuous inputs are documented and implemented. The fallback keeps position unknown and emits explicit budget-gap markers. |
| 6 | Do not run `ni_masking.py`; duplicate counts may be reused | **PASS.** There is no import or execution of `ni_masking.py`. |
| 7 | A4 firewall; branch-only outputs pending freeze/signed omission | **PASS as a process/documentary control.** The branch, report, authority block, and rendered output state the firewall. Code cannot itself prevent later misuse; the incident admission and A4 restriction must remain coordinator controls. |

## Findings

### F1 — Major — P2 primary pooling is equal-cell, not the card's equal-node estimand

The card fixes the primary as the **equal-node pooled summary over the seven primary nodes**, separately per sweep
(task card lines 10–12). The implementation instead defines supported cells as `(node, memory_mode)` pairs and takes
an unweighted mean of those cells (`theory_diagnostics.py` lines 1647–1735, 1779–1816, 1823–1824). The output says
“equal-cell” explicitly.

This is not generally equivalent to equal-node pooling. If one mode is unsupported at a node, that node contributes
one cell while a node with both supported modes contributes two; the effective node weights depend on observed
support. That changes the primary estimand and its interpretation, rather than merely changing presentation.

**Required fix:** implement the card's equal-node primary (for example, predeclare how modes are aggregated within
node, then average the fixed supported nodes equally), or obtain an explicit coordinator amendment changing the
primary to equal-cell. Keep mode cells descriptive and add a test with unequal mode support that proves node weights
are equal.

### F2 — Major — chronology gaps/corruption are not fail-closed and can be scored as complete

`preflight_source` counts budget gaps, duplicate budgets, nonmonotonic budgets, and identity mismatches, but a budget
gap is not added to `chronology_errors` at all (lines 558–570). `chronology` remains `raw_ledger` whenever all files
are readable and the other hard-error count is zero (lines 582–585). `build_pairs` then treats adjacent rows in the
available file as original adjacent attempts (lines 1542–1547). Thus a readable but truncated ledger with a budget
gap can produce a P2 pair across a missing attempt, contrary to the full-chronology and original-ordinal requirements.

Separately, duplicate/nonmonotonic/identity errors set `table_only_fallback` rather than refusing the source, and
`run_all` proceeds from that fallback to receipt verification, label reading, and P1 scoring (lines 1912–1922). The
specified fallback is for unavailable raw ledgers, not for readable ledgers whose ordering or identity is invalid.
The fallback also sorts table campaigns by `budget_index` (lines 905–910), while the preflight document says rows
remain in pinned table order.

**Required fix:** distinguish “raw unavailable” from “raw present but invalid/incomplete.” Refuse duplicate,
nonmonotonic, identity-mismatched, or otherwise ambiguous chronology before scoring. Treat budget gaps as incomplete
for full-prefix/P2 claims, or explicitly exclude affected campaigns with counts. Preserve pinned table order in the
fallback, or verify it is monotonic before using budget order. Add tests for a budget gap and for each corruption
class; none exists now.

### F3 — Major — an all-undefined P2 result crashes report rendering instead of emitting availability

When there are observed P2 cells but none is supported, `_bootstrap_p2_cells` returns only
`{"status": "unavailable", "reason": "no_supported_cells"}` (lines 1656–1657). `analyze_p2` leaves that object
unchanged when `supported_cells` is empty (lines 1808–1816). However, `render_markdown` enters the P2 table whenever
`p2["cells"]` is nonempty and then unconditionally reads `pooled["within_correlation"]` and
`pooled["within_minus_boundary"]` (lines 2147–2163). The result is a `KeyError` before JSON/Markdown publication.

This defeats the required behavior for sparse/undefined diagnostics: unsupported cells should be listed with counts
and the pooled result marked unavailable, not lost. The current tests exercise undefined moments and some undefined
bootstrap replicates, but not an all-unsupported P2 report.

**Required fix:** make rendering branch on pooled status, emit `NA`/unavailable for absent estimands, and add an
all-unsupported P2 output test.

### F4 — Minor / coordinator scope decision — raw-ledger access is train/dev-only, but the mixed table is read byte-wise

The corrected raw-ledger path iterates only the P3 train/dev assignment and opens at most 144 roots (lines 524–547);
the synthetic test verifies test-instance ledger paths are not opened. No test/evaluation label path exists, and the
receipted reader opens only `label_block.traindev.jsonl` from a `traindev` partition.

The proposal-table reader nevertheless reads and hashes the entire mixed `proposals.jsonl`, decodes every line, and
only then skips non-train/dev lines before JSON parsing (lines 399–449). Test-instance row bytes are therefore opened
and transiently held in memory, although their fields are not parsed into rows or retained in output. The unconditional
`test_or_evaluation_data_read: false` field (line 1947) does not disclose this distinction.

I do **not** classify this as test/evaluation label access, and the full-table SHA pin creates a real tension with a
projection-only read. It is nevertheless not byte-strictly train/dev-only. The coordinator should explicitly accept
this bounded full-table hash/line-scan read, or require a receipt-bound train/dev projection plus separate full-table
hash evidence. The prior broad raw-ledger incident remains disclosed and is not repeated by this code.

### F5 — Minor — the promised Compute/CLI handoff is absent

`PREFLIGHT.md` lines 93–95 say the exact real-run command and `for: compute` handoff are added with implementation
delivery, but the candidate contains neither. The CLI supports the necessary per-source table/index/release-root
options (lines 2202–2237), so this is documentation rather than a code defect. A paste-ready handoff should name a
fresh output directory, both source-specific roots/tables/indexes, and the no-run conditions pending coordinator
classification of the incident and the A4 firewall.

### F6 — Low — write-once is no-overwrite, but not atomic and `--stem` is unconstrained

`write_outputs` refuses existing paths and uses exclusive `xb` creation (lines 2182–2193), so it does not overwrite
prior evidence. However, the JSON and Markdown are not published atomically: failure after the first create leaves a
partial pair that blocks a retry. Also, `stem` is not constrained to a basename, so a caller can direct new aggregate
files outside `--output-dir`. Validate the stem and test existing-file/symlink refusal and partial-write behavior.

## Correctness and safety observed

- P1 uses the fixed `Ridge(alpha=1.0, solver="lsqr")`, intercept, fixed sparse hasher, train-only population
  standardization, unit row weights, and no dev-driven tuning. Current/future outcome perturbation leaves the proposal
  view unchanged; an earlier result changes only the augmented view.
- P1 keeps both memory modes in the same instance fold/resample and reports train→dev and unseen-pair analyses as
  descriptive sensitivities. There is no cross-sweep pooling.
- P2 validates raw/table comparison orientation, uses original ledger ordinals, handles keep boundaries and re-entry,
  weights each represented root equally within group, carries overlapping pairs and spells, treats duplicate draws as
  distinct, and does not zero-fill undefined correlations. The conditional interval and undefined fraction are reported
  when publication is reached.
- The one-to-one join checks source/node/instance/mode/proposal ID/budget and exact `sigma_node` equality. Labels are
  obtained only through `r1.c3.release.traindev_labels` after preflight and receipt verification; the `traindev`
  partition schema contains no evaluation file.
- The output boundary refuses protected keys, nonfinite aggregates, and unhashed instance IDs, and records code,
  input, ledger-tree, receipt, and output hashes. No real diagnostic result was calculated in this review.

## Test assessment

The 14 focused synthetic tests pass and cover the main causal-feature, join, spell, bootstrap, redaction, and
preflight-before-label paths. They do not cover F2's corrupted/gapped chronology, F3's all-unsupported P2 render, F4's
mixed-table byte boundary, or F6's second-write/partial-write behavior. The full-suite requirement remains with the
lead and is not claimed here.

## Final verdict

**NOT ACCEPTED @ `3223dc85b76946a289650ee0392d13acbca0a648`.** F1–F3 are major blockers: the P2 primary estimand
does not match the coordinator's equal-node condition, chronology integrity is not fail-closed, and a valid
all-undefined P2 result cannot be rendered. Fix those and add regression tests, then obtain a fresh tier-E review.
F4 requires an explicit coordinator scope decision; F5–F6 should be addressed in the same revision. No real diagnostic
run should proceed until the disclosed scope incident is classified and the A4 firewall is respected.
