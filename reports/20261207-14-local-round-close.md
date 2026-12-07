# Local round 20261207-14 — queue closed at the 47-cell P.4 checkpoint

for: coordinator

**Round** `local/20261207-queue-recheck`. **Research base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Compute checkpoint** `03f16e2cfe3a5c67460e390cf5687bc9d88fb7ab`.
**Report parent** `56d36533c9c01f3ac3bad9a1aebb7dac6587c777`.

- **Local idle.** Both current cards are published. The rows (g) inventory and HPO-REF desk implementation are delivered. The shared-card repeat list awaits an author row. Additional G.5 audit hosts and HPO-REF execution await their launch bindings and authority. The assigned worktree contains preexisting G.5 code edits and November drafts. [Queue][queue] · [Previous checkpoint](20261207-13-local-round-close.md)
- **Houseprice closed.** `local/20261126-01` and `local/20261127-27` are on published main. Compute completed `tasl2-cpuset-mlgym_houseprice-20261128`. All three seals ran on CPUs 0–7, matched the reference bit for bit and met the signed 9.486 s per-run ceiling. [Exact handoff](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice]
- **P.4 running on Ada.** At 05:18:54 UTC, `compute/20261207-04` reported 47/394 sealed cells, eight active fits and 24.311 held GPU-hours for `trackp-p4-p2-a5-20261206-a`. Check journal key `p4p2-grid-retry-20261207`, pane PID `2772796` and held driver PID `2772800`. Seven sealed `attempt-02` retries remain barred from selection and calibration, along with affected folds, pending the author's disposition. Selection, calibration and learning have yet to start. The hold and relaunch records await independent review. [Compute snapshot][compute] · [Author decision][author]
- **Gemma waits for capacity.** `compute/20261207-03` passed static preflight at `38c13b1d1e266f0d1113752a14e798b8da129e30`. Compute reports no job under `gemma-context-cifar10-20261207`. Recheck that key and two-card Ada admission under P.4 priority, then run fresh endpoint and isolated-worker smokes. [Compute snapshot][compute] · [Gemma card][gemma]
- **Other dependencies.** deepthought and TASL-2 were idle for Paper B. HTCondor jobs `760300.0` (running) and `760193.0` (held) were Paper A. TASL-7 GPU access awaits the host owner's NVML fix. Arms freeze awaits A5 selection and calibration, secondary arms, amendment bindings and host checks. The gate awaits explicit test/evaluation release. D.3b awaits frozen arms, the same-job smoke and separate launch authority. D.3c awaits its own prerequisites. Paper C has delivered its support and precision design and awaits signed authority for any new collection. [Compute snapshot][compute] · [PLAN §10][plan]

## Published deliveries verified

| Card | Branch tip | Recorded tests and review |
| --- | --- | --- |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Independent tier E ACCEPTED. Three focused passes. Full suite 5,013 → 5,016 passes with identical 123 failure/error IDs against `35c42b81880a444c55d25d604007366c7533ec82`. |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Independent tier E ACCEPTED, 17 focused passes. The accepted result from `kev-decision-value-20261207-a1`, PID `560683`, exit 0, is published. [Delivery and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Independent tier E ACCEPTED and cost recheck ACCEPTED. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery and hashes](20261207-05-gemma-context-spec.md) |

Both 7 Dec Local branches recorded 5,202 → 5,205 full-suite passes and identical 165 failure/error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`. Git ancestry confirms the published deliveries.

| Rehashed published object | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Fetched in isolated Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. Preserved the existing edits and drafts. This status-only report used Compute's timestamped host observations and recorded job IDs. New suite runs and independent deliverable review were inapplicable. Zero job submissions and zero sealed payload reads. Next round, fetch the coordinator and worker branches, check the existing job key and retry decision, and take the first ready Local card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/03f16e2cfe3a5c67460e390cf5687bc9d88fb7ab/reports/20261207-51-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
