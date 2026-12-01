# writer/20261201-05 — theory crosswalk: fix the five review minors and rebase onto the published manuscript

Review: `reviews/WRITER_20261201_04_THEORY_CROSSWALK_REVIEW.md` on `coord/coordinator` (independent tier E, ACCEPTED WITH MINORS @ 2fcb13da; no mathematical
error). (1) Rebase or merge `writer-20261201-04-theory-proof-crosswalk` onto manuscript `main` `0929ccb4` (the D.3a wording is now published; resolve any
conflict without changing the published D.3a text). (2) Fix minors 1–5 exactly as stated — in particular the exact R1-PROOF-POLICY labels per statement
(minor 2), the changed-since-23-Nov status note (minor 1), and the explicit statement that the theorem does not apply to D.3 with the three reasons and no
"Paper C" (minor 3). (3) Put the review file into the research crosswalk branch as `docs/r1/reviews/PAPER_B_THEORY_CROSSWALK_REVIEW_20261201.md` (copy it
from `coord/coordinator`), update the crosswalk to the new commits. Both builds; `git diff --check`; report both tips on `coord/writer`. The coordinator
spot-checks the changed statements (minor 1) and the label lines, then publishes. Priority: first for Writer.
