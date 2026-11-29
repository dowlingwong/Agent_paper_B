# local/20261129-05 — E-INT: carry the published reporting rules into the smoke/development spec (runbook §5)

When you fill the E-INT smoke and development spec after compute's Ada staging receipt (`compute/20261129-04`), include the published §5 rules: completion
and failure by cell and seed; B with and without A finishing within the cap; OOM recorded as infeasible, other invalid outcomes by cause; actual consumed
time charged in both cases; quality interaction `Y(A+B) - Y(A) - Y(B) + Y(base)` with `Y` = negative held-out cross-entropy on matched seeds with a valid
score in all four cells, covered seeds and paired uncertainty; incomplete coverage keeps all seeds in the feasibility table; no four-cell seed means
"unestimated". Tier-E review with the spec.
