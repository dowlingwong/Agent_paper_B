# writer/20261215-02 — Design role: DACBench step 1 — lock common state, budget and action definitions (R1-BC-DACBENCH)
Author row PLAN §10 15 Dec (e) R1-BC-DACBENCH; runbook §4E (docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md, "DACBench controls and transfer");
archived study docs/r1/references/DACBench_study.md; worked examples docs/r1/references/dacbench_oracles.py (development checks only). Write one design note
(branch per R1-LOCAL-BRANCH-LIMIT: detached worktree, remote task branch only) that fixes, for LeadingOnes (shared by B and C), OneMax, modified ToySGD and
SGD-DL: state, budget, action sets, information offered, execution price, horizon, seeds and the acceptance checks each kernel must pass; keep B's
proposal-information × execution-price comparison and C's matched horizon comparison as SEPARATE decision problems; state what each prediction is and how
it could fail; preserve R1-SUBMISSION-MIN and the existing contrast families. No collection. Report; fresh design review follows.
