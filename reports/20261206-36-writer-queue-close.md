# Writer round 20261206-36

- **Task and base.** Rechecked `writer/20261206-02` and all 18 Writer cards at research `main` `623d34c703088bec6d92d233f013de16d3954d9d` and coordinator tip `7d01b6f920a7ecf8e2643f16733358c17acc0fc3`. Writer report parent is `e62333ac8d2a637e3a2ec0f65484123df431cf2e`. The queue update changes only the coordinator status log, and Writer has no runnable card. [Queue][queue] · [Card][card] · [Original delivery](20261206-02-t1-release-done.md)
- **Deliverables and review.** [The manuscript repository][manuscript] branch `writer-20261206-02-t1-release-done` is at `32cea0b559e257cb25e3a50941c364d2e7eea974`. Coordinator tier-D review is pending. Manuscript `main` and the research submodule pin are at the manuscript base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` and is an ancestor of published research `main` through the tier-D claim-sheet merge `6631a0b3808ebc65b7f5fceadb99e031232fe122`. [Manuscript tip][tip] · [Claim sheet][sheet]
- **Question, method, measured result and claim.** Does adding noise-aware control to duplicate and no-op filtering improve audited terminal gain at the same budget? D.3a compared paired campaigns on 126 instances across seven tasks, capped each at 20 charged worker runs and 80 manager calls, and audited starting and final configurations on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns did not establish a gain from adding that control at these caps. Separately, the signed T1 release opened 703 label rows (487 train, 216 dev, zero evaluation rows). Test labels remain sealed. The receipt was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. [D.3a analysis][d3a] · [T1 receipt][receipt] · [Receipt review][receipt-review]
- **Checks.** Fresh README `latexmk` builds at `32cea0b5` both exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. The final passes show three overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). Both task diffs pass `git diff --check`. [Build instructions][build]
- **Next.** The coordinator reviews the exact manuscript tip and can publish it and advance the pin on acceptance. Writer is idle pending that review or a new handoff. Placeholders remain for per-task T1 collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. [Claim sheet][sheet]

## Recorded jobs and dependencies

| Work | Status and next check |
| --- | --- |
| Qwen4 Exp 3, `compute/20261206-05` | Ada scope `qwen4-exp3-r2-pilot-20261206.scope` was active at the latest Compute checkpoint, with **6/16** campaigns complete, each exit 0. The Qwen arm on root `33110104` had started. Check this scope, proposer servers `qwen4-exp3-r2-qwen-20261206` (GPU 5) and `qwen4-exp3-r2-gemma-20261206` (GPU 6), and the completed seal and review. Attempt `qwen4_35b_a3b-33110101-a1` remains a preserved infrastructure STOP. [Compute checkpoint][compute] |
| P.4 phase 2 (A5), `local/20261206-14` | Local stopped at project signing and handed the exact spec to Compute for the documented TASL-2 signer. Check `p4-phase2-project-signed-20261206` for the verified spec-only commit. Local can finish the authorization test and note minors in parallel. The signed commit, note recheck and author stage signature precede Compute dispatch. `trackp-p4-p2-a5-20261206-a` remains reserved. Ada preflights `p4p2-final-preflight-20261206` and `p4p2-final-guard-20261206` are complete. [Signer handoff][local] · [Launcher review][p4-review] |
| T1 release and rule/A3 fits | TASL-2 `t1-traindev-release-20261206-neg-inf-a1` (pane PID `31791`) exited 0. Deepthought `arms-t1-fits-20261206` is complete and the fits were **ACCEPTED WITH MINORS** at `1395ae6a753b84204706b7303ff2d164dd9834ca`. The published addendum closes the transfer check. [Receipt][receipt] · [Fit addendum][fits] |
| Arms freeze, gate and D.3b | Freeze still needs selected and calibrated A5 artifacts, secondary-arm artifacts, the frozen amendment block including `constants_fitter_sha256` and `g5_tail_amendment`, and the host-side `arms_freeze check`. The gate needs separate test-release authority and the single authorized read. D.3b needs frozen arms, a same-job smoke and separate launch authority under either gate verdict. [Queue][queue] · [Readiness sheet][readiness] |
| Other pending work | `compute/20261206-06` C15 MINOR-1 awaits original `synthetic-lane.log` at SHA-256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206` or author disposition. TASL-7 NVML remains with the host owner. The prior checkpoint identified HTCondor job `760193.0` as Paper A. Writer submitted zero experiments. [Compute checkpoint][compute] · [Previous Writer round](20261206-35-writer-queue-close.md) |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `f56086dfe9fe599b1505e45d871a2daa4194795d276a85071a4afba33bbccaa4` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| D.3a published analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| P.4 phase 2 exact launch spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Fresh gate non-pass preview PDF | `89736c994d714aa0097c2047e292278f1be5290c4d15bbae1959f42f8129a7b6` |
| Fresh gate-pass preview PDF | `b2a55225a596dc0c59c266bf14c0f5d900497c384b2eff7d95e3903037e2fa94` |

**Decided alone.** Used isolated writable Git checkouts inside the assigned worktrees because the originals denied writes to `FETCH_HEAD`. Preserved the existing edits and rebuilt the exact delivery tip with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner checkpoints.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/7d01b6f920a7ecf8e2643f16733358c17acc0fc3/STATE.md
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/7d01b6f920a7ecf8e2643f16733358c17acc0fc3/tasks/writer/20261206-02-t1-release-done.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[sheet]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[p4-review]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reviews/P4_PHASE2_LAUNCHER_INDEPENDENT_REVIEW_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/6a62f1fa282b654e3126984d1daadd4907850831/reports/20261206-36-round.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/abef7bedbd7aa9055bc8dbc9e72b3f280270e507/reports/20261206-43-p4-phase2-signer-handoff.md
[fits]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/reports/arms_t1_20261206/ADDENDUM.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/623d34c703088bec6d92d233f013de16d3954d9d/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
