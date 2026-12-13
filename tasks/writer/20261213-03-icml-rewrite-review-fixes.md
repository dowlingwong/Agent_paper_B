# writer/20261213-03 — apply the Tier D review of the ICML rewrite (next after your current card)

Review: research branch `review-20261213-ms-icml-claude` @ 055606072, docs/r1/reviews/MANUSCRIPT_ICML_REWRITE_TIER_D_REVIEW_20261213.md
(CHANGES REQUIRED; 44/44 numbers traced, 0 mismatches; figures and three builds sound). Base: manuscript `writer-20261213-01-icml-rewrite` 8a8cc77b.
Blocking: **B1** results.tex l.50 — give FIXR3−A0 −0.268 [−0.474, −0.061] and EGATE−A0 −0.271 [−0.479, −0.064] (Holm p 0.085 each) the same
"unadjusted interval excludes zero, but Holm…" treatment as A5−A2. **B2** limitations.tex l.7 — report the verification result as measured
(lowest means 0.237/0.233; FIXR3 ran out of fundable candidates in all 126 campaigns); call the costly-false-acceptance regime untested; call
the margin "a cheap baseline to compare against", not "a useful starting point". **B3** add a three-way conditional gate sentence (placeholder
macros, written before any value) to abstract and conclusion and one mention in the introduction.
Also: M2 appendix status note — proof review and empirical checks pending; state the weighted-offset form used by the main text and Fig. 2;
fix the dangling cross-reference app_results_main.tex l.107. M3 put the design MDE (~0.31σ) in the main text beside +0.231. M4 remove internal
`R1-…` IDs and dated deviation tables from the scientific text (keep a reproducibility map), reorder appendices. M5 report Kev training cost
from released records (or mark unmeasured). Minors as listed (abstract states 0/8, 0/5, Holm p 0.129; Fig. 2 caption: static cutoff
illustrative, bound pending review; Fig. 3 units; Fig. 4 label overlap; descriptive policy names).
Discussion: add the reviewer's observation as a stated alternative explanation, not a finding — the largest learned gain (tabular A5−A2
+1.163) coincides with A2's worst task (A2−A0 −0.652; four of A2's five call-cap stops on tabular), so part of the gain may come from budget
pacing rather than edit content; name the information ablation (runbook §4A) as the test. Title: keep the working title; the switch to
"From Proposal Forecasts to Audited Search Outcomes" is with the author (AUTHOR.md). Builds, page counts, report; the coordinator re-checks.
