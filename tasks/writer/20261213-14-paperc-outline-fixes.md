# writer/20261213-14 — Paper C outline: review fixes + improvements (next)

Review `review-20261213-paperc-outline-claude` @ 33cde22c7 (accept with two blocking fixes; theory re-derived exactly; all quoted numbers match).
Blocking: B1 README L13–14 "10 of 80 proposal calls remain" → "70 of 80" (each digits run used exactly one call; the call cap never bound).
B2 README L33–40: mark the restated identity, loss and sign condition "proof review pending (R1-PROOF-POLICY)"; "immediate oracle" → "the
immediate rule with known m".
Improvements (adopt; they strengthen the argument): (1) link theory to Q2's estimand — on a reversal the loss equals |C^π| − |m|, and E[Z(c)]
is the reduction in expected reversal loss from comparator c to a1; (2) add plan §3 step 2, an exact keep/discard oracle world, and do not put
E-SYN's +3/16 (a whole-policy verification gap) as an inset on the m × C^π map; (3) connect Q2 to Q1 via policy improvement (applying the Q2
rule at every decision should not do worse than N0 — state the assumptions under which this holds); (4) preview the likely STOP outcome
(rule ≡ always-keep) as a real scientific reading; (5) note that in digits the budget features largely track search progress.
Mark new statements "proof review pending". Report; the coordinator diff-checks.
