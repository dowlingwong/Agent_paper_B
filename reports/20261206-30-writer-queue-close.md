# Writer round 20261206-30

- **Task and bases.** Rechecked `writer/20261206-02` from published research `6631a0b3808ebc65b7f5fceadb99e031232fe122`, coordinator queue `226b516080210c3b2c2e7a158640fe4ffe2fa493` and Writer report parent `ce4112f97c944c669bcdeaa027440a27ce55bf57`. All 18 Writer cards have delivery records, including the combined delivery for `writer/20261126-02`. This report is the tip of `writer-report-20261206-30-queue-close`. [Queue][queue] · [Task delivery](20261206-02-t1-release-done.md)
- **Deliverables and review.** In [paper_B_manuscript][manuscript], branch `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`, based on `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The submitted tip awaits coordinator tier-D review. Manuscript `main` and the research pin both point to the base. In Agent_paper_B, the claim-sheet branch `writer-20261206-02-t1-release-done` at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` passed the coordinator's tier-D check and was merged at `6631a0b3`. [Manuscript tip][manuscript-tip] · [Published claim sheet][sheet]
- **Evidence.** Does adding noise-aware control improve the audited final configuration when both controllers filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks, capped at 20 charged worker runs and 80 manager calls. Each terminal audit compared the final and starting configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. These campaigns did not establish a gain from adding noise-aware control at the tested caps. The separate T1 train/dev release opened 703 label rows under the signed `neg_inf` rule (487 train, 216 dev). Test labels remain sealed and the release contained zero evaluation rows. [D.3a analysis][analysis] · [T1 receipt][receipt] · [Receipt review][review]
- **Checks.** At the submitted manuscript tip, both README `latexmk` builds exited 0. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**. Each final draft log has three existing overfull boxes (maximum 16.61 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` stopped at the unset gate-outcome guard (exit 12). The manuscript diff passed `git diff --check`. All seven published T1 receipt-manifest hashes matched. [Build instructions][build] · [Receipt manifest][manifest]
- **Next.** Writer is idle pending coordinator review of the submitted manuscript or a new handoff. On acceptance, the coordinator publishes the manuscript and advances `papers/manuscript`. Per-node T1 collection and audit budgets, screening counts, frozen-arm development results, the offline gate and its IQM populations, C1, D.3b, conditional A6, D.3c and reference results retain placeholders.

## Dependencies and recorded jobs

- **T1 release complete.** TASL-2 attempt and tmux ID `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, exited 0. The receipt was accepted with minors at `e0d49ad8ca029195780b23db644922c6f65b9ca5`, and its addendum is published. Local owns the ledger and readiness sheet (`local/20261206-10`) after Qwen4 scoring. Check reviewed A3/A5 fitting and P.4 phase 2 before arms freeze. The gate needs explicit test release and the authorized read. D.3b needs frozen arms, same-job smoke and launch authorization under either gate verdict. D.3c and HPO-REF have separate launch prerequisites. [Receipt review][review] · [Local card][ledger]
- **Qwen4 Exp 1 and Kev Exp 2 scoring complete.** The independent review returned **NOT ACCEPTED** at `2fe01d530c3d5d1168801f815e5c72860982d874`. Compute corrected the sign reading and reported start overlap at `b2842f64f61f6e7f332ca6260e2e4b6401b6a95b`. Check the remaining `compute/20261206-08` items, including the run/keep diagnostic, and the independent delta review before Local uses the development readout. [Compute card][scoring-card] · [Compute correction][scoring]
- **Qwen4 Exp 3 stopped.** Ada attempt `qwen4_35b_a3b-33110101-a1` stopped before the first baseline or proposer call. Compute stopped both proposer servers and recorded the STOP at `b2a7c1face4b4ac09da6a11ceb62873b34a26b9d`. Compute and the coordinator need an approved, reviewed harness fix and new pin before a fresh preflight. The C15 MINOR-1 follow-up separately awaits the original synthetic log or the author's disposition. [Compute STOP and checkpoint][compute]
- **Other lanes.** D.3a `d3a-prod-20261128-a`, Paper C A/A `20261204T0000Z-aa01` and paired fork `20261205T0000Z-fork01` are complete. Compute reports no jobs running in these lanes or the Qwen4 lane. The last recorded account-only HTCondor check found zero jobs and `760193.0` gone. TASL-7 NVML remains with the host owner. [Compute checkpoint][compute] · [Previous round](20261206-29-writer-queue-close.md)

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `b65e1467780a53db8ec033990c0c7265d8af4f58370c659692f55e57ca36d694` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Published claim sheet | `21db4e6fb2f88d267c12a3588d00a87888589a1f769a02d2a796e98023a2df0d` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| Published T1 receipt manifest | `796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5` |
| Independent receipt review | `69332395cf623f7159b98da9249969e1fb901e18631cd5ff85378e753618f208` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Gate non-pass preview PDF | `c8195ced83266e307b9f8afdd40154a03b0c3b4760400158d6482166f5b543d1` |
| Gate-pass preview PDF | `c872aef316237a9948debc5b6f6cc52410af7509b385c9c77dbbc7c07f307bc2` |

**Decided alone.** Used isolated checkouts inside the assigned worktrees because Git denied writes to the original `FETCH_HEAD` files. Preserved the existing local edits. Builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed checkpoints. Writer submitted zero jobs and read zero protected data paths.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/226b516080210c3b2c2e7a158640fe4ffe2fa493/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[manuscript-tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/reports/t1_traindev_neg_inf_20261206/MANIFEST.sha256
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[ledger]: https://github.com/dowlingwong/Agent_paper_B/blob/226b516080210c3b2c2e7a158640fe4ffe2fa493/tasks/local/20261206-10-t1-release-ledger-next.md
[scoring-card]: https://github.com/dowlingwong/Agent_paper_B/blob/226b516080210c3b2c2e7a158640fe4ffe2fa493/tasks/compute/20261206-08-scoring-report-fix.md
[scoring]: https://github.com/dowlingwong/Agent_paper_B/blob/aee3e0b84361eaba6b991e67bcdeef5379dec30b/reports/20261206-29-scoring-sign-correction.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/aee3e0b84361eaba6b991e67bcdeef5379dec30b/reports/20261206-28-scoring-exp3-stop.md
