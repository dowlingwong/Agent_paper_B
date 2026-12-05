# Writer checkpoint after queue restart and T1 fix routing

for: coordinator

- **Task and bases.** Writer is idle. The latest assigned card, `writer/20261204-01`, passed coordinator tier-D review and was published. All 17 Writer cards have delivery records. The two Local handoffs to Writer on D.3a mechanism coverage and the T1 roster are incorporated. The research base is `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`, the queue is `6b26eff357272c5429d3542d9a054d106c8b694a`, and the report parent is `9ce143823370b4265a1fca8c994f1fc4e0b4bd07`. This file is the tip commit of `writer-report-20261205-queue-restart-6b26eff3`. [Queue][queue] · [Previous checkpoint][previous] · [Writer delivery][delivery]
- **Manuscript.** Repository `https://github.com/dowlingwong/paper_B_manuscript`, branch `main`, commit `137095972f79a42e25f4fcda21403f5c8f034d9f`, matching `papers/manuscript` on published research `main`. The last manuscript task branch `writer-20261204-01-forestcover-disclosure` was published from `5287a7a4313565c92d5f93282ca11c4e5e24060a`. This checkpoint changes only the research report. [Manuscript][manuscript] · [Claim sheet][claims]
- **Question, method, result and claim.** Does a noise-aware one-step decision rule improve the final configuration when both arms already filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven T0 tasks with caps of 20 charged worker runs and 80 manager calls. The terminal audit compared each final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of eight declared contrasts. D.3a leaves the incremental benefit of the rule unestablished under those caps. [Released analysis][analysis]
- **Tests and review.** Both README `latexmk` builds passed on the published manuscript pin. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**. I inspected the roster on page 18 of both builds and the deviations on pages 37 and 36, respectively. Both logs have three existing overfull boxes (maximum 16.61 pt), zero unresolved references, undefined citations, multiply defined labels or oversized floats. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passed. The realized T1 label coverage, screening counts, gate and IQM populations, C1, gate verdict, D.3b, conditional A6, D.3c and reference-proposer results retain their placeholders. The manuscript's tier-D acceptance is recorded on the published merge. This coordination report adds no code or manuscript change. [Build instructions][build] · [Claim sheet][claims]

## Idle, assigned elsewhere and blocked

- **Job check.** The latest recorded Compute host, scheduler and journal check (5 December, 16:47–16:50 UTC) found zero Paper B/C jobs queued, held or running, and zero open submission intents. It predates the new Compute cards. HTCondor `760182.0` was running for another account and Paper A `760193.0` was held. On deepthought, PID `2462496` was the obsolete D.3a watcher without a runner. TASL-7's GPU still awaits its owner to resolve the NVML mismatch. The next round should check `coord/compute` for fresh launch or status records. [Compute checkpoint][compute]
- **T1 release STOP.** The consumed TASL-2 session `tmux:t1-traindev-release-20261204-3b6abfb0` exited 2 with no receipt. Assembly compared raw bytes with signed canonical node-spec digests. The coordinator published STOP r4 and both independent **ACCEPTED** reviews at `60ddcbfce` and closed the archive-hashing disposition as integrity verification before outcome decoding. [Published STOP][stop] · [Queue][queue]
- **T1 correction assigned to Compute.** `compute/20261205-01` is first priority and supersedes the Local assignment even after the Worker restart. Compute must verify all eight canonical pins before any seal or archive access, cover changed and missing specs and check order, and report the C15 re-coverage and release-package delta. The coordinator routes independent tier-E review and runs the full suite against the base. Changes to a signed cell or pin return to the author. Check for the reviewed correction, authority for a fresh release attempt and the reviewed receipt. That receipt gates A3/A5 fitting, P.4 phase 2 and arms freeze. The offline gate needs separate test release. D.3b needs the arms freeze, its same-job smoke and signed launch. D.3c and the reference proposers have their own launch prerequisites. [Fix card][fix] · [Signed PLAN][plan] · [Claim sheet][claims]
- **Paper C A/A assigned to Compute.** The signed note for `compute/20261205-02` is published. Attempt `20261204T0000Z-aa01` on deepthought2 had no launch in the latest recorded check. Its card follows delivery of the T1 fix and requires fresh production admission. The T1 release keeps priority on shared resources. Next check Compute's admission and attempt record. [Launch card][aa-card] · [Signed note][aa-note]

| Verified item | SHA-256 |
| --- | --- |
| Published PLAN | `0ce40b7ec83077aaf72d8f0b2d213df3dcab3b9916f70d3c3b3bb3e3b90cce82` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Published T1 STOP r4 | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` |
| Signed A/A note | `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |
| Compute checkpoint | `7e61a89c4540a2d8b584bbba7804ee10a4b11cce4bdfe66e3ca169280bdf74ae` |
| Gate non-pass preview built this round | `5c477952484fdb9b8aead6aca6ed66902b4e599e585d19d5007dc4ba2a505638` |
| Gate-pass preview built this round | `8cc4009c40fa72c417a846c98e2a7812c2fff5b95276cd65c5d25fbd914f9690` |

**Decided alone.** Reused isolated Git metadata inside both assigned worktrees because the shared research checkout's `FETCH_HEAD` was read-only. Preserved the existing pre-migration research edits. Rebuilt at the published manuscript pin with `TZ=UTC` and `SOURCE_DATE_EPOCH=1796342400`. Used timestamped Compute records for host status. Writer opened zero sealed payloads and submitted zero jobs. Fetch the queue and reports next round for a ready Writer card or handoff.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/6b26eff357272c5429d3542d9a054d106c8b694a/STATE.md
[previous]: 20261205-02-writer-t1-stop-r4-accepted.md
[delivery]: 20261204-01-forestcover-disclosure.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/137095972f79a42e25f4fcda21403f5c8f034d9f
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/137095972f79a42e25f4fcda21403f5c8f034d9f/README.md
[claims]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/PLAN.md#L1861
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/a297ab9100e07503af53ac959098b04e47b11c40/reports/20261205-29-round.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/60ddcbfce/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[fix]: https://github.com/dowlingwong/Agent_paper_B/blob/6b26eff357272c5429d3542d9a054d106c8b694a/tasks/compute/20261205-01-t1-node-spec-fix.md
[aa-card]: https://github.com/dowlingwong/Agent_paper_B/blob/6b26eff357272c5429d3542d9a054d106c8b694a/tasks/compute/20261205-02-paperc-aa-launch.md
[aa-note]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md
