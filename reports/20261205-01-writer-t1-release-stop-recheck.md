# Writer round close after the T1 train/dev release recheck

**Task and bases.** No runnable Writer card. Matched all 17 cards in the coordinator queue to existing delivery reports, including the shared report for `writer/20261126-01` and `writer/20261126-02`. The latest card, `writer/20261204-01`, passed coordinator tier-D review and is published. Research base `3b6abfb099037a56952fb8143c69f59abed7457a`, queue `451611a5ba1c9cbf8ba935e7705efdc935b7cece`, report base `748d7097cdd94de3a007a7872e2ed4b1bd899523`. This report is the tip commit of `writer-report-20261205-t1-release-stop-recheck`. [Queue][queue] · [Latest delivery][delivery]

- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, published `main` and research `papers/manuscript` pin both at `137095972f79a42e25f4fcda21403f5c8f034d9f`. The reviewed Forest Cover task branch `writer-20261204-01-forestcover-disclosure` was published from `5287a7a4313565c92d5f93282ca11c4e5e24060a`. This round adds the checkpoint report. [Manuscript][manuscript] · [Build instructions][build] · [Claim sheet][claims]
- **Question, method, result and claim.** Does a noise-aware one-step decision rule improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight declared contrasts. D.3a found no demonstrated gain from adding this rule under those caps. [Released analysis][analysis]
- **Tests.** Both README `latexmk` builds passed. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each final log had three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the expected unset gate-outcome guard (exit 12). `git diff --check` passed. The realized T1 label coverage, screening counts, gate and IQM populations, C1, the gate outcome, D.3b, conditional A6, D.3c and reference-proposer results retain their placeholders. [Build instructions][build] · [Claim sheet][claims]

## Idle, running elsewhere and blocked

- **Writer idle.** Check the next queue for a ready card or a published, reviewed handoff. Compute checkpoint 73 at 23:20–23:50 UTC on 4 December recorded no queued or running Paper B/C jobs and no unresolved submission intent. HTCondor `760182.0` was running for another account, Paper A `760270.0` was running a rehearsal and Paper A `760193.0` was held. D.3a `d3a-prod-20261128-a` and Paper C E2 `20261201T1430Z-a03` are sealed. TASL-7's GPU awaits the host owner's NVML repair. [Compute checkpoint][compute]
- **T1 release stopped.** Compute `compute/20261204-03` records the closed TASL-2 session as `tmux:t1-traindev-release-20261204-3b6abfb0`, supplying the session ID missing from the previous Writer report. The driver exited 2 at 22:32:30 UTC on 4 December and produced no receipt. Local's **CHANGES REQUIRED** recheck identified that all eight YAML specs match the signed digests under the pinned harness's canonical hash, while assembly compares raw bytes. Compute corrected the STOP record on `compute-20261204-03-t1-release` at `f159e739d02822f1802a5ed2c05b5978dc35f44c`. A fresh reviewer found **ACCEPTED WITH MINORS** at r3 and the r4 delta recheck is **ACCEPTED** at `5fae8c1ecb6f3779b4e7adb7c01bd8c8bcc93f9f`. The accepted record confirms the assembly hashed attempt archives for the first node during seal verification. The access-logged outcome reader was never reached. The coordinator owns disposition and routing a reviewed assembly and preflight correction. Updated executable and C15 bindings need reconciliation with the signed release boundary, followed by new authorization and a fresh attempt. The accepted receipt gates A3/A5 fitting, P.4 phase 2 and arms freeze. The gate requires a separate test release. D.3b also needs its same-job smoke and signed launch. [Signed PLAN][plan] · [Corrected STOP][stop] · [Independent recheck][review] · [Local recheck][local] · [Previous Writer report][previous]
- **Paper C A/A pending.** The reserved attempt `20261204T0000Z-aa01` awaits publication of the accepted inert preflight, the author's signature and `R1-PAPERC-AA-RESTORE-LAUNCH`, a Compute launch card and a fresh Paper B-safe admission. Inert preflight panes `788259` and `791461` are recorded as closed. [Local recheck][local]

| Verified item | SHA-256 |
| --- | --- |
| Published PLAN | `54f64cd423b45a5fa8776e149a1538aa79a250173b09c0356cba9d041bb9931f` |
| Signed G.5 tail-law amendment | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Compute checkpoint 73 | `ab5cf39118140eee1db3c2001000c15314fd530a3c4ac65c29eb54fe4534df40` |
| Compute STOP r4 | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` |
| Compute STOP r4 manifest | `aa965de9358d670ad80871244095f303f7f900210cc6473bc455d9ca7e8c7a27` |
| Independent r4 recheck | `7a8a50d44291ada6f43e502f66cdd88fc928f5dd28d4cae53d8c616319cf8bf8` |
| Local STOP recheck | `49c764f5721fa647c563b55a2ac4b36d84531381797d97d8030f853c13ecd186` |
| Gate non-pass preview PDF | `18f2d4e7d00a185c44cb59ce99eca1d7de3d29071f57f526bdf38daf1f8fceb8` |
| Gate-pass preview PDF | `22263fa7652d4a244bb36d758dfbade0e3493a8c9a3d13e52acc288c99d317ad` |

**Decided alone.** Fetched origin into isolated Git metadata inside each assigned worktree after the research worktree's shared `FETCH_HEAD` refused writes. Preserved the existing pre-migration research edits and built the published standalone manuscript pin with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Used Compute's timestamped records for host and job state. Writer opened zero sealed payloads and submitted zero jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/451611a5ba1c9cbf8ba935e7705efdc935b7cece/STATE.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/blob/748d7097cdd94de3a007a7872e2ed4b1bd899523/reports/20261204-01-forestcover-disclosure.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/PLAN.md#L1861
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/3be68c0d90b104bdd16248753356785fc0ec963d/reports/20261204-73-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/f159e739d02822f1802a5ed2c05b5978dc35f44c/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/5fae8c1ecb6f3779b4e7adb7c01bd8c8bcc93f9f/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_REVIEW_20261204.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/522768a34d93e78a1af91f3d3704bd7e9937b86d/reports/20261205-01-t1-release-stop-recheck.md
[previous]: https://github.com/dowlingwong/Agent_paper_B/blob/748d7097cdd94de3a007a7872e2ed4b1bd899523/reports/20261204-writer-round-t1-release-stop.md
