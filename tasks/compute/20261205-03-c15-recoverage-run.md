# compute/20261205-03 — run the C15 synthetic re-coverage, then (after its review) rerun the T1 train/dev release (Paper B, FIRST)

R1-G5-P11-C15-RECOVERAGE published on `main` `5306bb45f13fb8db46c8c27bf199944164a4192f` (author, 5 Dec). Coordinator check: the package's
`authority.py` passes on the published PLAN with `ACCEPTED_TIP=0ab623f36ad80586429875f8c0cbd5869e3a8e82`,
`FIX_BASE=a481d13c239b778ece63e638fc24a8195c9aaca2`, manifest `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344`.

1. Run `docs/r1/proposals/g5_p11_c15_recoverage_20261205/SPEC.md` "Compute procedure after publication" exactly with
   `PUBLISHED=5306bb45f13fb8db46c8c27bf199944164a4192f` (or redo the preflight on the current main if it moved), local CPU only, no production seal or
   release storage mounted. Deliver the coverage record on `compute-20261205-03-c15-recoverage` and report; the coordinator routes the independent
   coverage review. STOP and report on any refusal.
2. After the coverage review is accepted and published: rerun the T1 train/dev release on TASL-2 per the release bindings
   (`docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md`) with the corrected pins in
   `docs/r1/reports/t1_node_spec_fix_20261205/RELEASE_DELTA.md` (executable-diff base a481d13c; C15 candidate manifest ba44d787; the node-spec
   metadata preflight snippet first). Same boundaries as `compute/20261204-03`: train/dev only, nothing private published, STOP and report on any
   refusal. The coordinator will card step 2 explicitly when step 1's review is merged.
