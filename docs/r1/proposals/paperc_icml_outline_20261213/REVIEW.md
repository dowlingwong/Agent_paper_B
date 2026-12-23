# When Is Looking Ahead Worth It?

This is the integrated Paper C review draft for writer/20261220-28. The older outline records the planning history. Use [main.tex](main.tex) and [the anonymous PDF](anonymous.pdf) for the current text. The PDF is for review. Keep the provenance files outside any submission package.

Run in this directory with TeX Live, latexmk and BibTeX.

~~~sh
out=$(mktemp -d)
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$out" main.tex
~~~

The style, BibTeX style and three helper files come unchanged from [the anonymous 2027 kit in manuscript main](https://github.com/dowlingwong/paper_B_manuscript/blob/4287bc4996a4c4b44ae1d9713591e3ce782691ea/STYLE_SOURCE.md). The bibliography uses that revision's records and the [research positioning note](../../references/ICML_RESEARCH_POSITIONING_20261212.md). The two effective-horizon references use abbreviated author lists.

## Simulated skeptical ICML review

These are internal questions and revisions. No external review took place.

1. **Would waiting beat a trivial timing rule?** The first eligible call ties the warning on OneMax. The abstract and discussion now give the tie alongside the ToySGD gain. The appendix reports the five controls and actual calls so that one can check the distinction between regret along greedy paths and the payoff of a single correction. See the [corrected exact report](../../reports/paperc_exact_controls_20261217/score/REPORT.md), [fixed design](../../reports/paperc_exact_controls_20261217/prediction.json) and [finite verification law](../../../../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md).
2. **Did the predictor see the hidden world label?** It received noisy cues. Actions are fixed for the mixture before we score subgroups. The interval figure preserves the loss in the null case and the failed joint test. The subgroup comparison still fails under its original specification. See the [prediction design](PREDICTION.md), [original result review](../../reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md) and [reproduction and verdict](../../reports/c_repro_20261219/README.md).
3. **Could a constant action explain the result?** The digits table gives the immediate tree and both constants. We distinguish measured ties from ties in the paired terminal audit, including agreements and losses. See [the development memo](../../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md), [fork report](../../reports/paperc_digits_e2_fork_20261206/RESULT.md) and [retained stop](../../PLAN.md#10-open-decisions).
4. **Do the neural checkpoints establish a planning benefit?** The [pilot](../../reports/c_sgddl_pilot_20261219/README.md) tested support for fitting. The unit is a root, not each of its three sibling observations. The separate [memory boundary](../../reports/paperc_eint_cap_check_20261130/RECORD.md) failed to replicate.

5. **How can a signal help when both controllers keep the same edit?** The [finite design](../../../../paperC/docs/PAPERC_E_SYN_VERIFICATION_VALUE_PROPOSAL_20261129.md) charges a run for information about the last proposal. Sections 3–4 now separate proposals from runs and account for each sign. Four false positives cost more per case than a correct positive earns. A delayed signal also costs the safe alternative on negative signals. This is arithmetic on the released enumeration.

## Open items

- **Author decision on overlap.** The 32 cases in Sections 3–4 are the same finite example used in [the companion's Section 3](https://github.com/dowlingwong/paper_B_manuscript/blob/6696f5a6f716592fc00db98c2af195ee7ae2a9db/sections/theory.tex) and selected for its supplement. Shared results include agreement at both prices, 9/16 versus 3/8 with early delivery and the late tie. Count this as one study. The authors must decide retention, attribution, disclosure and any anonymous copy. The separate workshop statement remains open.

- The sole printed TBD needs the authors' AI disclosure. Confirm the byline and submission details outside the anonymous draft.
- The [independent derivation check](https://github.com/dowlingwong/Agent_paper_B/blob/e53556cba63f705ad56b412f3c2db272536799a0/reports/20261219-72-paperc-theory-proof-check.md) found no gap. The appendix adapts the derivations in [theory.tex](theory.tex) without its older results paragraph. Keep new proofs in the appendix pending the recorded Coordinator spot check under R1-PROOF-POLICY. See the accepted result fragment for the current interpretation.
- The dormant macros in [previews.tex](previews.tex) require eligible late roots, prospective actions, switch counts, signed paired gains by direction, harmful switches, a root-level interval, ordered comparator results and failure status. The stopped digits design supplies none of these fresh estimates and remains closed. The draft renders only the development reading.
- No fresh Kev trigger score, real policy effect or learning-method comparison exists. Q2 would need frozen predictions and signed pairs on independent roots. Q1 needs matched whole searches, terminal audits, costs and power. Q3 additionally needs eligibility and matched training and tuning budgets. No new operation follows from this draft.

**24 December 2026, Section 6.** The section now explains why the full gain is only 0.00147344 per decision and shows both shares in one table. The independent check passed (`step-a251f88f6d9a-3`). The margin grid stands in [SPEC.md](../../reports/c_repro_20261219/SPEC.md), section 2. The bound 6/192 follows from the largest effect of one channel, 6/64, times the probability 1/3 that this channel is active. The body still ends on page 7 with the build of the draft.
