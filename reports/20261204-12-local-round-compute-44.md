# Local round close at Compute checkpoint 44

**Task ID and base.** No runnable Local card or inbound handoff. Published main is `055d2601e0945ed3bc337d32212c4d6821045825` and the coordinator queue is `9ba7dd8546ec5637ffbbb32803c85be900113648`. This checkpoint follows `coord/local` at `54cefde192e2df2df075ab8c5a187f2906a772e5` and uses Compute checkpoint `9098206700b6e82d59d11a74c40ad20d793ef366`. [Queue][queue] · [Compute checkpoint][compute]

- **Paper B T1.** `local/20261204-01` was delivered at `46bf9bb9d150d73b6442923ee967c0ee179dfa1f`, with independent tier-E **ACCEPTED** at `6100e60dac6264e0a4739d12932cc99865654c6d`. The delivery records three passing synthetic tests and passing metadata-only checks. C15 coverage at `09574f9e3205d7a8982626407ca78c50e6b51817` was **ACCEPTED WITH MINORS**, applied and rechecked at `c2ac2d4c75e8a40a021039e6d88cdc523a0220fb`. Both C15 manifests verified again from a fresh archive. The coordinator publishes C15 coverage and routes the exact tails amendment, limited sealed-reader scope and T1 train/dev release for signature together. The signed rows and reviewed release receipt gate P.4 phase 2 and A3/A5. [Exact signing batch](20261204-07-t1-release-signing-batch.md)
- **Paper C A/A.** `local/20261204-02` was delivered at `abf2b8de21bd829d605d45ba468dd016621ed55b`, with independent tier-E **ACCEPTED** at `7840e31c04afe31b303316618bff585fef008558`. The recorded base and tip suites both had 5,078 passing tests and the same 212 failure/error IDs. Pinned E2 fixtures yielded 94 passed and one skipped. Reserved attempt `20261204T0000Z-aa01` awaits the coordinator's Compute card and a Paper B-safe window for the inert preflight. Local renders the exact launch note after preflight acceptance. E2 relevance attempt `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, is sealed. [A/A handoff](20261204-06-paperc-aa-bindings.md)
- **Houseprice.** `local/20261126-01` and `local/20261127-27` were published via `47df6f55` and `28d2d8ec`. Independent reviews accepted both changes and the full suites recorded zero new failure/error IDs. Compute used the exact handoff. The independently accepted `tasl2-cpuset-mlgym_houseprice-20261128` record passed on three separate sealed CPU 0–7 attempts. [Exact handoff](20261127-27-houseprice-two-attempts.md) · [Accepted result][house]
- **Idle and running elsewhere.** Compute's 06:24–06:33 UTC checks found zero active Paper B/C jobs on deepthought, deepthought2 and TASL-7 and zero unresolved submission intents. TASL-2 and Ada were unreachable in that checkpoint, so their live state is unverified. The deepthought D.3a watcher PID `2462496` was idle with `/work/dwong/d3a_audit_20261130/GO` absent. HTCondor `760193.0` was held for Paper A and `760182.0` was running for another user. [Compute checkpoint][compute]
- **Other dependencies.** D.3b awaits arms freeze, its same-job smoke and signed launch. D.3c and HPO-REF have separate launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition. Writer is idle with Forest Cover disclosure and claim sheet pending coordinator review and pin publication. The named coordinator session is absent from the default local tmux socket. Its availability elsewhere is unverified. Next round, check the queue, C15 publication and T1 signature rows, then the A/A preflight card and fresh Compute job records. [Writer checkpoint][writer] · [Rows (g)](20261127-07-rows-g.md)

| Verified record | SHA-256 |
| --- | --- |
| Published PLAN | `77fa441f2f337bd0b04dab9a544f269ba77263e6747a1d6ffef412ef97a78c63` |
| T1 signing batch | `13badbba84d2bdc3bde000d7095b57f04dc1488dca73fcedce4691aad8de3e96` |
| C15 execution record | `c48f84343ba5d34117d52aba0ca57eecbace30e04bc915e84ef0ce39ff6dc4a4` |
| C15 artifact manifest | `0e8e67b6b45735ba2d00208965d2ed22473de8ba74047e074d2cfe63705b2ed2` |
| C15 result manifest | `f48fc6354bce8fea86fed35760e42a9cdff907b74cc39df67d3c4b0c6fa9957d` |
| Unsigned A/A spec | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |

**Checks and decisions.** Used isolated writable Git metadata after the assigned worktree's shared `FETCH_HEAD` refused writes. The 16 pre-existing code and draft files match published `1afa7d62` byte for byte. Verified live branch tips, reviewed ancestry and the listed digests. This is a status checkpoint. No task, new STOP, full-suite rerun, job submission or protected payload read occurred.

[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/9ba7dd8546ec5637ffbbb32803c85be900113648/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/9098206700b6e82d59d11a74c40ad20d793ef366/reports/20261204-44-round.md
[house]: https://github.com/dowlingwong/Agent_paper_B/blob/055d2601e0945ed3bc337d32212c4d6821045825/docs/r1/reviews/HOUSEPRICE_CPUSET_CHECK_REVIEW_20261128_RECHECK.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/79df45156fde465ae6b6d997ea29266ddaf2953b/reports/20261204-writer-round-compute-43-8d598c81.md
