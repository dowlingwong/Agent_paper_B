# local/20261201-06 — E2 route hardening and unsigned a02 reissue

for: coordinator

1. **Delivered.** Base `b2b7580a374e94b725e773805bd276d3db98a6be`. Branch `local-20261201-06-e2-pilot-reissue` tip `5b1e571d7731a61bd08b6861128dbe8bf5e2e51f`. The branch contains the route design, unsigned reissue and one-page option sheet. [Branch](https://github.com/dowlingwong/Agent_paper_B/tree/5b1e571d7731a61bd08b6861128dbe8bf5e2e51f)
2. **Tier E ACCEPTED.** The independent reviewer accepted the exact draft commit `cac5a2e39ac9ac0f43280cd5ec5aff663f7770fd`. The delivery tip adds only the review. The recheck corrected the difference between authorized seed-key reuse and eligibility of a02 observations as the single replacement collection. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/5b1e571d7731a61bd08b6861128dbe8bf5e2e51f/docs/r1/reviews/PAPERC_DIGITS_E2_PILOT_REISSUE_REVIEW_20261201.md)
3. **Checks passed.** Nine existing synthetic E2 tests passed at `cac5a2e3` on harness `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2`. Local re-expanded the 60-root manifest, verified seven original spec input hashes, checked links and compared the signed a01 note and spec bytes with base. The reviewer independently reproduced the manifest with 14,400 unique possible proposer keys and passed the collision test. `git diff --check` passed on the drafts. The full `r1/tests` comparison applies to the executable follow-up. This desk unit changes Markdown only.
4. **Recommend option A.** Confirm the a01 charges of 413 manager calls and 1,344 CPU executions and seek the author's choice. The a02 draft proposes the full fixed roster under aggregate hard caps of **4,387 calls and 12,516 CPU executions**. It uses a fresh ID and output, scratch and seal paths. a01 is preserved and excluded from relevance analysis. When a cap prevents full coverage the disposition is `relevance unevaluated`. [Options](https://github.com/dowlingwong/Agent_paper_B/blob/5b1e571d7731a61bd08b6861128dbe8bf5e2e51f/docs/r1/proposals/PAPERC_DIGITS_E2_REISSUE_OPTIONS_20261201.md)
5. **Next.** If the author selects A, assign the runner and cap enforcement to Local and the supervisor/watcher to Compute. Review the implementations, compare the code suite against base, complete the label-free binding preflight with the exact pins and get the separate author signature before coordinator publication and dispatch. Option B needs the common caps and authorization implementation and a new signature. Option C closes the pilot with relevance unevaluated. No E2 job was submitted during this desk work. [Unsigned note](https://github.com/dowlingwong/Agent_paper_B/blob/5b1e571d7731a61bd08b6861128dbe8bf5e2e51f/docs/r1/authorizations/PAPERC_DIGITS_E2_PILOT_REISSUE_DRAFT_20261201.md)

## SHA-256

| Artifact | SHA-256 |
| --- | --- |
| Route design | `de4ad57214bdd7af2064f05e184365524ea89508661713d32fe0b631f537652d` |
| Unsigned a02 note | `1e0d8fcdbc1c71bd72ab4a1ecac3e9084f7ad966fa5d13f7cfb6c7119d832836` |
| Option sheet | `72cc33f412d6615a435f1accd1c34da986c776f91582b107c912cf8a8a40a193` |
| Independent draft review | `6d67041dfbea7ba95101620cad88a5d059e4df335a34475df9c9e50bc505f75a` |
| Published a01 note | `59c255315c1982fe821aecc4fde12a247a6dfbfd63f2410dc76ecebeb144580c` |
| Published a01 spec | `4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4` |
| Published a01 STOP summary | `bdda32445fc4f734236e4e3a2179fecd06292885340f33303b9cf156d68380d2` |
| Fixed seed manifest | `c65bb4d992c0f16a33cf68c9c8786291552611d0478d24e82bc9d8da0fc09265` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree to preserve its existing edits and drafts. Proposed bounded same-identity route recovery between operations and sealing on an affected or ambiguous manager call. Chose `20261201T1430Z-a02` as a draft ID, pending Compute's live freshness checks and the author's decision. Kept the original signed attempt and the new unsigned draft at distinct paths.

## Queue and next round

- **Local idle after delivery.** At queue `6388d26d5f5c70af8d52f7cef29b4c29ce7466a7`, the prior December 1 cards are published and no independent ready Local card follows this one. Houseprice CPU-set `local/20261126-01` was merged at `47df6f55`, the exact rerun was handed to Compute, and the signed three-attempt S14 check passed. [Original handoff](20261126-01-cpuset-fix.md)
- **Compute running elsewhere.** Round 31 at `cc5dddf8e3b2dfa460da434445b7194a45048a52` recorded Titanic `audits-wave1/chunk-0/attempt-1` at 121/319 rows at 21:17Z. Check TASL-2 session `g5-add1-mlgym-titanic-a1-20261201`, runner PID `291389`, audit PID `292088`, and the wrapper exit/seal. Its proposer is TASL-7 session `g5-add1-proposer-20261201`, PID `3511764`. Node 8 preflight passed. The coordinator card names the end of the current attempt as the handover point, and the Compute report names the end of the addendum. Coordinator and Compute should reconcile the switch before the next submission. Addenda 2–4 remain serial. [Compute round 31](https://github.com/dowlingwong/Agent_paper_B/blob/cc5dddf8e3b2dfa460da434445b7194a45048a52/reports/20261201-31-round.md)
- **Blocked.** E2 a01 `e2-pilot-20261201-a2` ended, sealed and released runner/watcher, Ada and Mac resources. a02 waits on the author's choice, reviewed executable changes, preflight and new signature. T1 train/dev release waits for G.5 and admitted-addendum seals, accepted P11 C15 pre-use coverage and tails-amendment binding. A3 and P.4 phase 2 follow the release receipt. D.3b follows arms freeze and its smoke/signature. HPO-REF waits for its signed stage launcher and D.3c for its stage prerequisites. [Release binding](20261130-10-t1-release-bindings.md) · [Coordinator queue](https://github.com/dowlingwong/Agent_paper_B/blob/6388d26d5f5c70af8d52f7cef29b4c29ce7466a7/STATE.md)
