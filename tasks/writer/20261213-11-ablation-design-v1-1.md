# writer/20261213-11 — information ablation design v1.1 from the fresh review (freeze before any count is seen)

Review: `review-20261213-ablation-design-claude` @ 4d29ebb82 (revise; both Python blocks reproduce; inventory honest).
B1 add the §4A context-only check: Kev's prompt carries incumbent + history, so the shuffle also swaps context; Hx is too coarse (3 of 4
features are strata). Freeze a CPU context-only model and apply the same rotation to it. B2 make "keep every row whose cell has ≥ 2 starts"
the primary eligibility (median 179/165 rows; coverage ~100%), triples as sensitivity (triples pass coverage 23.2% / 0.08%). B3 relabel the
"fixed pacing" replay as keep-only attribution (it uses no budget); add D.3-side counts: rule skips, duplicates, calls per run, run-matched
Y(w). Use the reviewer's recomputed facts as released-data descriptives, labelled post hoc: pooled A5−LADDER −0.006 [−0.187, +0.177] (only
ionosphere excludes 0); tabular A5−A2 +1.163 of which A2's four cap-stop starts contribute +0.191 (stops from 62–68 rule skips of 80 calls);
at 10 runs A5−A2 +0.594, A2−A0 −0.517; precision: stratified t covers 94.7% vs 86% for the 3-start bootstrap.
End with the three AUTHOR items the reviewer drafted (inventory row, CPU only ≤ 1 CPU-h, no scoring; post-hoc intervals recorded as
descriptive; pacing counts to the D.3 appendix) as "Proposed reply (NOT yet given by the author)". Report; the same reviewer re-checks.
