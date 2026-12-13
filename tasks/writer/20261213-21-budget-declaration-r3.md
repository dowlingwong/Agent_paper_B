# writer/20261213-21 — budget pilot declaration revision 3 (minors R1–R3; small)

Re-check `review-20261213-budget-design-claude` @ ee6d951b7: declaration 4e43e2241 ACCEPTED WITH MINORS. R1: update the author-only list for
13 Dec (g) R1-COORDINATOR-PROTECTED-AUTHORITY (author keeps claims/scope, evidence-validity STOPs, deletion, credentials) and set planning_base
to e2dc93b45 or later. R2: pin the scheduler commit and the tier-E delta-acceptance digest as inputs (<pin> until they exist), not prose.
R3: one line — re-attempts count against the same 65 GPU-h and run/call limits. State that the pilot runs ONLY through the batch scheduler
after I1–I3 are closed (no dedicated driver). Report tip + sha256.

## 13 Dec ~19:05 — add to rev 3 (small): P1 card admission (no override; empty cards reserved or a reviewed R1-CARD-SHARE admission rule) and the
declared limits (BATCH_GPU_HOURS unset, one card per lane, 65 GPU-h, one-sided charge check, driver-reported resources unchecked); scheduler pin =
main f30321feb (C1–C4) with tier-E a4eaa543 §10 as the delta-acceptance digest.
