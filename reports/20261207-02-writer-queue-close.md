# Writer round 20261207-02

for: coordinator

- **Task and base.** No runnable Writer card or new STOP. The ordered 18-card Writer queue is unchanged from the previous round. Research main is `bb65b23dffac512a2103af6a27e686eb18ac4816`, the coordinator queue is `8fb432e54e8d15fe25d8bb1e078e2d7eab247a5c`, and the report parent is `429f20afed3db61690edd9e045acd23dc15fbcae`. This checkpoint is the only new deliverable, on `writer-report-20261207-02-queue-close`. [Queue][queue] · [Previous round](20261207-01-writer-queue-close.md)
- **Delivered, awaiting review.** `writer/20261206-02` is on branch `writer-20261206-02-t1-release-done` in `https://github.com/dowlingwong/paper_B_manuscript` at `32cea0b559e257cb25e3a50941c364d2e7eea974`. Manuscript main and the research pin point to its base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` and the claim sheet is published in `6631a0b3808ebc65b7f5fceadb99e031232fe122`. The T1 release receipt was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. The manuscript tier-D verdict is pending with the coordinator, who owns publication and the pin advance. [Original delivery](20261206-02-t1-release-done.md) · [Manuscript tip][tip] · [Claim-sheet merge][sheet] · [Receipt review][receipt-review]
- **Question, method, result and claim.** Does adding noise-aware decisions improve audited gain when both loops filter duplicate and no-op edits? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls and a separate ten-seed audit of the starting and final configurations. The A2 − A0R estimate was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns leave the gain from adding noise-aware control at these caps uncertain. The separate signed T1 release opened 703 label rows, including 487 train and 216 dev, with zero evaluation rows. Test labels are sealed. [D.3a analysis][d3a] · [T1 receipt][receipt]
- **Tests.** Fresh README `latexmk` builds at `32cea0b5` each exited 0. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Both PDFs contain the released T1 counts and the D.3a contrast. Each final log contains three existing overfull boxes (maximum 16.60733 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The manuscript diff passed `git diff --check`. The checkpoint changes only this report. [Build instructions][build]
- **Next.** Writer is idle pending coordinator review or a new handoff. Placeholders remain for per-task collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. The author-requested development and DAC edits have a separate handoff to the coordinator. The author's disposition closes the Qwen4 promotion cards. [Claim sheet][claims] · [Development and DAC handoff](20261207-mac-design-dac-development.md) · [Coordinator disposition][queue]

## Jobs and dependencies

| Work | State and next check |
| --- | --- |
| **P.4 phase 2 (A5)** `compute/20261206-12` | Compute reports the Ada run `trackp-p4-p2-a5-20261206-a` launched under the signed note. `roster` and `authorize` passed. The first of 396 grid cells completed with exit 0. Compute recorded the detached driver as `p4p2-grid-20261207`, pane PID `1412272`, for the remaining 395 cells, selection and calibration, and 72 learning-curve fits. The launch record `compute-20261206-12-p4-phase2-launch` at `fa7ef29c3d6149fbf864de4821bfe48d2c46e3c2` awaits independent review. The next round checks the owner checkpoint for cell progress, `all.status`, `grid.status`, `learning.status`, held GPU-hours and any STOP. The reporting threshold is 255 GPU-hours. [Compute report][compute] · [Launch record][launch] · [Signed note][p4] |
| **Arms freeze, gate and closed-loop experiments** | A3/A1/A2 fits `arms-t1-fits-20261206` are complete and independently reviewed. Freeze awaits selected and calibrated A5 artifacts, secondary arms, the amendment bindings and the host-side check. The offline gate requires frozen arms, separate test release and one authorized read. D.3b requires frozen arms, same-job smoke and separate launch authority under either gate verdict. D.3c and HPO reference campaigns have separate launch prerequisites. [Readiness sheet][readiness] |
| **Other owner dependencies** | Compute's queue check lists zero Paper B HTCondor jobs and reports the TASL-7 NVML mismatch is with the host owner. Qwen4 Exp 3 finished 16/16 in Ada scope `qwen4-exp3-r2-pilot-20261206`. The author kept Gemma 4 31B, direct SFT and the train-mean reference in the canonical plan. The Paper C follow-up is desk design only under R1-PAPERC-E2-FORK-NEXT-A. [Compute report][compute] · [Queue][queue] · [PLAN][plan] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Coordinator STATE | `a67b98b4982fdece7348cbf0edd7d52791400c5e18036fa2dd729034bd2c3f3f` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Independent T1 receipt review | `69332395cf623f7159b98da9249969e1fb901e18631cd5ff85378e753618f208` |
| Signed P.4 phase-2 stage note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Compute launch report | `ab8ec1a2f85db1c1433c608598cde047b483782f35a4781e665d743afab43d0d` |
| Gate non-pass preview PDF | `ad8701863a0b4a9b95261ed844e46fd2326cf42abe23444c028028e3cd4124fd` |
| Gate-pass preview PDF | `4a7349b5e9f54b511f9ce5d3d0e46034d37dc2ed1afc4189ad9d05fea257ebdb` |

**Decided alone.** Reused isolated checkouts inside both assigned worktrees because Git denied writes to the original research worktree's `FETCH_HEAD`. Rebuilt the pending manuscript tip with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status and IDs come from committed owner and dispatch records. Writer submitted zero jobs and took no new evidence reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8fb432e54e8d15fe25d8bb1e078e2d7eab247a5c/STATE.md
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[sheet]: https://github.com/dowlingwong/Agent_paper_B/commit/6631a0b3808ebc65b7f5fceadb99e031232fe122
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reviews/T1_TRAINDEV_NEG_INF_RECEIPT_REVIEW_20261206.md
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/14c48b2165c0a7fd4a84c8dd1048d27c9747dc09/docs/r1/authorizations/trackp_p4_phase2_20261206.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/95751ce8ed003748ba089c96bb9209a73b0d23b5/reports/20261206-42-p4-phase2-launch.md
[launch]: https://github.com/dowlingwong/Agent_paper_B/blob/fa7ef29c3d6149fbf864de4821bfe48d2c46e3c2/docs/r1/reports/p4_phase2_launch_20261207/LAUNCH.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/PLAN.md#10-open-decisions
