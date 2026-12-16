# local/20261216-22 — P0, independent of §4A · §4F selector: end-to-end check on synthetic folds (tier 2)

The 27 Kev fold fits end in the coming hours (21 at 21:25 CET). Then the selector runs on real development rows. Its first real run should not be its first full run.

1. Build 27 synthetic fits in the exact file layout that Compute will hand over: three folds, the real candidate names, increments sidecar, manifests. Run the commands you gave to Compute in local -16, unchanged, from the fold outputs to the ranking report.
2. Planted cases with a known answer, each computed by hand or by a second short program: both selectors agree; they differ; exact tie; identical choices; one audited increment missing; one fit missing; one fit with rows lost; one candidate with a better loss only on rows that the others lack.
3. For each: expected ranking, reported ranking, pass or fail. A missing fit or a lost row must refuse or use the common support as §4F says, never rank in silence.
4. Change no scoring rule, support rule or tie rule. If the code differs from §4F, report the difference and the smallest fix; do not fix it in this card unless it is a crash.

No real rows, no fitting, no remote job. One page. No full suite if no code under `r1/` changes.
