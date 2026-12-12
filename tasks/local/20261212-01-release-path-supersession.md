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

## Coordinator tier-E review (review-20261212-release-path-claude @ 0e4d48cc): CHANGES REQUIRED @ d20e7f50 — do NOT merge to main
Real-shape dry run (simulated signed copy + supersession row + T0/T1 rows on a local copy of main) shows the first test release can never pass:
- **B2** `_chain_code_bindings`: compare the C1 chain receipt to the chain checkout's code map (3c5d3597), require `c1_rates` at the
  execution head = the signed unit-5 hash; drop the per-module comparison against the execution head and the release.py exception (live + sealed).
- **B3** sealed proof: delete the byte-exact comparison of the R1-A4-SUPPLEMENTARY-FREEZE row (it carries the signed annotation); keep the
  pattern check.
- **B4** sealed proof: PRE-SELECT node set = `p3_split.T0_NODES` (8, as `a4_freeze.check_record`), not the primary record's `t0_nodes` (7).
- **B5** add regression tests for B2–B4 with real-shape fixtures and include a real-shape dry-run script (local ref only, no partition opened)
  whose output you report for T0 and T1.
- Recommended: N1 exact-text live supersession-row check; N2 wrap A4FreezeError / D8 RuntimeError as ReleaseStop; take the C1 chain branch
  from the signed row and prefer an ancestor check.
- Draft wording (review §6): drop the "include or omit release_prerequisites_sha256" sentences; merge order = ONE push (impl + review-only
  binding + signed copy + PLAN row); signed copy must not contain "**Unsigned.**" or "approved: false"; signature block last fenced block.
  Rebind all digests/commits to the new implementation commit.
- **B1** (coordinator): after your fix, the coordinator's tier-E reviewer commits the review-only child (only docs/r1/reviews/*.md, JSON
  binding r1_c3_independent_review_binding/v1 with code_commit = your implementation commit, last line FINAL VERDICT). Leave
  `code_review_commit` as a placeholder until then; the coordinator fills it.
Push the fixed branch; report the implementation commit, digests, dry-run output, tests.
