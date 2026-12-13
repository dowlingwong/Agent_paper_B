# writer/20261213-07 — budget-scaling design v1.1 from the fresh review (text and simulation only; after your current card)

Review: `review-20261213-budget-design-claude` @ a7433f126, docs/r1/reviews/BUDGET_SCALING_DESIGN_REVIEW_20261213.md (CHANGES REQUIRED;
counts, formulas and simulation reproduce). Base: `writer-20261213-05-design-budget-scaling` 73617474. Apply:
M1 re-anchor variance on the released LADDER−A2 spread (1.25× A5−A2) and drop the assumption of D.3's shared-seed pairing unless the design
restores it; report power at 0.20 and 0.30 across the re-anchored scenarios; state that no released data support a 0.30 effect (descriptive
A5−LADDER +0.067 at w=5 → +0.012 at w=20) and add a pre-declared bounding readout. M2 matched arm M: secondary and contingent on donor support
(donor bank is W=20 only); the F−S primary must not depend on it. M3 replace the full design with the staged option: external pilot
(56 roots, F and S at W=5/40: 224 campaigns, ≤5,040 runs, ≤17,920 calls, ≤50 GPU-h) → stage 1 sized by the pilot (cap 560; plus a 168-root
W=10/20 and M subsample; 3,248 campaigns, ≤722 GPU-h) with stop/redesign rules (F call-capped on ≥20% of pilot roots, or pilot spread >1.5×
anchor). M4 saturation flag 20%. M5 wording: at W=5 the primary also switches verification off; offer the 10-vs-40 alternative.
End with one AUTHOR decision sheet (the reviewer's seven items: staged option, 5 vs 40 or 10 vs 40, planning effect + bounding readout,
M secondary, external pilot, 20% threshold, pilot GPU ceiling only), each with recommendation, cost and exact draft row text, labelled
"Proposed reply (NOT yet given by the author)". Report; the coordinator re-checks with the same reviewer.
