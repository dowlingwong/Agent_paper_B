# Local queue close at the 252-cell P.4 checkpoint

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`.
**Queue** `8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7`. **Report parent** `8a26faeb210d9bcb4d3acf58a3cc3fd0f3d68df2`.
**Delivery branch** `local-report-20261207-queue-b05cf912`. The commit containing this report is its tip. [Queue][queue] · [Previous round](20261207-30-local-round-close.md)

- **Local idle.** Both December 7 Local cards are published via `f8c632f6`. The Kev CPU handoff completed on deepthought and its independently accepted aggregate is published at `19c40f6b4`. No new Local card follows these in the fetched queue. [Kev delivery](20261207-04-kev-decision-value.md) · [Gemma delivery](20261207-05-gemma-context-spec.md)
- **Houseprice complete.** The exact `for: compute` rerun command was delivered and used for `tasl2-cpuset-mlgym_houseprice-20261128`. Compute recorded three distinct, deterministic seals on CPUs 0–7, each bit-identical to the declared TASL-2 G.1b reference. The per-attempt maxima 3.810, 3.858 and 3.848 seconds satisfy the signed 9.486-second ceiling. The two driver fixes and accepted PASS record are ancestors of published main. [Handoff](20261127-27-houseprice-two-attempts.md) · [Compute PASS][cpu-pass]
- **P.4 running on Ada.** At 15:03:35 UTC Compute recorded **252/394** seals, eight active fits and 101.5653 held GPU-hours under `trackp-p4-p2-a5-20261206-a`. Existing tmux key `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. The seals include the seven ratified retries. The driver had no new STOP and selection and calibration were pending grid completion. The coordinator routes combined independent review of the final grid and its launch, STOP, relaunch and hold records. [Compute snapshot][compute] · [Signed PLAN][plan]
- **Gemma blocked on capacity.** `compute/20261207-03` needs two free RTX 6000 Ada cards and fresh endpoint and isolated-worker smokes. All eight cards were leased to P.4 at the checkpoint. Static preflight `38c13b1d1e266f0d1113752a14e798b8da129e30` is staged with 5/5 manifest entries verified. The tmux session and journal key `gemma-context-cifar10-20261207` were absent. TASL-7 was idle and the current pilot spec binds Ada. [Compute snapshot][compute] · [Compute card][gemma]
- **Other idle and pending work.** TASL-2, TASL-7 and deepthought were idle for Paper B. Both deepthought2 GPUs had foreign processes. Compute saw no Paper B HTCondor job and recorded Paper A `760305.0` running and `760193.0` held. G.5's accepted rows-(g) inventory is complete. Its monitor and repeat list need signed disposition and coordinator routing, the parked extra-host unit needs admission, CPU attestation, a signed addendum and independent re-review, and the accepted HPO reference runner needs a signed stage launcher. [Rows (g)](20261127-07-rows-g.md) · [Audit-host STOP](20261127-06-g5-audit-hosts-stop.md) · [HPO runner](20261127-15-d3-hpo-ref-resume.md) · [Compute snapshot][compute]

| Published delivery | Branch and tip | Tests and independent verdict |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes with identical 179 failure and 26 error IDs. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes with identical 123 failure and error IDs. [Delivery and hashes](20261127-27-houseprice-two-attempts.md) |
| `compute/20261127-33` item 1 | `compute-houseprice-cpuset-20261128` @ `e1a16d59e298d1fb869f535d04dee60627046fda` | ACCEPTED at `280d846ed4afed85e6abba878087234746b8f7b5`. Three sealed PASS attempts and 19/19 capture manifest checks. [Compute PASS][cpu-pass] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Tier E ACCEPTED at `371254d7`. Seventeen focused passes. [Delivery](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Tier E ACCEPTED at `764960cb`, with accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery](20261207-05-gemma-context-spec.md) |

The two December 7 Local deliveries each recorded 5,202 to 5,205 full-suite passes with identical 165 failure and error IDs. The coordinator's merge recorded six additional passes with identical failure IDs. This status-only report was checked for published ancestry, SHA-256 bindings and whitespace. Repository tests and independent review are inapplicable to this report.

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice derived check spec | `323434a3d597f4a2900816ffff1d32cadbc7f3b6848b4c2bfad00da22334652d` |
| Coordinator STATE | `9a1ff2d2e3631817e75199a72b8755a3d0f9f881396c0206a2d11b46ea740498` |
| P.4 spec, signed commit `4b79adc34be97353213ea36217c6b3340f44c43f` | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 signed note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Compute snapshot | `699db178eaec2133ab0930ff4f948713c2fbed175f89ae128e22c91233ee4c59` |

**Decided alone.** Used isolated Git metadata in the assigned worktree because the shared `FETCH_HEAD` is write-protected. Preserved the parked expansion drafts and used Compute's time-stamped host and journal checks. Zero submissions and zero new Local STOPs.

**Next round.** Fetch the queue and reports and take the first ready Local card. Check the existing P.4 driver and Gemma's admission dependency with Compute. Arms freeze awaits trained and calibrated fits, secondary artifacts and amendment bindings. The gate requires a separate explicit test release and proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. D.3c and further Paper C collection have stage prerequisites. [Readiness sheet][readiness]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#7-december-2026-a--p4-phase-2-retry-disposition-author
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/b05cf912e893bb13d00e60a4e9c979e29b1c9d23/reports/20261128-04-houseprice-cpuset-pass.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/b05cf912e893bb13d00e60a4e9c979e29b1c9d23/reports/20261207-68-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/tasks/compute/20261207-03-gemma-context-pilot.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
