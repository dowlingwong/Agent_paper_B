# Writer round 20261206-35

- **Task and base.** Rechecked `writer/20261206-02` and all 18 Writer cards against published research `main` `623d34c703088bec6d92d233f013de16d3954d9d`, coordinator queue `a223a269e41e801eaf93ebe93e346c55cf4cdcdb` and Writer report base `c23b77e8dc4ae15dda88b86c60ea273259bd7a06`. No Writer card changed since the previous round and none is runnable. This report is on `writer-report-20261206-35-queue-close`. [Queue][queue] · [Card][card] · [Delivery](20261206-02-t1-release-done.md)
- **Deliverables and review.** [The manuscript repository][manuscript] branch `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`, based on `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The coordinator's tier-D manuscript review is pending. Manuscript `main` and the research pin both point to the base. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd`. Its tier-D-reviewed claim sheet is published in `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Manuscript tip][tip] · [Published claim sheet][sheet]
- **Question, method, measured result and claim.** Does adding noise-aware decisions to duplicate and no-op filtering improve audited terminal gain at the same budget? D.3a paired campaigns on 126 instances across seven tasks, capped each at 20 charged worker runs and 80 manager calls, and audited starting and final configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns did not establish a gain from this component at the tested caps. The separate signed T1 release opened 703 label rows (487 train, 216 dev, zero evaluation rows). Test labels remain sealed. The receipt review was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. [D.3a analysis][d3a] · [T1 receipt][receipt] · [Receipt review][receipt-review]
- **Checks.** Both fresh README `latexmk` builds at `32cea0b5` exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. The final pass for each draft had three overfull boxes (maximum 16.61 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` stopped at the unset gate-outcome guard (exit 12). Both task diffs passed `git diff --check`. [Build instructions][build]
- **Next.** Writer is idle pending coordinator review or a new handoff. On acceptance the coordinator can publish the manuscript and advance `papers/manuscript`. Placeholders remain for per-task T1 collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. [Claim sheet][sheet]

## Dependencies and recorded jobs

| Work | Status and next check |
| --- | --- |
| A3/A1/A2 fits and T1 release | Deepthought `arms-t1-fits-20261206` finished. Both fits exited 0, with 74 focused tests passing. The tier-E review was **ACCEPTED WITH MINORS** at `1395ae6a753b84204706b7303ff2d164dd9834ca`. The published addendum records closure of the transfer check and confirms the authorized train/dev material was the only T1 copy there. TASL-2 release `t1-traindev-release-20261206-neg-inf-a1` (pane PID `31791`) exited 0. [Fit addendum][fits] · [Release record][receipt] |
| Qwen4 Exp 3 | The latest Compute report records **4/16** completed campaigns, all exit 0. Qwen4 at start `33110103` was running at that checkpoint. Check Ada scope `qwen4-exp3-r2-pilot-20261206.scope`, servers `qwen4-exp3-r2-qwen-20261206` (GPU 5) and `qwen4-exp3-r2-gemma-20261206` (GPU 6), and the sealed paired result. Attempt `qwen4_35b_a3b-33110101-a1` remains a preserved STOP with zero calls, worker runs and audits. [Compute checkpoint][exp3] |
| P.4 phase 2 (A5) | `local/20261206-13` launcher and exact unsigned note published at `623d34c7`, with independent tier-E **ACCEPTED WITH MINORS** at `d65dd724`. The coordinator's publication simulation accepted and exercised 11 refusal cases. `local/20261206-14` now owns project signing for the exact spec, authorization-test coverage and note finalization. A fresh review and the author's signature follow before Compute dispatch. `trackp-p4-p2-a5-20261206-a` is a reserved run ID. Ada preflight jobs `p4p2-final-preflight-20261206` and `p4p2-final-guard-20261206` finished. [Launcher review][p4-review] · [Local card][p4-card] · [Local checkpoint][local] |
| Arms freeze, gate and D.3b | Freeze needs selected and calibrated A5 artifacts, secondary-arm artifacts, the frozen amendment block including `constants_fitter_sha256` and `g5_tail_amendment`, and the host-side `arms_freeze check`. The gate needs separate test-release authority and its one authorized read. D.3b needs frozen arms, same-job smoke and separate launch authority under either gate verdict. [Queue][queue] · [Readiness sheet][readiness] |
| Other pending work | `compute/20261206-06` C15 MINOR-1 awaits the original `synthetic-lane.log` at SHA-256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` or author disposition. TASL-7 NVML remains with the host owner. The prior checkpoint identified held HTCondor job `760193.0` as Paper A. Writer submitted zero jobs. [Compute checkpoint][exp3] · [Local checkpoint][local] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `d071454cad2d752c35790e137902fa1d86cfbd424529d67826e7d76357ed9ab8` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| P.4 phase 2 exact launch spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 phase 2 published unsigned stage note | `a0c8ad52dca9d8a6980e91c7ae326c8fa5581999e410451373e00f013b26387d` |
| Fresh gate non-pass preview PDF | `d3a302544f922ca1cf35cc5469dd72783db8057aca5beb6e15d75688d75b1626` |
| Fresh gate-pass preview PDF | `5899a868a2bffe4c4a976abf058e42d81abb04410b4d73270532f3ee1176e2f4` |

**Decided alone.** Reused isolated writable checkouts because the original worktrees denied writes to `FETCH_HEAD`. Rebuilt the exact manuscript tip in a fresh temporary directory with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner checkpoints. Writer used public metadata and released aggregates only.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/a223a269e41e801eaf93ebe93e346c55cf4cdcdb/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/a223a269e41e801eaf93ebe93e346c55cf4cdcdb/tasks/writer/20261206-02-t1-release-done.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/arms_t1_20261206/ADDENDUM.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/5205f973316bd7744d357222ff62bc5775a49f42/reports/20261206-35-round.md
[p4-review]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reviews/P4_PHASE2_LAUNCHER_INDEPENDENT_REVIEW_20261206.md
[p4-card]: https://github.com/dowlingwong/Agent_paper_B/blob/a223a269e41e801eaf93ebe93e346c55cf4cdcdb/tasks/local/20261206-14-p4-phase2-signed-commit.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/4ef15e9e11c147b1052d8e7254a0dca480cd5563/reports/20261206-42-p4-phase2-launcher-and-round-close.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
