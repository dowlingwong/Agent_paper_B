# Local round close — reviewed Paper C design and pending host scores

Post-delivery fetch found published main `83803af7b8ffd3bf6954673251f4e695ccb39e85`,
coordinator queue `ad7af9bc28fe38f9d4cfdb06f43ce1780a44ec11` and Compute report channel
`4ee6199f8a55b5e0c49ccf2b0e465022f7be1933`. The Local queue has no further desk-ready card.
The `paperb-local` supervisor pane is live and its loop is configured for 30-minute checks.

| Lane | State | Next dependency or recorded job |
| --- | --- | --- |
| Local `20261206-09` | Complete, idle after delivery | `local-20261206-09-paperc-support-precision` at `207f6ad81d1a956ac559a9c4f665cf24d9630631`, tier E ACCEPTED at `3fe3b4a0`. Base and tip share 174 failure/error IDs. Coordinator publication remains. [Delivery and hashes](20261206-31-paperc-digits-support-precision.md) |
| Qwen4 Exp 1 `local/20261206-04` | Awaiting aggregate host scores | Inference is complete. Teacher tmux `qwen4-teach-train-dt2-20261206` and server `qwen4-serve-dt2-20261206` finished. The independent review at `8369af3c` cleared scoring with the frozen forecasts. Check Compute's digest-verified primary 124-row score, 181-row Kev sensitivity, and M1/M2 record corrections. [Primary handoff](20261206-27-qwen4-exp1-scoring-handoff.md) · [Full-roster check](20261206-30-qwen4-exp1-full-roster-sensitivity.md) |
| Kev Exp 2 `local/20261206-05` | Awaiting aggregate host scores | Three paired fits completed with full dev forecasts. Check all three fit receipts, the paired score and M3 lease-capture correction. Scoring was cleared by `8369af3c`. [Scoring handoff](20261206-28-kev-exp2-scoring-handoff.md) · [Review disposition](20261206-29-qwen4-kev-scoring-review-cleared.md) |
| Qwen4 Exp 3 `compute/20261206-05` | Compute preparation | Ada prep `qwen4-exp3-prep-20261206-a2` (pane PID `2684175`) exited 0 with validation-only data manifest `ac954e82…e6f`. Confirm llama.cpp transfer `bash-c668760c28f84498`, both proposer runtime smokes, isolation and coordinator admission. Compute reported no active proposer servers in its last check and no campaign job ID. |
| T1 `compute/20261206-07` | Rerun complete, receipt review pending | TASL-2 tmux `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, passed once at `e0d49ad8`: 487 train + 216 dev rows. Coordinator unfroze main and routed `review-20261206-07-t1-receipt`. Check independent sanitized receipt acceptance and publication before A3/A5, P.4 phase 2 and arms freeze. D.3b still requires the freeze, same-job smoke and authorization. |
| Houseprice CPU-set | Closed | The fix `47df6f55` is published. Exact Compute rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed three sealed attempts, with accepted evidence at `d173ceb3`. |
| Other pending work | Dependencies remain | Paper C feasibility fork `20261205T0000Z-fork01` completed and is published. New Paper C collection would need separate authorization. HPO-REF awaits its signed launcher, D.3c awaits its stage prerequisites, and cases under the rows-(g) repeat-list proposal await disposition. TASL-7 NVML and Ada root capacity remain host-owner items. |

Decided alone to preserve the assigned worktree's existing edits using isolated task and report
checkouts. This round submitted zero server jobs. Publication to main remains with the coordinator.
