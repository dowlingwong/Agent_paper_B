# Local round close at the 166-cell P.4 checkpoint

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Research base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`.
**Queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Report parent** `d33bdf31f220fcc4399ee22ff53c545852cfcc69`.
The commit containing this report is the tip of `local-report-20261207-queue-0aaa953f`. [Queue][queue] · [Previous round](20261207-26-local-round-close.md)

- **Local is idle.** Both December 7 desk cards are ancestors of published main. The `local/20261126-07` inventory was accepted. Its monitor and repeat-list work waits for the author's `R1-G5-SHARED-REPEAT` disposition. The parked `local/20261126-06` audit-host unit needs a reviewed placement and CPU attestation plus signed addendum binding. The HPO reference runner awaits a signed stage launcher. [Rows (g) handoff](20261127-07-rows-g.md) · [Queue][queue]
- **Houseprice is complete.** The two driver fixes and accepted PASS record at `e1a16d59e298d1fb869f535d04dee60627046fda` are ancestors of published main. Run `tasl2-cpuset-mlgym_houseprice-20261128` supplied three deterministic, reference-identical seals on CPUs 0–7. Observed maxima were 3.810, 3.858 and 3.848 seconds against the signed 9.486-second ceiling. The completed `for: compute` handoff has the exact rerun command. [Handoff](20261127-27-houseprice-two-attempts.md) · [PASS review][houseprice]
- **P.4 is running on Ada.** At 12:44:56 UTC Compute counted 166/394 sealed cells (159 first attempts and seven unratified retries), eight running fits and 83.3656 held GPU-hours for `trackp-p4-p2-a5-20261206-a`. Recheck tmux `p4p2-grid-retry-20261207`, pane PID `2772796` and paused driver PID `2772800`. The author owns the retry decision. The coordinator owns independent review of the relaunch and hold records at `7abcf5d510072830df3ab3a8e29bbbc731e86cc7` and `6922fb56954c89c81818f2da60176852c6682a4b`. [Compute snapshot][compute] · [Author decision][author]
- **Gemma waits for capacity.** `compute/20261207-03` has a passing static preflight at `38c13b1d1e266f0d1113752a14e798b8da129e30` with 5/5 manifest entries reverified by Compute. The run journal key `gemma-context-cifar10-20261207` was absent. Compute checks that key and admission for two RTX 6000 Ada cards before the fresh endpoint and isolated-worker smokes. [Compute snapshot][compute] · [Gemma card][gemma]
- **Other lanes.** Deepthought and TASL-2 were idle for Paper B. Deepthought2 and TASL-7 had foreign occupancy. The only queued HTCondor job, `760193.0`, was held for Paper A. The Kev CPU result and A3/A1/A2 train/dev fits are complete. Arms freeze awaits A5 outputs, secondary arms, amendment bindings and host checks. The gate awaits explicit release. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. D.3c and further Paper C collection have separate stage prerequisites. [Compute snapshot][compute] · [Readiness sheet][readiness] · [PLAN §10][plan]

## Published deliveries verified by ancestry

| Card | Delivery branch and tip | Recorded tests and review |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | Independent ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes with identical 179 failure and 26 error IDs for the tested code. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Independent tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes with identical 123 failure and error IDs. [Delivery and hashes](20261127-27-houseprice-two-attempts.md) |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Independent tier E ACCEPTED at `371254d7`. Seventeen focused passes. Compute result independently ACCEPTED at `58232af1`, with delta recheck at `81ffa59a`. [Delivery and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Independent tier E ACCEPTED at `764960cb`, with an accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery and hashes](20261207-05-gemma-context-spec.md) |

Each December 7 desk branch recorded 5,202 to 5,205 full-suite passes with identical 165 failure and error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`. The coordinator's combined merge recorded six additional passes with identical failure IDs in its environment.

| Rehashed object | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Coordinator STATE | `59effa4bd2954f7f2f0106e1662559b0d26e8e1ae92eb668000724bd9d46e116` |
| Coordinator AUTHOR | `c4333ad99d458eb3b068740078f0e685b1385ad4b590f4184efc9dbd7881d9e2` |
| Compute snapshot | `66f449046f376907bc5ba3eae84f50870d2212ae608479a64376bce034afc005` |

**Decided alone.** Used isolated Git metadata after the assigned worktree denied writes to `FETCH_HEAD`. Preserved the parked G.5 code and drafts while verifying the accepted expansion implementation is in published main. Checked publication ancestry, binding hashes and report whitespace. Host state comes from Compute's time-stamped host and journal checks. Test counts and review verdicts come from the earlier deliveries. This checkpoint introduces no research unit or STOP, and required no new suite run, evidence read or job submission.

**Next round.** Fetch the queue and reports. Recheck the author's retry disposition, existing P.4 job and hold, and Gemma's two-card dependency. Resume Local from the first ready card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0aaa953faf0d0e57a379a4915083403cd7acbbd6/reports/20261207-64-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
