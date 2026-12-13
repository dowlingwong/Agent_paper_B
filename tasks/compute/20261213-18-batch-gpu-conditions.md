# compute/20261213-18 — batch scheduler: GPU conditions C1–C4 for the budget pilot + evidence-stage requirements

Tier-E delta `review-20261213-batch-adapter-claude` @ 002da7f9c §9: ACCEPT as inert code (Compute 537f87c6b + Local c1627ddfb; 350 batch tests;
e2e with defaults and non-zero CPU charges PASS). Before the budget pilot uses the scheduler: C1 prove GPU-hour accounting on Ada through the full
monitor → adapter → ledger path with non-zero GPU hours (engineering, ≤ 1 GPU-h); C2 a GPU-placed root that measures 0 GPU-h must FREEZE
(wrapper.py:232 reports a measured zero when PIDs are invisible to nvidia-smi; monitor.py:448 freezes only on "no sample"); C3 a card held by
the stage's own sibling unit must not count as a stuck block (monitor.py:1133/906) — or give each lane its own card; C4 the remaining limits are
declared in the launch note and BATCH_GPU_HOURS stays unset (wrapper.py:49-55). Before any EVIDENCE stage additionally: a scheduler-based
(independent) charge source, the driver-resource cross-check against process counters (interop.py:358), and a two-sided charge check
(receipts.py:80 is a lower bound only). Tests + worker review; the same tier-E reviewer re-checks. Priority: after -17 Part A and C1 phase B.

## 13 Dec ~16:45 — code base for this card: the integrated batch tree is now on main 90f25c5c9 (merge of local-20261213-20-batch-joint 73c83a54,
INERT; 350 batch tests pass). Implement C1–C4 on top of main 90f25c5c9 (not the older separate tips).
