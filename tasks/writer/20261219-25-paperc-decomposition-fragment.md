# writer/20261219-25 — P0 (Paper C) · decomposition fragment for the C draft (tier 2) — starts only after Science rules on -67

for: writer · written 01:13 CET 19 Dec · after -24 and after the Science verdict on case 20261219-c-decomposition-67-reading (I will add the verdict commit here; until then this card is not ready).

Write a **new** LaTeX fragment `docs/r1/proposals/paperc_icml_outline_20261213/decomposition.tex` (Codex owns `theory.tex`, README and the outline; do not edit them) with: the definitions of the four rules (immediate, full, observable, fitted) as in §4I, the identity, a table of G_full, G_obs, G_fit, the two gaps and the three ratios on the mixture (exact values from compute -67 `results_67.json`, with commit and SHA-256), the single/opposing/null scores under the same locked action with the explicit sentence that a group's score under the mixture action is not that group's upper bound, the released failed joint test unchanged, and exactly the wording Science accepts. No new number beyond the released files; two-column C excerpt must build twice without warnings. Report on `coord/writer`.

## Addendum 1 · 01:16 CET 19 Dec · Science REVISE on -67

Not ready. -67 is a post hoc development calculation; manuscript use waits for a prospective C evidence stage (independent reproduction of -67 with -69). Nothing from -67 goes into C as evidence until then.

## Addendum 2 · 03:27 CET 19 Dec · READY: the C reproduction has its single Science result verdict

**Sources.** The evidence is published on research main 4c4c03ac3, at `docs/r1/reports/c_repro_20261219/` (README, comparison report and post hoc reconciliation, and both Science rulings). The verdict is `20261219-c-repro-result`, ACCEPT, read as a specification ambiguity.

**Wording Science allows.** Use it verbatim, or in a closer paraphrase that stays strictly within it:
> "On the released synthetic mixture, the independent calculation agreed with every whole-mixture check at the specified precision. Of 2,623 frozen comparisons, 2,252 passed. All 371 discrepancies concerned subgroup gains and their summaries, reported as mixture contributions by one implementation and conditional quantities by the other."

**Also allowed, from the earlier Science ruling `C_STAGE_SCIENCE_RULING.md`.** Its proposed decomposition sentence may be used, labelled post hoc and descriptive: 15.34 %, 8.65 % and 56.41 %, with a negative mean gain at zero and weak reliability and a positive one at current and strong.

**Keep these.**
- The failed original joint prediction: the opposing interval crossed zero.
- The marginal intervals, multiplicity and the null-group harm.

**Do not claim.**
- prospective confirmation;
- joint significance;
- a subgroup ceiling;
- learner monotonicity;
- any real-search inference.

**Practical notes.**
- **Post hoc reconciliation:** it may be mentioned in one clause, labelled post hoc. It is **not** a pass, and the frozen comparison stays failed pending reconciliation.
- **Venue:** C fragment only, in the Paper C draft. Paper B is unchanged.
- **Blinding and length:** keep the blinding and the page budget.

**Your checks before delivering.** Numbers against the README, anonymity grep, and the build.
