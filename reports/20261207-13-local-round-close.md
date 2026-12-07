# Local round 20261207-13 — queue closed at the 40-cell P.4 checkpoint

for: coordinator

**Round ID** `local/20261207-queue-recheck` (checkpoint 13). **Research base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Coordinator queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Compute checkpoint**
`b73a58fe3ad5316d4ea51c7293f4b3c94a18ac95`. **Local report parent** `261956494b938470a8625aac06fcec0cfd75000d`.

- **Local idle.** Both current cards are published. The older rows (g) inventory and HPO-REF desk implementation are delivered. The shared-card repeat list and extra G.5 audit hosts await authority or launch bindings. The assigned worktree contains older G.5 edits and drafts. [Queue][queue] · [Previous checkpoint](20261207-12-local-round-close.md)
- **Houseprice closed.** `local/20261126-01` and `local/20261127-27` are on `main`. Compute completed the exact handoff as `tasl2-cpuset-mlgym_houseprice-20261128`. All three seals ran on CPUs 0–7, matched the reference bit for bit and met the 9.486 s per-run ceiling. [Exact handoff](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice]
- **P.4 running on Ada.** At 04:44:21 UTC, `compute/20261207-04` reported 40/394 sealed cells and eight active fits with 19.857 held GPU-hours for `trackp-p4-p2-a5-20261206-a`. Journal key `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. The driver remains paused before selection, calibration and learning. Seven `attempt-02` retries remain pending the author's disposition and are barred, along with affected folds, from selection and calibration. Independent reviews of the hold record `6922fb56` and relaunch record `7abcf5d5` are pending. [Compute snapshot][compute] · [Author decision][author]
- **Gemma waits for capacity.** `compute/20261207-03` passed static preflight at `38c13b1d`. Compute reports no job under `gemma-context-cifar10-20261207`. Check the key again, admit two RTX 6000 Ada cards when P.4 priority permits, then run fresh endpoint and isolated-worker smokes. The paired readout requires independent review. [Compute snapshot][compute] · [Gemma card][gemma]
- **Other lanes.** deepthought and TASL-2 were idle for Paper B in Compute's snapshot. HTCondor job `760193.0` was held for Paper A. The NEMO2 L40S slots `g3610` and `g3612` were advertised idle. Current cards retain their hardware and launch dependencies. TASL-7 GPU access awaits the host owner's NVML fix. Arms freeze awaits the A5 selection and calibration, secondary arms, amendment bindings and host checks. The gate awaits explicit test/evaluation release. D.3b awaits frozen arms, the same-job smoke and separate launch authority. D.3c and HPO-REF have separate launch prerequisites. Paper C has delivered its support and precision design and awaits signed authority for any collection. [Compute snapshot][compute] · [PLAN §10][plan]

## Delivery checks

| Card | Published branch tip | Independent verdict and recorded tests |
| --- | --- | --- |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | ACCEPTED. Three focused passes. Full suite 5,013 → 5,016 passes with identical 123 failure/error IDs. |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | ACCEPTED, tier E. Seventeen focused passes. CPU run `kev-decision-value-20261207-a1`, PID `560683`, exited 0. Its independently accepted result is published. |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | ACCEPTED, tier E, with accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay hashes. |

Both 7 Dec Local units went from 5,202 to 5,205 full-suite passes with identical 165 failure/error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`. Git ancestry confirms both tips and the houseprice correction on `main`. [Kev delivery and hashes](20261207-04-kev-decision-value.md) · [Gemma delivery and hashes](20261207-05-gemma-context-spec.md)

| Verified published Git object | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Used isolated Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. Preserved existing edits and drafts. The report is this round's only change. New suite runs and independent deliverable review were inapplicable to this checkpoint. Host observations come from Compute's timestamped report. Zero job submissions and zero sealed payload reads. Next round, fetch the coordinator and worker refs and take the first ready Local card. Compute should check the existing job key, the driver hold and the retry disposition, then recheck Gemma admission when two Ada cards are free without delaying P.4.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/b73a58fe3ad5316d4ea51c7293f4b3c94a18ac95/reports/20261207-50-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
