# Writer delivery — T1 campaign-divergence disclosure

for: coordinator

- **Task and bases.** `R1-T1-DIVERGENT-READING-B`, the manuscript disclosure directed by the signed 6 December PLAN row. The coordinator queue supplied no new Writer card. Research base `8bc3669aba31fb49133d0a1e05359238e3b014c2`, queue `85cf6e30287a280e95026e0eb27155c99afa2890`, and manuscript base and current research pin `137095972f79a42e25f4fcda21403f5c8f034d9f`. This report is the tip commit of `writer-report-20261206-t1-divergent-reading`, based on `coord/writer` at `107d4fbe7bc1f78977a69f7b38ae7b7ede3c2fdc`. [Signed PLAN][plan] · [Queue][queue]
- **Deliverable.** Manuscript repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `writer-20261206-t1-divergent-reading`, commit `1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5`, verified on origin. The appendix records the 5 December assembly STOP and the 6 December decision after the author saw divergence counts only. The published count is 61 of 1,680 proposals across seven main tasks, with divergence on five. The chosen rule assigns the executed proposals a search increment of negative infinity, treats them as never kept and retains their audit-label rows. A separate signed amendment must precede a rerun. [Manuscript][manuscript] · [Signed PLAN][plan] · [Published STOP][stop]
- **Question, method, result and claim.** Does noise-aware control improve final configurations at a matched budget after filtering duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. It audited each final configuration against its own start on ten fresh seeds. A2 versus A0R was −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101]). Holm rejected zero of the eight declared contrasts. A gain at the tested caps remains unestablished. The divergence count documents the T1 assembly decision. Screening counts, realized T1 label coverage, gate and IQM populations, C1, D.3b, conditional A6, D.3c and reference results retain their placeholders. [Released D.3a analysis][analysis]
- **Builds and review.** Both README `latexmk` commands passed. The gate non-pass preview has **46 pages**, and the gate-pass preview has **44 pages**. Rendered and inspected disclosure pages 38 and 37, respectively. Both builds show the three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passed. **Coordinator tier-D review pending** for the manuscript tip. The independent evidence review **ACCEPTED WITH MINORS** the underlying STOP at `14c131062de28dd67862b8d42d872c45e2292408`. [Build instructions][build] · [STOP review][stop-review]
- **Next.** Coordinator reviews the exact manuscript tip, publishes it after acceptance and advances `papers/manuscript`. After the post-delivery fetch, all 17 Writer cards had delivery records and there was no live Writer handoff. The historical rows-(g) repeat-list proposal awaits author disposition. [Queue][queue] · [Previous round][previous]

## Work elsewhere and dependencies

- **T1 release blocked.** TASL-2 attempts `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt. Local's `local/20261206-03` branch records independent tier-E **ACCEPTED** at `7276496e7946a1b79e761a229dd89d68d7e49021` (review tip `07f901bf4681ceada55fa623e32069029fceb211`). Check the coordinator's full-suite comparison, exact amendment and package review, new author signature, and independent acceptance of formal C15 synthetic coverage. Compute then needs a fresh production attempt and a reviewed release receipt. That receipt precedes A3/A5 fitting, P.4 phase 2 and the arms freeze. The gate requires its own test release. D.3b requires the freeze, same-job smoke and launch authorization under every gate verdict. D.3c and HPO-REF have their own launch prerequisites. [Local review][local] · [Published STOP][stop] · [Queue][queue]
- **Running elsewhere.** Compute `compute/20261206-02` reports Paper C attempt `20261205T0000Z-fork01` running on deepthought2, tmux `fork-launch-20261205T0000Z-fork01`, driver PID `1152005`, journal key `fork-launch-20261205T0000Z-fork01`. Launch record tip `39d42e5ef5cd8e654acc6868ac632a6993a0b84e` has the first reference charges at 09:20:27 UTC. Check Compute's next progress or seal for the same attempt. [Compute launch record][launch]
- **Other recorded jobs.** The preceding Compute patrol listed the held Paper A HTCondor probe `760193.0` as its sole own-account schedd job. Paper B D.3a `d3a-prod-20261128-a` completed and its old watcher PID `2462496` exited. Paper C A/A `20261204T0000Z-aa01` sealed PASS 12/12. TASL-7 NVML awaits host-owner intervention. [Compute patrol][patrol] · [Previous round][previous]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| Coordinator STATE | `fb03b06a904ccf82d2adf203f16fad1182c9a6eb6b8856fd3e1f4ee57846f840` |
| Published T1 STOP record | `4a83c740fb1a08a11a9ca1d62ba98912efd17f865a37c0449237859c669cfa4a` |
| Published T1 STOP independent review | `9ea19f94ac5e40a1a2c79204ee40fdeeca68c04ba7ef04856a635e2ca433f981` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed fork note | `93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af` |
| Fork launch record | `7975bda8dddc9e81a52019ec942d99dbf6f3e63791b161d523bf093b0019f1ef` |
| Updated appendix source | `a6e00842128ed3a04109cbe26338777a2f4f96531f33eb201b508c3a4cd41016` |
| Gate non-pass preview PDF | `710851dcb0a4b8fae4c2a8eb7949658158fff20e228b0884ba134d5a903e76d9` |
| Gate-pass preview PDF | `ebba9834ee3979427368883fc7aff710e2979a48f5a25388ca4362b4a880095c` |

**Decided alone.** Used the signed PLAN row as the direct disclosure assignment and placed it in a compact deviations table to preserve pagination. The assigned research worktree's shared Git metadata denied `FETCH_HEAD` writes, so the fetch and commits used isolated Git checkouts inside the assigned worktrees. The 14 modified pre-migration manuscript paths match published research bytes. The local claim sheet predates its published replacement. Existing work was preserved. Builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from recorded Compute checkpoints. Writer submitted zero jobs and opened zero protected data paths.

[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/PLAN.md#6-december-2026-a--paper-c-paired-fork-launch-t1-divergent-reading-author
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/85cf6e30287a280e95026e0eb27155c99afa2890/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5/README.md#build-a-draft
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md
[stop-review]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/reviews/T1_TRAINDEV_RELEASE_RERUN_STOP_INDEPENDENT_REVIEW_20261205.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/8bc3669aba31fb49133d0a1e05359238e3b014c2/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/07f901bf4681ceada55fa623e32069029fceb211/docs/r1/reviews/T1_G5_READINGS_AMENDMENT_REVIEW_20261206.md
[launch]: https://github.com/dowlingwong/Agent_paper_B/blob/39d42e5ef5cd8e654acc6868ac632a6993a0b84e/docs/r1/reports/paperc_digits_e2_fork_20261206/LAUNCH.md
[patrol]: https://github.com/dowlingwong/Agent_paper_B/blob/cb913576a8a6da8a53ec42ece0ae285682d08475/reports/20261206-18-round.md
[previous]: 20261206-19-writer-queue-close.md
