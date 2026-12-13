# writer/20261213-19 — Paper C Q2 next: oracle and synthetic worlds (PAPER_C_PLAN §3 steps 1–2), design + CPU implementation spec

Context: R1-PAPERC-Q2-FREEZE-STOP (PLAN §10 13 Dec (h), pending push): the digits E2 dev freeze stopped (a1 ≡ always-keep); the real-fork Q2
line is closed. Review 425854ac has suggested wording. (1) Update the Paper C outline (writer-20261213-14 309f714d) with the STOP and the
honest reading: "these features predict no sign change at this decision; support insufficient for a state-dependent rule" — not "immediate
rule sufficient", not "continuation irrelevant"; note the pattern fits a reference rule that discards measurement ties too readily (a threshold
question). (2) Design the CPU oracle worlds: step 1 reproduce the fixed-price NF/NI reduction and finite-budget DP pricing of a run given both
remaining budgets (the strong horizon-one reference); step 2 vary information arrival, ledger-dependent proposals and edit interactions
separately in exact or certified worlds, precompute where C^π can flip the sign of m, include late/useless signals and exogenous proposals,
and show true margins, predicted switches, missed opportunities and realized value. Freeze metrics and pass criteria before running; specify
the implementation for Local (Mac CPU). Report; fresh review follows.
