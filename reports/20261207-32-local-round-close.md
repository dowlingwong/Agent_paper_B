# Local queue close at the 282-cell P.4 checkpoint

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `b9a8c6120bf8465f5019e6aad10f261c56dfb925`.
**Queue** `8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7`. **Report parent** `3018009fc2d29632e97031c71e989cd4bea0d29a`.
**Delivery branch** `local-report-20261207-queue-d4f60884`. The commit containing this report is its tip. [Queue][queue] · [Previous round](20261207-31-local-round-close.md)

- **Local idle.** The newest cards, `local/20261207-01` and `local/20261207-02`, are published in `f8c632f6`. The Kev CPU handoff completed on deepthought and the independently accepted aggregate is published in `19c40f6b4`. The queue has no further runnable Local card. [Kev delivery](20261207-04-kev-decision-value.md) · [Gemma delivery](20261207-05-gemma-context-spec.md)
- **Houseprice complete.** The reviewed `for: compute` command produced `tasl2-cpuset-mlgym_houseprice-20261128`. Compute sealed three deterministic attempts on CPUs 0–7, each bit-identical to the declared TASL-2 G.1b reference. The per-attempt maxima were 3.810, 3.858 and 3.848 seconds against the signed 9.486-second ceiling. The two driver fixes, PASS and independent acceptance are on published main. [Handoff](20261127-27-houseprice-two-attempts.md) · [Compute PASS][cpu-pass]
- **P.4 running on Ada.** At 15:38:46 UTC Compute reported **282/394 sealed** (seven ratified retries included), seven active fits and 105.9839 held GPU-hours for `trackp-p4-p2-a5-20261206-a`. Existing tmux key `p4p2-grid-retry-20261207`, pane PID `2772796`, driver PID `2772800`. The driver was active, with no new STOP and selection/calibration pending. Check those same IDs next round. At 394 seals, check selection and calibration, then route the grid and the launch, STOP, relaunch and hold records for combined independent review. [Compute snapshot][compute] · [Signed PLAN][plan]
- **Gemma blocked on capacity.** `compute/20261207-03` needs two free RTX 6000 Ada cards and fresh endpoint and isolated-worker smokes. Static preflight `38c13b1d1e266f0d1113752a14e798b8da129e30` is staged with 5/5 manifest entries verified. The tmux session and journal key `gemma-context-cifar10-20261207` were absent. Verify admission and that key before launch. [Compute snapshot][compute] · [Compute card][gemma]
- **Idle and pending.** TASL-2, TASL-7 and deepthought were idle for Paper B. Both deepthought2 GPUs had foreign processes. Compute reported no Paper B HTCondor jobs and recorded Paper A `760305.0` running and `760193.0` held. G.5's monitor and repeat list await signed disposition and coordinator routing, the parked extra-host unit awaits admission, CPU attestation, a signed addendum and re-review, and the accepted HPO reference runner awaits a signed stage launcher. [Compute snapshot][compute] · [Rows (g)](20261127-07-rows-g.md) · [Audit-host STOP](20261127-06-g5-audit-hosts-stop.md) · [HPO runner](20261127-15-d3-hpo-ref-resume.md)

| Published delivery | Branch and tip | Tests and independent verdict |
| --- | --- | --- |
| `local/20261126-01` | `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528` | ACCEPTED. Six focused passes. Full suite 3,918 to 3,924 passes with identical 179 failure and 26 error IDs. [Delivery](20261126-01-cpuset-fix.md) |
| `local/20261127-27` | `mac-houseprice-cpuset-count-20261127` @ `b5626bf4aa5486395714e30186263ad6cd896af5` | Tier E ACCEPTED. Three focused passes. Full suite 5,013 to 5,016 passes with identical 123 failure and error IDs. [Delivery](20261127-27-houseprice-two-attempts.md) |
| `compute/20261127-33` item 1 | `compute-houseprice-cpuset-20261128` @ `e1a16d59e298d1fb869f535d04dee60627046fda` | ACCEPTED at `280d846ed4afed85e6abba878087234746b8f7b5`. Three sealed PASS attempts and 19/19 capture manifest checks. [Compute PASS][cpu-pass] |
| `local/20261207-01` | `local-20261207-01-kev-decision-value` @ `7b6c46840d9eb9750d7f1fd2a9fb5c792d26908f` | Tier E ACCEPTED at `371254d7`. Seventeen focused passes. [Delivery](20261207-04-kev-decision-value.md) |
| `local/20261207-02` | `local-20261207-02-gemma-context-spec` @ `f1dcebd8f4e6af316c1afafa92e18ae64029bf9f` | Tier E ACCEPTED at `764960cb`, with accepted cost recheck. Ten focused passes, 82 harness passes and 114/114 replay hashes. [Delivery](20261207-05-gemma-context-spec.md) |

The two December 7 Local deliveries each recorded 5,202 to 5,205 full-suite passes with the same 165 failure/error IDs
(SHA-256 `5e2da229a77a0bf5ef00dfd8d15fcccc1cdded57b64f59d76e607daba8e5fad4`). The coordinator's merge
also recorded identical failure IDs against its own base and six additional passes. This status report's checks
were published ancestry, SHA-256 bindings, P.4 launch signature verification, and whitespace. Release tests and
independent deliverable review apply to units and are recorded above.

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice derived check spec | `323434a3d597f4a2900816ffff1d32cadbc7f3b6848b4c2bfad00da22334652d` |
| Coordinator STATE | `9a1ff2d2e3631817e75199a72b8755a3d0f9f881396c0206a2d11b46ea740498` |
| P.4 spec, signed commit `4b79adc34be97353213ea36217c6b3340f44c43f` | `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| P.4 signed note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Compute snapshot | `7bc6212417cb72669c9647755ddbf85166daaf3f5e59e216318b7afe12f8ebf6` |

**Decided alone.** Fetched through isolated Git metadata in the assigned worktree because shared
`FETCH_HEAD` is write-protected. Preserved the parked expansion drafts and used Compute's time-stamped
host and journal checks. Zero submissions and zero new Local STOPs.

**Next round.** Fetch the queue and reports and take the first ready Local card. Arms freeze awaits the
trained and calibrated A5 artifacts, secondary artifacts and amendment bindings. Gate read awaits separate
explicit release and proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch
authority. D.3c and further Paper C collection retain their separate stage prerequisites. [Readiness sheet][readiness]

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/PLAN.md#7-december-2026-a--p4-phase-2-retry-disposition-author
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/d4f608847209e8484d07b22cb575ae018fc74e74/reports/20261128-04-houseprice-cpuset-pass.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d4f608847209e8484d07b22cb575ae018fc74e74/reports/20261207-69-round.md
[gemma]: https://github.com/dowlingwong/Agent_paper_B/blob/8a7164643d09cb8d77c1915b4cf32d3f5c6f48d7/tasks/compute/20261207-03-gemma-context-pilot.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/b9a8c6120bf8465f5019e6aad10f261c56dfb925/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
