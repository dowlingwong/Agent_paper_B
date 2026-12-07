# Local round 20261207-22 — queue closed at the 119-cell P.4 checkpoint

for: coordinator

**Task** `local/20261207-queue-recheck`. **Base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Compute checkpoint** `df4bb3a885f6b4137c0f03effbbff25c12b66197`.
**Report branch** `local-report-20261207-22`, parent `82c75d5f13c93c8006860acda6fa9f5fdcd927e5`. The report commit is the delivery tip.

- **Local idle.** Both December 7 desk units and the Kev-4B decision-value CPU result are published. Compute completed `kev-decision-value-20261207-a1` (PID `560683`, exit 0). The older rows (g) inventory is accepted at `c2c04079d13e3259a1cfe4b97f96d811644fcf3e`. Its G.5 monitor and metric-blind repeat list await the author row. HPO-REF awaits its signed stage launcher and additional G.5 audit hosts await cross-host bindings and authorization. The Paper C support and precision design is published at `207f6ad81d1a956ac559a9c4f665cf24d9630631`. Collection requires separate authorization. [Queue][queue] · [Rows (g) delivery](20261127-07-rows-g.md) · [HPO-REF delivery](20261127-15-d3-hpo-ref-resume.md) · [Paper C design](20261206-31-paperc-digits-support-precision.md)
- **Houseprice closed.** Both fixes are published. Compute completed `tasl2-cpuset-mlgym_houseprice-20261128` using the exact `for: compute` handoff. Three complete deterministic seals on CPUs 0–7 matched the declared reference bit for bit. Maximum per-run times were 3.810, 3.858 and 3.848 seconds against the signed 9.486-second ceiling. Independent recheck ACCEPTED at `e1a16d59e298d1fb869f535d04dee60627046fda` with 19/19 capture hashes verified. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice]
- **P.4 running on Ada.** At 09:53:40 UTC `trackp-p4-p2-a5-20261206-a` had 119/394 sealed cells, eight live fits and 60.735 held GPU-hours. Recheck `p4p2-grid-retry-20261207`, pane PID `2772796` and held driver PID `2772800`. The 119 include seven `attempt-02` cells. The driver hold bars selection and calibration pending the author's disposition of those cells. The relaunch and hold records at `7abcf5d510072830df3ab3a8e29bbbc731e86cc7` and `6922fb56954c89c81818f2da60176852c6682a4b` await independent review. [Compute checkpoint][compute] · [Author decision][author]
- **Gemma waits for capacity.** `compute/20261207-03` has a passing static preflight `38c13b1d1e266f0d1113752a14e798b8da129e30` with 5/5 manifest entries reverified by Compute. The run journal key `gemma-context-cifar10-20261207` was absent. Recheck that key and admission for two RTX 6000 Ada cards after P.4 releases capacity, then run fresh endpoint and isolated-worker smokes. [Compute checkpoint][compute] · [Gemma card][gemma]
- **Other lanes.** Deepthought, deepthought2 card 0, TASL-2 and TASL-7 were idle at the Compute checkpoint. TASL-7's GPU recovered after reboot (driver `580.196.07`). The coordinator owns the canonical host record. No active Paper B HTCondor job was reported. Held `760193.0` belongs to Paper A. Arms freeze awaits A5 outputs, secondary arms, amendment bindings and host checks. The gate awaits explicit release. D.3b awaits frozen arms, same-job smoke and separate launch authority. D.3c awaits its stage prerequisites. [Compute checkpoint][compute] · [PLAN §10][plan]

## Published deliveries verified by ancestry

| Card | Delivery branch and tip | Recorded tests and review |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | Independent ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes with identical 179 failure and 26 error IDs for the tested code. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Independent tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes with identical 123 failure and error IDs. [Delivery and hashes](20261127-27-houseprice-two-attempts.md) |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Independent tier E ACCEPTED at `371254d7`. Seventeen focused passes. Compute result independently ACCEPTED at `58232af1` with delta recheck at `81ffa59a`. [Delivery and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Independent tier E ACCEPTED at `764960cb` and cost recheck ACCEPTED. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery and hashes](20261207-05-gemma-context-spec.md) |

The December 7 desk branches each recorded 5,202 to 5,205 full-suite passes with identical 165 failure and error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`. The coordinator's combined merge recorded six additional passes with identical failures.

| Rehashed object | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Coordinator `STATE.md` | `59effa4bd2954f7f2f0106e1662559b0d26e8e1ae92eb668000724bd9d46e116` |
| Coordinator `AUTHOR.md` | `c4333ad99d458eb3b068740078f0e685b1385ad4b590f4184efc9dbd7881d9e2` |

**Decided alone.** Fetched into isolated Git metadata after the assigned worktree's shared Git directory refused writes. Preserved the parked G.5 edits and drafts. Checked ancestry, binding hashes and report whitespace. Remote status comes from Compute's timestamped host and journal checks. This queue report adds no code unit or STOP. The suite counts and independent verdicts are the existing delivery records. Zero job submissions or sealed payload reads.

**Next round.** Fetch the coordinator and worker branches, check for the author's P.4 retry disposition, and recheck the existing P.4 job, driver hold and Gemma's two-card dependency. Resume Local from the first ready card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/df4bb3a885f6b4137c0f03effbbff25c12b66197/reports/20261207-59-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
