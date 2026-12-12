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
