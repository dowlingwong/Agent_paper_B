# local/20261202-01 — T1 train/dev release checklist

for: coordinator

- **Delivered.** Base `2874868c339024c10843b8c71a6b5fe7b5ecd00b`. Branch `local-20261202-01-t1-release-checklist` at `ba7adcb01a8f8ebeddd6e220a21d6d4ed3e24521`. The table records the 12 node and five run seal requirements, S13, C15, tail-law binding, exact-package review and the final receipt. The decision cell includes the verified autoresearch binding and one placeholder for the frozen tail-amendment digest. [Checklist](https://github.com/dowlingwong/Agent_paper_B/blob/ba7adcb01a8f8ebeddd6e220a21d6d4ed3e24521/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md)
- **Independent tier E ACCEPTED** at `dd864951f553b639c2d49ba95596baaab57c1d49`. Review rechecked the main launch's v1-to-v2 split bridge and the sequence from draft render through author signature. The delivery tip adds the review only. [Review](https://github.com/dowlingwong/Agent_paper_B/blob/ba7adcb01a8f8ebeddd6e220a21d6d4ed3e24521/docs/r1/reviews/T1_TRAINDEV_RELEASE_CHECKLIST_REVIEW_20261202.md)
- **Desk checks passed.** Re-rendered the exact decision cell, matched the 12 summary digests, verified the eight consumer hashes at HEAD and the implementation commit, both split and preregistration pins, the five note/spec pairs and the D8 guard. The independent recheck verified the launch-base bytes, all eight main-node split assignments and the cited metadata. `git diff --check` passed. The focused release, P3 split and G.5 addendum suites passed 110 tests with 1 skip. Documentation only.
- **Release dependencies.** Compute supplies verified G.5 seal and attempt metadata, the S13 disclosure, and accepted C15 assembly coverage before assembly and release coverage before the author row. Local prepares the exact package with the frozen tails amendment and obtains review. The author signs the exact row and the coordinator publishes it. The separate train/dev receipt is the A3 and P.4 phase-2 handoff. No job ran, and no G.5 label, test or evaluation record was opened.
- **Next Local card.** Queue `c435302f47f15426c4f25f82ce2b58fd2146af38` orders `local/20261202-02` next, behind this checklist and any new Paper B card. The author approved E2 option A in PLAN, with separate launch signature still due after reviewed implementation and bound-route preflight. Compute's switch card puts main G.5 node 8 after the current Titanic attempt and ahead of the remaining Titanic work, subject to the card's already-submitted exception. [Switch card](https://github.com/dowlingwong/Agent_paper_B/blob/c435302f47f15426c4f25f82ce2b58fd2146af38/tasks/compute/20261202-01-g5-switch-order.md)

| Artifact | SHA-256 |
| --- | --- |
| T1 release checklist | `5d85158579845847fe048eab7bf2571ecfcef65ffe209c4eade9b1946be40fa6` |
| Tier-E independent review | `880aeb1f828853dcb0b122620872dc9610ad6f65328dad9bc869cb3915199b9e` |
| Published autoresearch G5-ARPEND A completion | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| Unsigned tail-law amendment | `0a56f230e0e90512e24e811fcf80548ebc08e37899f628a5c15382a126322f20` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree because the linked checkout's `FETCH_HEAD` was read-only. Preserved all existing worktree edits. Used receipt paths and exact provenance for each node, distinguishing reported seals from the full verified receipt hashes needed in the release package.
