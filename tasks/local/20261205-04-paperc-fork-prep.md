# local/20261205-04 — Paper C paired-fork feasibility: preparation package (behind Paper B)

R1-PAPERC-E2-FORK-A (`main` `5306bb45`; author, 5 Dec). Prepare the component exactly as the row and
`paperC/docs/PAPERC_DIGITS_E2_PAIRED_FORK_DECISION_DRAFT_20261205.md` option A say: runner/runtime/snapshot/audit contracts, seed manifest with
collision checks against all registered blocks (a03, A/A, Paper B D.3, prospective Q1 test seeds), the selection and propensity rules, hard ceilings
9,600 calls / 4,344 CPU enforced before dispatch, generated-fixture tests for revision accounting, manager-call-cap termination, both restore actions,
join/propensity replay, sealing and STOP paths; then the exact unsigned launch note. Independent tier-E review; the coordinator runs the full suite and
brings the note to the author. No collection. Any Paper B card for Local takes precedence.

## Round 2 (6 Dec, coordinator test run — condition C of the review not met)
Branch `local-20261205-04-paperc-fork-prep` @ 68ee5a01 merged onto main `ab10e2dc`: r1 full suite base vs merge identical failure IDs, but paperC adds
**one new failure**: `paperC/tests/test_e2_fork.py::test_cohort_freezes_roster_and_preserves_partial_stop` — `ValueError: the checked expansion differs
from the frozen seed manifest` (`e2_fork_run.load_manifest`, e2_fork_run.py:48): the committed `paperC/seeds/digits_e2_fork_manifest_20261205.json`
does not equal the canonical regeneration from the registries (the static review could not regenerate it). And
`test_real_harness_arms_revision_and_manager_cap` **SKIPPED** — it needs `AR_HARNESS_ROOT` at the bound harness `runner.base.HARNESS` (a3fedbbd);
the coordinator's harness is 9bb41680. Fix the manifest (regenerate from the published registries, check collisions again), run the whole
`paperC/tests/test_e2_fork.py` with a harness checkout at a3fedbbd so the real-harness test actually runs, report both results with output, and get a
review delta recheck. Paper B work first if any arrives.
