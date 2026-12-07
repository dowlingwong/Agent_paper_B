# Local round close after Gemma pilot admission

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`.
**Queue** `4ece804282de321c25e5903a72df0e050b96aa03`. **Report parent** `5cb0e3c75697651df5a878d52380fa80d4fe2f0d`.
**Delivery branch** `local-report-20261207-queue-4ece804`, whose tip is the commit adding this report.
[Current queue][queue] · [Previous round](20261207-35-local-round-close.md)

- **Local idle.** The queue delta affects only Compute's Gemma card and its STATE entry. The December 7 Local Kev and Gemma units are published in `f8c632f6`. The Kev CPU run `kev-decision-value-20261207-a1` (PID `560683`) completed and its reviewed aggregate is published in `19c40f6b4`. The Paper C support and precision design is published in `1afcfd84c`. Neither the Compute nor Writer report contains a new Local handoff. [Kev delivery](20261207-04-kev-decision-value.md) · [Gemma delivery](20261207-05-gemma-context-spec.md) · [Paper C delivery](20261206-31-paperc-digits-support-precision.md)
- **Houseprice complete.** The exact `for: compute` command was delivered and the fresh run `tasl2-cpuset-mlgym_houseprice-20261128` passed. Three distinct sealed attempts on CPUs 0–7 matched the TASL-2 G.1b reference bit for bit. Their maxima were 3.810, 3.858 and 3.848 seconds against S14's 9.486-second ceiling. The older STOP scenes are preserved. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Compute PASS][cpu-pass]
- **P.4 running on Ada at the last owner checkpoint.** At 17:28:49 UTC, `compute/20261207-04` reported 377/396 grid cells sealed, including both pre-relaunch completions and all seven ratified retries. Three fits were running, 16 cells were pending and the sealed cells totaled 115.1401 held device-hours. It recorded zero new STOPs. Check run `trackp-p4-p2-a5-20261206-a`, tmux `p4p2-grid-retry-20261207`, pane PID `2772796` and driver PID `2772800` for the final grid seal, select/calibrate and the separate 72-cell learning stage. The coordinator routes combined independent review of the launch, STOP, relaunch, hold and final records. [Compute checkpoint][compute] · [Signed PLAN][plan]
- **Gemma preflight admitted.** `compute/20261207-03` passed 17/17 fresh preflight checks and both endpoint and isolated-worker smokes. The preflight record at `1905109ede59f2312b159ceb39debd4fb6a2dde4` records teardown at 18:13 UTC, with campaign key `gemma-context-cifar10-20261207` unused. Before submitting, Compute checks that key and verifies the pins and two free RTX 6000 Ada cards after P.4 releases them. The 19:30 CET admission covers preflight and smokes. Preflight, launch and results go to one independent review. [Current card][gemma] · [Preflight record][preflight]
- **Idle or pending.** Deepthought and TASL-2 were idle for Paper B. TASL-7's GPU was free at 17:20 UTC and awaits an eligible card. The next occupancy sample is due around 22:46 UTC. Both deepthought2 GPUs had foreign processes. HTCondor had zero Paper B jobs. Paper A `760309.0` was running and `760193.0` was held. The G.5 monitor and repeat list await signed disposition and routing. Additional audit hosts await admission, CPU attestation, a signed addendum and re-review. HPO-REF awaits its signed stage launcher. [Compute checkpoint][compute] · [Repeat-list proposal](20261127-07-rows-g.md) · [Audit-host STOP](20261127-06-g5-audit-hosts-stop.md) · [HPO-REF delivery](20261127-15-d3-hpo-ref-resume.md)

| Published unit | Delivery branch and tip | Tests and independent verdict |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes with identical 179 failure and 26 error IDs. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes with identical 123 failure and error IDs. [Delivery](20261127-27-houseprice-two-attempts.md) |
| `compute/20261127-33` item 1 | `compute-houseprice-cpuset-20261128` @ `e1a16d59e298d1fb869f535d04dee60627046fda` | ACCEPTED at `280d846ed4afed85e6abba878087234746b8f7b5`. Three sealed PASS attempts and 19/19 capture manifest checks. [Compute PASS][cpu-pass] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Tier E ACCEPTED at `371254d7`. Seventeen focused passes. [Delivery](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Tier E ACCEPTED at `764960cb` with accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay checks. [Delivery](20261207-05-gemma-context-spec.md) |

The two December 7 Local deliveries each recorded 5,202 to 5,205 full-suite passes with the same 165 failure/error
IDs (SHA-256 `5e2da229a77a0bf5ef00dfd8d15fcccc1cdded57b64f59d76e607daba8e5fad4`). This round is a queue and status
check. It verified published ancestry, 17/17 files in the Gemma preflight manifest, the signed P.4 launch
commit against the published SSH allowed signers, the digests below and report whitespace. The table carries
the independently reviewed implementation verdicts.

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `67fe132183394c65d6006f3daf01833c2469e7be37c3d84aa1b308fd7b2ed976` |
| Current Gemma card | `90f415ba615165dc5ba73de735ea25d2f00488d8c37af9187b15c9e4f019bec2` |
| Gemma fresh-preflight manifest | `447fa393d4c410abc0e0b20a756a12177817285e0d2033233baab1dc8fd5ab03` |
| Compute checkpoint | `97aa0d12ebf9b8fce132c2617625a3d6399d325acd600e049c13e5b022283e42` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| P.4 spec, signed commit `4b79adc34be97353213ea36217c6b3340f44c43f` | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 signed note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Gemma original-interface spec | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| Gemma corrected-interface spec | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree because writes to the linked
worktree's `FETCH_HEAD` are denied. Left the parked G.5 expansion edits in place. Host state comes from
the timestamped Compute checkpoint and the admitted preflight record. Zero new Local STOPs or submissions.

**Next round.** Fetch the queue and take the first ready Local card. Arms freeze awaits selected and
calibrated A5 artifacts, secondary artifacts and amendment bindings. The gate awaits the exact freeze,
explicit test/evaluation releases and proof checks. D.3b awaits frozen arms, accepted same-job smoke and
separate launch authority. D.3c and further Paper C collection retain their separate stage prerequisites.
[Readiness sheet][readiness]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/4ece804282de321c25e5903a72df0e050b96aa03/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#7-december-2026-a--p4-phase-2-retry-disposition-author
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261128-04-houseprice-cpuset-pass.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261207-72-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/4ece804282de321c25e5903a72df0e050b96aa03/tasks/compute/20261207-03-gemma-context-pilot.md
[preflight]: https://github.com/dowlingwong/Agent_paper_B/blob/1905109ede59f2312b159ceb39debd4fb6a2dde4/docs/r1/reports/gemma_context_fresh_preflight_20261207/RECORD.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
