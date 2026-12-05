# Local round close — 5 December 2026

**Base** `049673ccb112e9a9f5dfeb39df94502ba20f26ea` (`origin/main`). **Queue** `b9b8726cdaa37e8f5e08a41d6388f92ba1b2413c`. **Report bases** Local `42b88d882e6010b3516d22802f017d76c9c4a6fd`, Compute `d46315824a8cacb59a733254a91d500b1b7718a1`. Rechecked the published task order, author decisions and direct handoffs. Local is idle with no runnable card. [Queue][queue] · [PLAN §10][plan]

| Local card | Published result and checks |
|---|---|
| `local/20261126-01`, then `local/20261127-27` | `mac-cpuset-repeats-20261126` @ `5f1aead0`, merged `47df6f55`; `mac-houseprice-cpuset-count-20261127` @ `b5626bf4`, merged `28d2d8ec`. Both independently accepted. Full suite had zero new failure or error IDs for either unit. Compute consumed the exact command and the fresh run `tasl2-cpuset-mlgym_houseprice-20261128` was independently **ACCEPTED** at `e1a16d59`. Three distinct sealed attempts on CPUs 0–7 met bit identity and the 9.486 s bound. [Original report](20261126-01-cpuset-fix.md) · [Exact handoff](20261127-27-houseprice-two-attempts.md) · [Rerun review][house] |
| `local/20261205-01` | Routed to `compute/20261205-01`. `compute-20261205-01-t1-node-spec-fix` @ `c538edc4d76852a930abfed9549ee3b00edc61a3` merged `18446e06` with independent Tier-E **ACCEPTED WITH MINORS**. Coordinator full-suite comparison found identical failure and error IDs (83 failures, 27 errors) and nine more passing. The published release-package delta is part of this merge. Compute's round report still names a Local package update, while the routing row and card assign the delta to Compute. The exact package review after C15 coverage remains open. [Routing card][routing] · [Package delta][delta] · [Review][fix-review] |
| `local/20261205-02` | `local-20261205-02-c15-recoverage-spec` @ `0f03693d69075758f30cedef814e85f4953a3cce` merged `c68647c6`; independent Tier-E **ACCEPTED** @ `0ab623f3`. Both full-suite runs had 5,076 passes, 211 failures and three errors with identical failure and error IDs. Developer synthetic and authority checks passed. The official execution and coverage review require the new author row. [Delivery report](20261205-07-c15-recoverage-spec.md) |
| `local/20261205-03` | `local-20261205-03-paperc-aa-readout` @ `8aadc104b8476efc95b4e8e0cf0c5a94d88a19d1` merged at this round's base. Independent Tier-E **ACCEPTED** @ `dc218498`; aggregate results, scope, source digests and links verified in the documentation review. [Delivery report](20261205-08-paperc-aa-readout.md) |

## Pending work and job identities

- **T1 release blocked.** The previous TASL-2 session `t1-traindev-release-20261204-3b6abfb0` stopped with exit 2 and no receipt. Check for published `R1-G5-P11-C15-RECOVERAGE` and the Compute dispatch. After author confirmation, Compute executes the synthetic lane. Independent coverage review and exact package review precede a fresh release dispatch. Local reviews the resulting sanitized receipt with a fresh reviewer. A3/A5, P.4 phase 2 and arms freeze await the receipt. D.3b also needs its same-job smoke and signed launch. The offline gate has its own release and proof prerequisites. D.3c and HPO-REF remain behind their stage conditions. [Author queue][author] · [Release STOP][stop] · [Compute round][compute]
- **Paper C A/A finished.** Attempt `20261204T0000Z-aa01` on deepthought2, tmux `aa-restore-20261204T0000Z-aa01-c`, runner PID `3515121`, exited 0 and sealed with **PASS 12/12**. The Compute round confirms runner and lease cleanup and an empty project schedd. The paired-fork decision awaits the author's A/B choice. [Result][aa] · [Compute round][compute]
- **Running elsewhere.** The latest cited pool snapshot recorded Paper A `760193.0` Held and foreign `760182.0` Running. The latest Compute report identifies no active Paper B or C evidence job. TASL-7 NVML mismatch and Ada root disk pressure remain host-owner issues. [Pool snapshot][pool] · [Compute round][compute]

## Binding checks

| Published file | SHA-256 |
|---|---|
| C15 re-coverage SPEC | `a2eb62cb23753e44a7c341b2e8d02ab22550de805c9211cec2034813a768cacf` |
| C15 candidate-code manifest (all seven paths verified against published Git blobs) | `ba44d7875adacc69ece1b02eb21d4a9115ad6fa8cfa0dc685209f3561193c344` |
| Signed T1 bindings package | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Published PLAN | `0ce40b7ec83077aaf72d8f0b2d213df3dcab3b9916f70d3c3b3bb3e3b90cce82` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree because the shared `FETCH_HEAD` was unwritable. All 16 modified or untracked project files equal published `1afa7d62` bytes. This checkpoint used published Git objects and Compute's job observations. It changed no code, submitted zero jobs and read zero protected payloads. Its checks are ref, ancestry and byte verification. The existing independent reviews and suite runs are cited above.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/b9b8726cdaa37e8f5e08a41d6388f92ba1b2413c/STATE.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/b9b8726cdaa37e8f5e08a41d6388f92ba1b2413c/AUTHOR.md
[routing]: https://github.com/dowlingwong/Agent_paper_B/blob/b9b8726cdaa37e8f5e08a41d6388f92ba1b2413c/tasks/compute/20261205-01-t1-node-spec-fix.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/049673ccb112e9a9f5dfeb39df94502ba20f26ea/docs/r1/PLAN.md#10-open-decisions
[delta]: https://github.com/dowlingwong/Agent_paper_B/blob/18446e06e1bcd4947492d52c720e8caaf3c3491b/docs/r1/reports/t1_node_spec_fix_20261205/RELEASE_DELTA.md
[fix-review]: https://github.com/dowlingwong/Agent_paper_B/blob/18446e06e1bcd4947492d52c720e8caaf3c3491b/docs/r1/reviews/T1_NODE_SPEC_FIX_REVIEW_20261205.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/049673ccb112e9a9f5dfeb39df94502ba20f26ea/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/60ddcbfc/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[aa]: https://github.com/dowlingwong/Agent_paper_B/blob/aa777ba26a4083ca10ac9088342958546ef0817d/docs/r1/reports/paperc_aa_restore_20261205/SEALED_RESULT.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d46315824a8cacb59a733254a91d500b1b7718a1/reports/20261205-36-round.md
[pool]: https://github.com/dowlingwong/Agent_paper_B/blob/d46315824a8cacb59a733254a91d500b1b7718a1/reports/20261205-29-round.md
