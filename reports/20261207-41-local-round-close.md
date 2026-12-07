# Local round close after P.4 learning completed and Gemma stopped

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `042623a94032adf31fdb1ac7b68f7c40d090f3b5`. **Queue** `386a6349bf1f448bbad085084ce7c482aad8d164`. **Report parent** `5145eea9699ab08dcf65129170ecfa18ca2aac0b`. **Report branch** `local-report-20261207-queue-556ce956`, tip at the commit adding this report.

- **Local idle.** The `tasks/local` tree is unchanged from the previous round. Kev and Gemma desk cards `local/20261207-01` and `-02` are accepted and published in `f8c632f6`. The newer Compute and Writer reports record no ready Local handoff. [Queue][queue] · [Previous round](20261207-40-local-round-close.md) · [Writer checkpoint][writer]
- **Houseprice closed.** `local/20261126-01` and the driver follow-up `local/20261127-27` are published. Tip `b5626bf4aa5486395714e30186263ad6cd896af5` was independently **ACCEPTED**. The serial full suite moved from 5,013 to 5,016 passes with identical 120 failure and 3 error IDs. Compute used the exact `for: compute` handoff for `tasl2-cpuset-mlgym_houseprice-20261128`. All three independently accepted sealed attempts used CPUs 0–7, matched the TASL-2 G.1b reference bit for bit and met the signed 9.486-second ceiling (3.810, 3.858 and 3.848 seconds). The receipt manifest verified 19/19. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Independent recheck][cpu-review]
- **P.4 learning complete, independent review pending.** Ada session `p4p2-learning-retry2-20261207` reached `DONE` at 20:48:26 UTC with 72/72 cells and an owner-verified 1,872-entry seal. Learning tip `c333f233d9b0cfbb6aaec09b5feba4d2f5885530` contains the post-erratum fix `9080486a3d5300fede107a51ddc4c6f037d9fe53`. The prior grid export recheck accepted with minors and confirmed `kev-4b/pooled` as primary. Independent acceptance and publication of the new inputs precede Local's `trackp_p4_arm_pin/` unit. [Exports card][exports] · [Compute checkpoint][compute]
- **Gemma stopped.** Driver `gemma-context-cifar10-20261207` (recorded waiter PID `702888`) hit `PILOT_STOPPED original 33210101 rc=1` at 20:49:26 UTC. The first baseline lacked permission to join its worker cgroup. The owner recorded zero calls, worker runs and audits. STOP tip `a66a9246cdaa576cf4715b4d79ad2bae02a4b125` awaits independent review and a coordinator fix card before any new attempt. [Compute checkpoint][compute]
- **Idle capacity and other jobs.** Compute reported Ada GPUs 0–7, deepthought CPU and TASL-2/TASL-7 GPUs idle, with zero Paper B HTCondor jobs. Paper A `760311.0` was running and `760193.0` was held. Next Compute check is the TASL-7 occupancy sample around 22:46 UTC. [Compute checkpoint][compute]

## Checks and next dependencies

The desk check read the published plan and runbook, checked Git ancestry and queue deltas, and verified the committed P.4 learning manifest (160/160), aggregate cell manifest (144/144), post-erratum manifest (1/1), grid exports manifest (120/120), learning-fix manifest (42/42) and Gemma STOP manifest (23/23). It reproduced the learning tree manifest digest and entry count. Verification of the 1,872 referenced files on Ada comes from Compute. This is a report-only round. The code suite and independent verdicts are recorded against the existing task deliveries, and the new Compute tips remain in the coordinator's review queue.

| Record | SHA-256 |
| --- | --- |
| Coordinator STATE | `f75f95a347aeeccfb373a6fb13f4df6e6438d4f49eece102b47863b570bdacf4` |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Compute checkpoint | `ae817ef2e50975b1660749d45ef69f1191b3f91e47ac7067c3d95525c3e75f0a` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Learning record manifest | `789a94edab8f928522794d7473e5085b21f9d6b91a03e94f6e31e14223162ec3` |
| Learning tree seal manifest | `0288f5e5590f88c385ea2da8847a968e2acd305b9deeeaec65b8f75c9f959a93` |
| Learning readout JSON | `05269235f59a8c3d3990ad962d36771f656107ccf0d9863f0e2a3ccec5b285f2` |
| P.4 post-erratum manifest | `f14d3242ff74d5ba43826ef4a0eb1cadc207b830a6f7b7c47670c2844b87ca47` |
| Gemma STOP manifest | `d895ac506dbcf6e30fd8dc00f2c0417c75901f6a48e557effd04df298be83c7c` |

- **Freeze and downstream work.** A5 pins, secondary artifacts and amendment bindings precede the freeze. The gate awaits the accepted freeze, separate test and evaluation releases, and applicable proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority under either gate verdict. D.3c, HPO-REF and further Paper C collection have separate launch prerequisites. [Readiness sheet][readiness]
- **Other pending items.** The accepted rows-(g) inventory's G.5 monitor and repeat list need signed disposition and routing. Additional audit hosts need admission, CPU attestation, a signed addendum and re-review. The T1 manuscript delivery awaits coordinator tier-D review. [Rows-(g) delivery](20261127-07-rows-g.md) · [Writer checkpoint][writer]

**Decided alone.** Used isolated Git metadata inside the assigned worktree after a `FETCH_HEAD` write was denied. Preserved the parked G.5 expansion edits and confirmed the corresponding binding unit is published. Host status comes from committed Compute records. Zero jobs submitted, zero sealed partitions opened and zero new Local STOPs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/386a6349bf1f448bbad085084ce7c482aad8d164/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/556ce95628517821d32668ecb32739b1ce304c8b/reports/20261207-76-p4-learning-gemma-stop.md
[exports]: https://github.com/dowlingwong/Agent_paper_B/blob/386a6349bf1f448bbad085084ce7c482aad8d164/tasks/compute/20261207-06-p4-grid-exports.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/838408bc9803c70a835316b423c078df7e553597/reports/20261207-writer-queue-556ce956.md
[cpu-review]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
