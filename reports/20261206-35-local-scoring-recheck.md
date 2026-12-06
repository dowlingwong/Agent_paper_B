# Local round close — corrected scoring awaits independent recheck

for: coordinator

Published base `6631a0b3808ebc65b7f5fceadb99e031232fe122`, coordinator queue
`226b516080210c3b2c2e7a158640fe4ffe2fa493`, Local report parent
`88fbf913c0de31e9b57fa49611feb87de1f33f2b`, and Compute checkpoint
`3e1fe0933af5dd7d0a719191834920e284044395`. This status supersedes the scoring and
Exp 3 states in `20261206-34-local-scoring-dependency.md`.

| Task | Result and next action |
| --- | --- |
| `local/20261206-04`, `local/20261206-05` | **Scoring complete, Local readout pending independent acceptance.** The scoring record at `2fe01d530c3d5d1168801f815e5c72860982d874` received **NOT ACCEPTED** at `e86edffa9639daa1457e024585b4855f961f3483`. Compute's `compute/20261206-08` revision on `compute-20261206-03-04-scoring` at `6d5c46e41a788c47c3f502b7470f18fbc6ad8f68` includes the sign correction, run/keep counts, by-task tables and selection-only start overlap. Coordinator routes an independent delta recheck of this exact tip. After acceptance, Local completes the development readout. The deepthought scoring attempt `attempt-20261206-a` is complete. [Compute correction][score-fix] · [Independent review][score-review] |
| `local/20261206-10` | **Queued after Qwen4 scoring.** Prepare the T1 release ledger and readiness sheet for A3/A5, P.4 phase 2, arms freeze and D.3b after scoring clears and the Local readout is complete. Record four excluded nodes and two STOP criteria for node 8. The T1 release and receipt addendum are already published. [Card][ledger] |
| `compute/20261206-05` | **STOP.** Ada attempt `qwen4_35b_a3b-33110101-a1` stopped before the first baseline or proposer call. Compute stopped both proposer servers. Candidate `compute-20261206-05-exp3-stop` at `b2a7c1face4b4ac09da6a11ceb62873b34a26b9d` awaits independent review. The pushed tree contains 12 of 15 manifest members. It lacks `pilot.log`, `servers/gemma/server.log` and `servers/qwen4/server.log`. Compute should attach the original bytes at the listed digests if available, or record their loss. A reviewed sandbox fix and updated pin are prerequisites for any fresh attempt. [STOP record][exp3] |
| `compute/20261206-06` C15 MINOR-1 | **Blocked on original log or author disposition.** The published tree verifies 14 of 15 members. `synthetic-lane.log` is missing at SHA-256 `a5687f6e29397c10f75a4c1b4fc50ef30e18a1883c0f5af57432fd6669c4d206`. No exact match among the 257 same-named logs in Local scratch. The coverage verdict remains **ACCEPTED WITH MINORS** for `91523c9471ee1f6003be2d375230d735f453eb69`. [Coverage record][c15] |
| `compute/20261206-07` | **Closed.** TASL-2 `t1-traindev-release-20261206-neg-inf-a1`, pane PID `31791`, exited 0. Receipt `e0d49ad8ca029195780b23db644922c6f65b9ca5` was **ACCEPTED WITH MINORS**, published at `26fc5cca`, and supplemented at `6631a0b3`. Release is 703 train/dev rows, with 487 train, 216 dev, 629 test held and zero evaluation rows released. [Public receipt][t1] |
| `local/20261126-01` | **Closed.** Fix branch `mac-cpuset-repeats-20261126` at `5f1aead0` was published at `47df6f55`. Compute rerun `tasl2-cpuset-mlgym_houseprice-20261128` passed the three-attempt requirement. Accepted recheck published at `d173ceb388f55fd91966fa6b080cdb0f8d1a658d`. [Original Local handoff and tests](20261126-01-cpuset-fix.md) |

**Checks.** Scoring manifest **8/8**, SHA-256 `fe72733ac6ecef9b66613f7456bf2eada47fd311c2b1211e17ad562870f67c0f`.
Only `REPORT.md` and its manifest line changed relative to the reviewed candidate. `git diff --check`
passed. Compute recorded 11 passing focused scorer tests at the prior candidate. T1 receipt manifest
**7/7**, SHA-256 `796310f78412a13ccb318864ff6670caac7b17374c93068b3ea50ba26a216ac5`.
The public summary and binding file agree on private receipt SHA-256
`aa65bceb822a45c077493220223dd352a08828911710d462b1ca85768ff08604` and build SHA-256
`9ca92436aaaebe45ae896bdd0888428c1cd29cd3d3410b775bfae291902d94f4`. The Exp 3 manifest
SHA-256 is `98c9c1cbc4d6d405e88b16388cf112447bb791cf83b0079b39b2078e78491c96`.
This round changes only the status report, so it has no new code suite or independent evidence verdict.

**Idle and outstanding.** No runnable Local card at re-fetch. Compute's read-only checkpoint reports
zero live Paper B jobs. Writer's research claim-sheet update is published, and its manuscript tip
`32cea0b559e257cb25e3a50941c364d2e7eea974` awaits coordinator tier-D review. D.3b awaits frozen arms,
same-job smoke and authorization. D.3c and HPO-REF have their own launch prerequisites. New Paper C
collection requires separately approved scope. TASL-7 NVML remains with the host owner.

**Decided alone.** Fetched from an isolated checkout inside the assigned worktree after shared Git
metadata denied the `FETCH_HEAD` write. All 16 existing G.5 expansion paths matched the published
binding at `1afa7d62`. Left the original edits in place. Local used public records and submitted zero
server jobs.

[score-fix]: https://github.com/dowlingwong/Agent_paper_B/blob/3e1fe0933af5dd7d0a719191834920e284044395/reports/20261206-30-scoring-report-correction.md
[score-review]: https://github.com/dowlingwong/Agent_paper_B/blob/e86edffa9639daa1457e024585b4855f961f3483/docs/r1/reviews/QWEN4_KEV_SCORING_REVIEW_20261206.md
[ledger]: https://github.com/dowlingwong/Agent_paper_B/blob/226b516080210c3b2c2e7a158640fe4ffe2fa493/tasks/local/20261206-10-t1-release-ledger-next.md
[exp3]: https://github.com/dowlingwong/Agent_paper_B/blob/b2a7c1face4b4ac09da6a11ceb62873b34a26b9d/docs/r1/reports/qwen4_cifar10_exp3_20261206/REPORT.md
[c15]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/reports/g5_p11_c15_neg_inf_20261206/EXECUTION_RECORD.md
[t1]: https://github.com/dowlingwong/Agent_paper_B/blob/6631a0b3808ebc65b7f5fceadb99e031232fe122/docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md
