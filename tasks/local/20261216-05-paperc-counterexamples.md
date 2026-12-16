# local/20261216-05 — P1 · Paper C: counterexamples and development checks (tier 1, spare CPU only, LAST in your order)

Source: reports/20261216-paperc-theory-design-ruling.md §1–§3 and §6 (tier 1 part). Never ahead of a Paper B card.
1. Exact-rational script enumerating every counterexample in §3 (nonadditive objective, endogenous price, shared cap, feedback, interaction, information, insufficient state, tie, continuation/occupancy, boundary): print both totals and the gap identity.
   Report any example whose stated numbers do not reproduce; do not repair the text.
2. Known fixtures with the accepted kernels (68942868): n=10 gap 8/75, n=20 strict conflicts at scores 8–11, n=50 zero conflicts, 96.73% vs 54.28%, the score-eight sign change, ToySGD four sequences and the 3/8 boundary.
3. Exposure audit (reading only): have the candidate validation grids of §4 (n ∈ {14,22}; the ToySGD c/A/β/H grid) ever been computed in any branch or report? Yes/no with references. Do NOT compute them.
Cap: one core, 10 CPU-minutes. Forbidden: any validation-grid map, GPU, SGD-DL, continuation data, training. Result: a short finding on your report branch, labelled exploratory.
