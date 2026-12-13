# local/20261213-04 — P1 threshold-regret proposition: proof/implementation check and known-truth validation (Design role)

Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa: canon/PAPER_B_PLAN.md "Candidate proposition", runbook §4C items 1–2 (spec for 3–4).
1. Match `prop:app-gap` and prerequisites to the current manuscript revision (paper_B_manuscript main; Writer branch when it lands):
   non-inert mixture, pre-execution measurability, variance convention, units, degenerate cases; verify the decomposition
   E[w]{Var_w(t)+(E_w[t]-c)^2} for E[w]>0 and the zero-weight case separately. Write discrepancies, do not fix the manuscript yourself.
2. Known truth: Gaussian mixtures varying noise, inert mass, signal spread, threshold dispersion and constant offset independently; include
   identical thresholds, miscentering alone, tiny positive variance, tail thresholds, ties. Exact loss by quadrature vs independent simulated
   payoff differences vs the bound. **Freeze tolerances and Monte Carlo error criteria in a committed spec before running.** Zero loss at the
   oracle, no unexplained violation, show tail looseness, plus a labeled misspecification stress test.
3. Draft (no run) the real-data and prospective-prediction spec of §4C items 3–4 on authorized development data only: grouped out-of-fold
   fits, locked population/cutpoints, high-minus-low proxy strata, what result contradicts the prediction, data availability, precision.
CPU only, Mac or Compute-routed. No gate/C1/test material. Fresh-agent review; report. Promotion to main text needs R1-PROOF-POLICY review.

## REASSIGNED 13 Dec 11:10 (coordinator) → Writer in the Design role (`writer/20261213-15`); Local is stopped on the Step-5 budget pool.
