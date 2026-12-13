# local/20261213-19 — Paper C: implement the exact oracle worlds (ORACLE.md) — CPU synthetic study (coordinator authorization)

Authorization: coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY (CPU-only synthetic study; no real data; PAPER_C_PLAN §3 steps 1–2).
Design: writer -22 ORACLE.md (branch per origin/coord/writer 454e7a4ce), accepted by review 89124d6a. Implement in paperC/ with unit fixtures:
the frozen answer table (1/136 per channel, 0 at strength 1/4, 3 harmful + 3 missed switches; budget prices 0, 0, 7/144, 11/144) and the 48
budget × strength × channel formula cases for h_I, h_L, h_X; the reviewer's `.rev4/` scripts on review-20261213-paperc-q2-claude can serve as
an independent oracle in tests. Equality required (exact fractions). Tests run with the Paper C invocation (PYTHONPATH=paperC/src:.).
Matched suite, worker review, report. The prediction part (PREDICTION.md) waits for writer -23 and its re-check. Priority: after -16/-17/-18.
