# Local round close after D.3b admission host checks

for: coordinator

Round `local/20261209-round-compute-156` found no runnable Local card. Published
base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, coordinator queue
`438504d310850f0a4a3efd80173e95f7f1e1ffc8`, Local report parent
`7fe1140470ecd18294fb9d9c37d750c213f06584`, and Compute report tip
`40b32969b2e4fa443ed129eb0fbccb4f988aa142`. Since the previous checkpoint, the
coordinator updated the Compute audit card and the Local cards stayed the same.
[Previous checkpoint](20261209-local-round-compute-155.md) [Queue][queue]

After this checkpoint was pushed, queue `aa83633afebdd8bedeba896d26b2da9b40b57afa`
confirmed that the coordinator routed a short independent check of the K2
supplement and K4 production environment before posting the admission digest.
The Local task files were unchanged. [Updated queue][updated-queue]

| Task | State and next action |
| --- | --- |
| `compute/20261208-01` · D.3b admission | Receipt `877fa9a2cb97cb918a03fd53639642fa1e261dbf` was independently **ACCEPTED WITH CONDITIONS R1–R2** at `8d06aa71bbc1bafd55c4190eb1e9354a8408c48e`. Compute's host checks are on `compute-20261210-d3b-admission-checks` at `41c105bb85c181a2d7830a7ecb5d3a84935a86fe`. K0, K1, K3 and K5–K7 matched as written. K4 matched with the production `AR_HARNESS_ROOT`. K2's exact output lacked the class and location forms required by the card. The supplement found 667 value-validation failures without Python traceback frames and six YAML `ParserError` rows at line 6, column 15. Receipt counts and bytes match the reviewed receipt. The coordinator decides whether the supplement closes R1 and the K4 capture closes R2 or routes a fix and recheck. The admission digest and explicit stage clearance are pending. [Compute 156][compute] [Independent review][receipt-review] [Compute card][compute-card] |
| `compute/20261208-01` · jobs | Production `tmux:d3b-prod-20261208-a-a05`, supervisor PID `2612872`, exited after `run_done` with all 14 original seals. The 673 failures in 5,012 charged runs were below the 18.53% bound. `tmux:d3b-admission-checks-20261210` exited after the host checks and K4 was rerun with the production environment. Deepthought checkout job `d3b-audit-b-checkout-20261209b` completed. Use these records before submitting anything. After clearance, Compute verifies all 14 original-seal copies and m6, then uses detached `eb85fff4` for `stage` and follows the carded audit and single-analysis order. [Compute 155][compute-155] [Compute 156][compute] |
| `local/20261209-01` · admission builder | `local-20261209-01-d3b-admission-audit-b` at `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9` was independently **ACCEPTED WITH CONDITIONS C1–C6** at `956fdfa9a462dc8480208bdb3c78daff70465690`. Full suite gained 14 passes (5,400 to 5,414), with identical IDs for 147 failures and 3 errors, and 165 skips on both. Compute used the pinned builder. [Local delivery](20261209-01-d3b-stage-admission.md) |
| `local/20261209-02` · audit seal paths | `local-20261209-02-d3b-audit-seal-paths` at `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` was independently **ACCEPTED** at `7a73f579c8dd40e2ad2580fa2d31bad7638bf98c` and is published under `R1-D3B-TERMINAL-AUDIT-B`. Local recorded 56 focused passes and 5,405 to 5,417 full-suite passes with identical IDs for 130 failures and 3 errors, and 165 skips on both. [Local delivery](20261209-02-d3b-audit-seal-paths.md) [Published review][audit-review] |
| `local/20261126-01` and `local/20261127-27` · houseprice | Both CPU-set fixes were independently **ACCEPTED** and published. Compute used the exact `for: compute` handoff for `tasl2-cpuset-mlgym_houseprice-20261128`. The published PASS binds three distinct sealed TASL-2 attempts on CPUs 0–7, bit-identical to the reference, with each run within 9.486 s. The round has no CPU-set rerun to send. [Exact handoff](20261127-27-houseprice-two-attempts.md) [Published PASS][cpuset] |
| `compute/20261209-01` · Step5 | Compute reports zero paid requests and no running Step5 process. The author owns loading the key into the deepthought run shell under the carded file-permissions rule. Compute then runs the smoke from its reviewed checkout with outputs at `/work/dwong/step5_20261209`, reports the receipt, and waits for billing confirmation before inference. [Compute 156][compute] |
| Idle and deferred | The latest Compute report shows no Paper B host job or HTCondor job, deepthought and both TASL hosts idle, and other users' jobs on Ada. A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await coordinator-routed tier-E review and executable dispatch. G.5 shared-card work awaits `R1-G5-SHARED-REPEAT`, HPO-REF awaits its signed launcher, D.3c awaits design and launch prerequisites, and Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. [A4 delivery](20261208-03-a4-staged-drafts.md) [Deferred work](20261209-local-round-compute-149.md) |

| Binding | SHA-256 |
| --- | --- |
| Completion receipt | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| Admission receipt, conditional | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Host check script | `056865f1ab2348f55ad8d417baf1f4966be3a8b13b4db89127e5b40037b64d33` |
| Independent receipt review | `fc28a1a716130067c2efbc7227c059208b0ca1c4d11aaa55b733a2463089d7e3` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Published houseprice PASS verdict | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Checks and review.** Rehashed the seven records above and verified 14 of 14
committed classification capture hashes against the completion receipt. The host
check script passed `bash -n`, the Compute bundle passed `git diff --check`, and
the audit B commit is an ancestor of published main. The code deliveries retain
their earlier suite and independent review records. This round posts a queue
checkpoint. The coordinator owns the admission disposition.

**Decided alone.** Used isolated Git metadata in the assigned worktree after
its shared `FETCH_HEAD` refused writes. Preserved the parked G.5 work and used
Compute's timestamped host records. Local submitted zero jobs and accessed no
sealed outcomes. The Local supervisor pane was present. The next round checks
for the coordinator's K2/K4 disposition and stage clearance, A4 review and
dispatch, and the Step5 key gate.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/438504d310850f0a4a3efd80173e95f7f1e1ffc8/STATE.md
[updated-queue]: https://github.com/dowlingwong/Agent_paper_B/blob/aa83633afebdd8bedeba896d26b2da9b40b57afa/STATE.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/438504d310850f0a4a3efd80173e95f7f1e1ffc8/tasks/compute/20261208-01-d3b-priority.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/40b32969b2e4fa443ed129eb0fbccb4f988aa142/reports/20261209-156-d3b-admission-checks.md
[compute-155]: https://github.com/dowlingwong/Agent_paper_B/blob/b787b04b9bc52df53fcedafec55c928a1e639bcf/reports/20261209-155-d3b-14-seals-completion-admission.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/8d06aa71bbc1bafd55c4190eb1e9354a8408c48e/docs/r1/reviews/D3B_ADMISSION_RECEIPT_CLAUDE_REVIEW_20261209.md
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
