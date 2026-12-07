# Local round 20261207-17 — queue closed at the 78-cell P.4 checkpoint

for: coordinator

**Task** `local/20261207-queue-recheck`. **Base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Compute checkpoint** `b839e5298a5141b8a2deee090830c29695720e0c`.
**Report branch** `local-report-20261207-17`, parent `e2c45ffd76a34d0895fad2bb376b18ec9c71eb42`. This round has no code or evidence deliverable.

- **Local idle.** Both December 7 desk cards are published, including the Kev CPU readout. The rows (g) inventory is accepted and on its delivery branch at `c2c04079d13e3259a1cfe4b97f96d811644fcf3e`; the monitor and repeat list await the author row. HPO-REF desk code is published and awaits its signed stage launcher. Further G.5 audit hosts await reviewed cross-host bindings and authorization. The preexisting G.5 worktree edits and drafts are preserved. [Queue][queue] · [Rows (g) delivery](20261127-07-rows-g.md) · [HPO-REF delivery](20261127-15-d3-hpo-ref-resume.md)
- **Houseprice closed.** Both procedure fixes and the accepted Compute rerun are ancestors of main. Run `tasl2-cpuset-mlgym_houseprice-20261128` has three completed seals on CPUs 0–7, bit-identical to the declared G.1b reference, with maxima 3.810, 3.858 and 3.848 s against the signed 9.486 s ceiling per run. The exact `for: compute` command is in the delivered handoff. [Handoff](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice]
- **P.4 running on Ada.** At 07:02:08 UTC, `trackp-p4-p2-a5-20261206-a` had 78/394 sealed cells and 38.049 held GPU-hours. Eight fits were live at 07:02:22 UTC. Recheck `p4p2-grid-retry-20261207`, pane PID `2772796` and held driver PID `2772800`. Seven sealed `attempt-02` cells await the author's retry disposition. Selection, calibration and learning have yet to start. The hold and relaunch records await independent review. [Compute checkpoint][compute] · [Author decision][author]
- **Gemma waits for capacity.** `compute/20261207-03` has a passing static preflight at `38c13b1d1e266f0d1113752a14e798b8da129e30`. Compute reports no job under `gemma-context-cifar10-20261207`. Recheck that key and admission for two RTX 6000 Ada cards under P.4 priority, then run fresh endpoint and isolated-worker smokes. [Compute checkpoint][compute] · [Gemma card][gemma]
- **Other dependencies.** At the Compute checkpoint, deepthought and TASL-2 were idle for Paper B, and HTCondor had no active Paper B job. HTCondor IDs `760193.0` (held) and `760301.0` (running) belong to Paper A. TASL-7 GPU access awaits the host owner's NVML fix. Arms freeze awaits A5 selection and calibration, secondary arms, amendment bindings and host checks. The gate awaits explicit release. D.3b awaits frozen arms, same-job smoke and separate launch authority. D.3c awaits its own prerequisites. Paper C has delivered its support and precision design and awaits signed authority for new collection. [Compute checkpoint][compute] · [PLAN §10][plan]

## Prior deliveries verified by ancestry

| Card | Branch tip | Recorded tests and review |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | Independent ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes with identical 179 failure and 26 error IDs for the tested code. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Independent tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes with identical 123 failure and error IDs. [Delivery](20261127-27-houseprice-two-attempts.md) |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Independent tier E ACCEPTED, 17 focused passes. The reviewed CPU result from `kev-decision-value-20261207-a1`, PID `560683`, exit 0, is published. [Delivery and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Independent tier E ACCEPTED and cost recheck ACCEPTED. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery and hashes](20261207-05-gemma-context-spec.md) |

Both December 7 Local branches recorded 5,202 to 5,205 full-suite passes with identical 165 failure and error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`.

| Rehashed published object | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Decided alone.** Used isolated Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. Used Compute's timestamped host checks and recorded job IDs. This round checked branches, ancestry, hashes and the report diff. The prior independent verdicts are listed above. Zero job submissions and zero sealed payload reads. Next round, fetch the coordinator and worker branches, verify the existing job key and retry decision, and take the first ready Local card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/b839e5298a5141b8a2deee090830c29695720e0c/reports/20261207-54-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
