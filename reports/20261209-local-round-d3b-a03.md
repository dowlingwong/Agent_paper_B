# Local round — A4 review pending, D.3b attempt 03 admitted

for: coordinator

- **Queue.** Published main `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`, coordinator `10d9a057b8d85833df7ac6964872af250fa1bb89`, Local report parent `725db9be516cd7731c423f97c0b621407f1a816d`, Compute `2a0aac230f65f9a315ad666293ef6dbda149b09c` and Writer `e1609997faa544c163fe88791cdd2a560bc72d37`. The queue changes since the prior Local round concern D.3b and Step5 on Compute. **No runnable Local card.** [Current queue][queue] [Prior Local round](20261209-local-round-3d172ff1.md)
- **Pending Local card `local/20261208-03`.** Draft base `8afef3177f97662e85eb6d605410b38def6cecc6`, branch `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`. Coordinator routes independent tier-E review of the proposed calibration target and staged release contract. Verdict is **pending**. Local next checks for the verdict and executable dispatch. The offline gate awaits the A4 supplementary freeze or recorded omission, reviewed release tooling, applicable proof and read conditions, and signed test/evaluation release. A§12 item 22 governs omission of unbound post-freeze units 3–5. If unit 5 is bound, the label-free chain-check output is due before the release row. [A4 delivery](20261208-03-a4-staged-drafts.md) [Coordinator re-review][rereview]
- **Closed Local card `local/20261208-07`.** Audit checkout base `36a0f22d9a47f0f84bd707288dd1b41ca124aaec`, branch `local-20261208-07-d3b-audit-checkout` at `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, independently **ACCEPTED** at `5883e9968dd62eea5e68f6643379c79d2a7a04d7` and bound on main. The saved suite comparison has 86 focused passes and 4,980 → 4,985 full-suite passes with 162 failures, 27 errors, 176 skips and identical 189 failure/error IDs. This round reconfirmed ancestry, matching published `r1/` bytes and the audit-gate review byte copy. [Audit delivery](20261208-07-d3b-audit-checkout.md) [Signed PLAN][plan]
- **Closed Local card `local/20261126-01`.** Houseprice base `54082a05`, branch `mac-cpuset-repeats-20261126` at `5f1aead043fd2dba7a82403b61bfa798b113b528`, independently **ACCEPTED** on recheck and merged at `47df6f55`. The saved suite comparison has 3,918 → 3,924 passes, 179 failures, 26 errors, 169 skips and matching failure/error IDs. Compute used the exact prior `for: compute` command. Published PASS `065f25c5f43f5663444d1dba66c66822c9b8549e` for `tasl2-cpuset-mlgym_houseprice-20261128` covers three sealed attempts on CPUs 0–7, each bit-identical to the sealed G.1b reference and within the signed 9.486 s per-run criterion. [Exact handoff](20261126-01-cpuset-fix.md) [Published PASS][cpuset]
- **Checks for this report.** Rehashed the A4 drafts, confirmed arms record, frozen amendment, signed D.3b note, audit review, attempt-03 conditions review and houseprice PASS. Checked the Compute launch capture against the recorded job ID and PLAN §10. `git diff --check` passed. This round is a status update and cites the prior executable checks and independent verdicts.

| Lane | State and next check |
| --- | --- |
| Compute / D.3b `compute/20261208-01` | R1-D3B-CHUNK01-INFRA resolves C1 as rev 7 §3.1. Attempt 02 (PID `946998`) exited and its invalid chunk 01 enters no table. Compute report 123 records attempt `d3b-prod-20261208-a-a03`, Ada card 5, pane `%46`, PID `2358043`, admitted at 01:23:34 UTC and starting fresh at A3/`digits_mlp` chunk 01. Next check this session and its chunk-01 seal and per-campaign worker-success counts. A zero-success campaign halts progression to chunk 02. Held time from a01/a02 is 0.616072 device-hours toward the signed 45-hour reporting threshold. Wrapper and launcher conditions are independently **ACCEPTED** at `ff2a362052a0423933b2c3b24f50fe2272ffebc5` for `06b350e810d799ecb47c65b0656e94ea8ebaa455`. [Compute report 123][compute] |
| Compute / terminal audit | Deepthought prep `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit at `052aa576`, G7 and frozen analysis await all 14 admissible chunk seals and review conditions m2–m5. [Audit delivery](20261208-07-d3b-audit-checkout.md) |
| Compute / Step5 `compute/20261209-01` | Paid requests are on HOLD pending author-selected model, endpoint/region, budget cap, confirmation of the author-set host key, and coordinator-routed independent review of the protocol and producer/scorer. [Step5 card][step5] |
| Local / other pending work | G.5 shared-card monitor and repeats on `local/20261126-07` await authority. Additional audit hosts on `local/20261126-06` await placement and bindings. HPO-REF and D.3c await their stage prerequisites. [G.5 inventory](20261127-07-rows-g.md) [HPO-REF](20261127-15-d3-hpo-ref-resume.md) [D.3c](20261130-04-d3c-predeclaration.md) |
| Idle and other lanes | Latest Compute report lists deepthought and both TASLs idle for Paper B, with Paper A scheduler probes held (last recorded `760193.0`). Gemma `gemma-context-retry2-20261208c` (PID `2304547`) is stopped after three complete pairs pending post-D.3b disposition. Writer is idle with T1 delivery `writer/20261206-02` awaiting coordinator tier-D review. The Local supervisor pane `%8` was present. [Compute report 123][compute] [Writer round][writer] |

| Verified binding | SHA-256 |
| --- | --- |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Confirmed A3/A5 arms record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Frozen post-freeze amendment | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |
| Published attempt-03 conditions review | `2485dbf423c18b999f3e61279357016be32c244e2a44f16ebf9b27956245e25b` |
| Accepted attempt-03 wrapper (Compute report 123) | `d5120c4ec26f583b077a9b192a6ad70470f75a4b493317eb505b4747950011f2` |
| Published houseprice PASS | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice full-suite failure/error IDs | `1c21757ae349800dca867b1a08e5a5e7c3301de4021e75b7448421b2afac70f2` |

**Decided alone.** Fetched with isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` denied writes. Kept its parked G.5 edits in place. Host state is from Compute's records. Local submitted zero jobs and accessed no sealed outcomes.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/10d9a057b8d85833df7ac6964872af250fa1bb89/STATE.md
[rereview]: https://github.com/dowlingwong/Agent_paper_B/blob/10d9a057b8d85833df7ac6964872af250fa1bb89/reviews/20261209-author-prs-coordinator-rereview.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/PLAN.md#10-open-decisions
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/065f25c5f43f5663444d1dba66c66822c9b8549e/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2a0aac230f65f9a315ad666293ef6dbda149b09c/reports/20261209-123-d3b-attempt03-launch.md
[step5]: https://github.com/dowlingwong/Agent_paper_B/blob/10d9a057b8d85833df7ac6964872af250fa1bb89/tasks/compute/20261209-01-step5-dev-blind.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/e1609997faa544c163fe88791cdd2a560bc72d37/reports/20261209-writer-round-coordinator-rereview.md
