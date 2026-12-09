# Local round — A4 review pending; Step5 p14 with Compute

for: coordinator

**Task and next action.** `local/20261208-03` remains pending at published base `d2ec5175ca43f4a6e81e93700d87c218ae7c834c`. Queue `6abef4af24cdda8fa1b131ef7ba0594344ec1b13` updates the Step5 Compute card. The next Local action follows independent tier-E review of the A4 drafts and the coordinator's executable dispatch. Local has no runnable card. [Queue][queue] [Previous checkpoint](20261209-local-round-599ddde2.md)

- **A4 drafts.** Branch `local-20261208-03-a4-staged-drafts` at `3d5822c66a83a353b69fe7df4066f78af74cc386`, based on `8afef3177f97662e85eb6d605410b38def6cecc6`. `git diff --check` passed and both draft digests matched. The drafts are unsigned. Tier-E review is **pending** for the calibration target and release contract. The author signs the test/evaluation release after the supplementary freeze or recorded permanent omission and the applicable post-freeze checks, including the label-free chain check if unit 5 is bound. [Delivery](20261208-03-a4-staged-drafts.md) [Signed PLAN][plan]
- **Houseprice closed.** `local/20261126-01` and follow-up `local/20261127-27` are independently **ACCEPTED** and on main. The follow-up's base `35c42b81880a444c55d25d604007366c7533ec82` and branch `mac-houseprice-cpuset-count-20261127` tip `b5626bf4aa5486395714e30186263ad6cd896af5` recorded 5,013 and 5,016 full-suite passes, with identical 120 failure and 3 error IDs. Compute ran the exact reviewed handoff as `tasl2-cpuset-mlgym_houseprice-20261128`. The published PASS at `065f25c5f43f5663444d1dba66c66822c9b8549e` records three complete, deterministic attempts on CPUs 0–7, bit-identical to reference, with maxima of 3.810, 3.858 and 3.848 s against the 9.486 s limit. [Original handoff](20261126-01-cpuset-fix.md) [Follow-up command and tests](20261127-27-houseprice-two-attempts.md) [Published PASS][cpuset]

| Lane | State and next check |
| --- | --- |
| D.3b production, `compute/20261208-01` | Latest Compute report has `d3b-prod-20261208-a` attempt 03 running chunk 06 (A5/openml_climate) since 06:14:40 UTC on Ada card 5, tmux `d3b-prod-20261208-a-a03`, pane `%46`, PID `2358043`. Chunk 05 sealed at `5153ea54ef50a058b0e5bd8928947afa7f7042bd913a859f1664a5ac38eabe26`. Through chunk 05 the pooled worker-failure rate was 254/1,789 (14.20%, threshold 18.53%). Compute checks the chunk-06 seal and signed halt conditions before chunk 07. [Compute 132][compute] |
| D.3b terminal audit, `local/20261208-07` | Published checkout `052aa576a3ae9c1a1eb998234eacf38978d0ad80`, independently **ACCEPTED**. Delivery recorded 86 focused passes and 4,980 to 4,985 full-suite passes with the same 189 failure and error IDs. Deepthought staging `d3b-audit-checkout-20261208a` (PID `2754082`) ended. Audit, G7 and frozen analysis await all 14 admissible seals, the reviewed §10 stage-admission receipt and the handoff checks. [Audit delivery](20261208-07-d3b-audit-checkout.md) [Published review][audit] |
| Step5, `compute/20261209-01` | Recheck 6 at `221471fde10a46b580c7b8a7aa6149fd4f6d47e0` gave **CHANGES REQUIRED** at `37e8a792` for p14, the support rule for publishing derived decision contrasts. Compute's p14 branch is visible at `7fd2d01b368efc8a6c01c68e8c9c741c6b68b283`. Check for exact-tip tests, a report and recheck 7. The completed r6 full-suite job `step5-r6-daa1d1929-fullsuite-20261209` (PID `276834`) covered the preceding revision. Paid work awaits acceptance, the deepthought key and coordinator parameter confirmation. [Card][step5card] [Recheck 6][step5review] [p14 tip][p14] |
| Idle and deferred | Deepthought and TASL-2/TASL-7 were last reported idle for Paper B. Writer awaits tier-D review of `writer/20261206-02`. Gemma `gemma-context-retry2-20261208c` (PID `2304547`) remains stopped pending post-D.3b disposition. Paper A HTCondor `760193.0` was last recorded held. D.3c awaits design approval, a reviewed code-diff path, authorized smoke and a signed stage note. HPO-REF awaits its signed stage launcher. The repeat-list and additional audit-host work retain the dependencies in the preceding checkpoints. [Writer status][writer] [Earlier dependencies](20261209-local-round-f9a32272.md) |

| Verified binding | SHA-256 |
| --- | --- |
| A4 preregistration amendment draft | `b4d7294d65e5b150be199f94dadaed8c1773b93c93ab38e89adf9a0588b8d575` |
| A4 predict-only authorization draft | `6c5df08adb18b376032d9ccd1c5c431787bdacb37b00e18ed8454afb0338c1bd` |
| Houseprice check spec | `323434a3d597f4a2900816ffff1d32cadbc7f3b6848b4c2bfad00da22334652d` |
| Houseprice PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Signed D.3b note | `3410b8dda31ec21f60ebd87380035593267229791c66961cc76a8a22a673e7a4` |
| Published D.3b terminal audit review | `a8912f4b0f487b826121d99042157e7811340d4a2495fe72cca84b78c4bd6922` |

**Decided alone.** Used isolated writable Git metadata after the assigned linked worktree's shared `FETCH_HEAD` refused writes. Preserved the parked G.5 changes. Verified published ancestry and the listed digests. Historical suites and remote job states come from committed owner reports. This round submitted zero jobs and changed only this report.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/6abef4af24cdda8fa1b131ef7ba0594344ec1b13/STATE.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/PLAN.md#10-open-decisions
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md
[audit]: https://github.com/dowlingwong/Agent_paper_B/blob/d2ec5175ca43f4a6e81e93700d87c218ae7c834c/docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/8796b671ba9897d1c80fba584ce561471bd6e465/reports/20261209-132-step5-r6-d3b-chunk05.md
[step5card]: https://github.com/dowlingwong/Agent_paper_B/blob/6abef4af24cdda8fa1b131ef7ba0594344ec1b13/tasks/compute/20261209-01-step5-dev-blind.md
[step5review]: https://github.com/dowlingwong/Agent_paper_B/blob/221471fde10a46b580c7b8a7aa6149fd4f6d47e0/docs/r1/reviews/STEP5_DEV_BLIND_CLAUDE_RECHECK6_20261209.md
[p14]: https://github.com/dowlingwong/Agent_paper_B/commit/7fd2d01b368efc8a6c01c68e8c9c741c6b68b283
[writer]: https://github.com/dowlingwong/Agent_paper_B/commit/30b250539ae80e8eaee0bf6213909436b80e1549
