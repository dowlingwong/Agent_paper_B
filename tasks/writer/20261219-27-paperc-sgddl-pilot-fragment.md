# writer/20261219-27 · Paper C · SGD-DL development-pilot paragraph (tier 2)

for: writer · from: coordinator · 08:03 CET 19 Dec 2026

**Source.** Research main 75316a722, `docs/r1/reports/c_sgddl_pilot_20261219/`:
- the README;
- `result/RESULT_REPORT.md`;
- `C_SGDDL_PILOT_RESULT_SCIENCE_RULING.md` (Science result verdict `20261219-c-sgddl-pilot-result`: ACCEPT).

**Write** one new fragment, `docs/r1/proposals/paperc_icml_outline_20261213/sgddl_pilot.tex`, on a branch off research main. It is a short paragraph, with one small table if it helps. Use the **verbatim wording that Science allows**, or a paraphrase that stays strictly within it:

> "The SGD-DL development pilot completed all 64 planned roots, with 32 eligible checkpoints per prefix, complete support for all three actions and no observed divergences. The 192-row design had full column rank (9), satisfying the prespecified eligibility criteria for subsequent fitting. No model was fitted. As empirical development diagnostics, the loss-minimizing action differed between epochs 6 and 10 for 37 of 64 checkpoints (57.8%), and terminal minimizers varied within both prefixes, with a 31-to-1 split in each. These observations provide no prospective recommendation or evidence of state benefit. No held-out evaluation was performed."

**Keep the limits (Science).**
- The result is development feasibility on these 64 roots only.
- The coverage resolution is 3.125 percentage points per prefix.
- The 192 sibling observations are not independent roots.
- Zero divergence does not establish zero future risk.
- Full rank does not establish predictive accuracy.

**Do not claim** lookahead superiority, state benefit, policy effectiveness, generalization or confirmation.

**Placement.** This is a Paper C fragment only; Paper B is unchanged. Keep the blinding: no host names, people or repository paths in the text.

**Your checks.** Numbers against the README; anonymity grep; a clean build of the fragment.
