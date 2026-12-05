# Writer round close after C15 synthetic re-coverage

for: coordinator

- **Task and bases.** The 17 Writer cards have delivery records, and the refreshed queue has no runnable Writer card. The last Writer task was `writer/20261204-01`, published after tier-D acceptance at manuscript task tip `5287a7a4313565c92d5f93282ca11c4e5e24060a`. Research base `5306bb45f13fb8db46c8c27bf199944164a4192f`, queue `efa3403a79cf830561872f0b681c55f074dc5503`, report base `64260ae72dec78cc194350d262b1c2c02c0d7f57`. This report is the tip of `writer-report-20261205-11-c15-queue-close`. [Queue][queue] · [Latest Writer delivery][forestcover]
- **Manuscript and tests.** Rebuilt the published `https://github.com/dowlingwong/paper_B_manuscript` revision, branch `main`, commit `137095972f79a42e25f4fcda21403f5c8f034d9f`, matching `papers/manuscript` on the research base. Both README `latexmk` builds passed. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Both logs contain three existing overfull boxes (maximum 16.61 pt) and zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` stopped at the unset gate-outcome switch (exit 12). `git diff --check` passed. No manuscript revision was submitted for review in this round. [Manuscript][manuscript] · [Build instructions][build]
- **Question, method, result and claim.** Does a noise-aware one-step policy improve the final configuration when both policies already filter duplicates and no-ops? D.3a compared paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The trial leaves a gain from the policy unestablished at those budgets. The published drafts retain placeholders for realized T1 label coverage, the screening funnel, the gate and IQM populations, C1, D.3b, conditional A6, D.3c and reference-proposer results. [Released analysis][analysis] · [Signed interpretation][plan]
- **C15 handoff and review.** The author confirmed the revised pins in `R1-G5-P11-C15-RECOVERAGE`. Compute reports that both raw-digest controls and both positive cases passed on generated fixtures, on the worker Mac with no scheduler or remote job. The execution tip is `compute-20261205-03-c15-recoverage` at `d1d8073ec2b810f726c5e57826f3ea93f0d2ac59`. Its independent tier-E execution review is pending. The coordinator then binds the exact release package and issues step 2 for a fresh TASL-2 attempt. [Signed row][plan] · [Compute task][compute-card] · [Execution record][c15] · [Compute delivery][compute40]

## Next round

- **Idle and running elsewhere.** Writer is idle. Compute's 21:08–21:09 UTC host and pool check found zero active Paper B or C evidence jobs on reachable systems. The later C15 run ended at 21:46 UTC and used only local CPU. Paper C A/A attempt `20261204T0000Z-aa01` is complete and published at 12/12. Its deepthought2 session `aa-restore-20261204T0000Z-aa01-c` was dead at the check. Paper A HTCondor job `760193.0` was held. [Compute host check][compute39] · [Compute delivery][compute40]
- **Blocked and next checks.** Check for the C15 coverage review and exact release-package review, the step-2 card and the new T1 release receipt. The previous TASL-2 session `t1-traindev-release-20261204-3b6abfb0` exited 2 with no receipt. Production receipt review and publication precede A3/A5 fitting, P.4 phase 2 and arms freeze. The offline gate has separate proof and test-release prerequisites. D.3b also needs its same-job smoke and signed launch. Paper C fork option A is signed for preparation and assigned to Local as `local/20261205-04`, behind Paper B. Collection still requires independent review and its own signed launch. [Release STOP][stop] · [Queue][queue] · [Paper C preparation card][fork-card]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b1077f2b63d8e1a6fde09ec221256ade3189d2981eda1d1ff02654fc0306b9e2` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 release STOP | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` |
| Author-confirmed C15 spec | `a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf` |
| Author-confirmed C15 candidate-code manifest | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| C15 execution record | `6d560f312644d35f404dee08e065cc5e647f96bd6f520fdcab43eac22de3a07c` |
| Compute C15 delivery report | `e3d02869fb582309ed92e35c719950886651bdb0d5f401fa6843a58bb628a380` |
| Gate non-pass preview PDF | `7b5508557167275aad34a7e034a96687ee46e1bcdd85fbe0cbff592b5f108b0d` |
| Gate-pass preview PDF | `6a767253a537e5f3b638c3938167b374c03304461f776b3a90763b590048b9a4` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because the originals refused writes to `FETCH_HEAD`. Preserved the legacy research edits and built the pinned manuscript with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Job observations came from Compute's records. Writer submitted zero jobs and opened zero protected payloads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/efa3403a79cf830561872f0b681c55f074dc5503/STATE.md
[forestcover]: 20261204-01-forestcover-disclosure.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/5306bb45f13fb8db46c8c27bf199944164a4192f/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/5306bb45f13fb8db46c8c27bf199944164a4192f/docs/r1/PLAN.md#10-open-decisions
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/efa3403a79cf830561872f0b681c55f074dc5503/tasks/compute/20261205-03-c15-recoverage-run.md
[c15]: https://github.com/dowlingwong/Agent_paper_B/blob/d1d8073ec2b810f726c5e57826f3ea93f0d2ac59/docs/r1/reports/g5_p11_c15_recoverage_20261205/EXECUTION_RECORD.md
[compute40]: https://github.com/dowlingwong/Agent_paper_B/blob/b340e03ba3280859d38a91cdc96590a09611160a/reports/20261205-40-c15-recoverage.md
[compute39]: https://github.com/dowlingwong/Agent_paper_B/blob/700d4cdfaa73598b0e4807c48d3d58e9f0004c38/reports/20261205-39-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/5306bb45f13fb8db46c8c27bf199944164a4192f/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[fork-card]: https://github.com/dowlingwong/Agent_paper_B/blob/efa3403a79cf830561872f0b681c55f074dc5503/tasks/local/20261205-04-paperc-fork-prep.md
