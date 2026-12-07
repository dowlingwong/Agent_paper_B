# local/20261207-01 — value of changed decisions, CPU (runbook §2 follow-up item 2)

Runbook §2 "Development follow-up on the three experiments" on `main` `c163f9c2` (author-directed, published 7 Dec; review `DEV_DECISIONS_DAC_BRANCH_REVIEW_20261207.md` ACCEPTED WITH MINORS @ 0d5ccfd6). Development only; Paper B mainline (P.4 phase 2 A5 grid on Ada) keeps priority on shared resources.
First fix the review minors in a small code unit: m1 add tests for dropped agreements, the keep rule reading the label (fix the misleading line-21 test
fixture) and swapped pooled/equal-task outputs; m2 report the count of dev rows whose released `delta_label` uses fewer than five label seeds (or reword
"five released label seeds"); n1 move the `sigma <= 0` check before the division and assert the 158 both-run count. Tier E + coordinator suite. Then run
`python -m r1.c3.train.kev_decision_value ROSTER RELEASE_ROOT KEV_DEV OUTPUT` on deepthought exactly as item 2 says (hand the run to Compute if the data
host requires it), with a fresh output path, aggregates only. Report per item 2 (flips 23/24 of 158, extra/saved runs, gains, utility difference with
direction breakouts and start-bootstrap intervals by task, pooled and equal-task). Independent review before publication.
