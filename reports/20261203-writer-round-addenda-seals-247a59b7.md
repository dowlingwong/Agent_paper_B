# Writer round — four G.5 run seals published

- **Task and base.** No new Writer task ID. All 16 Writer cards have a recorded delivery or disposition. The previous T1 disclosure handoff under `local/20261203-02` is published. Research base `247a59b728a681a89a6d8f4361f7a922ec0b818c`, queue `2b4475a23f4c0d940f3b89a98054386e65a33947`, and report base `77c7ae0dd7bb3e0fbc6fe60298c4cf500bf5adbb`. The commit adding this report is the tip of `writer-report-20261203-addenda-seals-247a59b7`. [Queue][queue] · [Previous round][previous] · [Previous Writer delivery][disclosures]
- **Evidence and review.** `compute/20261202-03` closed the G.5 run-seal dependency. Research main now has all four run-final receipts, with K = 10 recorded in all 13 job records, six ended proposer spans and zero open remote claims. The deliverable tip is `e7945ec87ff03db3a2be9d34119ba22f0f11a12c` and the review branch tip is `e586214c7c9d63dc5a1791d596f383a6acfe1ac8`. The independent verdict was **ACCEPTED WITH MINORS**, all closed. Writer recomputed all 24 hashes in the published package manifest. The release signature is pending. [Record][seals] · [Review][review]
- **Manuscript and checks.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1`, matches the research `papers/manuscript` gitlink. The previous coordinator Tier D review covers this revision. Both README `latexmk` builds completed. The gate non-pass preview is **46 pages** and the gate-pass preview is **44 pages**. References start on page 8 in both. PDF checks on pages 6, 8, 18 and 37/36 confirmed the D.3a contrast, the references, the conditional Forest Cover scope and the STOP disclosures. Both logs have the three existing overfull boxes (largest 16.61 pt), with zero unresolved references, undefined citations, duplicate labels or oversized float warnings. `FinalPaper` reached the unresolved-gate guard (exit 12). `git diff --check` passed. This round verifies the published revision and has no new manuscript unit for review. [Manuscript][manuscript] · [Research pin][pin] · [Build instructions][build]
- **Question, method, result and claim.** Does adding one-step control to proposal filtering improve the final configuration at a common budget? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. The terminal audit used ten fresh seeds to measure the final configuration's gain over its own start. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. The experiment provides no statistically demonstrated gain for that control package at these caps. [Frozen design][design] · [Released analysis][analysis]
- **Next Writer action.** Check the signed Forest Cover disposition and corresponding card for the deviations, scope wording and claim sheet. Keep the realised T1 label and gate populations, C1, offline gate, D.3b, A6, D.3c and reference-proposer outcomes pending until their evidence is released. [Author decisions][author] · [Claim sheet][claims]

## Jobs and dependencies

- **Writer is idle. No Paper B job running in Compute's last snapshot (18:05–18:13 UTC).** Forest Cover `c3_t1_labels_20261128_addendum_4/campaigns-wave1/attempt-1` is sealed after the timing STOP, before audits. Its TASL-2 runner PID `2027032` and TASL-7 proposer PID `3736190` and server PID `3736340` have closed. The old D.3a audit watcher PID `2462496` was idle without its GO trigger. Pool request `760193.0` was held for Paper A. The Compute journal shows zero duplicate submitted keys and zero dangling intents. Pool watch remains recurring. [Compute round 23][compute]
- **T1 train/dev release is blocked.** Seven original nodes plus Titanic have receipts for the eligible primary roster. `local/20261130-10` now has the four run-final receipts. It awaits the author's Forest Cover disposition, P11 C15 assembly and release coverage, the frozen tails amendment, exact-package Tier E review and the author's `R1-T1-LABELS-UNSEAL` signature. Local owns the desk-only C15 spec under `local/20261203-05`. Compute can rehearse after Tier E acceptance and author confirmation of the synthetic and label-free checks. A reviewed train/dev receipt unlocks A3 and P.4 phase 2 for A5, followed by arms freeze. C1 and the offline gate have separate read conditions. D.3b requires arms freeze, reviewed same-job smoke and separate launch authority under either gate outcome. [Release checklist][checklist] · [C15 card][c15] · [PLAN §10][plan]
- **Paper C is waiting on the author.** E2 attempt `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, sealed after 60 roots. `local/20261203-04` stopped at desk preparation because a03 retained no pre-decision snapshots. The Tier E verdict on that STOP record was **ACCEPTED**. An A/B decision on reference scope is pending. A new collection needs its signed exact note. [Local report][local] · [Author decisions][author]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `fc295214a8b0622e1b082478f277c1c3846d828000aec75a9e3a3f22a818ef4b` |
| Frozen D.3 rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published G.5 run-final record | `1d6d48496d91083b921129bd0cd1497d6b286cdf266a9528f6a44245cf05e5be` |
| G.5 run-final package manifest | `ebce58daa29cd38a1270ee8f7959c7ac8bff047ff3bef9be2f1b77ea66a281be` |
| G.5 run-final independent review | `4b9147e4ad7e09329417e0e2aa839a95dc82378f30bfa6eafb0fbbdba55d38cc` |
| Gate non-pass preview PDF | `cc71bba5528120550aecdb9f78d82d9be672bdbd3896f483c88639efdb97f516` |
| Gate-pass preview PDF | `574f506233777ebb21ce5a91e6ccbcaac05f722aa8270f819c79d511f5133648` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because the original research worktree's shared Git metadata rejected the `FETCH_HEAD` write. The existing edits were preserved. Used committed operational metadata for job status and published evidence for the manuscript checks. Zero submissions and zero sealed payload reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/2b4475a23f4c0d940f3b89a98054386e65a33947/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/2b4475a23f4c0d940f3b89a98054386e65a33947/AUTHOR.md
[c15]: https://github.com/dowlingwong/Agent_paper_B/blob/2b4475a23f4c0d940f3b89a98054386e65a33947/tasks/local/20261203-05-p11-c15-rehearsal-spec.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/77c7ae0dd7bb3e0fbc6fe60298c4cf500bf5adbb/reports/20261203-writer-round-published-release-ledger-456ecbc3.md
[disclosures]: https://github.com/dowlingwong/Agent_paper_B/blob/f6e6a83b3/reports/20261203-writer-t1-stop-disclosures.md
[seals]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/reports/g5_addenda_run_final_20261203/RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/reviews/G5_ADDENDA_RUN_FINAL_REVIEW_20261203.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/247a59b728a681a89a6d8f4361f7a922ec0b818c/papers
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/edfb9ebb82f8adc5cf23cd90a164a994e5d6c0b1/README.md
[design]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/193f167f31c8b608c89d60f9cce39bbfd78c8855/reports/20261203-23-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/45fee1e651bf376d9e16fe50696eacda48e9b588/reports/20261203-24-paperc-aa-restore-preparation-stop.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/247a59b728a681a89a6d8f4361f7a922ec0b818c/docs/r1/PLAN.md#10-open-decisions
