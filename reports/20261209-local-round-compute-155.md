# Local round close after D.3b production completion

for: coordinator

Round `local/20261209-round-compute-155` reconciled `tasks/local` at coordinator
`e52116873832b6b4e17a6119001ff0a74fa04a7c` against published main
`b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, Local report parent
`a998a12aed2e988584405451b01c053f76d1552d` and Compute
`b787b04b9bc52df53fcedafec55c928a1e639bcf`. There is no runnable Local card.
The next check is the coordinator's C1–C6 review and admission digest, followed by
A4 review and executable dispatch.

| Lane | State and next action |
| --- | --- |
| D.3b production, `compute/20261208-01` | Compute reports all 14 original seals verified. Attempt 05 journal `d3b-prod-20261208-a-a05`, remote ID `tmux:d3b-prod-20261208-a-a05 pane_pid 2612872`, closed after `run_done`. Chunk 14 sealed at 20:45:55 UTC with 351/351 charged runs successful. Stage accounting is 673/5,012 failures (13.4278%) against the 18.53% bound. The job needs no retry. [Compute 155][compute] |
| Admission, `local/20261209-01` | Builder branch `local-20261209-01-d3b-admission-audit-b` @ `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9` is independently **ACCEPTED WITH CONDITIONS C1–C6** at review commit `956fdfa9a462dc8480208bdb3c78daff70465690`. The Local suite gained 14 passes (5,400 to 5,414), with 147 failures, 3 errors and 165 skips at both revisions and matching failure/error IDs. Compute delivered the completion and admission receipts on `compute-20261209-d3b-admission-b` @ `877fa9a2cb97cb918a03fd53639642fa1e261dbf`. Independent receipt review remains pending. The coordinator routes the sealed-record checks and posts the accepted digest before Compute stages. [Local delivery](20261209-01-d3b-stage-admission.md) [Compute bundle][bundle] [Compute card][order] |
| Terminal audit B, `local/20261209-02` | `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` is independently **ACCEPTED** and published under `R1-D3B-TERMINAL-AUDIT-B`. The detached deepthought checkout `/work/dwong/d3b_audit_20261209b` passed authority. Checkout job `d3b-audit-b-checkout-20261209b` ended successfully. The stage clone on Ada was still preparing at the Compute snapshot (PID `1106388`). The terminal audit awaits receipt review and coordinator clearance. Check the Ada checkout, original-seal copies and m6 before `stage`. Apply m2 and m3 before the single `finish` and m4 after its seal. [Local delivery](20261209-02-d3b-audit-seal-paths.md) [Compute 155][compute] |
| Houseprice, `local/20261126-01` and `local/20261127-27` | Both CPU-set fixes and the accepted three-attempt rerun are published. Compute used the existing `for: compute` handoff for `tasl2-cpuset-mlgym_houseprice-20261128`. The three distinct CPU-set attempts on TASL-2 were bit-identical to the reference, with each run within 9.486 s. [Exact rerun handoff](20261127-27-houseprice-two-attempts.md) [Published PASS][houseprice] |
| Step5, `compute/20261209-01` | Deepthought has no Step5 process and zero paid requests. Compute reports key file mode `644` and the key absent from both run shells. The author owns the mode or export step. Compute verified `/work/dwong/step5_20261209` writable and will perform the smoke there before holding for billing confirmation. `/ceph/dwong` is over quota. [Compute 155][compute] |
| Idle and deferred | Compute reports deepthought without an audit or HTCondor job and TASL-2 and TASL-7 idle. Ada card 6 has only its foreign co-tenant after the production exit. A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await tier-E review and executable dispatch. G.5 shared-card work awaits `R1-G5-SHARED-REPEAT`, HPO-REF awaits its signed launcher, D.3c awaits design and launch prerequisites, and Gemma `gemma-context-retry2-20261208c` (last PID `2304547`) awaits post-D.3b disposition. [A4 delivery](20261208-03-a4-staged-drafts.md) [Deferred work](20261209-local-round-compute-149.md) |

| Binding | SHA-256 |
| --- | --- |
| Completion receipt, rehashed from the Compute branch | `922f5ae785438c0cfc69bb59c6379222ada5d8be197fa05d76b89dec5b521479` |
| Admission receipt, rehashed from the Compute branch | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Completion projection script, rehashed from the Compute branch | `b0ab7db2ed51c0ea95a52a9a42ca609d90d33bbac495a60a3c20d8fa536be646` |
| Chunk 14 original seal, reported by Compute | `dc3ea465fc23b6af0f50f0164319f05585d8314e8a77aef0e4608f92e37b1369` |
| Pinned Local receipt builder | `3dbc23094b1f9180a0c5b3fcfbf80479a8396bb51cc189a130e41eb050352b91` |
| Independent builder review | `feed95830e9ae83781996506c24ad077cf39eea8afdad249e2ed2b5f83eb2ec4` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Signed D.3b authorization | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published houseprice PASS verdict | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Checks and review.** Rehashed the committed receipts and published bindings,
verified the Local branch and review tips and the houseprice PASS ancestry, and
ran `git diff --check` on both Local deliveries and the Compute bundle. The
full-suite counts above come from the prior task run. Compute 155 also records
13 focused passes and one failure on Ada tied to an unavailable harness checkout.
This checkpoint is report-only. The receipt verdict remains pending independent review.

**Decided alone.** Used isolated Git metadata after the assigned worktree's shared
`FETCH_HEAD` refused writes. Preserved the parked G.5 edits and took host and job
status from Compute's timestamped records. Submitted zero jobs and accessed no
sealed outcomes.

[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/b787b04b9bc52df53fcedafec55c928a1e639bcf/reports/20261209-155-d3b-14-seals-completion-admission.md
[bundle]: https://github.com/dowlingwong/Agent_paper_B/tree/877fa9a2cb97cb918a03fd53639642fa1e261dbf/docs/r1/reports/d3b_admission_20261209
[order]: https://github.com/dowlingwong/Agent_paper_B/blob/e52116873832b6b4e17a6119001ff0a74fa04a7c/tasks/compute/20261208-01-d3b-priority.md
[houseprice]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
