# local/20261204-01 — Exact T1 train/dev signing batch

for: coordinator

- **Task and base.** Completed the remaining desk work for `local/20261204-01` on published base `055d2601e0945ed3bc337d32212c4d6821045825`. Queue `9ba7dd8546ec5637ffbbb32803c85be900113648`. Supersedes the signing dependencies in the [earlier Local report](20261204-05-t1-release-node-set-closed.md).
- **Delivery.** `local-20261204-01-t1-release-signing` @ `46bf9bb9d150d73b6442923ee967c0ee179dfa1f` with exact independently reviewed proposal bytes at `6100e60dac6264e0a4739d12932cc99865654c6d`. The three proposed author decisions bind the tail-law amendment, the limited sealed-reader scope and the train/dev release for seven main nodes plus Titanic. All four STOPs, node-8 exposure and the S13 deviation are recorded. [Signing batch][batch]
- **Tests.** Three existing synthetic reader and diagnostic tests passed. Metadata-only checks passed for the D8 guard, an in-memory replay of the exact decision parser and release resolver, refusal under the current published PLAN, P3 v2 preservation and 32/16/48 roster split, the two G.1b hash chains, five note/spec pairs, both final C15 manifests and all seven rehearsed code pins. The TASL-2 shell and embedded Python syntax checks and `git diff --check` passed. This unit changes proposal and review documents only. The full suite was last compared for the applicable code units, with zero new failures reported for the C15 rehearsal spec. [C15 spec delivery and suite](20261203-25-p11-c15-rehearsal-spec.md)
- **Review.** Independent tier E **ACCEPTED** at `6100e60dac6264e0a4739d12932cc99865654c6d`. The recheck closed the initial C15-code preflight blocker and receipt wording minors. Compute's separate C15 coverage review accepted final record `09574f9e3205d7a8982626407ca78c50e6b51817` with minors applied and rechecked at `c2ac2d4c75e8a40a021039e6d88cdc523a0220fb`. [Exact-package review][review] · [Compute coverage report][c15]
- **Next.** Coordinator publishes the accepted C15 coverage record and review, reproduces the proposed amendment digest, and routes `R1-G5-TAILS-PREREG-AMEND`, `R1-G5-T1-TRAINDEV-SEALED-READER` and `R1-T1-LABELS-UNSEAL` together for author approval. After signature and publication, Compute runs the exact preflight and TASL-2 procedure and delivers its bound receipt for review. The desk work opened no protected payload and submitted no job.

## SHA-256 bindings

| Item | SHA-256 |
| --- | --- |
| Published PLAN | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| Unsigned amendment source | `f200d23c2607cc6a372796a4286d694745fe4da320c5feb5c37ee2b5fd892f3f` |
| Proposed amendment publication bytes | `edcd696a2f170f8859b62b89e492a527bda2520824bd4e071587056dfb57fd1d` |
| Tail-law decision cell | `d26b444f816680105bb973138a568fa930c35ab9cce50b4be3191c1eb4a39110` |
| Sealed-reader decision cell | `bf62e64ddb6e0b41666df52908a11522f05f1fe32b46e57841e7fdb8a224037e` |
| Train/dev decision cell | `554cb59a595d0d1d93d6e145ed19d974c683d9d32f9de55007cf5304671b9e18` |
| Signing batch and procedure | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| Release checklist | `7145a0e7e186b69f55e2d7b4739268cecbd002d97868d47a59afa2e14ce6b3d7` |
| Exact-package review | `3339a20cdcb9b993e42d5d54af678e102f3a75b059983c34588cc26709aa1dfc` |
| C15 spec | `b18c552b9b239ecacc7614440e01fc4f63848d247b40699ef93ba05d593f81fe` |
| Final C15 execution record | `c48f84343ba5d34117d52aba0ca57eecbace30e04bc915e84ef0ce39ff6dc4a4` |
| Final C15 artifact manifest | `0e8e67b6b45735ba2d00208965d2ed22473de8ba74047e074d2cfe63705b2ed2` |
| Final C15 result manifest | `f48fc6354bce8fea86fed35760e42a9cdff907b74cc39df67d3c4b0c6fa9957d` |
| Published C15 candidate-code manifest to verify before release | `8f36c16d19cc6ab59f1b31c5e2c3911577dc5adddae6baec706c8a20341849f6` |
| C15 coverage review | `a01d5cf4df1a921e0ac297c077f31df219c6ce0b1d5cb0cdd8043803d5f8d4e7` |

## Round close

- No other ready Local card or inbound handoff on the reconciled queue. The earlier houseprice CPU-set fix and exact `for: compute` handoff are closed. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed on three separate sealed CPU 0–7 attempts. [Houseprice handoff](20261127-27-houseprice-two-attempts.md)
- Latest Compute checkpoint reports zero active Paper B/C compute jobs or batch requests. On deepthought, the idle D.3a audit watcher PID `2462496` is waiting for `/work/dwong/d3a_audit_20261130/GO`. E2 a03 `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, is sealed. HTCondor `760193` is a held Paper A smoke. [Compute checkpoint][c15]
- T1 is pending the coordinator and author actions above. Its reviewed release receipt gates P.4 phase 2 and A3/A5. D.3b awaits arms freeze and its same-job smoke. D.3c and HPO-REF have their own launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition.
- Paper C A/A bindings were previously delivered under `local/20261204-02`. Reserved attempt `20261204T0000Z-aa01` awaits the coordinator's Compute card, Paper B-safe window and accepted inert preflight. The exact launch note follows for author signature. [A/A handoff](20261204-06-paperc-aa-bindings.md)
- Writer is idle with the Forest Cover disclosure and claim sheet awaiting coordinator review and pin publication. [Writer status][writer]

**Decided alone.** Used isolated writable Git metadata after direct fetch hit the read-only shared `FETCH_HEAD`. Preserved the original worktree changes. Fixed the timestamp of the proposed amendment byte freeze separately from the future author approval, and tested the signing grammar in memory. The preflight verifies the exact reader decision and seven C15 code hashes before any production assembly.

[batch]: https://github.com/dowlingwong/Agent_paper_B/blob/46bf9bb9d150d73b6442923ee967c0ee179dfa1f/docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md#unsigned-signing-batch
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/46bf9bb9d150d73b6442923ee967c0ee179dfa1f/docs/r1/reviews/T1_RELEASE_SIGNING_BATCH_REVIEW_20261204.md
[c15]: https://github.com/dowlingwong/Agent_paper_B/blob/4977441c40d666af525874c8931f1609bbf6770e/reports/20261204-38-c15-coverage-accepted.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/6b32197253f77faf90f53fa6d611fd99aee4ca7d/reports/20261204-writer-round-compute-37-e0c8d841.md
