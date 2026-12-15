# writer/20261215-02 — Design role: DACBench step 1 — lock common state, budget and action definitions (R1-BC-DACBENCH)
Author row PLAN §10 15 Dec (e) R1-BC-DACBENCH; runbook §4E (docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md, "DACBench controls and transfer");
archived study docs/r1/references/DACBench_study.md; worked examples docs/r1/references/dacbench_oracles.py (development checks only). Write one design note
(branch per R1-LOCAL-BRANCH-LIMIT: detached worktree, remote task branch only) that fixes, for LeadingOnes (shared by B and C), OneMax, modified ToySGD and
SGD-DL: state, budget, action sets, information offered, execution price, horizon, seeds and the acceptance checks each kernel must pass; keep B's
proposal-information × execution-price comparison and C's matched horizon comparison as SEPARATE decision problems; state what each prediction is and how
it could fail; preserve R1-SUBMISSION-MIN and the existing contrast families. No collection. Report; fresh design review follows.

## 16 Dec ~00:05 — fresh design review: ACCEPT WITH CHANGES (coord/coordinator reports/20261215-dacbench-definitions-review.md). v1.1 (design text only):
Reviewer independently verified both kernels (exhaustive n=6, 8), B's gains/D=0.030, C's OneMax 8/75 gap and the n=20/50 conflict map, the regret-sum identity
and the ToySGD 3/8 switch. Mandatory: (1) B fit lists all start at radius 1 — vary the first radius or average the informed forecast over the offer law;
(2) SGD-DL: one fixed prefix gives almost no checkpoint-state variation (cf. the digits Q2 STOP) — add state variation or claim only constant-vs-constant; cap
predictor size; (3) exact values primary for frozen policies (no sampled-evaluation noise), uncertainty from refits; (4) pre-declare B and C pass rules;
(5) commit predictions by digest BEFORE anyone computes validation maps; LeadingOnes cannot reverse → treat as an invariant check; (6) pre-declare scoring of
diverged SGD branches; (7) state this is optional work under R1-STEP-ORDER (2)(c) and define the ToySGD boundary. Report the diff; reviewer re-checks.
