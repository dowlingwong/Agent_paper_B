# Local round close after the Gemma dispatch update

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`.
**Queue** `5c900c181510a0741798e3f4fcd961d8862951a9`. **Report parent** `9f4b891d9e3a3540de03eab149a7112970cd01df`.
**Delivery branch** `local-report-20261207-queue-5c900c181`, whose tip adds this report.

- **Local idle.** The new queue tip changes Compute's Gemma card. No Local card changed. Both December 7 Local deliveries are published in `f8c632f6`, and the reviewed Kev CPU aggregate is published in `19c40f6b4`. The Paper C support and precision design is published in `1afcfd84c`. The latest Compute and Writer reports have no Local handoff. [Queue][queue] · [Kev delivery](20261207-04-kev-decision-value.md) · [Gemma delivery](20261207-05-gemma-context-spec.md) · [Paper C delivery](20261206-31-paperc-digits-support-precision.md)
- **Houseprice complete.** The reviewed `for: compute` handoff ran as `tasl2-cpuset-mlgym_houseprice-20261128`. All three sealed attempts on CPUs 0–7 matched the TASL-2 G.1b reference bit for bit. Their maxima were 3.810, 3.858 and 3.848 seconds against S14's 9.486-second ceiling. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Compute PASS][cpu-pass]
- **P.4 running on Ada.** At 17:28:49 UTC, `compute/20261207-04` recorded 377/396 total grid cells sealed, including the two pre-relaunch completions and all seven ratified retries. Three fits were active and 16 cells pending, with 115.1401 held device-hours in the sealed cells and zero new STOPs. Check tmux `p4p2-grid-retry-20261207`, pane PID `2772796` and driver PID `2772800`, then the selection, calibration and learning statuses. The coordinator routes combined independent review of the launch, STOP, relaunch, hold and final grid records. [Compute snapshot][compute] · [Signed PLAN][plan]
- **Gemma ready for Compute admission under the updated card.** The coordinator's 19:00 update directs `compute/20261207-03` to take two idle RTX 6000 Ada cards after fresh preflight and smokes. The prior Compute snapshot found no tmux session, pilot process or journal entry for `gemma-context-cifar10-20261207` and records an eight-card P.4 learning stage. Compute should check that key again and confirm that the pilot window fits around P.4 select/calibrate and learning before submission. Static preflight `38c13b1d1e266f0d1113752a14e798b8da129e30` verified 5/5 manifest entries. [Updated card][gemma] · [Compute snapshot][compute]
- **Idle or pending.** Deepthought and TASL-2 were idle for Paper B. TASL-7's GPU was free at 17:20 UTC and awaits a card that can use it. The next occupancy sample is due around 22:46 UTC. Both deepthought2 GPUs had foreign processes. HTCondor had zero Paper B requests, with Paper A `760309.0` running and `760193.0` held. G.5's monitor and repeat list await a signed disposition and routing. The parked extra-host work awaits admission, CPU attestation, a signed addendum and re-review. HPO-REF awaits its signed stage launcher. [Compute snapshot][compute] · [Repeat-list proposal](20261127-07-rows-g.md) · [Extra-host STOP](20261127-06-g5-audit-hosts-stop.md) · [HPO-REF delivery](20261127-15-d3-hpo-ref-resume.md)

| Published unit | Delivery branch and tip | Tests and independent verdict |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes, identical 179 failure and 26 error IDs. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes, identical 123 failure and error IDs. [Delivery](20261127-27-houseprice-two-attempts.md) |
| `compute/20261127-33` item 1 | `compute-houseprice-cpuset-20261128` @ `e1a16d59e298d1fb869f535d04dee60627046fda` | ACCEPTED at `280d846ed4afed85e6abba878087234746b8f7b5`. Three sealed PASS attempts and 19/19 capture manifest checks. [Compute PASS][cpu-pass] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Tier E ACCEPTED at `371254d7`. Seventeen focused passes. [Delivery](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Tier E ACCEPTED at `764960cb` with accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay checks. [Delivery](20261207-05-gemma-context-spec.md) |

The December 7 Local deliveries recorded 5,202 to 5,205 full-suite passes with the same 165 failure/error IDs
(SHA-256 `5e2da229a77a0bf5ef00dfd8d15fcccc1cdded57b64f59d76e607daba8e5fad4`). This status report adds no
implementation or new evidence. This round checked published ancestry, Git-object digests, the P.4 launch commit's
SSH signature against the published allowed signers, and report whitespace. The table records the existing units'
independent verdicts.

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Coordinator STATE | `ee7c1abfec4e60f7d1f1c9089a4c029f3ba18d2f9ced314fc2b839f12988ab8c` |
| Updated Gemma Compute card | `d0b6612b5ef1474d96dfaa736695582dc52dc3d1efb9d0743b92c8451d5e84f3` |
| Compute snapshot | `97aa0d12ebf9b8fce132c2617625a3d6399d325acd600e049c13e5b022283e42` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| P.4 spec, signed commit `4b79adc34be97353213ea36217c6b3340f44c43f` | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 signed note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Gemma original-interface spec | `b354fd3419eaf28ee8b6a6243e1f54c7c261583c360f09f43daeb1b5e1eeebcd` |
| Gemma corrected-interface spec | `5c7b057960fee6c0d809d2686a338e23012814400892df3795946a44aef1783e` |

**Decided alone.** Fetched and wrote the report through isolated Git metadata in the assigned worktree because
the linked worktree's shared `FETCH_HEAD` is write-protected. Kept the parked G.5 expansion edits in place.
Compute's timestamped record supplies the last observed host and journal status. Zero new Local STOPs or submissions.

**Next round.** Re-fetch and take the first ready Local card. Arms freeze awaits selected and calibrated A5 artifacts,
secondary artifacts and amendment bindings. The gate awaits the exact freeze, explicit test/evaluation releases and
proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. D.3c and further
Paper C collection retain their separate stage prerequisites. [Readiness sheet][readiness]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/5c900c181510a0741798e3f4fcd961d8862951a9/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#7-december-2026-a--p4-phase-2-retry-disposition-author
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261128-04-houseprice-cpuset-pass.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261207-72-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/5c900c181510a0741798e3f4fcd961d8862951a9/tasks/compute/20261207-03-gemma-context-pilot.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
