# Local round close after the Gemma waiter was recorded

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `042623a94032adf31fdb1ac7b68f7c40d090f3b5`. **Queue** `ed486168d1dcadc45ad87a7eaeb15fe04179e9f5`. **Report parent** `7594061887539bb15a0c7f34635c4bbcca96e4fe`. **Delivery branch** `local-report-20261207-queue-ed486168`, tip at this report's commit.

- **Local idle.** The coordinator added the Gemma waiter status to `STATE.md`. The `tasks/local` tree is identical to the one checked in the previous round. The Kev decision-value and Gemma desk cards `local/20261207-01` and `-02` are accepted and published in `f8c632f6`. The latest Compute and Writer reports have no new Local handoff. [Queue][queue] · [Previous round](20261207-38-local-round-close.md) · [Writer checkpoint][writer]
- **Houseprice complete.** The exact `for: compute` handoff ran as `tasl2-cpuset-mlgym_houseprice-20261128`. All three independently accepted sealed attempts used CPUs 0–7, matched the TASL-2 G.1b reference bit for bit and stayed within S14's 9.486-second ceiling (3.810, 3.858 and 3.848 seconds). Driver tip `b5626bf4aa5486395714e30186263ad6cd896af5` is on published main and was independently **ACCEPTED**. The serial full suite moved from 5,013 to 5,016 passes with identical 120 failure and 3 error IDs. The receipt manifest verifies 19/19. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Compute PASS][cpu-pass] · [Independent recheck][cpu-review]
- **P.4 learning running at the last Compute checkpoint.** Ada tmux `p4p2-learning-retry2-20261207`, pane PID `404799`, was at 43/72 cells as of 19:25 UTC with zero fit failures in the current attempt. Check `learning.status` for `DONE`, then the sanitized readout, learning tree seal, consolidated cost and independent review under `compute/20261207-06`. Two pre-fit STOP scenes are preserved. [Compute checkpoint][compute] · [Export card][exports]
- **Gemma submitted and waiting.** Detached driver `gemma-context-cifar10-20261207`, pane PID `702888`, was in `WAIT_LEARNING` with zero campaign attempts started. It waits for P.4 learning `DONE` and empty Ada GPUs 5 and 6, then repeats preflight and smokes. Check `launch.status` and `launch.log` through Compute. [Compute checkpoint][compute] · [Queue][queue]
- **Idle capacity.** At the Compute checkpoint, deepthought and deepthought2 CPUs were idle for Paper B, TASL-2 was idle and TASL-7 was free and awaiting an eligible card. Check the TASL-7 occupancy sample due around 22:46 UTC. HTCondor had zero Paper B jobs and Paper A `760193.0` held. [Compute checkpoint][compute]

## Checks and next dependencies

This round checked the published task and review ancestry, queue delta, and public Git-tree hashes. P.4 run `trackp-p4-p2-a5-20261206-a` sealed 396/396 cells, followed by selection and calibration for ten folds. Independent recheck `adb88bb1c2353dc2db70a5cece0d82bf38814d2d` of `9469229f80254f35f72ee64f4b841887f17ffc0a` is **ACCEPTED WITH MINORS** and confirms `kev-4b/pooled` as primary. This report-only round used Git and digest checks. The code tests and accepted verdicts are in the linked original deliveries. [Independent exports recheck][review]

| Record | SHA-256 | Checks |
| --- | --- | --- |
| Coordinator STATE | `87ae7090c8a03b33f32ccb697facf7d10d0018792c85a02318b4fd1c82f56912` | Latest queue, only the Gemma waiter entry added |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` | Current §10 |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` | Published path under `docs/r1/runbooks/` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` | Matches PLAN |
| P.4 content manifest | `9b71659af04bf9107f164fed31b10cab0d76168d81fb155225a6f6e95ae0db52` | 74/74 |
| P.4 delivery manifest | `f5d89456e5495eec4156f9c31701ec2a111bdc1b1bb0766ffbdc749937c284a7` | 96/97, `drivers/scope-test.out` missing |
| P.4 seal manifest | `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3` | 8,851 unique paths in the published manifest |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` | Independent recheck ACCEPTED |

- **A5 pins and arms freeze.** Compute owns MINOR-A–D and the reviewed learning readout. MINOR-C requires sealing or exporting the 20 launcher-written build receipts. Local's `trackp_p4_arm_pin/` unit follows the accepted inputs. The freeze also needs secondary artifacts and amendment bindings. The gate awaits the accepted freeze, separate test and evaluation releases, and proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. [Export card][exports] · [Freeze readiness][readiness]
- **Other dependencies.** The G.5 monitor and repeat list need signed disposition and routing. Additional G.5 audit hosts need admission, CPU attestation, a signed addendum and re-review. HPO-REF awaits its signed stage launcher. D.3c and further Paper C collection have separate stage prerequisites. The T1 manuscript delivery is pending coordinator review. [Previous round](20261207-38-local-round-close.md) · [Writer checkpoint][writer]

**Decided alone.** Used isolated Git metadata after the assigned worktree denied writes to the shared `FETCH_HEAD`. Preserved the parked G.5 expansion edits and checked that the corresponding binding unit was published. Host status comes from committed owner reports. This round submitted zero jobs and opened zero sealed partitions. No new Local STOP.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ed486168d1dcadc45ad87a7eaeb15fe04179e9f5/STATE.md
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261128-04-houseprice-cpuset-pass.md
[cpu-review]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/adb88bb1c2353dc2db70a5cece0d82bf38814d2d/docs/r1/reviews/P4_PHASE2_EXPORTS_RECHECK_20261207.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ad01c319c0cc2e34e0408b1f7da6fab6941fe644/reports/20261207-74-p4-exports-gemma-launch.md
[exports]: https://github.com/dowlingwong/Agent_paper_B/blob/ed486168d1dcadc45ad87a7eaeb15fe04179e9f5/tasks/compute/20261207-06-p4-grid-exports.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/2be723186e27173f235b88ee2d64094da367715f/reports/20261207-writer-queue-ed486168.md
