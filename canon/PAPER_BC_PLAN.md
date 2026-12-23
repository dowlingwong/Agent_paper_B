# B+C candidate · When Is One-Step Prediction Enough for Automated Research?

22 December 2026 · [R1-BC-JOINT-DESIGN in PLAN §10](../docs/r1/PLAN.md#10-open-decisions) · [Joint runbook](../docs/r1/runbooks/PAPER_BC_PREDICTION_PLANNING.md)

**Decision.** Design one joint paper first. Preserve [B](PAPER_B_PLAN.md) and [C](PAPER_C_PLAN.md) as independent manuscripts and fallbacks. The publication decision remains open. Under **23 Dec 2026 · [R1-BC-QUALITY-EXPANSION-DEC23 & R1-BC-QUALITY-X2-X1-DEC23](../docs/r1/PLAN.md#10-open-decisions) (E3 and X1)**, the author authorizes up to **18 GPU-h and 7 CPU-h** for `E3` (same-backbone `Kev-4B-NoEdit` control plus 140-root single-fork `2×2` E2 comparison) and, following `X2`, up to **65 GPU-h and 15 CPU-h** for `X1` (168-start / 672-campaign full end-to-end `2×2` closed-loop policy deployment; see [joint runbook](../docs/r1/runbooks/PAPER_BC_PREDICTION_PLANNING.md)) once `deepthought2` §4A protection allows and Science accepts each pinned stage record. Existing scientific decisions, sealed reads, priorities and resource limits still govern.

## What the paper would explain

A search receives a candidate edit and measures its validation score. The edit can look good today yet remove the most promising next move. Better forecasts help only through the actions they change and the terminal value of those changes. The empirical question is whether access to the edit changes the value of considering the future at the same decision.

| Question | Measurement | Evidence boundary |
|---|---|---|
| Q1. Does the proposal add predictive information? | Out-of-sample forecast score on identical proposals, plus disagreement and margin by task | B supplies pre-execution evidence. The new post-measurement forecast has a different information set |
| Q2. When is a one-step action sufficient? | Immediate and terminal margins at the same fork, cost of a wrong action, frequency and size of reversals | C supplies exact examples and limits on timing. Its synthetic results cannot diagnose B's campaigns |
| Q3. Does proposal information change the benefit of planning? | Paired four-policy interaction on common new roots, with audited terminal outcomes and matched caps | Only the new crossed experiment directly answers this. A full-policy claim requires full campaigns |

Use joint Q1–Q3 only in the candidate. Keep historical labels B C1–C3 and C Q1–Q3 unchanged in provenance tables. The old C learning question stays open in [Paper D](PAPER_D_PLAN.md). No GRPO, DAgger or learned timing claim follows from the joint comparison.

## One testable argument

At the keep/discard decision after a run, let x denote the full eligible history, including remaining budgets. Let m be expected immediate audit quality for keep minus discard. Let q be the corresponding terminal contrast under a **common frozen continuation**. Write q = m + c. A controller sees a declared subset of x. The auditor can condition on the complete record.

For binary actions, exact immediate and terminal choices agree strictly when |m| > |c|. With an estimated immediate margin m̂ and pointwise error at most e, |m̂| > e + |c| is sufficient for sign agreement by the triangle inequality. These are local sufficient conditions. A feasible certificate needs valid bounds known before acting. Mean forecast accuracy alone supplies neither bound. Treat equalities, ties and unresolved signs explicitly.

For actions a* optimal for q, a0 optimal for m, and â chosen using the forecast, terminal regret equals

    Q(a*) − Q(â) = [Q(a*) − Q(a0)] + [Q(a0) − Q(â)].

The second term is signed. For example, if m = 1 and c = −2, exact myopic choice keeps, but an incorrect immediate prediction favoring discard improves terminal quality by 1. This example motivates measuring terminal consequences alongside prediction scores. It does not establish a new theorem or identify the cause of earlier results.

For two locked recommendations u,v in {0,1}, their conditional terminal difference is (u−v)q. With a single shared fork, the interaction is the difference of two planning-induced action changes times q. This connects observable recommendations to payoff. With policies that change future state visitation, estimate their whole-policy difference directly. Never sum local effects over a selected trajectory.

## Editorial design and decision

Open with one concrete keep/discard example. Show B's forecast, action and terminal results with their own denominators. Introduce the sign condition to explain what remains unknown. Use C's exact controls to demonstrate the mechanisms, then test both factors together. Close with the limits of transfer and the actual cost paid.

A joint submission is preferable if the same-state comparison is credible, its uncertainty supports a substantive conclusion, and the full argument survives removal of secondary experiments. An informative null or adverse result qualifies. Keep separate manuscripts if the interventions are confounded, only synthetic evidence connects the studies, or uncertainty leaves both material benefit and harm possible. Science assesses evidence. The author decides submission scope after seeing a standalone candidate and both fallbacks.
