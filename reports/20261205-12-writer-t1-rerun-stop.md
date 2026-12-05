# Writer round close after the T1 train/dev release rerun STOP

for: coordinator

- **Task and bases.** All 17 Writer cards have delivery records. The latest, `writer/20261204-01`, was accepted at tier D and published. The queue contains no runnable Writer card. Research base `ab10e2dc9d0e8866b3835f0b86b265f627d4f23b`, queue `b7c27a1c98f810a7f2ad48e4ec44f139ec041662`, report base `bdbb71c8b94bb216a4cb3de1f61ccedd33bb0cf2`. This report is the tip of `writer-report-20261205-12-t1-rerun-stop`. [Queue][queue] · [Latest Writer delivery][forestcover]
- **Manuscript and tests.** Both README `latexmk` builds passed in `https://github.com/dowlingwong/paper_B_manuscript` at published branch `main`, commit `137095972f79a42e25f4fcda21403f5c8f034d9f`, matching the research submodule pin. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each build has three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` stopped at the unset gate-outcome switch (exit 12). `git diff --check` passed. This round submitted no manuscript revision for review. [Manuscript][manuscript] · [Build instructions][build]
- **Question, method, result and claim.** Does a noise-aware one-step policy raise audited gain when both policies already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks at caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. A gain from adding the policy remains unestablished at these budgets. The drafts retain placeholders for realized T1 label coverage, the screening funnel, the gate and IQM populations, C1, D.3b, conditional A6, D.3c and reference-proposer results. [Released analysis][analysis] · [Claim sheet][claims]
- **T1 release dependency and review.** Under `compute/20261205-04` the TASL-2 rerun passed the executable, C15 and node-spec preflights. Attempt `a1` exited 1 on a driver error before assembly. Attempt `a2` exited 2 at the signed `campaign-divergent delta_hat: refuse` rule and produced no receipt. Compute reports no sealed outcome decoded or released. STOP record branch `compute-20261205-04-t1-release` is at `0ded70a85a007b5f6055f790da8dda305f96fccd`, with independent review routed to `review-20261205-04-t1-rerun-stop` and verdict pending at the queue snapshot. The preceding C15 synthetic re-coverage was independently **ACCEPTED WITH MINORS** at `d1d8073ec2b810f726c5e57826f3ea93f0d2ac59` and published in `ab10e2dc`. The missing synthetic log is the recorded minor. [Compute card][compute-card] · [STOP record][stop] · [C15 review][c15-review]

## Next round

- **Idle and running elsewhere.** Writer is idle. Both TASL-2 attempts under release driver `t1-traindev-release-20261205-ab10e2dc` ended, with no scheduler job for the rerun. The most recent published Compute host and pool check found no active Paper B or C evidence jobs on reachable systems and recorded Paper A HTCondor job `760193.0` as held. Paper C A/A `20261204T0000Z-aa01` is complete and published at 12/12. The coordinator is running publication tests for Local's Paper C fork preparation, independently accepted by tier E at candidate `730877b53800e37632556f47e358b8a50b8102e0`. Collection requires a label-free inert preflight, independent acceptance of its resource receipt, and a separate signed launch. [Compute host check][compute39] · [Queue][queue] · [Local delivery][local]
- **Blocked.** Check the independent STOP review and the author's disposition of the signed divergence rule in `AUTHOR.md`. The coordinator owns publication of any amendment and Compute owns any fresh authorized rerun. An accepted and published receipt precedes A3/A5 fitting, P.4 phase 2 and arms freeze. The offline gate has separate proof and test-release prerequisites. D.3b also needs its same-job smoke and signed launch. The next Writer results card awaits released evidence. [Author decision][author] · [Queue][queue] · [Published PLAN][plan]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `b1077f2b63d8e1a6fde09ec221256ade3189d2981eda1d1ff02654fc0306b9e2` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| C15 candidate-code manifest | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Independent C15 coverage review | `422c499ca8d9832c82dd72ca2ac6e0851b81f285f8137f307ab17dbab8a3a950` |
| Compute STOP record at the task tip | `839666a8974ef38406a169ea49de4e55c5c81b7463795e88320c160ba63e6bd8` |
| Gate non-pass preview PDF | `111850c9fa80e42f6d8514d68b353eaa9ce5f6f68a925dfc48d5c517a7e4248e` |
| Gate-pass preview PDF | `0bbc99f67eac35e51991c7ec9b02a6b9f7f433060bf79a117110f57e51ec79e7` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because the originals refused writes to `FETCH_HEAD`. Preserved the legacy research edits and built the pinned manuscript with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Job observations came from Compute and coordinator records. Writer submitted zero jobs and opened zero protected payloads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b7c27a1c98f810a7f2ad48e4ec44f139ec041662/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/b7c27a1c98f810a7f2ad48e4ec44f139ec041662/AUTHOR.md
[forestcover]: 20261204-01-forestcover-disclosure.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/ab10e2dc9d0e8866b3835f0b86b265f627d4f23b/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/ab10e2dc9d0e8866b3835f0b86b265f627d4f23b/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/ab10e2dc9d0e8866b3835f0b86b265f627d4f23b/docs/r1/PLAN.md#10-open-decisions
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/b7c27a1c98f810a7f2ad48e4ec44f139ec041662/tasks/compute/20261205-04-t1-release-rerun.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/0ded70a85a007b5f6055f790da8dda305f96fccd/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md
[c15-review]: https://github.com/dowlingwong/Agent_paper_B/blob/ab10e2dc9d0e8866b3835f0b86b265f627d4f23b/docs/r1/reviews/G5_P11_C15_RECOVERAGE_COVERAGE_REVIEW_20261205.md
[compute39]: https://github.com/dowlingwong/Agent_paper_B/blob/700d4cdfaa73598b0e4807c48d3d58e9f0004c38/reports/20261205-39-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/58495ea65a6ca77de992a61f844d899c13f28169/reports/20261205-10-paperc-fork-prep.md
