# Writer round 20261206-25

- **Task and base.** Queue and draft verification at research `main` `4921c787093b15c7d71f7942d995aeb95ee0f083`, coordinator `eeffbe50fc01d586a301bc9f57a52c2e0e583bb8`, and report parent `dc20374d06b16e0a149edab9c0a3ff94d26d59bf`. All 17 Writer cards have delivery records. The combined restructure report covers `writer/20261126-02` as its card directs. There is no ready Writer card or handoff. This report commit is the tip of `writer-report-20261206-25-queue-close`. [Queue][queue] · [Combined delivery](20261126-01-manuscript-restructure.md)
- **Manuscript and review.** `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`, matches the research pin. The published manuscript incorporates the coordinator's tier-D accepted divergence disclosure from `writer-20261206-t1-divergent-reading` at `1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5`. This round verifies the published revision and files a status report. [Manuscript][manuscript] · [Disclosure delivery](20261206-t1-divergent-reading.md)
- **Tests.** Both README `latexmk` builds passed. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**. Each final log has three existing overfull boxes (maximum 16.61 pt), with no undefined references or citations, multiply defined labels, or oversized floats. `FinalPaper` stopped at the unset gate-outcome guard (exit 12). `git diff --check` passed. Screening counts, realized T1 label coverage, the offline gate and its IQM populations, C1, D.3b, conditional A6, D.3c, and reference results retain their placeholders. [Build instructions][build]
- **Question, method, result and claim.** Does noise-aware control improve the audited final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. Each terminal audit compared a final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units (unadjusted 95% t interval [−0.167, +0.101]). Holm rejected zero of the eight declared contrasts. A gain from adding noise-aware control at these caps remains unestablished. [Released analysis][analysis]
- **Next.** Writer is idle pending released evidence or a new handoff. The historical rows-(g) repeat list awaits author disposition. Recheck the C15 coverage review and the T1 production release package, the Qwen4 development cards, and the independent review of the completed Paper C fork. [Queue][queue] · [Prior round](20261206-24-writer-queue-close.md)

## Dependencies and recorded jobs

- **T1 release remains blocked.** The author signed `R1-G5-S8-READINGS-AMENDMENT` and `R1-G5-P11-C15-NEG-INF`. Compute has `compute/20261206-06` for the CPU-only synthetic coverage, with no published job ID or task-branch tip at this snapshot. Independent coverage acceptance, exact release-package review, a fresh TASL-2 assignment and a reviewed train/dev receipt follow. Old attempts `t1-traindev-release-20261205-ab10e2dc` and `t1-traindev-release-20261205-ab10e2dc-a2` ended without a receipt. A3/A5 fitting, P.4 phase 2 and arms freeze await the receipt. The gate waits for its own test release. D.3b needs frozen arms, same-job smoke and authorization under either gate verdict. D.3c and HPO-REF have separate launch prerequisites. [Signed PLAN][plan] · [C15 card][c15]
- **Qwen4 development work is with Local and Compute.** Local Exp1 protocol branch `local-20261206-04-qwen4-exp1-protocol` was at `19cd72b45d21038c8a2a4b3ba0df420b50ed4d0e`. Compute has acknowledged `compute/20261206-03..05`. Check Compute for the Exp1 serving/inference job ID or log path. Exp2 training needs the Exp1 teacher predictions and the Local student package. Exp3 campaigns need the accepted CIFAR-10 paired spec. The latest Compute report on `coord/compute` predates the new cards and recorded zero own-account HTCondor jobs, with `760193.0` gone. [Local protocol branch][exp1] · [Queue][queue] · [Compute patrol][compute]
- **Paper C fork completed.** Compute reported attempt `20261205T0000Z-fork01` on deepthought2 complete at 24/24 fork points and 48/48 pairs, on `compute-20261206-02-fork-result` at `3b9f8f1b5d031fb7d050836fa07306e22e034482`. The driver (PID `1152005`) exited, the `fork-launch-20261205T0000Z-fork01` tmux session closed, the lease was released, and the journal has no open intent. Coordinator routed the independent tier-E review. The previous D.3a (`d3a-prod-20261128-a`) and Paper C A/A (`20261204T0000Z-aa01`) attempts are complete. [Fork completion record][fork] · [Queue][queue]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `55ab1d619e821372a89da3b8956286cb5b1c2e903c4ab8297e505af1a83c831c` |
| Coordinator STATE | `1e1d2372b064cb6890afa29d32c4bd5385df5d121b9d9cacc166270c156a4453` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Authorized C15 synthetic spec | `ecdbd94d6df69acbf9a165df432de48e3e0dbf9da62669140e867db0aabbd203` |
| Published D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Fork completion report | `5e7e467fdc4138e53650d72057e245558d1eb0fcadc2b299ed8cc480a9db822b` |
| Gate non-pass preview PDF | `7738b1446a4b92f77ffa1af4edd3f4a3aa578e58bf3f823f49fafda8ea95b594` |
| Gate-pass preview PDF | `3cdf779fa2d5ef915f94f784f46ff4c153c5ff65e5f0e5ca9757e5ece83529c1` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because shared Git metadata denied `FETCH_HEAD` writes. Preserved the existing research edits and scratch files. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from recorded worker and coordinator observations. Writer submitted zero jobs and opened zero protected data paths.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/eeffbe50fc01d586a301bc9f57a52c2e0e583bb8/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/4921c787093b15c7d71f7942d995aeb95ee0f083/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/4921c787093b15c7d71f7942d995aeb95ee0f083/docs/r1/PLAN.md#6-december-2026-b--t1-readings-amendment-s8--neg_inf-and-c15-synthetic-re-coverage-author
[c15]: https://github.com/dowlingwong/Agent_paper_B/blob/eeffbe50fc01d586a301bc9f57a52c2e0e583bb8/tasks/compute/20261206-06-c15-neg-inf-run.md
[exp1]: https://github.com/dowlingwong/Agent_paper_B/commit/19cd72b45d21038c8a2a4b3ba0df420b50ed4d0e
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2918aa2a4ecbd8db6b92d00b3c50ce0f8e6b5b6b/reports/20261206-23-fork-progress.md
[fork]: https://github.com/dowlingwong/Agent_paper_B/blob/3b9f8f1b5d031fb7d050836fa07306e22e034482/docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md
