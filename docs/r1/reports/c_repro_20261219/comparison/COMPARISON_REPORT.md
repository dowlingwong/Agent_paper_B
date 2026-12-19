# C reproduction · Coordinator comparison report · 03:24 CET 19 Dec 2026

Stage R1-C-REPRO-P0 (Science ACCEPT 20261219-c-repro-stage-r3). Local committed its outputs before this comparison (`coord/local` 7e46376c7, `reports/20261219-73-part2/paperc_repro_outputs.json`).

| Item | SHA-256 |
|---|---|
| KEY_MAP v3 | `aa63a9b4bedebd384311a761dc329cc8fe5b94f0e9ae75f825d539b4199a2b41` |
| Local outputs | `897416f240379bbba7c295ec54cd83dad7dbac975d690f9cdaec912a1ab62fcd` |
| Reference v3 | `f63dbb305a3e1ce9006678ea4ccc5e21f9c808d5b334217f98361b41797148cd` |
| Comparison script `compare_keymap.py` (this directory) | see SHA256SUMS |

## Result: 2252 of 2623 entries pass; **371 fail**. Under SPEC §5 the reproduction therefore **fails pending reconciliation**.

Every entry was evaluated. No entry was skipped, excluded or retried. The full per-entry results are in `comparison.json`.

## Where the failures are

**All 371 failures share one pattern.** Each is a gain-type quantity — G, B, H, M; the fitted per-seed values, their 32-seed means and the derived interval of G; and the exact variance — for one of the three subgroups `single`, `opposing` or `null`. In every one of these entries, Local's value equals the reference value multiplied by the subgroup's probability mass (12/37, 24/37 or 1/37), and the variance by its square. The Coordinator checked this exactly for every failing entry, using rational arithmetic for the exact fields and decimal arithmetic at 1e−9 relative tolerance for the 9-digit decimals. **No failure falls outside this pattern.**

- **What Local reports.** Each subgroup's gains are its **contribution to the full-mixture expectation**, E[gain · 1{group}].
- **What the reference reports.** The **conditional** expectation within the subgroup, E[gain | group] (`finalize_acc` divides by the group mass).
- **What agrees exactly.** Every entry for the `all` group passes. So do every count, every probability mass, the ties, the cancellation cells (including all 32 per-seed values), the ratios with the undefined sentinel, both loss identities on both sides, the mixture ordering values, the must-hold inequalities and G_obs monotonicity, the cells, total and group masses, H3 (7/60 and 0), the input checks and the label fields.

## Assessment for Science (the Coordinator does not decide)

- **Why the two differ.** SPEC v2 §4 asks for "G, B, H, M for each rule and group" without stating whether subgroup values are conditional or contribution-weighted. The two implementations chose different conventions. The difference is a fixed, known scale per subgroup, and every relation between quantities holds on both sides.
- **Options.**
  - (a) Treat this as a substantive failure. The reproduction then stands failed, and any repeat needs a new SPEC version with a new stage.
  - (b) Treat it as a specification ambiguity. A reconciliation note would state the convention and would show the exact factor for every failing entry, which this report already contains. A conversion would only be allowed if Science explicitly authorizes it.
- **Retained either way.** Nothing has been recomputed or re-run, and every discrepancy is kept as it is.

## Failure counts by subgroup, field and comparator (over the five levels)

| Group | Field | Comparator | n |
|---|---|---|---:|
| null | `rules/fitted/<g>/G` | exact | 5 |
| null | `rules/fitted/<g>/H` | exact | 5 |
| null | `rules/fitted/<g>/derived_interval_G/lower_12sig` | sig9 | 10 |
| null | `rules/fitted/<g>/derived_interval_G/mean` | exact | 10 |
| null | `rules/fitted/<g>/derived_interval_G/mean_12sig` | sig9 | 10 |
| null | `rules/fitted/<g>/derived_interval_G/sd_squared` | exact | 5 |
| null | `rules/fitted/<g>/derived_interval_G/sd_squared` | sqrt_then_sig9 | 10 |
| null | `rules/fitted/<g>/derived_interval_G/upper_12sig` | sig9 | 10 |
| null | `rules/fitted/<g>/mean_G` | exact | 5 |
| null | `rules/fitted/<g>/mean_H` | exact | 5 |
| null | `rules/fitted/<g>/per_seed_G` | exact_elementwise_32 | 5 |
| null | `rules/fitted/<g>/per_seed_H` | exact_elementwise_32 | 5 |
| null | `rules/observable/<g>/G` | exact | 3 |
| null | `rules/observable/<g>/H` | exact | 3 |
| opposing | `rules/fitted/<g>/B` | exact | 5 |
| opposing | `rules/fitted/<g>/G` | exact | 5 |
| opposing | `rules/fitted/<g>/H` | exact | 5 |
| opposing | `rules/fitted/<g>/M` | exact | 5 |
| opposing | `rules/fitted/<g>/derived_interval_G/lower_12sig` | sig9 | 10 |
| opposing | `rules/fitted/<g>/derived_interval_G/mean` | exact | 10 |
| opposing | `rules/fitted/<g>/derived_interval_G/mean_12sig` | sig9 | 10 |
| opposing | `rules/fitted/<g>/derived_interval_G/sd_squared` | exact | 5 |
| opposing | `rules/fitted/<g>/derived_interval_G/sd_squared` | sqrt_then_sig9 | 10 |
| opposing | `rules/fitted/<g>/derived_interval_G/upper_12sig` | sig9 | 10 |
| opposing | `rules/fitted/<g>/mean_B` | exact | 5 |
| opposing | `rules/fitted/<g>/mean_G` | exact | 5 |
| opposing | `rules/fitted/<g>/mean_H` | exact | 5 |
| opposing | `rules/fitted/<g>/mean_M` | exact | 5 |
| opposing | `rules/fitted/<g>/per_seed_B` | exact_elementwise_32 | 5 |
| opposing | `rules/fitted/<g>/per_seed_G` | exact_elementwise_32 | 5 |
| opposing | `rules/fitted/<g>/per_seed_H` | exact_elementwise_32 | 5 |
| opposing | `rules/fitted/<g>/per_seed_M` | exact_elementwise_32 | 5 |
| opposing | `rules/full/<g>/B` | exact | 5 |
| opposing | `rules/full/<g>/G` | exact | 5 |
| opposing | `rules/observable/<g>/B` | exact | 4 |
| opposing | `rules/observable/<g>/G` | exact | 4 |
| opposing | `rules/observable/<g>/H` | exact | 3 |
| opposing | `rules/observable/<g>/M` | exact | 4 |
| single | `rules/fitted/<g>/B` | exact | 5 |
| single | `rules/fitted/<g>/G` | exact | 5 |
| single | `rules/fitted/<g>/H` | exact | 5 |
| single | `rules/fitted/<g>/M` | exact | 5 |
| single | `rules/fitted/<g>/derived_interval_G/lower_12sig` | sig9 | 10 |
| single | `rules/fitted/<g>/derived_interval_G/mean` | exact | 10 |
| single | `rules/fitted/<g>/derived_interval_G/mean_12sig` | sig9 | 10 |
| single | `rules/fitted/<g>/derived_interval_G/sd_squared` | exact | 5 |
| single | `rules/fitted/<g>/derived_interval_G/sd_squared` | sqrt_then_sig9 | 10 |
| single | `rules/fitted/<g>/derived_interval_G/upper_12sig` | sig9 | 10 |
| single | `rules/fitted/<g>/mean_B` | exact | 5 |
| single | `rules/fitted/<g>/mean_G` | exact | 5 |
| single | `rules/fitted/<g>/mean_H` | exact | 5 |
| single | `rules/fitted/<g>/mean_M` | exact | 5 |
| single | `rules/fitted/<g>/per_seed_B` | exact_elementwise_32 | 5 |
| single | `rules/fitted/<g>/per_seed_G` | exact_elementwise_32 | 5 |
| single | `rules/fitted/<g>/per_seed_H` | exact_elementwise_32 | 5 |
| single | `rules/fitted/<g>/per_seed_M` | exact_elementwise_32 | 5 |
| single | `rules/full/<g>/B` | exact | 5 |
| single | `rules/full/<g>/G` | exact | 5 |
| single | `rules/observable/<g>/B` | exact | 4 |
| single | `rules/observable/<g>/G` | exact | 4 |
| single | `rules/observable/<g>/H` | exact | 3 |
| single | `rules/observable/<g>/M` | exact | 4 |


## POST HOC reconciliation (03:26 CET 19 Dec). Labelled post hoc; **the frozen comparison remains FAILED pending reconciliation**

This section follows Science's result verdict `20261219-c-repro-result`, which ACCEPTs the specification-ambiguity reading (`reports/20261219-sci-packets/C_REPRO_RESULT_SCIENCE_RULING.md`). Script: `reconcile_posthoc.py`. Output: `reconciliation_posthoc.json`. It uses only the committed Local outputs, reference v3 and `comparison.json`. Nothing was rerun, replaced or re-passed.

**Method.**
- **Conversion.** Every failing subgroup gain, ordered per-seed value and 32-seed mean from Local is divided by its group mass (12/37, 24/37 or 1/37), and every variance by the squared mass.
- **Intervals.** They are reconstructed from the converted exact seed values with the frozen rules: divisor 31, Local's own `t_quantile_15sig` string, 60-digit Decimal and 12-significant-digit ROUND_HALF_EVEN.
- **Comparison.** Rationals are compared exactly. Decimals are compared by **identical 9-significant-digit string rounding**, with no tolerance; this replaces the 1e−9 tolerance of the first classification, as Science required.

**Result.** **371 of 371** discrepancies reconcile exactly, and **no residual mismatch** remains.
- **Zeros.** Science asked for zeros to be included. The 94 subgroup gain-type entries that passed the frozen comparison with value 0 stay 0 after the division. The 15 variance self-consistency entries are scale-consistent on each side. No nonzero subgroup gain-type entry passed in the frozen comparison, so the conversion breaks no passing entry.
- **What is retained.** Both originals (Local's contribution values and the reference's conditional values) and all 371 discrepancies are kept in `comparison.json` and `reconciliation_posthoc.json`.
- **Frozen outcome.** The frozen outcome stays 2,252 / 2,623. A changed comparison rule would require a new versioned stage.

**Wording Writer may use** (Science, verbatim): "On the released synthetic mixture, the independent calculation agreed with every whole-mixture check at the specified precision. Of 2,623 frozen comparisons, 2,252 passed. All 371 discrepancies concerned subgroup gains and their summaries, reported as mixture contributions by one implementation and conditional quantities by the other." The failed original joint prediction, the marginal intervals, multiplicity and the null-group harm are preserved.
