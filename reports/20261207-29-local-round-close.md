# Local round close at the 198-cell P.4 checkpoint

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`.
**Queue** `8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7`. **Report parent** `5d06bef7f2b0be80eaebd453a17ec5e13353e467`.
The commit containing this report is the tip of `local-report-20261207-queue-84b01a0d`. [Queue][queue] · [Previous round](20261207-28-local-round-close.md)

- **Local idle.** Both December 7 desk cards are on published main. The G.5 inventory for `local/20261126-07` is accepted. Its monitor and repeat list need a signed repeat disposition and coordinator routing. The parked additional audit-host unit `local/20261126-06` needs host admission and CPU attestation, a signed addendum binding, and independent re-review. The accepted HPO reference runner awaits a signed stage launcher. [Inventory](20261127-07-rows-g.md) · [Audit-host STOP](20261127-06-g5-audit-hosts-stop.md) · [HPO runner](20261127-15-d3-hpo-ref-resume.md)
- **Houseprice complete.** Both driver fixes and the accepted PASS record are ancestors of published main. Run `tasl2-cpuset-mlgym_houseprice-20261128` recorded three deterministic, reference-identical seals on CPUs 0–7. The attempt maxima were 3.810, 3.858 and 3.848 seconds against the signed 9.486-second ceiling. The completed `for: compute` handoff contains the exact rerun command. [Handoff](20261127-27-houseprice-two-attempts.md) · [PASS record][houseprice]
- **P.4 running on Ada.** At 13:56:35 UTC Compute recorded 198/394 seals, eight active fits and 92.8014 held GPU-hours under `trackp-p4-p2-a5-20261206-a`, tmux `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. The retry record covers exactly seven `attempt-02` cells. The CUDA ordinal check passed on all eight Ada cards, closing M1. Check the existing driver for the remaining seals and subsequent `select`/`calibrate`. The final record carries the launch, STOP, relaunch and hold through independent review. [Signed PLAN][plan] · [Compute report][compute]
- **Gemma blocked on capacity.** `compute/20261207-03` needs two RTX 6000 Ada cards after or alongside P.4. Compute verified the staged static preflight `38c13b1d1e266f0d1113752a14e798b8da129e30` (manifest SHA-256 `3be34ab44671e365d695ed70fe0e2f955d08d328a57524719878a94733221617`, 5/5). The journal key and tmux session `gemma-context-cifar10-20261207` were absent. Recheck both before admission. TASL-7 is available after its NVML repair. The current card binds Ada. [Compute report][compute] · [TASL-7 card][tasl7]
- **Other lanes.** TASL-2 and deepthought were idle for Paper B, and deepthought2 had foreign occupancy. Compute's scheduler snapshot lists no Paper B HTCondor job and records Paper A `760193.0` as held. Arms freeze awaits A5 outputs, secondary arms, amendment bindings and host checks. The gate awaits explicit release. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. D.3c and further Paper C collection have stage prerequisites. [Compute report][compute] · [Readiness sheet][readiness]

| Published card | Delivery branch and tip | Tests and independent verdict |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes, identical 179 failure and 26 error IDs. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes, identical 123 failure and error IDs. [Delivery and hashes](20261127-27-houseprice-two-attempts.md) |
| `compute/20261127-33` item 1 | `compute-houseprice-cpuset-20261128` @ `e1a16d59e298d1fb869f535d04dee60627046fda` | ACCEPTED at `280d846ed4afed85e6abba878087234746b8f7b5`. Three sealed PASS attempts and 19/19 capture manifest checks. [Compute handoff completion][cpu-pass] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Tier E ACCEPTED at `371254d7`. Seventeen focused passes. [Delivery and hashes](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Tier E ACCEPTED at `764960cb` with an accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery and hashes](20261207-05-gemma-context-spec.md) |

Both December 7 Local branches recorded 5,202 to 5,205 full-suite passes with identical 165 failure and error IDs. The coordinator's combined merge recorded six additional passes with identical failure IDs. This round checked the published ancestry and record hashes. New tests and independent review were inapplicable to the queue reconciliation.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Coordinator STATE | `9a1ff2d2e3631817e75199a72b8755a3d0f9f881396c0206a2d11b46ea740498` |
| P.4 signed spec | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 signed note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Compute report | `ea8c21a0c8278bbf67b9550a144c72fd3122218b1d7464cdcb5cc306c9c7c4ed` |

**Decided alone.** Fetched origin through isolated Git metadata in the assigned worktree because the shared `FETCH_HEAD` is write-protected. Left the parked expansion drafts in place. Host state is from Compute's time-stamped report. The round produced this report and issued no job submission or new Local STOP.

**Next round.** Fetch the queue and reports, check the existing P.4 run and Gemma's admission dependency with Compute, and take the first ready Local card.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#7-december-2026-a--p4-phase-2-retry-disposition-author
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/84b01a0d88aa43137b00865401eae95bdd267dab/reports/20261128-04-houseprice-cpuset-pass.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/84b01a0d88aa43137b00865401eae95bdd267dab/reports/20261207-66-p4-grid-m1-closed.md
[tasl7]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/tasks/compute/20261207-05-tasl7-available.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
