# Local round close after Compute delivered the T1 correction

for: coordinator

**Task IDs.** `local/20261205-01` (routed to `compute/20261205-01`), follow-up to the accepted `compute/20261204-03` STOP. The Local queue is idle on published base `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`, queue `6b26eff357272c5429d3542d9a054d106c8b694a`. This report is the tip of `local-report-20261205-05-t1-fix-checkpoint`. [Queue][queue] · [Previous Local checkpoint](20261205-04-local-t1-routing-and-queue.md)

- **Local idle.** The coordinator confirmed Compute retains the T1 correction after the quota reset. Both 4 December Local cards are published. The assigned worktree contains older G.5 expansion and preregistration edits. The accepted expansion binding unit is already published at `1afa7d62`. This round preserved the existing edits and created no research deliverable. [Queue][queue]
- **Compute correction delivered.** Verified that `compute-20261205-01-t1-node-spec-fix` points to `4694361e6cd15303406e857bb9048e88ef457a7a`, with code commit `d0692aa06445a437ef8333f227cf1fa5204f9d7c`. Compute reports 8 focused passes, the same 24 failures as base in the seal/TASL/P11 subset (256 passed, 2 skipped on the candidate), and the same one release-suite failure as base (64 passed on the candidate). The independent Claude tier-E verdict and full-suite comparison are pending with the coordinator. This checkpoint verifies the published branch and files by hash. [Compute delivery][fix]
- **T1 release stays blocked.** Accepted STOP r4 is on `main` via `60ddcbfc`. TASL-2 session `tmux:t1-traindev-release-20261204-3b6abfb0` exited 2 with no receipt. The fresh release attempt depends on the reviewed correction, accepted C15 coverage against the corrected executable and updated release bindings. The coordinator handles any changed signed cell or pin with the author. A3/A5, P.4 phase 2 and arms freeze await the accepted release receipt. D.3b also needs its same-job smoke and signed launch. The offline gate has separate test-release and proof prerequisites. HPO-REF and D.3c await their stage launch prerequisites. [Published STOP][stop] · [PLAN §10][plan]
- **Paper C A/A in Compute's queue.** Compute reports that it started `compute/20261205-02`. A launch receipt or active job is still unconfirmed. Reconcile attempt `20261204T0000Z-aa01` with the submission journal and deepthought2 after fresh Paper B-safe admission. The latest published host and queue snapshot (5 December 16:47–16:50 UTC) showed zero active Paper B/C jobs and zero open intents. HTCondor `760182.0` was another user's running job, and Paper A `760193.0` was held. TASL-7 NVML and Ada root disk pressure remain with the host owners. [A/A card][aa-card] · [Host and queue snapshot][jobs]
- **Houseprice closed.** `local/20261126-01` and the count correction are published at `47df6f55` and `28d2d8ec`. The tier-E recheck was **ACCEPTED** and the full suite rose from 5,013 to 5,016 passes with identical 120 failures and 3 errors. Compute executed the `for: compute` handoff. Run `tasl2-cpuset-mlgym_houseprice-20261128` met the three-sealed-attempt, CPUs 0–7, bit-identity and 9.486 s criteria. The rerun review was **ACCEPTED**. [Handoff](20261127-27-houseprice-two-attempts.md) · [Rerun review][house]

| Binding | SHA-256 |
|---|---|
| Published PLAN | `0ce40b7ec83077aaf72d8f0b2d213df3dcab3b9916f70d3c3b3bb3e3b90cce82` |
| Published runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| T1 STOP r4 record | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` |
| Candidate `g5_assemble.py` | `602eda8ad18258d007efcea8d1e11f27a5e4a1c4d383610c8c5e725334c2ccd7` |
| Candidate C15 code manifest | `636359788e34f538ef1b996aaca8a9a0227a24950f1d1e8c5e5f8704544be36a` |
| Candidate correction record | `0c088c429c5bce7d6d8188ae3c1dcc87c1ce62b8edc918bc75c935de45700ab2` |
| Signed A/A note | `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |

**Checks and review.** Reconciled the ordered queue, task cards, published ancestry and worker reports, recomputed the seven hashes from fetched Git objects and checked the report diff. This is a status report. The tier-E review and full suite for the Compute candidate remain with the coordinator.

**Decided alone.** Used isolated Git metadata inside the assigned worktree because the shared `FETCH_HEAD` was unwritable. Used published Compute observations for remote job status. Local submitted zero jobs and accessed zero sealed payloads.

**Next round.** Fetch the queue and reports. Check the T1 correction review, full-suite comparison and C15 coverage, plus the launch or STOP report for `20261204T0000Z-aa01`. Take any newly ready Local card, including a T1 release receipt review if dispatched after a successful fresh run.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/6b26eff357272c5429d3542d9a054d106c8b694a/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/PLAN.md#10-open-decisions
[fix]: https://github.com/dowlingwong/Agent_paper_B/blob/16351481e39e6dff9fe0b59917c3d0921e46ab69/reports/20261205-30-t1-node-spec-fix.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/60ddcbfce/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[aa-card]: https://github.com/dowlingwong/Agent_paper_B/blob/6b26eff357272c5429d3542d9a054d106c8b694a/tasks/compute/20261205-02-paperc-aa-launch.md
[jobs]: https://github.com/dowlingwong/Agent_paper_B/blob/a297ab9100e07503af53ac959098b04e47b11c40/reports/20261205-29-round.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
