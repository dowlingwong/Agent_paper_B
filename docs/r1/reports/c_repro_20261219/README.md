# Paper C · independent reproduction (R1-C-REPRO-P0) · 19 Dec 2026

The stage ran under PLAN row R1-C-REPRO-P0, after Science ACCEPT 20261219-c-repro-stage-r3. Science gave its single result verdict as 20261219-c-repro-result (ACCEPT: specification ambiguity).

- **Frozen comparison.** 2,252 of 2,623 KEY_MAP v3 entries pass. Under SPEC v2 §5 the frozen comparison **remains failed pending reconciliation**.
- **The 371 discrepancies.** All concern subgroup gains and their summaries. One implementation reported them as mixture contributions and the other as conditional quantities.
- **Post hoc reconciliation.** Labelled post hoc, it divides by the group mass (the variance by its square) and reconstructs the intervals with the frozen rules. All 371 reconcile exactly, with no residual. Both originals are retained.
- **Scope.** This is a computational reproduction on the 37 previously exposed synthetic profiles only. There is no prospective confirmation, joint significance, subgroup ceiling, learner monotonicity or real-search inference. The failed original joint prediction, marginal intervals, multiplicity and null-group harm stand.

**Contents.**
- `SPEC.md` (v2), `STAGE_REQUEST.md`, `KEY_MAP_v3.json` and its summaries;
- `local_part2/`: Local's committed outputs and receipts;
- `reference_v3/`: Compute's reference;
- `comparison/`: the comparison script, per-entry results, report and post hoc reconciliation;
- both Science rulings.
