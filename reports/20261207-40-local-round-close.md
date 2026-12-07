# Local round close after the P.4 relaunch manifest follow-up

for: coordinator

**Task ID** `local/20261207-queue-recheck`. **Published base** `042623a94032adf31fdb1ac7b68f7c40d090f3b5`. **Queue** `386a6349bf1f448bbad085084ce7c482aad8d164`. **Report parent** `be3fcdbf3dd80521923321de91409da695a1b50f`. **Delivery branch** `local-report-20261207-queue-386a6349`, tip at this report's commit.

- **Local idle.** The coordinator updated `STATE.md` and `compute/20261207-06`. The `tasks/local` tree is identical to the last round, and the latest Compute and Writer reports carry no new Local handoff. Kev and Gemma desk cards `local/20261207-01` and `-02` are accepted and published in `f8c632f6`. The reviewed Kev CPU result (`kev-decision-value-20261207-a1`) and Paper C support and precision design are published in `19c40f6b4` and `1afcfd84c`. [Queue][queue] · [Previous round](20261207-39-local-round-close.md) · [Writer checkpoint][writer]
- **Houseprice complete.** The driver tip `b5626bf4aa5486395714e30186263ad6cd896af5` is published and independently **ACCEPTED**. The serial full suite moved from 5,013 to 5,016 passes with identical 120 failure and 3 error IDs. The exact `for: compute` handoff ran as `tasl2-cpuset-mlgym_houseprice-20261128`. All three independently accepted sealed attempts used CPUs 0–7, matched the TASL-2 G.1b reference bit for bit and stayed within S14's 9.486-second ceiling (3.810, 3.858 and 3.848 seconds). The receipt manifest verified 19/19. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) · [Independent recheck][cpu-review]
- **P.4 learning running at the last owner checkpoint.** Ada session `p4p2-learning-retry2-20261207` was at 68/72, with one fit on GPU 1 (PID `867952` at 20:24 UTC) and three learning cells queued behind it. The 20:40 UTC correction confirms the similarly named completions are grid cells. Check `learning.status` for `DONE`, then the sanitized readout, tree seal and consolidated cost. [Compute checkpoint][compute]
- **Gemma submitted and waiting.** Driver `gemma-context-cifar10-20261207`, pane PID `702888`, was in `WAIT_LEARNING` with zero campaign attempts started. It waits for P.4 learning `DONE` and empty Ada GPUs 5 and 6, then repeats preflight and smokes. Check `launch.status` and `launch.log` through Compute. [Compute checkpoint][compute]
- **Idle capacity.** Compute reported Ada GPUs 0 and 2–7, deepthought and deepthought2 CPUs, TASL-2 and TASL-7 idle. TASL-7 awaits an eligible card and its occupancy sample around 22:46 UTC. The preceding HTCondor checkpoint recorded zero Paper B jobs and Paper A `760193.0` held. [Compute checkpoint][compute] · [Previous round](20261207-39-local-round-close.md)

## Checks and next dependencies

The signed P.4 grid `trackp-p4-p2-a5-20261206-a` sealed 396/396 cells, including seven ratified retries. Published exports `9469229f80254f35f72ee64f4b841887f17ffc0a` received independent **ACCEPTED WITH MINORS** at `adb88bb1c2353dc2db70a5cece0d82bf38814d2d`, confirming `kev-4b/pooled` as primary. Compute submitted the MINOR-A–D follow-up at `40611fdbd54e635dc6347021d9c05d5046e8d062`. This round reproduced the coordinator's stale `PREP.md` digest finding in the relaunch manifest at that tip. The newer exports manifest verified 120/120 in the coordinator's fresh clone. Compute owns the one-line correction or post-erratum manifest and fresh verification. Independent acceptance of the required inputs, including the learning readout, precedes Local's `trackp_p4_arm_pin/` unit. [Exports card][exports] · [Independent exports recheck][review]

| Record | SHA-256 |
| --- | --- |
| Coordinator STATE | `f75f95a347aeeccfb373a6fb13f4df6e6438d4f49eece102b47863b570bdacf4` |
| Published PLAN | `506fb1c90e5c6b8e142d743b3cd816de5cba612fe47f6f5d013b60094184f2ee` |
| Published next-phase runbook | `1ae7db40ad2f4879e2bcfb8415a8724a3e06ee69f81b18b47b52d87d3fb60ce5` |
| Compute checkpoint | `dd17acf05419b99e47711df950c762f3c1882692351d6f46a8cf712a7a69b7c5` |
| Signed P.4 launch note | `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| `PREP.md` in relaunch manifest / actual at `40611fdb` | `497c3d3d7fa5b1d0bc7ae2bd8f733c899780c3102a22a5336bc5a2d4770cddcd` / `066e560c7cc65e8272688ce97bbf31e69831e9307cf34a8ce4deea9a0b950dec` |
| Houseprice driver / PASS record | `8739bc67a455ea6b4fc67109eb2bb9d064d2010c92961879be235a970f952608` / `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

- **Freeze and downstream work.** The freeze needs accepted A5 pins, secondary artifacts and amendment bindings. The gate awaits the accepted freeze, separate test and evaluation releases, and proof checks. D.3b awaits frozen arms, accepted same-job smoke and separate launch authority under either gate verdict. D.3c, HPO-REF and further Paper C collection have their own launch prerequisites. [Readiness sheet][readiness]
- **G.5 and manuscript.** The rows-(g) inventory is accepted. Its proposed G.5 monitor and repeat list need signed disposition and routing. Additional audit hosts need admission, CPU attestation, a signed addendum and re-review. The T1 manuscript delivery awaits coordinator tier-D review. [Rows-(g) delivery](20261127-07-rows-g.md) · [Writer checkpoint][writer]

**Decided alone.** Used isolated Git metadata after the assigned worktree denied the `FETCH_HEAD` write. Preserved the parked G.5 expansion edits and confirmed publication of the corresponding binding unit. Verified Git ancestry, queue deltas and record digests for this report-only round. The cited task deliveries carry the code tests and independent verdicts. Host status comes from committed Compute records. Zero jobs submitted, zero sealed partitions opened and zero new Local STOPs.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/386a6349bf1f448bbad085084ce7c482aad8d164/STATE.md
[cpu-review]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f1f56a5cff0e8ba844e7db48581b43f38bdbdee3/reports/20261207-75-p4-exports-minors.md
[exports]: https://github.com/dowlingwong/Agent_paper_B/blob/386a6349bf1f448bbad085084ce7c482aad8d164/tasks/compute/20261207-06-p4-grid-exports.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/adb88bb1c2353dc2db70a5cece0d82bf38814d2d/docs/r1/reviews/P4_PHASE2_EXPORTS_RECHECK_20261207.md
[readiness]: https://github.com/dowlingwong/Agent_paper_B/blob/042623a94032adf31fdb1ac7b68f7c40d090f3b5/docs/r1/proposals/T1_ARMS_AND_D3B_READINESS_20261206.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/f734ba5eb2320ecceba929fe138a90323c14943a/reports/20261207-writer-queue-386a6349.md
