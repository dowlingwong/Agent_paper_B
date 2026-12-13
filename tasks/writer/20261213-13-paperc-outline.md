# writer/20261213-13 — Paper C ICML outline and theory section draft ("When Is Looking Ahead Worth It?"), placeholders only

Source: canon/PAPER_C_PLAN.md at main 40f1ad9fd (§1–§5, "ICML narrative and figures"), runbook §6, released E-SYN record
paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md, digits E2 feasibility RESULT (paperc_digits_e2_fork_20261206), Q2 design v2
(writer-20261213-08-paperc-q2-v2 21f2f1cb, accepted for the dev freeze only). Deliver on a research branch under docs/r1/proposals/:
1. An eight-page argument outline in Q2 → Q1 → Q3 order: the E2 state with explicit remaining budgets; the margin identity q^π = m + C^π and
   the reversal-loss expression (plan §3) with assumptions stated; what an empirical contribution requires (out-of-sample prediction,
   independent terminal gain); E-SYN exact results as the controlled illustration; Q2 paired-fork design; Q1 whole-policy design; Q3 RL
   go/no-go and cost comparison; discussion of forecasting error, near ties, missing support, information timing and state shift.
2. A LaTeX-ready theory section draft (definitions, the identity, the reversal-loss expression, when |C^π| < |m| leaves the action
   unchanged), each statement marked "proof review pending (R1-PROOF-POLICY)".
3. A figure plan (oracle map over immediate margin × continuation difference; paired-fork diagram with the information cutoff; distribution
   of root-level oriented gains incl. zero mass; Q1 policy comparison) with data sources and which figures cannot exist yet.
4. Outcome previews for Q2 support / contradiction / unresolved, as placeholder macros, written before any fresh data.
No new numbers beyond released records; no claim of any Paper C result. Report; a fresh review follows.
