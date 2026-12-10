# writer/20261210-03 — manuscript follow-up: review minors + runbook §3 item 7 appendix items

Review `review-20261210-manuscript-d3b-esyn-claude` @ 50a9bd97 (Agent_paper_B, docs/r1/reviews/MANUSCRIPT_D3B_ESYN_CLAUDE_REVIEW_20261210.md):
**ACCEPTED** @ paper_B_manuscript 1beeae65. On a new manuscript branch from 1beeae65:
1. MINOR `sections/results.tex:115`: state that the 0.308 within-node SD figure is a design figure and assumes a common SD across nodes
   (rev 7 §7.3; same wording rule as R1-D3A-READING-B (3) at `app_design.tex:227`). Keep 0.308 (released file governs).
2. MINOR `sections/results.tex:74`: fix the main-table caption so it covers both the paired-difference rows (unadjusted 95 % t intervals)
   and the per-arm mean rows (no interval, rev 7 §7.3); identify LADDER as a D.3a arm, descriptive.
3. NITs: replace internal labels in reader-facing text ("Paper C's E-SYN study", "Kev" — tie the forecast sidecar to A5) per the
   anonymity convention; make the main-table sign formatting consistent (`generated/numbers.tex:132` vs `:135`).
4. Runbook §3 item 7 (rest): in the audit appendix cite the stratified Sweep 1 recorded-versus-fresh summary as a descriptive diagnostic
   with its Paper C attribution (canon/PAPER_B_PLAN.md: 144 terminal-vs-start and 452 retained-edge comparisons; digits/append-only median
   +0.001253 over 108 post-first keeps from 18 roots; show node/memory denominators and cell variation), and briefly cite the published
   digits E2 forks as feasibility evidence under a fixed continuation. B's C1, gate and D.3 keep their own populations.
Build both variants; report tip, page counts and remaining slots. No gate/C1/test value.
