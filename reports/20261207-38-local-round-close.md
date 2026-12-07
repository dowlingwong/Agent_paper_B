# Local round close after the P.4 exports recheck

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `042623a94032adf31fdb1ac7b68f7c40d090f3b5`.
**Queue** `b8b05c001339f4bee1c1b4df8b9a3e97d763981c`. **Report parent** `64fcab26d706c1ee880c2920e6db22d959a599ff`.
**Delivery branch** `local-report-20261207-queue-b8b05c00`, tip at this report's commit.

- **Local idle.** The new queue delta belongs to Compute card `20261207-06`. Local cards `20261207-01` and `20261207-02` are already accepted and merged in `f8c632f6`. The current Compute and Writer reports contain no new Local handoff. No new Local STOP. [Queue][queue] · [Previous round](20261207-37-local-round-close.md)
- **Houseprice complete.** The reviewed `for: compute` command ran as `tasl2-cpuset-mlgym_houseprice-20261128`. Three distinct sealed attempts on CPUs 0–7 matched the TASL-2 G.1b reference bit for bit and took at most 3.810, 3.858 and 3.848 seconds against S14's 9.486-second ceiling. The driver tip `b5626bf4aa5486395714e30186263ad6cd896af5` is published, tier E **ACCEPTED**, and its base-to-tip suite gained three passes with the same 123 failure and error IDs. Compute's sealed record was independently accepted. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Compute PASS][cpu-pass] · [Acceptance recheck][cpu-review]
- **P.4 exports published.** For run `trackp-p4-p2-a5-20261206-a`, the grid sealed 396/396 cells, then selection and calibration finished for ten folds. The independent recheck `adb88bb1c2353dc2db70a5cece0d82bf38814d2d` of Compute tip `9469229f80254f35f72ee64f4b841887f17ffc0a` is **ACCEPTED WITH MINORS** and confirms `kev-4b/pooled` as primary. The 8,851-path seal covers 403 attempt directories including the seven preserved pre-retry trees. [Independent recheck][review]
- **Compute running on Ada at 19:25 UTC.** P.4 learning `p4p2-learning-retry2-20261207` (pane PID `404799`, GPUs 0–7) was at 43/72 cells, with zero fit failures in its current attempt. Check `learning.status` for `DONE`, then the sanitized readout, learning seal, total cost and independent review. Two pre-fit STOP scenes are preserved. [Compute checkpoint][compute]
- **Gemma submitted and waiting.** Detached driver `gemma-context-cifar10-20261207` (pane PID `702888`) was in `WAIT_LEARNING` with zero campaign attempts started. It waits for P.4 learning `DONE` and empty Ada GPUs 5 and 6, then repeats preflight and smokes. Check `launch.status` and `launch.log` through Compute. [Compute checkpoint][compute]

## Checks

Verified the reviewed driver tip is an ancestor of published main. Recomputed SHA-256 values against committed bytes and checked the export manifests. The seal check is of committed metadata. Compute owns verification of the private artifact tree. This report adds no code. Full-suite and independent review evidence for completed tasks is in their linked deliveries.

| Record | SHA-256 | Checks |
| --- | --- | --- |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` | Independent recheck ACCEPTED |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` | Published hash agrees with PLAN |
| P.4 export content manifest | `9b71659af04bf9107f164fed31b10cab0d76168d81fb155225a6f6e95ae0db52` | 74/74 |
| P.4 export delivery manifest | `f5d89456e5495eec4156f9c31701ec2a111bdc1b1bb0766ffbdc749937c284a7` | 96/97, `drivers/scope-test.out` missing |
| P.4 learning-fix manifest | `752d163e0ac887d52d292c5a8a3bb99d0d11b1c5ef3d034c0067fc1bc5ab04a2` | 35/38, two STOP logs and `captures/smoke.out` missing |
| P.4 seal manifest | `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3` | 8,851 unique paths |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` | Current §10 |
| Next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` | Published path under `docs/r1/runbooks/` |
| Coordinator STATE | `b61210d6e1c4ae317e948184840a5621223767f1de22bb9d339d52cb3269b0c7` | Latest queue |

## Next round

- **P.4 arm pins and arms freeze.** Compute card `20261207-06` tracks MINOR-A–D and the reviewed learning readout. In particular, MINOR-C requires the 20 launcher-written build receipts to be sealed or exported before the pins cite them. After the reviewed records arrive, Local prepares the `trackp_p4_arm_pin/` entries. Freeze also needs secondary artifacts and amendment bindings. The gate awaits the accepted freeze, separate test and evaluation releases, and proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority. [Compute card][exports] · [Freeze readiness][readiness]
- **Idle capacity.** At the Compute checkpoint, deepthought/deepthought2 CPUs were idle for Paper B, TASL-2 was idle and TASL-7 was free and awaiting an eligible card. The next TASL-7 occupancy sample is due around 22:46 UTC. HTCondor showed zero Paper B jobs and Paper A `760193.0` held. [Compute checkpoint][compute]
- **Other dependencies.** The G.5 monitor and repeat list need signed disposition and routing. A larger G.5 audit host set needs admission, CPU attestation, a signed addendum and re-review. HPO-REF, D.3c and further Paper C collection have separate stage prerequisites. [Previous round](20261207-37-local-round-close.md)

**Decided alone.** Used isolated Git metadata inside the assigned worktree because writes to its linked `FETCH_HEAD` were denied. Left the parked G.5 edits in place. Host state is from committed owner reports. This round submitted zero jobs and opened zero sealed partitions.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b8b05c001339f4bee1c1b4df8b9a3e97d763981c/STATE.md
[cpu-pass]: https://github.com/dowlingwong/Agent_paper_B/blob/e48bb63d9655934355794bb33def8fb19aff3c48/reports/20261128-04-houseprice-cpuset-pass.md
[cpu-review]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/adb88bb1c2353dc2db70a5cece0d82bf38814d2d/docs/r1/reviews/P4_PHASE2_EXPORTS_RECHECK_20261207.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/ad01c319c0cc2e34e0408b1f7da6fab6941fe644/reports/20261207-74-p4-exports-gemma-launch.md
[exports]: https://github.com/dowlingwong/Agent_paper_B/blob/b8b05c001339f4bee1c1b4df8b9a3e97d763981c/tasks/compute/20261207-06-p4-grid-exports.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
