# C1 full read — published record (13 Dec 2026)

Authority: PLAN §10 R1-C1-CHAIN-REBIND (author, 13 Dec (c)), R1-C1-CHECKOUT-PLAN-SYNC (13 Dec (j)), R1-C1-PHASE-B-ATTEMPT-2 (13 Dec (k)).
The single `c1_rates analyze --mode full` ran once (attempt-02, rc 0, 2026-12-13T13:45:54Z, deepthought) from the code tree of side-branch pin
`63824c96` plus a docs-only PLAN sync, with binding `dc8d4bd9…` and the attempt-02 chain receipt `0915d386…`. Files under `attempt-02/` are
copied byte-for-byte from branch `c1-20261213-full` @ `2524a07f7` (that branch descends from the side-branch pin and is never merged into main);
`analyze.log` is Compute's evidence copy `analyze-attempt2-cont.log` (sha256 `72b6b824…`) so that `SHA256SUMS.report` verifies.
First reader: `docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md` (integrity VALID).

Notes for any table built from `c1_rates.json`: (1) eight per-node intervals are degenerate ([0,0] or [1,1]) and express no uncertainty;
(2) report Z and the δ_n rows beside each threshold-0 headline cell — most measured gains lie within δ_n of zero (label uncertainty);
(3) intervals resample instances, not audit seeds; (4) no campaigns are missing (288 eligible per sweep; the schema has no separate missingness
field — absence is shown by the empty left-out list and 100% label/evaluation coverage); (5) no between-sweep test is declared and nothing
supports an equivalence claim; (6) do not present sweep-2 duplicate runs (43.6% of runs) as the D.3 A0 repeat rate (declared unmeasured);
(7) the logged "fatal: not a git repository" line comes from the sealed sweep-1 builder replay running outside a repository; the same line is in
the signed 10 Dec chain-check log.
