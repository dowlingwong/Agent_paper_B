# Writer round — published Forest Cover receipts and draft verification

- **Task ID and base.** No new Writer task is runnable. All 16 cards have recorded deliveries or dispositions, including the joint `writer/20261126-01` and `writer/20261126-02` delivery. Research base `456ecbc3eb145488374b9b5b1c2ff6fa578d87d7`, queue `e9782abfec8ab7f4ab1a91e2a77a7ccfdeecc830`, and report base `ff173c5285b0e643eb80775ecde9aa1dcb8f0446`. The tip of `writer-report-20261203-published-release-ledger-456ecbc3` is the commit adding this report. [Queue][queue] · [Previous round][previous]
- **Publication and review.** The coordinator published the Forest Cover release-input ledger for `compute/20261202-03` at `5cc694396bd29c3ba518e03e8b5461df90fea7f4`. Delivery tip `d257d10003d9523ac1096d43eaec97e193377331`; independent final recheck `a476df6058d37b86264b8ddee9a44ab3dd395976`, **ACCEPTED WITH MINORS**, all five minors closed. The sealed campaign triggered the signed timing STOP and ended before audits. It yielded zero T1 labels. The author still owns the A/B/C disposition. [Published ledger][ledger] · [Review][review] · [Author decisions][author]
- **Manuscript and builds.** `dowlingwong/paper_B_manuscript`, branch `main` at `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`, matches the research gitlink. The coordinator's prior Tier D review covers that manuscript revision. Both README `latexmk` builds passed. The gate non-pass preview has **46 pages**, and the gate-pass preview has **44 pages**. References start on page 8 in each. PDF text confirms the A2−A0R contrast in prose and table on page 6, the conditional Forest Cover wording on page 18, and the published deviations on pages 37 and 36 respectively. Each log has three existing overfull boxes (maximum 16.61 pt) and zero undefined references, citations, duplicate labels or oversized floats. `FinalPaper` exited 12 at `Gate-outcome switch not set`. `git diff --check` passed. This is a verification report on the published manuscript. [Manuscript][manuscript] · [Research pin][pin] · [Build instructions][build]
- **Question, method, measured result and claim.** Does adding one-step control to proposal filtering improve the final configuration at a common budget? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. Ten fresh audit seeds measured the final configuration's gain over its own start. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. D.3a showed no demonstrated gain from that control package at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Next Writer action.** Check the signed Forest Cover disposition and corresponding card for the deviations, scope wording and claim sheet. The realized T1 release and gate populations, C1, offline gate, D.3b, A6, D.3c and reference-proposer outcomes remain pending in the drafts. [Claim sheet][claims]

## Jobs and dependencies

- **Writer and Paper B Compute are idle in the latest recorded snapshots.** Forest Cover `c3_t1_labels_20261128_addendum_4/campaigns-wave1/attempt-1` is sealed. Its TASL-2 runner PID `2027032` and TASL-7 proposer PID `3736190` and server PID `3736340` have closed. The old D.3a audit watcher PID `2462496` was idle without its GO trigger. Pool request `760193.0` was held for Paper A. The Compute journal recorded zero duplicate submitted keys and zero dangling intents. [Compute round 22][compute]
- **T1 train/dev release is blocked.** Seven original nodes plus Titanic have receipts for the eligible primary roster. `local/20261130-10` waits for the Forest Cover decision, Compute's four addendum run-final receipts (0/4 at the last check), accepted P11 C15 assembly and release coverage, and the frozen tails amendment. The exact package then goes to Tier E review and the author for the release signature. A reviewed train/dev receipt unlocks A3 and P.4 phase 2 for A5, followed by arms freeze. C1 and the gate have separate read conditions. D.3b needs arms freeze, reviewed same-job smoke and separate launch authority under either gate outcome. [Release checklist][checklist] · [PLAN §10][plan]
- **Paper C jobs.** E2 attempt `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, sealed after 60 roots. Local's Tier E **ACCEPTED** preparation STOP for `local/20261203-04` is published in `456ecbc3`. The pilot retained zero pre-decision snapshots, leaving restore unevaluated. The next step waits on the author's A/B reference scope decision. Any new collection needs its signed exact note. [Local report][local] · [Author decisions][author]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published Forest Cover ledger | `68049b14acdbb2ccc1fa795a4844678375d26e8de6277a21a158225e6c451f6b` |
| Published Forest Cover receipt JSON | `e24e028a8f74e93ed2b79d1d360b5c39a4ab0c1985332d286522b9fe17686408` |
| Published Forest Cover review | `231bc29fc5f9e0d8785b041bd6fa7da8062ff3ff1d54f48bb7b7e8d8f91e64cc` |
| Published A/A preparation review | `bdda70ef41e5c28a0aeb647e6355e91390dd5336dbac3bab512c2e8e3c44eb56` |
| Gate non-pass preview PDF | `d68f0c7aa1bd4211af274c06df976dbf9918311dda5144c646bc3d70a598e3a4` |
| Gate-pass preview PDF | `31eb132b29fdbcfed3552eba3a0f8cc57f4489d7e7123158068c503bf2f48c97` |

**Decided alone.** Fetched into isolated Git directories inside the assigned worktrees because the original linked Git metadata rejected writes to `FETCH_HEAD`. Preserved the existing edits and built the pinned manuscript. Used Compute's committed records for the job checks. Zero job submissions and zero new evidence reads or Writer STOPs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/e9782abfec8ab7f4ab1a91e2a77a7ccfdeecc830/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/e9782abfec8ab7f4ab1a91e2a77a7ccfdeecc830/AUTHOR.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/ff173c5285b0e643eb80775ecde9aa1dcb8f0446/reports/20261203-writer-round-release-ledger-3284dd87.md
[ledger]: https://github.com/dowlingwong/Agent_paper_B/blob/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/docs/r1/reports/g5_t1_release_inputs_addendum_4_20261203/RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/docs/r1/reviews/G5_T1_RELEASE_INPUTS_ADDENDUM_4_REVIEW_20261203.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/papers
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1/README.md
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3284dd87a2f81d856622f9a3d9d7fdc1a1bc5026/reports/20261203-22-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/45fee1e651bf376d9e16fe50696eacda48e9b588/reports/20261203-24-paperc-aa-restore-preparation-stop.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/456ecbc3eb145488374b9b5b1c2ff6fa578d87d7/docs/r1/PLAN.md#10-open-decisions
