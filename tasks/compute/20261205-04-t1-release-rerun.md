# compute/20261205-04 — T1 train/dev release rerun on TASL-2 (step 2 of compute/20261205-03; Paper B FIRST)

The C15 synthetic re-coverage is accepted and published: record `docs/r1/reports/g5_p11_c15_recoverage_20261205/` (d1d8073e) + review
`docs/r1/reviews/G5_P11_C15_RECOVERAGE_COVERAGE_REVIEW_20261205.md` (ACCEPTED WITH MINORS @ d1d8073e), merged `main` `ab10e2dc`. Authority:
the 4 Dec signed T1 cells (unchanged) + R1-G5-P11-C15-RECOVERAGE (FIX_BASE a481d13c, candidate manifest ba44d787).

Rerun the release exactly per `docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md` with the substitutions in
`docs/r1/reports/t1_node_spec_fix_20261205/RELEASE_DELTA.md`: executable-diff base a481d13c; the C15 `coverage=` path and digest replaced by the newly
accepted candidate manifest (`docs/r1/reports/g5_p11_c15_recoverage_20261205/candidate-code.sha256`, sha256 ba44d787…); the node-spec metadata
preflight first. Fresh clean checkout of current `origin/main`, fresh attempt paths (the 4 Dec attempt stays preserved). Train/dev only; test labels,
evaluation values, raw logs, STOP text and per-split test label-kind counts stay private. STOP and report on any refusal; do not adjust the package.
Deliver the sanitized receipt record on `compute-20261205-04-t1-release`; the coordinator routes Local + an independent reviewer to verify it.

Small follow-up (after the release, low priority): MINOR-1 of the coverage review — force-add the preserved `synthetic-lane.log`
(sha256 f6ca6429…) so `docs/r1/reports/g5_p11_c15_recoverage_20261205/MANIFEST.sha256` verifies in place.
