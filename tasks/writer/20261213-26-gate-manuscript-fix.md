# writer/20261213-26 — gate manuscript: one required fix + two minors (first reader f15b9fba "Manuscript check 13 Dec")

All numbers in writer-20261213-24-secondary @ b4fd6837 match the records; default build 8 main pages, 48 total, 0 overfull. Required C1:
sections/app_results_main.tex, "The gate does not pass", third block — "The one-sided lower bounds cannot rule out gains of that size" is wrong.
The signed post-freeze amendment (A§5) declares one-sided UPPER bounds (reported per A§10); with 180/2000 resamples screened neither arm has a
finite upper bound at 97.5% or 95%, so the data exclude no effect size. Rewrite the sentence accordingly and add the upper bound column for A3
and A5 in tab:ladder (+∞ / "unbounded", per the record). Minors: m1 "Do the same policies do well in search?" — replace hand-picked Digits/Tabular
examples by the declared rank-agreement statistic or all seven rows; m2 app_design.tex "the gate passes if either arm passes" → "if the first-
ranked arm passes" (Holm step-down). Builds + page counts; report; the coordinator diff-checks and merges to manuscript main.
