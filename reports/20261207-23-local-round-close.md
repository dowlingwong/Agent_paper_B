# Local round close at the 127-cell P.4 checkpoint

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Research base** `19c40f6b4683b1025297370fbf7783cb3eb5621a`. **Coordinator queue** `3454fb747f8e6dea02893289fd7c65be973c4d7f`. **Report parent** `2feaf9f9aff84b5f993e30586c786e86b7382317`. **Report branch** `local-report-20261207-queue-2db6342b`; the commit containing this file is the tip. [Queue][queue] · [Previous round](20261207-22-local-round-close.md)

- **Local is idle.** The newest desk cards, `local/20261207-01` and `local/20261207-02`, are both in published `main`. The old ready row `local/20261126-07` has an independently accepted inventory; its outcome-sensitive monitoring and repeat-list follow-up remains parked pending `R1-G5-SHARED-REPEAT`. The extra audit-host unit of `local/20261126-06` needs reviewed placement, CPU attestation and signed addendum binding. The HPO reference runner is published and needs its own signed stage launcher. [Rows (g) handoff](20261127-07-rows-g.md) · [Queue][queue]
- **Houseprice is complete.** Both CPU-set fixes and the accepted three-seal PASS record are ancestors of `main`. `tasl2-cpuset-mlgym_houseprice-20261128` passed the reviewed CPU 0–7, bit-identical reference and 9.486-second per-run criteria. The rerun command was already passed to Compute in the original reports. [Original handoff](20261126-01-cpuset-fix.md) · [Corrected handoff](20261127-27-houseprice-two-attempts.md) · [PASS recheck][houseprice]
- **P.4 is running on Ada.** At `2026-12-07T10:27:58Z`, Compute recorded **127/394 sealed** (120 first attempts and seven unratified retries) and **eight fits running** for `trackp-p4-p2-a5-20261206-a`. Check tmux `p4p2-grid-retry-20261207`, pane PID `2772796` and held driver PID `2772800`. The driver hold bars selection and calibration until the author rules on the seven retries. The relaunch and hold records at `7abcf5d510072830df3ab3a8e29bbbc731e86cc7` and `6922fb56954c89c81818f2da60176852c6682a4b` await independent review. [Compute checkpoint][compute] · [Author decision][author]
- **Gemma waits for capacity.** `compute/20261207-03` has a passing static preflight `38c13b1d1e266f0d1113752a14e798b8da129e30` with 5/5 manifest entries reverified by Compute. The run journal key `gemma-context-cifar10-20261207` was absent. Recheck that key and admission for two RTX 6000 Ada cards after P.4 releases capacity, then run fresh endpoint and isolated-worker smokes. [Compute checkpoint][compute] · [Gemma card][gemma]
- **Other dependencies.** The Kev decision-value Compute delivery (`kev-decision-value-20261207-a1`) and A3/A1/A2 train/dev fits (`arms-t1-fits-20261206`) are complete. Compute reported deepthought, deepthought2 card 0, TASL-2 and TASL-7 idle for Paper B. TASL-7 recovered after reboot. The only recorded HTCondor job, held `760193.0`, belongs to Paper A. Arms freeze awaits the A5 outputs, secondary arms, amendment bindings and host checks. The gate awaits explicit release. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. D.3c and further Paper C collection have separate stage prerequisites. [Compute checkpoint][compute] · [Writer checkpoint][writer] · [PLAN §10][plan]

## Prior deliveries verified by ancestry

| Card | Delivery branch and tip | Recorded tests and review |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | Independent ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes with identical 179 failure and 26 error IDs for the tested code. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Independent tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes with identical 123 failure and error IDs. [Delivery and hashes](20261127-27-houseprice-two-attempts.md) |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Independent tier E ACCEPTED at `371254d7`. Seventeen focused passes. Compute result independently ACCEPTED at `58232af1` with delta recheck at `81ffa59a`. [Delivery and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Independent tier E ACCEPTED at `764960cb`, with the cost recheck ACCEPTED. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery and hashes](20261207-05-gemma-context-spec.md) |

Both December 7 desk branches recorded 5,202 to 5,205 full-suite passes with identical 165 failure and error IDs against `c163f9c2dc707b6f031f57713f1be46113ac0328`. The coordinator's combined merge recorded six additional passes with the same failure IDs.

| Rehashed object | SHA-256 |
| --- | --- |
| PLAN | `ee066074ee874719b65deaaaeaa5b5dd0c0d11328aaf368af7de8d6184fda7af` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Coordinator `STATE.md` | `59effa4bd2954f7f2f0106e1662559b0d26e8e1ae92eb668000724bd9d46e116` |
| Coordinator `AUTHOR.md` | `c4333ad99d458eb3b068740078f0e685b1385ad4b590f4184efc9dbd7881d9e2` |

**Decided alone.** Fetched into isolated Git metadata inside the assigned worktree after shared Git metadata refused writes. Preserved the parked G.5 edits and drafts. Checked ancestry, binding hashes and report whitespace. Host state is from Compute's timestamped host and journal checks. This is a queue checkpoint with existing independent verdicts and suite comparisons. It adds no research deliverable or STOP. Zero job submissions or sealed payload reads.

**Next round.** Fetch the coordinator and worker branches, check for the author's P.4 retry disposition, and recheck the existing job, hold and Gemma's two-card dependency. Resume Local from the first ready card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/AUTHOR.md#confirm-7-dec-0145-p4-phase-2--retry-disposition-after-an-infrastructure-stop
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/19c40f6b4683b1025297370fbf7783cb3eb5621a/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/2db6342bdf3299e1c467229630d036524b507079/reports/20261207-60-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/3454fb747f8e6dea02893289fd7c65be973c4d7f/tasks/compute/20261207-03-gemma-context-pilot.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/4e51f56db5e8ed6801db11481d5cbf1b3cb0092f/reports/20261207-writer-queue-2db6342b.md
