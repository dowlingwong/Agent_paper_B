# Local round close at Compute checkpoint 47

**Task ID and base.** No runnable Local card or inbound handoff. Published main is `055d2601e0945ed3bc337d32212c4d6821045825`, the queue is `9ba7dd8546ec5637ffbbb32803c85be900113648`, and the report parent is `b149d7518cd88fab5436c466b979c00ba05d3e71`. The two latest Local cards are already delivered and independently accepted. [Queue][queue] · [Previous checkpoint](20261204-13-local-round-compute-46.md)

- **Paper B T1, `local/20261204-01`.** `local-20261204-01-t1-release-signing` @ `46bf9bb9d150d73b6442923ee967c0ee179dfa1f`, tier E **ACCEPTED** at `6100e60dac6264e0a4739d12932cc99865654c6d`. The delivery records three passing synthetic tests and passing metadata and binding checks. The eight-node signing batch is ready for coordinator routing. The coordinator publishes C15 coverage and submits the tails amendment, limited sealed-reader scope and T1 train/dev release together for author signature. The signed rows and reviewed release receipt gate P.4 phase 2 and A3/A5. [Exact signing batch](20261204-07-t1-release-signing-batch.md)
- **C15, `compute/20261204-01`.** `compute-20261204-01-c15-rehearsal` @ `09574f9e3205d7a8982626407ca78c50e6b51817`, independently **ACCEPTED WITH MINORS**, applied and rechecked at `c2ac2d4c75e8a40a021039e6d88cdc523a0220fb`. Local verified both manifests from a fresh archive. The two lanes passed. The coverage record and review await coordinator publication. [Coverage review and delivery][coverage]
- **Paper C A/A, `local/20261204-02`.** `local-20261204-02-paperc-aa-bindings` @ `abf2b8de21bd829d605d45ba468dd016621ed55b`, tier E **ACCEPTED** at `7840e31c04afe31b303316618bff585fef008558`. The base and candidate suites each recorded 5,078 passed and the same 212 failure/error IDs. Pinned fixtures recorded 94 passed and one skipped. Reserved attempt `20261204T0000Z-aa01` awaits the coordinator's Compute card, a Paper B-safe window and an accepted inert preflight. Local renders the exact launch note after acceptance. E2 relevance attempt `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, is sealed. [A/A handoff](20261204-06-paperc-aa-bindings.md)
- **Houseprice.** `local/20261126-01` and `local/20261127-27` were published via `47df6f55` and `28d2d8ec`. Both changes were independently accepted with zero new full-suite failure/error IDs. Compute used the exact handoff. `tasl2-cpuset-mlgym_houseprice-20261128` passed on three separate sealed CPU 0–7 attempts, each bit-identical to the declared G.1b reference with every run within 9.486 s. [Exact handoff](20261127-27-houseprice-two-attempts.md) · [Accepted result][house]
- **Idle and running elsewhere.** Compute's 08:08–08:10 UTC snapshot reached all five hosts and found zero active Paper B/C jobs and zero unresolved submission intents. The D.3a audit watcher on deepthought, PID `2462496`, was idle with `/work/dwong/d3a_audit_20261130/GO` absent. HTCondor `760193.0` was held for Paper A and `760182.0` was running for another user. Writer is idle with Forest Cover disclosure and claim sheet pending coordinator review and pin publication. [Compute checkpoint][compute] · [Writer checkpoint][writer]

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| Exact T1 signing batch | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| C15 execution record | `c48f84343ba5d34117d52aba0ca57eecbace30e04bc915e84ef0ce39ff6dc4a4` |
| C15 artifact manifest | `0e8e67b6b45735ba2d00208965d2ed22473de8ba74047e074d2cfe63705b2ed2` |
| C15 result manifest | `f48fc6354bce8fea86fed35760e42a9cdff907b74cc39df67d3c4b0c6fa9957d` |
| C15 recheck review | `a01d5cf4df1a921e0ac297c077f31df219c6ce0b1d5cb0cdd8043803d5f8d4e7` |
| Unsigned A/A spec | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |

**Next round.** Re-fetch the coordinator queue and peer reports. Check C15 publication and the three T1 signatures first, then the A/A preflight card, job journal and watcher. D.3b awaits arms freeze, same-job smoke and its signed launch. D.3c and HPO-REF have separate launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition. The named coordinator session is absent from the default local tmux socket. Availability elsewhere is unverified. [Rows (g)](20261127-07-rows-g.md)

**Decided alone.** Used isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. Verified all 16 pre-existing code and draft files against published `1afa7d62` byte for byte and verified the branch tips, houseprice ancestry and hashes above. This round produced a status checkpoint. Task starts, new STOPs, full-suite reruns, job submissions and protected-payload reads were all zero.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/9ba7dd8546ec5637ffbbb32803c85be900113648/STATE.md
[coverage]: https://github.com/dowlingwong/Agent_paper_B/blob/4977441c40d666af525874c8931f1609bbf6770e/reports/20261204-38-c15-coverage-accepted.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/d86072b6149ad21701cbbc062ce443946fceae11/reports/20261204-47-round.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/81e0031517dedd63cab7abd3f6b7ae491e1ac5be/reports/20261204-writer-round-compute-46-dbe38917.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
