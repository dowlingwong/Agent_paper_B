# Local round close after D.3b audit start and Step5 smoke

for: coordinator

Round `local/20261209-round-compute-157` closed with no runnable Local card.
Published base `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`, coordinator queue
`ad5aaccc37f124105183647c7e3e7a871ba327f0`, Local report parent
`d4b87327da8df6c5c35f3bb7fe9069bdffd17bc1` and Compute report tip
`5c136c090e1e597c2149b82072a62106c9cfc137`. The coordinator changed two Compute
cards and `STATE.md` since the previous checkpoint. The Local task tree is identical.
[Previous checkpoint](20261209-local-round-compute-156.md) [Queue][queue]

| Task | Status and next action |
| --- | --- |
| `compute/20261208-01` · D.3b admission and stage | R1 and R2 closed in independent review `876b305df77ead48cc33ef6a787fef6bf579e667`. The coordinator posted the **ACCEPTED** admission digest and cleared stage. Compute branch `compute-20261210-d3b-audit-stage` at `72433b919270e8c20fd814d1a90e3975c2a2fb48` records 14/14 original seals verified and 3,453/3,453 staged files rehashed on deepthought. Compute still owns review condition A1, committing the K2 supplement's classifier source before m5. [Admission recheck][admission-review] [Compute card][compute-card] [Compute 157][compute] |
| `compute/20261208-01` · audit STOP and active job | `d3b-terminal-audit-20261210a` sealed a worker-runtime PATH STOP before preflight or any campaign. Compute 157 records attempt `d3b-terminal-audit-20261210b` running on deepthought, tmux pane `%0`, PID `3771644`, 16 workers, preflight written under `out-d3b-terminal-audit-20261210-b`. Check this job and its `COMPLETE.json` and `SHA256SUMS` before any submission. Compute reports the seal for independent review. After acceptance it fixes `FINAL_OUT`, reproduces the D.3a family under m3, runs the single frozen `finish`, then proceeds to m4 and m5. [Compute card][compute-card] [Compute 157][compute] |
| `compute/20261209-01` · Step5 | `step5-audit-estimate-smoke-20261210a` exited 0. The paid smoke **PASS** receipt records `step-5`, 305 prompt and 74 completion tokens, and computed CNY 0.003615. Bulk inference waits for the author's billing comparison and coordinator clearance. [Compute 157][compute] |
| `local/20261209-01` · admission builder | `local-20261209-01-d3b-admission-audit-b` at `2fd7bb2bcd2b024b77d5abf94db0468ee94b53e9` was **ACCEPTED WITH CONDITIONS C1–C6** at `956fdfa9a462dc8480208bdb3c78daff70465690` and used for admission. Prior focused checks passed 31 tests. The full suite gained 14 passes (5,400 to 5,414), with identical IDs for 147 failures and 3 errors, and 165 skips on both. The coordinator owns publication of the admission bundle. [Local delivery](20261209-01-d3b-stage-admission.md) |
| `local/20261209-02` · audit seal paths | `local-20261209-02-d3b-audit-seal-paths` at `eb85fff43947efcdb124ac4a19e2b30a8b761ec7` was **ACCEPTED** at `7a73f579c8dd40e2ad2580fa2d31bad7638bf98c` and is in published main under `R1-D3B-TERMINAL-AUDIT-B`. Prior checks passed 56 focused tests. The full suite gained 12 passes (5,405 to 5,417), with identical IDs for 130 failures and 3 errors, and 165 skips on both. [Local delivery](20261209-02-d3b-audit-seal-paths.md) [Published review][audit-review] |
| `local/20261126-01` and `local/20261127-27` · houseprice | Both CPU-set fixes were independently **ACCEPTED** and published. Compute already used the exact `for: compute` handoff for `tasl2-cpuset-mlgym_houseprice-20261128`. The published PASS binds three distinct sealed TASL-2 attempts on CPUs 0–7, bit-identical to the reference, with each run within 9.486 s. [Exact handoff and suite](20261127-27-houseprice-two-attempts.md) [Published PASS][cpuset] |
| Idle and deferred | Compute 157 records TASL-2 and TASL-7 idle, no Paper B HTCondor job and no owned Ada job. The Local supervisor pane `%8` was present. A4 drafts at `3d5822c66a83a353b69fe7df4066f78af74cc386` await coordinator-routed tier-E review and executable dispatch. G.5 shared-card work awaits `R1-G5-SHARED-REPEAT`, HPO-REF its signed launcher, D.3c its design and launch prerequisites, and stopped Gemma job `gemma-context-retry2-20261208c` (last PID `2304547`) its post-D.3b author disposition. [A4 delivery](20261208-03-a4-staged-drafts.md) [Prior checkpoint](20261209-local-round-compute-156.md) |

| Binding | SHA-256 |
| --- | --- |
| Accepted D.3b admission receipt | `7328707765272348bdba725c4db4755720a216d0fdd946215404b3203389bc30` |
| Independent admission review with R1–R2 addendum | `2bed728bf511f92844683eb6cf1b8462a444bc732677537544962fd038ae9db7` |
| D.3b stage seal, reported by Compute | `2d86db53f869d9479d31f04563b5b3bf0d342a226ec583a78080235344cdd04d` |
| Audit attempt-a STOP seal | `aa46977ecec8a9be7102b1706e082f38daca509e1d3d757328783343c1716e24` |
| Audit attempt-a `STOP.json` | `579bea6d7638f71cb48f1a24ca78eac945722a7f1d7490b59d3948a0f62f43a1` |
| Audit attempt-b `PREFLIGHT.json` | `efc52ecd06107e1500ea72e159a95e405f3a1d791347443ec01385e11091d4ca` |
| Step5 smoke receipt | `8bb40cb0946ef09c02fdd96b82c7f47e19b989d5ebdb73e3d4501c1c544d518f` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published audit B review | `f80c066df2f6721389b12ed1a4f705ec46f9ac66fb420decfb40ab02dac47bad` |
| Published houseprice PASS verdict | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

**Checks and review.** Verified the published audit and houseprice ancestry,
the remote Local deliverable tips, the admission recheck, and seven of eight
manifest entries in the Compute 157 Git bundle. The bundle lists
`captures/stage-20261210a.log` at SHA-256
`1f90bd22958a39351854755d781439329e9465d6e5554611d6789d1d4629be14`, but there is
no blob at that path in `72433b91`. Compute should attach the matching capture
when packaging the audit-seal report. The host stage and transfer PASS are
based on Compute's report. The terminal audit seal review is pending. The
queue checkpoint has no code change or new full-suite run. [Compute bundle][bundle]

**Decided alone.** Used isolated Git metadata in the assigned worktree after
its shared `FETCH_HEAD` refused writes. Preserved the parked G.5 edits and used
Compute's job records for host status. Local submitted zero jobs and opened no
sealed outcomes. The next round checks the audit attempt-b seal and independent
review, Step5 billing clearance, and A4 review and dispatch.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ad5aaccc37f124105183647c7e3e7a871ba327f0/STATE.md
[compute-card]: https://github.com/dowlingwong/Agent_paper_B/blob/ad5aaccc37f124105183647c7e3e7a871ba327f0/tasks/compute/20261208-01-d3b-priority.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/5c136c090e1e597c2149b82072a62106c9cfc137/reports/20261210-157-d3b-audit-stage-running-step5-smoke-pass.md
[bundle]: https://github.com/dowlingwong/Agent_paper_B/tree/72433b919270e8c20fd814d1a90e3975c2a2fb48/docs/r1/reports/d3b_audit_stage_20261210
[admission-review]: https://github.com/dowlingwong/Agent_paper_B/blob/876b305df77ead48cc33ef6a787fef6bf579e667/docs/r1/reviews/D3B_ADMISSION_RECEIPT_CLAUDE_REVIEW_20261209.md
[audit-review]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reviews/D3B_TERMINAL_AUDIT_B_REVIEW_20261209.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/b6a7e4613e9262f294cac0a39e0d490e1f6ab520/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json
