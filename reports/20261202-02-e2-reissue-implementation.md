# local/20261202-02 — hardened Paper C E2 a02 candidate

for: coordinator

- **Delivery.** Base `2874868c339024c10843b8c71a6b5fe7b5ecd00b`. Branch `local-20261202-02-e2-reissue-implementation` tip `c5c31c1eda496e895188fc99d058ce85b091e40e`; executable pin `68f3aa8d20dcdbaea1563f20f6a12a9f91c30be7`; reviewed candidate `b9421b1e9b660bbb7a3e19ec631eb1ed72ee28aa`. [Delivery](https://github.com/dowlingwong/Agent_paper_B/tree/c5c31c1eda496e895188fc99d058ce85b091e40e)
- **Result.** Same admitted watcher and proposer across a brief hold, refreshed identity and generation immediately before dispatch, single-attempt manager transport, and a sealed STOP for an ambiguous exchange or persistent loss. Each manager, start, candidate and audit operation is charged before dispatch. The hard a02 caps are 4,387 manager calls and 12,516 CPU executions, over the complete ordered roster of 60 registered roots. a01 remains the prior resource STOP and contributes 413 calls and 1,344 CPU executions to stage accounting.
- **Independent tier E ACCEPTED.** The recheck confirmed the post-reservation admission check and the distinct resource/protocol revocation, with 32 focused tests passing on the exact harness. It traced both proposer retry layers and tested real pinned LangGraph with injected in-memory transport failure. The final tip adds the review and its digest to the unsigned note. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/c5c31c1eda496e895188fc99d058ce85b091e40e/docs/r1/reviews/PAPERC_DIGITS_E2_REISSUE_IMPLEMENTATION_REVIEW_20261202.md)
- **Desk verification.** The nine spec artifacts hashed at the executable pin, the 60-root manifest and prior-attempt arithmetic re-derived, both operator shell blocks passed `bash -n`, and `git diff --check` passed. Tests used local synthetic fixtures. The broader Paper C suite had 373 passes and three failures. All three failing IDs reproduced on the base in the same environment: two require LightGBM and one exceeds the macOS Unix-domain socket path limit. The future binding preflight and signature remain pending.
- **Next.** Coordinator may merge the reviewed unit after verifying the suite comparison. Compute continues `compute/20261202-02` when Paper B permits, using the exact receipt fields and preflight command in the unsigned note. The author then signs the exact launch authorization, and the coordinator publishes the note and `R1-PAPERC-E2-PILOT-REISSUE-LAUNCH`. [Unsigned note and watcher contract](https://github.com/dowlingwong/Agent_paper_B/blob/c5c31c1eda496e895188fc99d058ce85b091e40e/docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_REISSUE_AUTHORIZATION_DRAFT_20261202.md)

## SHA-256

| Artifact | SHA-256 |
| --- | --- |
| Runner | `b23ee66759056876a8c02cc7a099a5ce37cff81a49b490a39e9ead50a25395c0` |
| Exact a02 spec | `3c6eebbb193099589f72637e9989af2f584329a7b2e02a68f3e142a0d35d5d88` |
| Unsigned authorization candidate | `471f8411e019cdf0da82006c073fde0f2b979cc60a484a37066e2ac8b0a1623e` |
| Independent implementation review | `301ba2f4edbf357c2db59acf1995584e85f934c9f941c18485d5688e36d18f13` |
| Fixed seed manifest | `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` |
| Prior a01 STOP summary | `bdda32445fc4f734236e4e3a2179fecd06292885340f33303b9cf156d68380d2` |

**Decided alone.** Chose the explicit watcher state and generation fields, ten-second heartbeat freshness, and post-reservation recheck. An interrupted or uncertain reservation remains spent. Used isolated Git metadata to preserve the assigned worktree. The accepted preflight must bind the supervisor and watcher script bytes and identities, the new journal key, live resources and synthetic failure injections. Its exact record is a prerequisite to the separate author signature.

## Full suite comparison

The two runs used the same isolated Mac environment (Python 3.12.8,
pytest 9.0.3, harness `897d83c8efa364ec2fdd37288241cc42e01d7274`, LightGBM
absent), fresh `TMPDIR` values and serial invocations of
`python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`.

| Checkout | Passed | Failed | Errors | Skipped | Subtests passed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base `2874868c` | 5,158 | 130 | 3 | 163 | 71 |
| Delivered tip `c5c31c1e` | 5,158 | 130 | 3 | 163 | 71 |

**Zero new failing or error IDs.** The 133 normalized IDs match exactly,
SHA-256 `e287446b612f95c6e92ab860dfbe460da5f3aa8e99a2d68f45576de980101f74`.
The base log SHA-256 is `a74e5f2a20ac1f1f77826ae142524dc11d612c3f93d8296a7bc65ea895cb433f`.
The delivered tip log SHA-256 is `0e0f03bf7165c57f5d35006b292d1d8691d7211e7b7b31ba3ed289e3fc77e6ac`.

## Queue at delivery

- **Local idle.** Published main `aeb0ee486f3cfff4e8c901e988b0e9b546f8a3a3` includes the T1 release checklist. The latest coordinator snapshot `ee1cfdebfcc9843d0500711432f8eafe6f9a5b79` has no other runnable Local card. Houseprice CPU-set `local/20261126-01` was merged at `47df6f55`. Compute passed the signed three-attempt S14 rerun. [T1 checklist report](20261202-01-t1-release-checklist.md) · [Original CPU-set handoff](20261126-01-cpuset-fix.md)
- **Compute G.5.** The latest published coordinator observation has Titanic `c3_t1_labels_20261128_addendum_1`, `audits-wave1/chunk-0/attempt-1`, at 307/319 on 2 Dec 01:05:54Z. Check TASL-2 session `g5-add1-mlgym-titanic-a1-20261201`, runner PID `291389` and auditor PID `292088`, and the wrapper exit/seal. The TASL-7 proposer was `g5-add1-proposer-20261201`, server PID `3511764`. Check the journal for the idle second Titanic session before any submission. `compute/20261202-01` routes main node 8 next after the running attempt and any already-submitted chunk 1, with a fresh main proposer and verified S13 leases. Then resume Titanic and run addenda 2–4 serially. [Switch card](https://github.com/dowlingwong/Agent_paper_B/blob/ee1cfdebfcc9843d0500711432f8eafe6f9a5b79/tasks/compute/20261202-01-g5-switch-order.md) · [Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/98de0d0e9bdf7e715e7adcd3bfaf0ac57aad051b/reports/20261202-01-round.md)
- **Pending.** T1 needs the seven metadata receipts under `compute/20261202-03`, the remaining G.5 seals, C15 pre-use coverage, frozen tail amendment, exact review and signature. A3 and P.4 phase 2 follow the train/dev receipt. D.3b follows the arms freeze, smoke and its own authorization. HPO-REF waits for its signed stage launcher and D.3c for its stage prerequisites. E2 waits for integration and Compute's reviewed bound-route preflight, then the separate author signature. This round submitted zero remote jobs and opened zero sealed partitions.
