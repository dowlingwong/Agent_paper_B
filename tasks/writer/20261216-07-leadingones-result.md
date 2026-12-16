# writer/20261216-07 — LeadingOnes B result into the manuscript

Source: main `728bd8075`, `docs/r1/reports/dacbench_b_cpu_v1/scoring/RESULT.md` and `TABLES.md`. Science verdict: supported (`reports/20261216-leadingones-b-scoring-stage-v8/SCIENCE_RESULT_VERDICT.md` on coord/coordinator).

1. Use the wording Science gave, in substance unchanged. Role: an auxiliary consistency check for the one-step mechanism. Not a main result, not in the abstract.
2. In the same place: the oracle price, why the radius-blind forecast earns 0 there, and the sensitivity to the price: 0.002188, 0.002238, 0.002596 at 0.02, 0.10, 0.20; 0.000334, 0.000764, 0.007901 at the lower gain, the higher gain and the midpoint of lower gain and mean; 0.016004 at the mean price over all 96 states; some differences of single configurations are negative.
3. Intervals describe training variation over 32 refits. No inference on new states, prices, tasks, trajectories, terminal gain, transfer, Kev, the gate or Paper C.
4. Short: one paragraph and, if needed, one small appendix table. The main text stays inside the page limit.
5. Reproducibility appendix: one start, zero retries, result sealed before the single reading, independent recomputation exactly equal.

The main question of the paper is still open until §4A. Write nothing that anticipates it.
