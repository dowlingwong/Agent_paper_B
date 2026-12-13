# writer/20261213-09 — budget design v1.1 minors R1–R2 (small; before -08)

Re-check: `review-20261213-budget-design-claude` @ 77d052a4e ("Re-check 13 Dec": v1.1 8ad82a02 ACCEPTED WITH MINORS).
R1: item 7's 50 GPU-h pilot ceiling can never pass the design's own worst-case admission (8.7 s/call pooled, ≤ 11.56 s; worst case ≈ 60 h;
expected 15–20 h). Set the ceiling to 65 GPU-h all-in in the text, the cost table and item 7's draft row (state 50 h was proposer-only).
R2: say plainly that the binding redesign rule is "required n > 560 → defer" (≈ 38% of central-scenario pilots) and that the 1.5× spread
trigger is subsumed. Nothing else. Report the new tip and document sha256; the coordinator puts the sheet to the author.
