# local/20261215-03 — DACBench step 1 (CPU): verify the shared LeadingOnes kernel + OneMax extension; enumerate modified ToySGD (R1-BC-DACBENCH)
Runbook §4E order 1; references docs/r1/references/DACBench_study.md and dacbench_oracles.py on main 2184bb16. Implement/verify ONE shared LeadingOnes kernel
(used by both B and C) and the OneMax extension with exact small-n checks against independent enumeration/closed forms; independently enumerate the modified
ToySGD example (momentum boundary). CPU only, deterministic seeds, tests; coordinate definitions with writer/20261215-02 (do not wait — flag any conflict).
Work detached (R1-LOCAL-BRANCH-LIMIT): remote task branch only, zero new local branches. Independent review; report. No B/C sweep yet (order 2 follows).
