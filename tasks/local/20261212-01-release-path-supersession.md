# Local 20261212-01 — P0: release path + G.5 code-pin supersession (before the first test release)

Context: A4 ran; its supplementary record is on main cf4500cd (2a47a64e…; confirmation row pending the author). Per the coordinator
review `review-20261212-a4-record-claude` (daa2dd90) §4, `check_publication` still fails until the signed
R1-G5-TAILS-CODE-PIN-SUPERSESSION exists, and release.py on main must stay 5b5f6d4f until that signature.

Do:
1. Rebase/refresh the held release-split lineage (e2575bb2…) onto current main: replacement `r1/c3/release.py` that verifies the confirmed
   A3/A5 record (4818c70b) + the A4 supplementary record (or signed omission) per R1-A4-STAGED-FREEZE, the supersession, and the exact
   test-release row clause in the review §4 (both T0 and T1 rows bind both records + amendment 139339a6 + supersession path/sha).
   Bind the A4 checker module (`r1/c3/a4_freeze.py`, as at 265d1616 unless it must change) and any separate prerequisite checker.
2. Fill every placeholder in `docs/r1/proposals/C3_SWEEP2_G5_TAILS_CODE_PIN_SUPERSESSION_DRAFT_20261210.md` with digests recomputed from the
   tip; list the implementation commit; keep `approved: false`.
3. Tests: synthetic end-to-end — release refuses without supersession/confirm rows; accepts with simulated signed rows; never reads labels.
   Matched full suite base vs tip (0 new failure IDs). Worker review; then the coordinator routes a full tier-E Claude review at the tip.
No real test/evaluation release, no label reads, no PLAN rows. Push branches; report commit, digests, suite result.
Storage rule (00-PRIORITY.md) applies.
