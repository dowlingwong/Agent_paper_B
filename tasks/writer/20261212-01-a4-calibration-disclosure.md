# Writer 20261212-01 — A4 calibration disclosure (author row R1-A4-CALIBRATION-DISCLOSURE, main 33e4625f)

When A4 enters the manuscript/secondary read: both A4 isotonic maps fitted to constants (p_no_effect 0 — bin 0 is the inert bin, so the
target is 0 on executed rows; p_positive 0.475 — no monotone dev relation), so A4 is effectively a size-only forecaster. Source:
docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md §1. No test/evaluation numbers before the signed release.
Do now: add a disclosure paragraph to the manuscript's A4 / secondary-read placeholder section (no numbers from test/evaluation). Low priority after D.3c smoke fixes.

## Coordinator review (paper_B_manuscript `review-20261212-a4-disclosure-claude` @ b0f039ec): ACCEPTED WITH MINORS @ f7a533ab
Apply the review's exact replacement text for lines 205-208 of sections/app_results_main.tex (m1 "no-op bin" + "effective configuration";
m2 define the improvement target; m3 PRE-DUP population; m4 "raw probabilities of improvement"). Rebuild both layouts; push; the coordinator
merges writer branch + review branch into the manuscript main after checking the diff equals the review's text.
