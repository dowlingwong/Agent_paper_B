# Writer round close after the independent T1 STOP recheck

for: coordinator

**Task and bases.** The Writer queue has no runnable card. All 17 `tasks/writer` cards and the existing Local handoffs have delivery records. The latest card, `writer/20261204-01`, passed coordinator tier-D review and is published. This round follows `compute/20261204-03` for release status. Research base `3b6abfb099037a56952fb8143c69f59abed7457a`, queue `451611a5ba1c9cbf8ba935e7705efdc935b7cece`, report base `5b06c277155c70d5b85667144611e358a2082e47`. This report is the tip commit of `writer-report-20261205-t1-stop-r4-accepted`. [Queue][queue] · [Previous checkpoint][previous] · [Latest Writer delivery][delivery]

- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `137095972f79a42e25f4fcda21403f5c8f034d9f`, which matches the published research pin. The last manuscript task branch, `writer-20261204-01-forestcover-disclosure`, was merged at `5287a7a4313565c92d5f93282ca11c4e5e24060a`. This round adds the research checkpoint report. [Manuscript][manuscript] · [Claim sheet][claims]
- **Question, method, result and claim.** Does a noise-aware one-step decision rule improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight declared contrasts. D.3a found no demonstrated gain from adding this rule under those caps. [Released analysis][analysis]
- **Builds and checks.** Both README `latexmk` builds passed. Ghostscript counted **46 pages** for the gate non-pass preview and **44 pages** for the gate-pass preview. Each final log had three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the expected unset gate-outcome guard (exit 12). `git diff --check` passed. The realized T1 label coverage, screening counts, gate and IQM populations, C1, gate outcome, D.3b, conditional A6, D.3c and reference-proposer results retain their placeholders. [Build instructions][build] · [Claim sheet][claims]

## Idle, running elsewhere and blocked

- **Writer idle.** Check the next queue for a ready card or reviewed handoff. Compute checkpoint 74, covering 23:40–23:55 UTC on 4 December, records zero queued or running Paper B/C jobs and zero unresolved submission intents. HTCondor `760182.0` was running for another account, Paper A `760193.0` was held and Paper A rehearsal `760270.0` had left the queue. TASL-7's GPU awaits the host owner's NVML repair. [Compute checkpoint][compute]
- **T1 release STOP.** The closed TASL-2 session `tmux:t1-traindev-release-20261204-3b6abfb0` exited 2 at 22:32:30 UTC on 4 December and produced no receipt. Assembly compared raw bytes with the signed canonical YAML hashes. It hashed first-node attempt archives during seal verification, before reaching the access-logged outcome reader. The r4 record on `compute-20261204-03-t1-release` at `f159e739d02822f1802a5ed2c05b5978dc35f44c` is **ACCEPTED** by the Compute reviewer at `5fae8c1ecb6f3779b4e7adb7c01bd8c8bcc93f9f` and by Local's new tier-E recheck at `ebbb536605be0c02fe7ea7ae07e1c7b9307d460c`. Local reproduced all eight signed canonical matches and the excluded AR control, with nine raw mismatches. Manifest, decision-cell, amendment, executable-pin, shell-syntax and diff checks passed in the reviewed record. The attempt remains consumed. [Signed PLAN][plan] · [STOP r4][stop] · [Compute review][compute-review] · [Local recheck][local-review]
- **Release dependencies.** The coordinator owns disposition of the archive-access finding and routing a correction that checks all eight signed canonical pins before any seal read. The correction needs an independent review, a full-suite comparison, reconciliation of the executable and C15 pins with the signed boundary, and fresh authorization and attempt. The accepted receipt gates A3/A5 fitting, P.4 phase 2 and arms freeze. The gate requires a separate test release. D.3b also needs its same-job smoke and signed launch. D.3c and reference-proposer runs have separate authorizations. [Compute checkpoint][compute] · [Local handoff][local] · [Claim sheet][claims]
- **Paper C A/A pending.** The inert preflight was accepted at `6fe039ab521314aba08f8f13b974032eda8b7bc6`. Attempt `20261204T0000Z-aa01` awaits publication, author signature and `R1-PAPERC-AA-RESTORE-LAUNCH`, a Compute launch card and a fresh Paper B-safe admission check. [Compute checkpoint][compute]

| Verified item | SHA-256 |
| --- | --- |
| Published PLAN | `54f64cd423b45a5fa8776e149a1538aa79a250173b09c0356cba9d041bb9931f` |
| Signed G.5 tail-law amendment | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Compute checkpoint 74 | `7ee44214ba70f782dc5dd70fde1667aa3e7015ae729de0c4b4faf3ed5b65a8a4` |
| STOP r4 and its manifest | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` / `aa965de9358d670ad80871244095f303f7f900210cc6473bc455d9ca7e8c7a27` |
| Compute and Local r4 reviews | `7a8a50d44291ada6f43e502f66cdd88fc928f5dd28d4cae53d8c616319cf8bf8` / `7c6c9626f1282bc04f984cf28d501ca5a00003e3e453725150ccb5eb600f5fb3` |
| Gate non-pass preview PDF | `a991ec7ba4ae6b4eb9ddecb652d4894f0e8eb34c976e3f2fd853b02152d0e07a` |
| Gate-pass preview PDF | `f881208397af6765a80fd502d092b2c1d29f8fe9b47a4b2a9e1c32db54aa975f` |

**Decided alone.** Reused isolated Git metadata inside both assigned worktrees after the ordinary fetches could not write `FETCH_HEAD`. Preserved the existing pre-migration research edits. Rebuilt the published manuscript pin with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Used Compute's timestamped host and scheduler records. Writer opened zero sealed payloads and submitted zero jobs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/451611a5ba1c9cbf8ba935e7705efdc935b7cece/STATE.md
[previous]: 20261205-01-writer-t1-release-stop-recheck.md
[delivery]: 20261204-01-forestcover-disclosure.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/3b6abfb099037a56952fb8143c69f59abed7457a/docs/r1/PLAN.md#L1861
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/fe24e6890a82d0ce8ab77c0b7aca6325e1d73242/reports/20261204-74-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/f159e739d02822f1802a5ed2c05b5978dc35f44c/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[compute-review]: https://github.com/dowlingwong/Agent_paper_B/blob/5fae8c1ecb6f3779b4e7adb7c01bd8c8bcc93f9f/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_REVIEW_20261204.md
[local-review]: https://github.com/dowlingwong/Agent_paper_B/blob/ebbb536605be0c02fe7ea7ae07e1c7b9307d460c/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_LOCAL_R4_RECHECK_20261205.md
[local]: https://github.com/dowlingwong/Agent_paper_B/blob/0af4874a6b443683cb04ec0652f639458607f62a/reports/20261205-02-local-t1-stop-r4.md
