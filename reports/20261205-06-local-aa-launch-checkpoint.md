# Local round close after the Paper C A/A launch

**Tasks and base.** Local is idle at published base `96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7`, queue `23ee1ae35285923342582dec161ee6945d064017`. `local/20261205-01` is assigned to Compute as `compute/20261205-01`. This checkpoint follows `compute/20261204-03` and `compute/20261205-02` and is the tip of `local-report-20261205-06-aa-launch-checkpoint`. [Queue][queue] · [Previous Local checkpoint](20261205-05-local-t1-fix-checkpoint.md)

- **Local idle.** Both 4 December Local cards are published. All 16 outstanding research paths in the assigned checkout match the published G.5 expansion binding at `1afa7d62` byte for byte. The rows-(g) inventory is delivered and the repeat-list proposal awaits disposition. No runnable Local card or handoff was found. [Expansion binding][expansion] · [Rows (g)](20261127-07-rows-g.md)
- **T1 release blocked.** Compute delivered `compute-20261205-01-t1-node-spec-fix` at `4694361e6cd15303406e857bb9048e88ef457a7a`. Compute reports eight focused passes, the same 24 failures as base in the seal/TASL/P11 subset (256 passed, two skipped on the candidate), and the same one release-suite failure as base (64 passed on the candidate). The coordinator's independent Claude tier-E verdict and full-suite base comparison are pending. C15 coverage against the corrected executable and updated release bindings are required for a fresh attempt. The earlier TASL-2 session `t1-traindev-release-20261204-3b6abfb0` exited 2 with no receipt. Its STOP r4 was independently **ACCEPTED** and published at `60ddcbfc`. A3/A5, P.4 phase 2 and arms freeze await the release receipt. D.3b also needs same-job smoke and a signed launch. The offline gate has its own test-release and proof prerequisites. HPO-REF and D.3c await their stage launch prerequisites. [Compute correction][fix] · [STOP r4][stop] · [PLAN §10][plan]
- **Paper C A/A running at last observation.** Compute observed the signed `20261204T0000Z-aa01` attempt on deepthought2, tmux `aa-restore-20261204T0000Z-aa01-c`, runner PID `3515121`, at 18:03 UTC on 5 December. Preflight returned 0 with `dispatch: false`; production then started. Launch record branch `compute-20261205-02-paperc-aa-launch` is at `6ae96e554450e1fc35ea2f4efa7c229eea782576`. Launch record review and sealed outcome are pending. Compute owns the next job check and result or STOP. [Compute launch report][launch-report] · [Launch record][launch-record]
- **Launch capture publication gap.** Compute reports 25/25 host-side hashes verified. From the delivered Git tip, 23 of the 25 manifest entries match and `captures/driver.log` and `captures/preflight.out` are absent. Both names match the published ignore patterns. Compute can publish the preserved launch-time captures with the existing hashes for independent review. This observation concerns the launch record. [Manifest][manifest]
- **Houseprice closed.** `local/20261126-01` and count correction `local/20261127-27` were published at `47df6f55` and `28d2d8ec`. The latter's full suite rose from 5,013 to 5,016 passes with identical 120 failures and three errors; its tier-E recheck was **ACCEPTED**. Compute consumed the exact `for: compute` handoff. The `tasl2-cpuset-mlgym_houseprice-20261128` rerun was independently **ACCEPTED** against the three distinct sealed attempts, CPUs 0–7, bit identity and 9.486 s criteria. [Handoff](20261127-27-houseprice-two-attempts.md) · [Rerun review][house]

| Verified binding | SHA-256 |
| --- | --- |
| Published PLAN | `0ce40b7ec83077aaf72d8f0b2d213df3dcab3b9916f70d3c3b3bb3e3b90cce82` |
| Published runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| T1 STOP r4 | `2155c68890a615542076359a7b47365db066229bb6764e2de7501b2362fe95f4` |
| T1 correction `g5_assemble.py` | `602eda8ad18258d007efcea8d1e11f27a5e4a1c4d383610c8c5e725334c2ccd7` |
| Signed A/A note | `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |
| A/A spec | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| A/A launch record | `a7503827e98e335a1985121a43323c7dbe960f10238c1ad7f8260c1d6a40888b` |
| A/A launch manifest | `a6db4d8922000eb882ec6e03636e692c9d9cd1a921d03be366864f7033cbcbc1` |

**Checks and decisions.** Used isolated Git metadata in the assigned worktree because the shared `FETCH_HEAD` was unwritable. Checked exact refs, published ancestry, worktree bytes and the committed manifest. This is a queue checkpoint with no new code, test run or independent review verdict. Preserved the existing edits and used Compute's recorded observations for remote job state. Local made zero submissions and zero protected payload reads.

**Next round.** Fetch the queue and reports. Check the T1 correction review, full-suite comparison and C15 coverage, then a fresh release receipt if Compute is dispatched. Check the A/A session `aa-restore-20261204T0000Z-aa01-c` through the next Compute report and the launch capture follow-up. At the last cited batch-job check, `760193.0` was held for Paper A and `760182.0` was another user's running job. TASL-7 NVML mismatch and Ada root disk pressure remain host-owner items. [Latest Compute launch][launch-report] · [Batch-job snapshot][jobs]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/23ee1ae35285923342582dec161ee6945d064017/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/PLAN.md#10-open-decisions
[expansion]: https://github.com/dowlingwong/Agent_paper_B/commit/1afa7d62
[fix]: https://github.com/dowlingwong/Agent_paper_B/blob/16351481e39e6dff9fe0b59917c3d0921e46ab69/reports/20261205-30-t1-node-spec-fix.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/60ddcbfc/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[launch-report]: https://github.com/dowlingwong/Agent_paper_B/blob/e8b280cdfbeb5b0de2db58e5166b9931e00b660d/reports/20261205-31-aa-restore-launch.md
[launch-record]: https://github.com/dowlingwong/Agent_paper_B/blob/6ae96e554450e1fc35ea2f4efa7c229eea782576/docs/r1/reports/paperc_aa_restore_20261205/LAUNCH_RECORD.md
[manifest]: https://github.com/dowlingwong/Agent_paper_B/blob/6ae96e554450e1fc35ea2f4efa7c229eea782576/docs/r1/reports/paperc_aa_restore_20261205/SHA256SUMS.launch
[jobs]: https://github.com/dowlingwong/Agent_paper_B/blob/a297ab9100e07503af53ac959098b04e47b11c40/reports/20261205-29-round.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/96c50f3c9c7cb9d86c29ae891c9cf46fdc7818d7/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
