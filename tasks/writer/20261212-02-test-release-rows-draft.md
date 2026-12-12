# Writer 20261212-02 — Draft the T0/T1 test-release decision package (unsigned; P0 prep)

After the author signs the G.5 code-pin supersession (pending), the next author step is the FIRST test/evaluation release:
rows R1-S2-LABELS-TEST-RELEASE (T0, split v1) and R1-T1-LABELS-TEST-RELEASE (T1, split v2). Prepare the decision package now so it can be
reviewed while the signature is pending:
1. `docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md`: the exact row texts for T0 and T1 as the release grammar at implementation
   commit 7afb2cfcb (r1/c3/release.py, release_checks.py, release_prerequisites.py, a4_freeze.py) requires — derive them from the code
   (patterns/helpers), not from prose; binding clause per docs/r1/reviews/A4_SUPPLEMENTARY_RECORD_CLAUDE_REVIEW_20261212.md §4 and the
   coordinator R2 review on branch review-20261212-release-path-binding (RELEASE_PATH_SUPERSESSION_CLAUDE_REVIEW_R2_20261212.md);
   placeholders ONLY for values unknown before signature (supersession signed-copy sha, release commit) — list them.
2. What each release unlocks and in what order (gate read under the signed gate, C1 rates, A4 secondary read with the calibration and
   openml_wdbc disclosures, D.3 outputs), which signed rows each step needs, and what stays forbidden; one-page plain summary for the author.
3. A synthetic check: on a scratch copy, insert your draft rows after a simulated supersession row and show `release_row` parses both (no
   partition opened, no labels). Report.
No PLAN edits, no label reads. Push on a writer branch; the coordinator routes tier-E review.

## Coordinator tier-E review (review-20261212-test-release-rows-claude @ 9531e936): ACCEPTED WITH MINORS @ b98aca9a
Rows are byte-identical to release.row_text and pass the real-shape dry run for both tiers — DO NOT change the rows. Fix the summary:
F1 primary gate needs BOTH tiers (one primary read; d3_gate_output requires both rows); F2 only no-effect is zero by construction; 0.475 is a
fitted constant; A4 = size-only forecaster (R1-A4-CALIBRATION-DISCLOSURE); F3 A4 read is descriptive per-node under PRE-SECONDARY A, no
verdict, not a gate input (no governed "after the gate" order); F4 list all PRE-SECONDARY A reads (g 0.05/0.2, per-mode, leave-one-suite-out,
leave-one-node-out, secondary-arms per-node table) besides PRE-DUP/PRE-WDBC; F5 fix the D.3b link to the files that carry those figures.
Write in D1 recommendation: both rows in ONE push; D2 release commit 7afb2cfc is mandatory + the conditions for running at a later main
commit (descends from the row commit; 11 pinned files, 10 C1 chain dependency files unchanged; c1_rates = signed unit-5 hash; fetched
origin/c1-chain-checkout-20261210); D3 publishing a row lifts that tier's raw-label lock immediately (access limits become policy); D4 release
runs: T0 = sweep1 + sweep2, T1 = g5 — name the order and the STOP/retry rule for a refused run. Push; report new draft sha256.
