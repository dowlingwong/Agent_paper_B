# Local round close after the P.4 hold release

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Research base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`.
**Queue** `8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7`. **Report parent** `ac880e9cb1c0611a0787611735f0d325ecd2a189`.
The commit containing this report is the tip of `local-report-20261207-queue-235155b5`. [Queue][queue] · [Previous round](20261207-27-local-round-close.md)

- **Local is idle.** Both December 7 desk deliveries are on published main. The accepted `local/20261126-07` inventory is complete. Its G.5 monitor and repeat-list work waits for a signed repeat disposition and coordinator routing. The parked `local/20261126-06` audit-host unit needs admission and CPU attestation, signed addendum binding and re-review. The accepted HPO reference runner awaits a signed stage launcher. [Rows (g) handoff](20261127-07-rows-g.md) · [Audit-host STOP](20261127-06-g5-audit-hosts-stop.md) · [HPO runner](20261127-15-d3-hpo-ref-resume.md)
- **Houseprice is complete.** The two driver fixes and accepted PASS record are on main. Run `tasl2-cpuset-mlgym_houseprice-20261128` supplied three deterministic, reference-identical seals on CPUs 0–7. Maxima were 3.810, 3.858 and 3.848 seconds against the signed 9.486-second ceiling. The completed `for: compute` handoff contains the exact rerun command. [Handoff](20261127-27-houseprice-two-attempts.md) · [PASS review][houseprice]
- **P.4 is running on Ada.** The author ratified all seven retries in `R1-P4-PHASE2-RETRY-A`, and Compute released the hold on the existing driver. Compute counted 179/394 seals, eight active fits and 88.0901 held GPU-hours at 13:20:45 UTC. Recheck run `trackp-p4-p2-a5-20261206-a`, tmux `p4p2-grid-retry-20261207`, pane PID `2772796` and driver PID `2772800`. After the grid seals, the existing driver can select and calibrate. The coordinator owns independent review of the launch, STOP, relaunch and hold records with the final grid record. [Signed PLAN][plan] · [Compute snapshot][compute]
- **Gemma waits for two Ada cards.** `compute/20261207-03` has a passing static preflight at `38c13b1d1e266f0d1113752a14e798b8da129e30` (manifest SHA-256 `3be34ab44671e365d695ed70fe0e2f955d08d328a57524719878a94733221617`, 5/5 reverified). Compute found no `gemma-context-cifar10-20261207` journal key or process. Recheck the journal and two-card admission before the endpoint and isolated-worker smokes. TASL-7's RTX 4090 is idle after the NVML repair. Using it for the Gemma comparison would require a reviewed spec change. [Compute snapshot][compute] · [TASL-7 card][tasl7]
- **Other lanes.** Deepthought and TASL-2 were idle for Paper B. Deepthought2 had foreign occupancy. HTCondor IDs `760193.0` (held) and `760304.0` (running) are Paper A. The Kev CPU result and A3/A1/A2 train/dev fits are published. Arms freeze awaits A5 outputs, secondary arms, amendment bindings and host checks. The gate awaits explicit release. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. D.3c and further Paper C collection have their own stage prerequisites. [Compute snapshot][compute] · [Readiness sheet][readiness]

| Published card | Branch and tip | Tests and independent verdict |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes, identical 179 failure and 26 error IDs. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes, identical 123 failure and error IDs. [Delivery and hashes](20261127-27-houseprice-two-attempts.md) |
| `compute/20261127-33` item 1 | `compute-houseprice-cpuset-20261128` @ `e1a16d59e298d1fb869f535d04dee60627046fda` | ACCEPTED at `280d846ed4afed85e6abba878087234746b8f7b5`. Three sealed PASS attempts and 19/19 capture manifest checks. [Compute report][cpu-pass] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Tier E ACCEPTED at `371254d7`. Seventeen focused passes. [Delivery and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Tier E ACCEPTED at `764960cb` with an accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery and hashes](20261207-05-gemma-context-spec.md) |

Each December 7 desk branch recorded 5,202 to 5,205 full-suite passes with identical 165 failure and error IDs.
The coordinator's combined merge recorded six additional passes with identical failure IDs.

| Rehashed object | SHA-256 |
| --- | --- |
| PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Signed P.4 phase-2 note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Coordinator STATE | `9a1ff2d2e3631817e75199a72b8755a3d0f9f881396c0206a2d11b46ea740498` |
| Coordinator AUTHOR | `e36851bb2213ee0f073c7a96a7e524b287901dd0c5454cc8937f9f6f92ce0c4d` |
| Compute snapshot | `3fe04155b9b263b199e06d3cf4ae02789d34ce5b0018c82e0e33f6707b9e6fdf` |

**Decided alone.** Used isolated Git metadata in the assigned worktree after its shared `FETCH_HEAD` was write-protected.
Preserved the parked expansion drafts and verified publication of the accepted implementation. Checked Git ancestry and
binding hashes against fetched refs. Host observations come from Compute's time-stamped records. This round was a queue
reconciliation with no new research unit, full-suite run, evidence read, submission or Local STOP.

**Next round.** Fetch the queue and reports, check the existing P.4 run and Gemma's admission dependency with Compute,
and take the first ready Local card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#10-open-decisions
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/235155b5ca492ee4ef2aa3d357b93bc208b2b886/reports/20261128-04-houseprice-cpuset-pass.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/235155b5ca492ee4ef2aa3d357b93bc208b2b886/reports/20261207-65-p4-hold-released.md
[tasl7]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/tasks/compute/20261207-05-tasl7-available.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
