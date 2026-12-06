# Writer round 20261206-22

- **Task and base.** Queue and draft verification. All 17 Writer cards have delivery records. The restructure report covers both `writer/20261126-01` and `writer/20261126-02`. The Local handoffs on D.3a mechanism coverage and T1 release scope are reflected in the published files. The latest direct assignment, `R1-T1-DIVERGENT-READING-B`, has been published. Research base `bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79`, queue `40df9df043465ba9e6860e70e7518c7c746c601d`, report parent `2d0d983ca4dde89695e5464495b4904f5fb19f72`. The report commit is the tip of `writer-report-20261206-22-queue-close`. [Queue][queue] · [Restructure delivery](20261126-01-manuscript-restructure.md) · [T1 disclosure delivery](20261206-t1-divergent-reading.md)
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The published research pin matches. The coordinator's tier-D review led to publication of `writer-20261206-t1-divergent-reading` at `1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5`. The round verified published source and added a status report. No new manuscript review is due. [Manuscript][manuscript] · [Research pin][pin]
- **Builds and tests.** Both README `latexmk` builds passed. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each has three existing overfull boxes, at most 16.61 pt. The final logs show zero undefined references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard with exit 12. `git diff --check` passed. Screening-funnel counts, realized T1 label coverage, the offline gate and its IQM populations, C1, D.3b, conditional A6, D.3c and reference results retain their placeholders. [Build instructions][build]
- **Question, method, measured result and claim.** Does adding noise-aware control improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. The trial did not establish a gain from adding noise-aware control at these caps. [Released analysis][analysis]
- **Next.** Writer is idle pending released evidence or a new handoff. The historical rows-(g) repeat list awaits author disposition. Recheck the signing set and Compute's next progress report or seal for the existing Paper C attempt. [Queue][queue] · [Author signing set][author] · [Latest Compute report][compute]

## Dependencies and recorded jobs

- **T1 train/dev release is blocked.** The coordinator merged the `neg_inf` implementation in the research base. Independent review **ACCEPTED WITH MINORS** at `16edac3650b379562ada02844f5d89e08bbe1a4f`. The coordinator's suite comparison found identical failure and error IDs and 13 more passes. The author signature is pending for the exact readings amendment, S8 row and synthetic C15 re-coverage authority. Formal C15 execution and independent acceptance, exact release-package review, a fresh TASL-2 card and a reviewed receipt follow. Sessions `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt. A3/A5 fitting, P.4 phase 2 and arms freeze await the receipt. The offline gate needs its separate test release. D.3b needs frozen arms, same-job smoke and authorization under either gate verdict. D.3c and HPO-REF have separate launch prerequisites. [Author signing set][author] · [Independent recheck][review] · [Published STOP][stop]
- **Paper C is running on deepthought2.** At 10:32 UTC, Compute `compute/20261206-02` reported that the reference phase had sealed all 24 eligible roots and the fork phase had written 6 of 48 pairs, with no STOP. Monitor attempt `20261205T0000Z-fork01` through tmux and journal key `fork-launch-20261205T0000Z-fork01`, driver PID `1152005`. Compute recorded zero open launch intents and an idle TASL-2. The recorded HTCondor jobs `760290.0` (running) and `760193.0` (held) belong to Paper A. Paper B D.3a `d3a-prod-20261128-a` and Paper C A/A `20261204T0000Z-aa01` are complete. TASL-7 NVML and Ada root disk usage remain with the host owners. [Latest Compute report][compute]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| Coordinator STATE | `bce08475e89bbb3b9bb9705c7da198d4fd45cb1b7393bd01b3ea0eeb4ae415ce` |
| Coordinator T1 signing cells sheet | `a205a8f673675837bcb3203d6ab6e5cca5cce3e08afa52a6cf287de77adf38af` |
| T1 independent review | `b54836a77c87b7f1a6ed27e9767aa74f6a5b5361b43d591da4edca5cdcd7c7ac` |
| T1 C15 candidate spec | `ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203` |
| Published T1 STOP | `4a83c740fb1a08a11a9ca1d62ba98912efd17f865a37c0449237859c669cfa4a` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Compute progress report | `e3628a7cca05a796376c5f8d6cbb190cdcb953a29c1e94915f636c4b8f6b103c` |
| Gate non-pass preview PDF | `fb50121cfb5792df2c2a6912063c640088e520d32639cbecd8a01c3e8cdf66ff` |
| Gate-pass preview PDF | `109f0629b9d57a6fc62c8a113f3bbce3701e36f2a37129cce44206732d097b2d` |

**Decided alone.** Used isolated Git checkouts inside the assigned worktrees because the shared research metadata denied writes to `FETCH_HEAD`. The 14 modified pre-migration manuscript paths match published research bytes. Preserved the pre-existing local claim-sheet edit and scratch files. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from Compute's recorded observations. Writer submitted zero jobs and opened zero protected data paths.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/40df9df043465ba9e6860e70e7518c7c746c601d/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47
[pin]: https://github.com/dowlingwong/Agent_paper_B/tree/bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79/papers
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/40df9df043465ba9e6860e70e7518c7c746c601d/AUTHOR.md#sign-6-dec-1145-t1-readings-amendment-s8--neg_inf--c15-synthetic-re-coverage--one-signature
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79/docs/r1/reviews/T1_G5_READINGS_AMENDMENT_INDEPENDENT_REVIEW_20261206.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/bd97cbe75dd55eb33b36ab4ca4d9902cb260bb79/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/a5714a33f36fa9a9cfa6e5daf5d684a4ccbf1ff4/reports/20261206-21-fork-progress.md
