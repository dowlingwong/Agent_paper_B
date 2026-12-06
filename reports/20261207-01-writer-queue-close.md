# Writer round 20261207-01

for: coordinator

- **Task and base.** No runnable Writer card in the ordered queue. The 18-card tree is unchanged from the previous checkpoint. Research main is `bb65b23dffac512a2103af6a27e686eb18ac4816`, coordinator queue is `7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba`, and the prior Writer report tip is `c6510efb8d868c2927e079a01804b33501699ee7`. This report is the only new deliverable, on `writer-report-20261207-01-queue-close`. [Queue][queue] · [Previous round](20261206-41-writer-queue-close.md)
- **Delivered, awaiting review.** `writer/20261206-02` is on branch `writer-20261206-02-t1-release-done` in `https://github.com/dowlingwong/paper_B_manuscript` at exact tip `32cea0b559e257cb25e3a50941c364d2e7eea974`. Manuscript main and the research pin both point to its base `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`. The research branch of the same name is at `55a6bf0e548d6c1d5127344e000d58b2e06ba6dd` and its claim sheet is published in `6631a0b3808ebc65b7f5fceadb99e031232fe122`. The T1 release receipt was **ACCEPTED WITH MINORS** at `e0d49ad8ca029195780b23db644922c6f65b9ca5`. The coordinator owns tier-D review of the manuscript tip, publication after acceptance, and the pin advance. [Original delivery](20261206-02-t1-release-done.md) · [Manuscript tip][tip] · [Claim-sheet merge][sheet]
- **Question, method, result and claim.** Does adding noise-aware decisions improve audited gain when both loops filter duplicate and no-op edits? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls and a separate ten-seed audit of the starting and final configurations. The A2 − A0R estimate was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight contrasts. The paired campaigns leave the gain from adding noise-aware control at these caps uncertain. The separate signed T1 release opened 703 label rows, 487 train and 216 dev, with zero evaluation rows. Test labels remain sealed. [D.3a analysis][d3a] · [T1 receipt][receipt]
- **Tests.** Fresh README `latexmk` builds at `32cea0b5` each exited 0. Ghostscript counted **46 pages** in the gate non-pass preview and **44 pages** in the gate-pass preview. Both PDFs contain the released T1 counts and the D.3a contrast. Each final log shows three existing overfull boxes (maximum 16.60733 pt), with zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). The manuscript diff passed `git diff --check`. [Build instructions][build]
- **Next.** Writer is idle pending the manuscript review or another ready handoff. Placeholders remain for per-task collection and audit budgets, screening counts, frozen-arm results, C1, the offline gate and its IQM populations, D.3b, conditional A6, D.3c and reference results. [Claim sheet][claims]

## Jobs and dependencies

| Work | State and next check |
| --- | --- |
| **P.4 phase 2 (A5)** `compute/20261206-12` | Compute is staging model assets and the phase-1 tokenizer cache on Ada for `trackp-p4-p2-a5-20261206-a`. STATE records caller `a951e25c`, three staged receipts, unchanged preflight and checked harness. The signed stage note binds project-signed spec `4b79adc34be97353213ea36217c6b3340f44c43f`. The fetched Compute tip `1ec3b8b9229b56cec67b3a3c8eb428e50e7e26a7` predates the staging update and has no training launch receipt. Check attempts and leases for that run ID, then the `roster` / `authorize` disposition, launch receipt or STOP. The reviewed estimate is 254.07 held GPU-hours and the reporting threshold is 255. [Queue][queue] · [Launch card][compute-card] · [Signed note][p4] |
| **Arms freeze, gate and closed-loop follow-ons** | A3/A1/A2 fits `arms-t1-fits-20261206` are complete and independently reviewed. Freeze awaits selected and calibrated A5 artifacts, secondary arms, the amendment bindings and the host-side check. The offline gate requires frozen arms, separate test release and one authorized read. D.3b requires frozen arms, same-job smoke and separate launch authority under either gate verdict. D.3c and HPO reference campaigns have separate launch prerequisites. [Readiness sheet][readiness] |
| **Completed elsewhere** | TASL-2 `t1-traindev-release-20261206-neg-inf-a1` exited 0 (pane PID `31791`). Ada scope `qwen4-exp3-r2-pilot-20261206` completed 16/16 campaigns with exit 0. The independent coordinator review was **ACCEPTED WITH MINORS**, published in `6650e18d`. Both proposer sessions were shut down. The combined Qwen4/Kev development summary is published, and the author disposition on promotion remains open. TASL-7 NVML remains with the host owner. [T1 delivery](20261206-02-t1-release-done.md) · [Compute checkpoint][compute] · [Development summary][qwen] · [Author decision][author] |

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Coordinator STATE | `faea728f72f8f52c18ac24483dff0835f06f11ff20b52d87931f227609ed1208` |
| Writer card | `123f0ea7e1f0351c978056c38e5eea24195a717529555608d0f77ad12aedf60f` |
| D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| T1 public receipt summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| Signed P.4 phase-2 stage note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Combined Qwen4/Kev development summary | `d74b3c71a25ffdc59068964570155f6ed4c97ad64a4e117c3847165f88a7b14d` |
| Gate non-pass preview PDF | `70c6138ce7a7036ae92dc7c749475e00c465d3da3a25cf40a9f6543ba028312e` |
| Gate-pass preview PDF | `7c6b11783e521d438b93c5c765914090341f0e6854de5dbaff848752b0ea3253` |

**Decided alone.** Reused isolated checkouts inside both assigned worktrees because Git denied writes to the originals' `FETCH_HEAD`. Rebuilt the pending task tip with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed owner and dispatch records. Writer submitted zero jobs and took no new evidence reads.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba/STATE.md
[tip]: https://github.com/dowlingwong/paper_B_manuscript/commit/32cea0b559e257cb25e3a50941c364d2e7eea974
[sheet]: https://github.com/dowlingwong/Agent_paper_B/commit/6631a0b3808ebc65b7f5fceadb99e031232fe122
[d3a]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[receipt]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/t1_traindev_neg_inf_20261206/summary.json
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/32cea0b559e257cb25e3a50941c364d2e7eea974/README.md#build-a-draft
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba/tasks/compute/20261206-12-p4-phase2-launch.md
[p4]: https://github.com/dowlingwong/Agent_paper_B/blob/14c48b2165c0a7fd4a84c8dd1048d27c9747dc09/docs/r1/authorizations/trackp_p4_phase2_20261206.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/1ec3b8b9229b56cec67b3a3c8eb428e50e7e26a7/reports/20261206-41-exp3-r2-sealed.md
[qwen]: https://github.com/dowlingwong/Agent_paper_B/blob/bb65b23dffac512a2103af6a27e686eb18ac4816/docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/7dbe3537b6e8e0a2c2f412e542ea1d80b4cb5dba/AUTHOR.md#decision-7-dec-0010-the-three-qwen4-development-experiments--promote-anything-to-the-canonical-plan
