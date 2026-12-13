# local/20261213-19 — Paper C: implement the exact oracle worlds (ORACLE.md) — CPU synthetic study (coordinator authorization)

Authorization: coordinator, under R1-COORDINATOR-EXPERIMENT-AUTHORITY (CPU-only synthetic study; no real data; PAPER_C_PLAN §3 steps 1–2).
Design: writer -22 ORACLE.md (branch per origin/coord/writer 454e7a4ce), accepted by review 89124d6a. Implement in paperC/ with unit fixtures:
the frozen answer table (1/136 per channel, 0 at strength 1/4, 3 harmful + 3 missed switches; budget prices 0, 0, 7/144, 11/144) and the 48
budget × strength × channel formula cases for h_I, h_L, h_X; the reviewer's `.rev4/` scripts on review-20261213-paperc-q2-claude can serve as
an independent oracle in tests. Equality required (exact fractions). Tests run with the Paper C invocation (PYTHONPATH=paperC/src:.).
Matched suite, worker review, report. The prediction part (PREDICTION.md) waits for writer -23 and its re-check. Priority: after -16/-17/-18.

## 13 Dec ~14:50 — extended: also implement PREDICTION v3 (coordinator authorization, R1-COORDINATOR-EXPERIMENT-AUTHORITY; CPU synthetic)
PREDICTION v3 6f5709704 accepted (review 32c35150): 125 test-cue vectors exact, 32 committed seeds (file hash verified), replicate interval
(multiplier 2.04), population predictions stated in advance (incl. "expect joint failure"). Pin PREDICTION v3, ORACLE.md and the seed file in
your manifest; the exact-control equality check must pass BEFORE any scoring; implement the fixtures v3 lists; use the reviewer's `.rev4/`
scripts as an independent cross-check. Readout wording: opposing group headline "no improvement"; present the whole as a computed demonstration,
not a discovery. Run on the Mac CPU after tests pass; commit outputs + SHA256SUMS; report; the coordinator routes review.
