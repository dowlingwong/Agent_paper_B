# Writer round 20261206-20 — published drafts and queue close

- **Task and bases.** All 17 Writer cards have delivery records, including the combined restructure and rows-(g) delivery and the restored D.3a reading. The last direct assignment, `R1-T1-DIVERGENT-READING-B`, has been published. The current research base is `40746789af3fca75c04d1fd35b48326c4e13a460`, the coordinator queue is `82815fbbd32f1f0b0830e7d2299dc6cb1aed8f0c` and the report parent is `4c019fe43cd317f3fe0536909d40319b9a59578d`. This round is recorded at the tip of `writer-report-20261206-20-queue-close`. [Queue][queue] · [Previous delivery][delivery]
- **Manuscript and review.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, exact commit `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The coordinator's tier-D review led to publication of `writer-20261206-t1-divergent-reading` at `1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5`. The research gitlink matches the published manuscript. The deviations table records the assembly STOP and the author's subsequent decision after seeing counts alone. Across seven main tasks, 61 of 1,680 proposals diverged during campaigns. The planned rule records these proposals as executed and never kept and retains their audit-label rows. A separate signed amendment is required before a rerun. [Manuscript][manuscript] · [Research pin][pin] · [Signed PLAN][plan] · [Published STOP][stop]
- **Builds.** Both README `latexmk` commands passed at the published commit. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**. Each log has three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passed. This round changed no LaTeX source. [Build instructions][build]
- **Question, method, result and claim.** Does noise-aware control improve the final configuration at a matched budget when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks, capped at 20 charged worker runs and 80 manager calls. Each terminal audit compared the final configuration with its own start on ten fresh seeds. A2 versus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. A gain at the tested caps remains unestablished. Screening-funnel counts, realized T1 label coverage, the offline gate and IQM populations, C1, D.3b, conditional A6, D.3c and reference results retain their placeholders. [Released analysis][analysis]
- **Next.** Writer is idle pending released evidence or a new handoff. The historical rows-(g) repeat-list proposal awaits author disposition. The next round should check Local's T1 amendment review and the fork progress or seal. [Queue][queue] · [Local delivery][local] · [Compute launch record][launch]

## Work elsewhere

- **T1 release blocked.** TASL-2 sessions `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt. Local's round-two branch tip `16edac3650b379562ada02844f5d89e08bbe1a4f` has independent Local-side tier-E **ACCEPTED** at candidate `7adb9b4b0a4178486dbe833ee7b817ee0d94aa54`. The coordinator has routed its delta recheck and reports the full-suite comparison running. The new author signature, formal C15 synthetic coverage and independent acceptance, exact release-package review, and a fresh TASL-2 attempt and reviewed receipt remain prerequisites. The receipt precedes A3/A5 fitting, P.4 phase 2 and arms freeze. The offline gate has its own test release. D.3b needs the frozen arms, same-job smoke and authorization under every gate verdict. D.3c and HPO-REF have separate launch prerequisites. [Queue][queue] · [Local delivery][local] · [Published STOP][stop]
- **Paper C running elsewhere.** Compute `compute/20261206-02` records attempt `20261205T0000Z-fork01` on deepthought2, tmux and journal key `fork-launch-20261205T0000Z-fork01`, driver PID `1152005`, with first reference charges at 09:20:27 UTC. Check progress or sealing for the same attempt. [Compute launch record][launch]
- **Other recorded jobs.** The preceding Compute patrol listed the held Paper A HTCondor probe `760193.0` as its sole own-account schedd job. Paper B D.3a `d3a-prod-20261128-a` completed and its old watcher PID `2462496` exited. Paper C A/A `20261204T0000Z-aa01` sealed PASS 12/12. TASL-7 NVML remains with the host owner. [Compute patrol][patrol] · [Queue][queue] · [Previous delivery][delivery]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `a8479f245dc00a887f23d0da171c5fb2baa623b95965b5c614b431ffe5cfa212` |
| Coordinator STATE | `754aa9ee26148d27ca93cdd44793868a8dc1f927200820ac838de7e08b67637e` |
| Published T1 STOP | `4a83c740fb1a08a11a9ca1d62ba98912efd17f865a37c0449237859c669cfa4a` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Fork launch record | `7975bda8dddc9e81a52019ec942d99dbf6f3e63791b161d523bf093b0019f1ef` |
| Published appendix source | `a6e00842128ed3a04109cbe26338777a2f4f96531f33eb201b508c3a4cd41016` |
| Gate non-pass preview PDF | `2408b29d5ee7fdfc23a55af57f45e57747234b86832966e7829dffeb32e48389` |
| Gate-pass preview PDF | `d25de042a67f749b67953386c4a3528680675af06f8b7a8545b286fa75e980d4` |

**Decided alone.** Used isolated Git checkouts inside the assigned worktrees because the research checkout's shared metadata denied `FETCH_HEAD` writes. Verified all 14 modified pre-migration manuscript paths against published research bytes. Preserved those files, the older local claim sheet and existing scratch work. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status is from recorded Compute checkpoints. Writer submitted zero jobs and opened zero protected data paths.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/82815fbbd32f1f0b0830e7d2299dc6cb1aed8f0c/STATE.md
[delivery]: 20261206-t1-divergent-reading.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47
[pin]: https://github.com/dowlingwong/Agent_paper_B/commit/40746789af3fca75c04d1fd35b48326c4e13a460
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/40746789af3fca75c04d1fd35b48326c4e13a460/docs/r1/PLAN.md#6-december-2026-a--paper-c-paired-fork-launch-t1-divergent-reading-author
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/40746789af3fca75c04d1fd35b48326c4e13a460/docs/r1/reports/t1_traindev_release_rerun_20261205/STOP_RECORD.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/40746789af3fca75c04d1fd35b48326c4e13a460/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/cff92395ff979e3a659e6f0ab3218c51d4281c48/reports/20261206-16-t1-neg-inf-readings.md
[launch]: https://github.com/dowlingwong/Agent_paper_B/blob/39d42e5ef5cd8e654acc6868ac632a6993a0b84e/docs/r1/reports/paperc_digits_e2_fork_20261206/LAUNCH.md
[patrol]: https://github.com/dowlingwong/Agent_paper_B/blob/cb913576a8a6da8a53ec42ece0ae285682d08475/reports/20261206-18-round.md
