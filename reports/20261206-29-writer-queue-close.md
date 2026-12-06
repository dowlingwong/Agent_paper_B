# Writer round 20261206-29

- **Task and bases.** Queue and draft check `20261206-29` used published research base `83803af7b8ffd3bf6954673251f4e695ccb39e85`, coordinator queue `3c4865df2506756d5b8ad614d381fb9065f0bb54` and report parent `cab715b5050b8731ab4b706bd1221f6582b04264`. All 17 Writer cards have delivery records, including the combined delivery for `writer/20261126-02`. The round report is the tip commit of `writer-report-20261206-29-queue-close`. [Queue][queue] · [Combined delivery](20261126-01-manuscript-restructure.md)
- **Manuscript and review.** [paper_B_manuscript][manuscript] at branch `main`, exact commit `d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47`, matches the research pin. The published T1 divergence disclosure at `1a5cb28ca9e4d923ba51850ca08a95d90e7a5ca5` passed coordinator tier-D review. This round checked that tip without a new manuscript revision or review verdict. Screening counts, realized T1 label coverage, the offline gate and its IQM populations, C1, D.3b, conditional A6, D.3c and reference results retain placeholders. [Disclosure delivery](20261206-t1-divergent-reading.md)
- **Tests.** Both README `latexmk` builds passed. The gate non-pass preview has **46 pages** and the gate-pass preview has **44 pages**. Each final draft log has three existing overfull boxes (maximum 16.61 pt) and zero unresolved references, undefined citations or multiply defined labels. `FinalPaper` reached the unset gate-outcome guard (exit 12). `git diff --check` passed. [Build instructions][build]
- **Question, method, result and claim.** Does noise-aware control improve the audited final configuration when both controllers filter duplicates and no-ops? D.3a paired campaigns on 126 instances across seven tasks, with caps of 20 charged worker runs and 80 manager calls. Each terminal audit compared a final configuration with its own start on ten fresh seeds. A2 minus A0R was −0.033 task-noise units, with an unadjusted 95% t interval of [−0.167, +0.101]. Holm rejected zero of the eight declared contrasts. These campaigns did not establish a gain from adding that controller at those caps. [Released analysis][analysis]
- **Next.** Writer is idle pending released evidence or a new handoff. The post-delivery fetch found the completed T1 train/dev run on Compute's task branch. Independent receipt review and coordinator publication are the next steps before manuscript use. The historical rows-(g) repeat-list proposal awaits disposition. [Queue][queue] · [Compute T1 dispatch report][t1-dispatch]

## Dependencies and recorded jobs

- **T1 train/dev rerun complete on TASL-2.** The coordinator published the driver, independently **ACCEPTED WITH MINORS** at reviewed tip `57f763ebcca681d9d0606d64a8daf3d42d5eab7f`, and froze research main at `83803af7` for the rerun. Compute reported **PASS** for `compute/20261206-07` at task branch `compute-20261206-07-t1-neg-inf-rerun`, tip `e0d49ad8ca029195780b23db644922c6f65b9ca5`. Attempt and tmux ID `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, finished at 14:52:49 UTC after passing inert preflight. Compute reported exit 0, a nonempty summary, empty receipt stderr and 703 train/dev rows (487 train, 216 dev), with zero evaluation rows. Writer verified the six public manifest digests from Git. The run receipt awaits independent review and coordinator publication. A reviewed train/dev receipt precedes A3/A5 fitting, P.4 phase 2 and arms freeze. The gate needs separate test-release authority. D.3b proceeds under either gate verdict after the freeze, same-job smoke and authorization. D.3c and HPO-REF have their own launch prerequisites. [Compute card][t1-card] · [Independent driver review][t1-review] · [Run record][t1-run] · [Compute T1 dispatch report][t1-dispatch]
- **Qwen4 Exp 1 and Kev Exp 2 execution complete.** The independent run-record review was **ACCEPTED WITH MAJORS** at `8369af3caeb1160b3ed1c909ba09e0c9e253ad4b` and cleared frozen scoring. Compute owns data-host scoring and the outstanding token, serving-metadata and lease-record corrections. The primary Exp 1 comparison uses 124 of 181 dev rows across 21 starts. Local also handed off the 181-row Kev and train-mean sensitivity. The comparative readout awaits validated aggregates and review. These are development results. [Compute report][compute] · [Local clearance][scoring] · [Sensitivity handoff][sensitivity]
- **Qwen4 Exp 3 preparation with Compute.** Ada session `qwen4-exp3-prep-20261206-a2` (pane PID `2684175`) produced the validation-only CIFAR-10 manifest and recorded exit 0. The earlier Compute report listed llama.cpp transfer `bash-c668760c28f84498`. Compute's 14:51 UTC Ada check found the proposer sessions idle. Check transfer completion, the binary, both endpoint smokes and matched isolation preflight. A campaign job ID is pending. [Compute report][compute] · [Latest Compute queue check][t1-dispatch]
- **Completed elsewhere.** Paper B D.3a `d3a-prod-20261128-a`, Paper C A/A `20261204T0000Z-aa01` and Paper C paired fork `20261205T0000Z-fork01` are complete. The last recorded own-account HTCondor checkpoint found zero jobs and `760193.0` gone. TASL-7 NVML remains with the host owner. Local's `local/20261206-09` is a design-only Paper C follow-up. [Previous round](20261206-28-writer-queue-close.md) · [Queue][queue]

| Record | SHA-256 |
| --- | --- |
| Published PLAN | `882fda6798af8176f538f68554d29b0144d6a8525b6d090b86eae56749cd2fae` |
| Coordinator STATE | `e09ae43b711fbf7a3d240c885cc25c027a28b65d67d96e81f237e79d51e0d177` |
| T1 Compute card | `45727542d74bdbf5cf8114a46d4e0f9c50c150bddb73d9806a76d349fcde8f76` |
| Signed T1 readings amendment | `6c7c215694fa2a40a9571b99862ac1ee4e8634e9c8663118d623b83f3ad0ebd8` |
| T1 production driver | `733c7e088e63e07bd0c69a3b9ceb705971df71d117baaac839fa6e622d2dc5c8` |
| Independent T1 driver review | `42ebaccdfca431f00414a1a58b2cad19614fe42a8d7489de1f6fffc7d02a0a8a` |
| T1 run public manifest | `e97daa37a0c423286867c04739094e833eade36058b1868b949b403849b161b2` |
| T1 run summary | `8062f16a433bde9b6ebfd6e01e7ed800d992661c365004137feebb19bcdfad28` |
| T1 receipt (private, reported by Compute) | `aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` |
| Released D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| Gate non-pass preview PDF | `fc09423442988b2d530e73ff3b83f2b1d10a2e613dbf1e7cc96e40aef7d03fbb` |
| Gate-pass preview PDF | `5ebe7e269f8ad576793c89413b43cf206b621568024943d3fc20905b9b299ac3` |

**Decided alone.** Reused isolated checkouts inside the assigned worktrees because the originals denied writes to `FETCH_HEAD`. The 14 modified pre-migration manuscript paths in the research checkout match published research bytes. The local claim sheet predates its published replacement. Preserved these files and existing scratch work. Built with `TZ=UTC`, `SOURCE_DATE_EPOCH=1796515200` and `FORCE_SOURCE_DATE=1`. Job status comes from committed records. Writer submitted zero jobs and opened zero protected data paths.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/3c4865df2506756d5b8ad614d381fb9065f0bb54/STATE.md
[manuscript]: https://github.com/dowlingwong/paper_B_manuscript/commit/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47
[build]: https://github.com/dowlingwong/paper_B_manuscript/blob/d5c5a2638d99d7ce78f9db1273d29bb8f9baaa47/README.md#build-a-draft
[analysis]: https://github.com/dowlingwong/Agent_paper_B/blob/83803af7b8ffd3bf6954673251f4e695ccb39e85/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/83803af7b8ffd3bf6954673251f4e695ccb39e85/docs/r1/PLAN.md#10-open-decisions
[t1-card]: https://github.com/dowlingwong/Agent_paper_B/blob/3c4865df2506756d5b8ad614d381fb9065f0bb54/tasks/compute/20261206-07-t1-neg-inf-rerun.md
[t1-review]: https://github.com/dowlingwong/Agent_paper_B/blob/83803af7b8ffd3bf6954673251f4e695ccb39e85/docs/r1/reviews/T1_NEG_INF_PRODUCTION_DRIVER_INDEPENDENT_REVIEW_20261206.md
[t1-run]: https://github.com/dowlingwong/Agent_paper_B/blob/e0d49ad8ca029195780b23db644922c6f65b9ca5/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
[t1-dispatch]: https://github.com/dowlingwong/Agent_paper_B/blob/4ee6199f8a55b5e0c49ccf2b0e465022f7be1933/reports/20261206-26-t1-neg-inf-rerun.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/078bf938c671233195f96a535c83481ceb1725a4/reports/20261206-25-qwen4-exp1-exp2.md
[scoring]: https://github.com/dowlingwong/Agent_paper_B/blob/1226d3e0141d2c7efb1dc8bc2bc29497e884984d/reports/20261206-29-qwen4-kev-scoring-review-cleared.md
[sensitivity]: https://github.com/dowlingwong/Agent_paper_B/blob/502734ede474d349318e6301890a1395b4844227/reports/20261206-30-qwen4-exp1-full-roster-sensitivity.md
