# local/20261129-04 — check that the D.3 analysis output matches the published Y(w) reporting (runbook §3 item 6)

Runbook §3 item 6 (published `fc4a504d`) asks, per arm and node, for the mean secondary `Y(w)` at 5/10/15/20 over campaigns that reached each checkpoint,
the count of those campaigns, and unreached checkpoints recorded as `missing_w` (frozen rev 6 §7.5). Check (read-only, synthetic data) that
`r1/c3/d3_analysis.py` and the §8 outcome-table builders emit exactly that: means, counts, `missing_w`, no p-value or verdict. If something is missing,
specify the minimal change and fold it into Unit B of `local/20261129-03` (the same rev 7 rebinding of the analysis pins), not a separate pin change.
Report the finding. Priority: together with Unit B.
