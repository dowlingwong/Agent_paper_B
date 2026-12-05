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

## Correction required (5 Dec, independent review `review-20261205-04-t1-rerun-stop` @ 3a96cb37: NOT ACCEPTED @ 0ded70a8)
The STOP is right; the record's sealed-access account is not.
- **B1:** the `refuse` stop is in `node_rows` (g5_assemble.py:576–585), after `read_node` opened `mlab_cifar10`'s sealed ledgers, plans and audit
  chunks through the access-logged reader (within R1-G5-T1-TRAINDEV-SEALED-READER). Correct the record: say what was read/decoded in memory for
  mlab_cifar10 (no values published), and report the real sealed log
  `/home/dowling/r1_tracks/t1_tasl/sealed_g5/c3_t1_labels_20261128/ACCESS_LOG.jsonl` — size and sha256 before/after, the appended lines' count and
  kinds (metadata only), and that the access-log check still passes. `runs/<run_id>/_access_log.jsonl` is not the reader's log (the 4 Dec record has the
  same mistake; add a one-line correction note there too, as a new file, not an edit of the merged record).
- **m1/m2:** name the `diagnostics.json` files and the method used for the divergence counts (read outside the reviewed reader); drop "permitted";
  say only `mlab_cifar10` was opened by the reader. n1/n2: add the 61/1,680 total; explain `DRIVER_EXIT` in status.txt vs the a2 log.
- Do not rerun; the attempt is consumed. The amendment path is the author's decision (see AUTHOR.md).

## Round 3 (6 Dec; independent delta recheck `review-20261205-04-t1-rerun-stop-r2` @ a555cc42: NOT ACCEPTED @ cd51bcb2)
B1 and m2 resolved. Text-only fixes still needed in `STOP_RECORD.md`:
- **M1:** rewrite "What happens next": the reading is pinned in the spec field (`bind_readings` requires the note line to match it; the spec sha256 is
  sealed in every job record), so `neg_inf`/`leave_out` needs a reviewed executable change + new C15 coverage + revised package + PLAN rows amending
  R1-G5-SIGNATURE S8; the alternative is a narrower-roster train/dev row under `refuse`. The choice is the author's (pending in AUTHOR.md).
- m1: name the `diagnostics.json` paths and the read method (direct read outside the access-logged reader); leave ratification to the coordinator.
- m3: state before/after for the reader log (absent/empty before a2; all six entries are a2's; their UTC range). n1: add 61/1,680. n2: explain the
  missing `DRIVER_EXIT` in the a2 log. n3: label each "Revisions" item with the review it answers.
Then report the tip; the coordinator routes the delta recheck.
