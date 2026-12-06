# Writer round 20261206-31

- **Task and base.** Rechecked `writer/20261206-02` against research main `a951e25c430c5626786829f87417dbf76c32fe60`, coordinator queue `8e9b40e844a196943b8ab5565a5dbe7f546e9b77` and previous Writer report tip `20a510b23540a7053582e6d050927578e553e4d5`. All 18 Writer cards have delivery records. The latest queue adds no Writer task. This report is the only change on `writer-report-20261206-31-queue-close`. [Queue][queue] · [Task][card] · [Delivery](20261206-02-t1-release-done.md)
- **Branches and review.** In [paper_B_manuscript][manuscript], `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`, based on `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. Coordinator tier-D review is pending. Manuscript main and the research submodule pin point to the base. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. The coordinator accepted the claim sheet and published it in `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Manuscript tip][tip] · [Claim sheet][sheet]
- **Evidence and claim.** Does adding noise-aware decisions to duplicate and no-op filtering improve audited terminal gain at the same budget? D.3a compared paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls and a terminal audit on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The campaign comparison did not establish a gain from adding noise-aware decisions at these caps. The separate T1 release covers 703 fresh-seed audit label rows under the signed campaign-divergence rule (487 train, 216 dev, zero evaluation rows). The test partition remains sealed. [D.3a analysis][d3a] · [T1 receipt][receipt] · [Receipt review][receipt-review]
- **Build checks.** Both README `latexmk` builds exited 0 at `32cea0b5`. The gate non-pass preview has **46 pages**, and the gate-pass preview has **44 pages**. Checked the release counts and inspected the rendered release paragraph in both previews. Each log has three existing overfull boxes (maximum 16.61 pt) and zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The manuscript diff passed `git diff --check`. The published release manifest verified 7/7 and the development-scoring manifest verified 8/8. [Build instructions][build] · [Release manifest][receipt-manifest] · [Scoring manifest][score-manifest]
- **Next.** Writer is idle pending coordinator review or a new handoff. On acceptance, the coordinator publishes the manuscript and advances `papers/manuscript`. Placeholders remain for per-node T1 collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. [Queue][queue] · [Claim sheet][sheet]

## Dependencies and recorded jobs

- **T1 release complete.** The TASL-2 attempt and tmux ID `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, exited 0. The receipt was accepted with minors at `e0d49ad8ca029195780b23db644922c6f65b9ca5`; the addendum is published. With development scoring cleared, check Local's readout and `local/20261206-10` ledger and readiness sheet. A3/A5 fitting and P.4 phase 2 precede arms freeze. The gate requires separate test-release authority and the authorized read. D.3b requires frozen arms, same-job smoke and launch authorization under either gate verdict. [Receipt][receipt] · [Local card][ledger]
- **Qwen4 Exp 1 and Kev Exp 2 scoring complete.** The deepthought scoring attempt `attempt-20261206-a` finished. The corrected report at `6d5c46e41a788c47c3f502b7470f18fbc6ad8f68` was independently **ACCEPTED** at `952af38f51bf0e13fd86df32ae1a0ffcb4aba7c6` and published. On the common 124-row development roster, the task train mean had the lowest ranked probability score (0.02310). Qwen4 scored 0.02795 and produced valid forecasts on 124 of 181 rows. The paired three-seed distillation comparison estimated a change of −0.000104 RPS with a 95% interval of [−0.000688, +0.000471]. The dev scoring clears Local's readout. The author and coordinator decide whether to promote the pilot results. [Scoring report][scores] · [Review][score-review] · [Runbook][runbook]
- **Qwen4 Exp 3 stopped.** Ada attempt `qwen4_35b_a3b-33110101-a1` stopped at the worker sandbox remount before any calls, runs or audits. Both proposer servers stopped. The next check is Local's `local/20261206-11` validation-only fix, new pin and tier-E review. Compute then needs a fresh preflight and smoke. The C15 MINOR-1 follow-up separately awaits the original synthetic log or author disposition. [Exp 3 STOP][exp3] · [Local card][sandbox] · [Local checkpoint][local]
- **Other recorded jobs.** D.3a `d3a-prod-20261128-a`, Paper C A/A `20261204T0000Z-aa01` and paired fork `20261205T0000Z-fork01` are complete. Compute reports zero live Paper B jobs in its last checkpoint. The two HTCondor IDs in that checkpoint, `760293.0` running and `760193.0` held, belong to Paper A. TASL-7 NVML remains with the host owner. [Compute checkpoint][compute] · [Previous round](20261206-30-writer-queue-close.md)

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `5a515b3ef2a646457b3a5d336945db30f11bf6774cc3b040cba3d7ea409f311b` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Claim sheet | `21db4e6fb2f88d267c12a3588d00a87888589a1f769a02d2a796e98023a2df0d` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| T1 release manifest | `796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5` |
| Independent T1 receipt review | `69332395cf623f7159b98da9249969e1fb901e18631cd5ff85378e753618f208` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Qwen4/Kev scoring manifest | `fe72733ac6ecef9b66613f7456bf2eada47fd311c2b1211e17ad562870f67c0f` |
| Qwen4/Kev scoring review | `788474868865e40b0a21c913876c25a9d99ac3bcb1b47fe30ea12ed23a8478ab` |
| Gate non-pass preview PDF | `df2c528dff770e211a5d9d93ccfbe812d805ee46fd0fb2365f88723da4834063` |
| Gate-pass preview PDF | `953e4b969a4e0918e34eb37c5b1ed38e7b2f1aba95a01baa16e28cd49c147475` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees after the shared research checkout denied writes to `FETCH_HEAD`. The existing local changes were left in place. The desk builds used `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Ghostscript verified the PDF page counts and rendered the release paragraph. Job status comes from committed checkpoints. Writer submitted zero jobs and read zero protected data paths.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8e9b40e844a196943b8ab5565a5dbe7f546e9b77/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/8e9b40e844a196943b8ab5565a5dbe7f546e9b77/tasks/writer/20261206-02-t1-release-done.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[receipt-manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/t1_traindev_neg_inf_20261206/MANIFEST.sha256
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[ledger]: https://github.com/dowlingwong/Agent_paper_B/blob/8e9b40e844a196943b8ab5565a5dbe7f546e9b77/tasks/local/20261206-10-t1-release-ledger-next.md
[scores]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/qwen4_kev_scoring_20261206/REPORT.md
[score-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reviews/QWEN4_KEV_SCORING_REVIEW_20261206.md
[score-manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/reports/qwen4_kev_scoring_20261206/MANIFEST.sha256
[runbook]: https://github.com/dowlingwong/Agent_paper_B/blob/a951e25c430c5626786829f87417dbf76c32fe60/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#qwen4-and-kev-priority-experiments-6-dec-2026
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/eca5a9760fb860634f7ec00778dfc82eaf6f86c2/reports/20261206-28-scoring-exp3-stop.md
[sandbox]: https://github.com/dowlingwong/Agent_paper_B/blob/8e9b40e844a196943b8ab5565a5dbe7f546e9b77/tasks/local/20261206-11-exp3-sandbox-fix.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/d8fa9379cae64d53efd534cf264d8b2f27ff2f27/reports/20261206-35-local-scoring-recheck.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/eca5a9760fb860634f7ec00778dfc82eaf6f86c2/reports/20261206-30-scoring-report-correction.md
