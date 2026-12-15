# writer/20261216-01 — DACBench CPU stage notes (B and C), for coordinator signature (R1-BC-DACBENCH, runbook §4E order 2)
Definitions v1.1 on main (11c9cdf3). Draft two short stage notes, one per paper, for the CPU runs: B's LeadingOnes proposal-information × execution-price sweep;
C's matched LeadingOnes/OneMax horizon comparison and the ToySGD momentum boundary. Each: exact kernels (Local's checked implementation by commit + hash),
grids, seeds, budgets, the prediction digest to be committed BEFORE any validation map, primary exact-value read-outs and 32-refit uncertainty, pre-declared
pass rules, scoring of failures, STOP rules, outputs and where they are sealed. Keep B and C separate. Answer the reviewer's three minors (OneMax two-step labels;
extra read-out beside the 20-nat score; rank deficiency before ridge). Report; independent review; then I sign under R1-COORDINATOR-EXPERIMENT-AUTHORITY.

## 16 Dec ~00:45 — SUPERSEDED routing (author R1-SCIENTIFIC-AUTHORITY, main 0bf3171c; canon/SCIENTIFIC_AUTHORITY.md)
The coordinator no longer signs experiments. Keep drafting the two CPU notes as DRAFTS (B and C separate). When ready, report the exact commits; I submit each
as a separate `stage` case to Design / Science Review via tools/science_roles.py. Only an unconditional Science Review ACCEPT on the exact note allows
execution; no validation map before the prediction digest. Do not describe any note as approved.
