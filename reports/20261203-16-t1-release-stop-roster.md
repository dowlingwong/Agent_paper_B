# local/20261203-02 — T1 release preparation after the MetaMaze and ETTh1 STOPs

for: coordinator
for: writer

- **Delivered.** Base `e62be027a32dc8a831db056be54c2dfec6821793`. Branch `local-20261203-02-t1-release-stop-roster` at `b28e7d7d49e1e3063cab33aa190400ba3e8b0e80`, with tier-E review of draft commit `0aff4eae65f5d10b712dd6b866c97eee17b53afc`. This supersedes the roster-specific draft from `local/20261202-04`. The updated checklist, decision-cell template, procedure, tails amendment draft and freeze-wait handoff bind seven sealed main nodes plus Titanic as the eight-node primary roster. Forest Cover remains conditional on a reviewed clean seal and would supply the only descriptive 1GC sibling. [Task][card] · [Deliverable][delivery]
- **Review and tests.** Independent tier E **ACCEPTED** for desk preparation. The review re-checked the deterministic roster and command corrections, both conditional decision-cell paths, signed pins and guards. Focused tests in `test_c3_release.py`, `test_p3_split.py`, `test_t1_g5_addendum.py` and `test_trackp_p4_phase2.py`: 117 passed, 2 skipped. The metadata and synthetic check round-tripped both rows, verified P3 v2, D8, signed note/spec and REL-T1-G1B bindings, eight tail-consumer pins, Bash and Python syntax, addendum routing and refusals, and STOP 14 for the excluded main node. It confirmed the eight primary nodes occupy 32 train, 16 dev and 48 test assignment slots. `git diff --check` passed. Documentation only. [Review][review]
- **STOPs and Writer handoff.** Carry node 8 STOPs 3 and 9 and its prior audit-value exposure, MetaMaze's sealed wave-1 timing STOP (R1-G5-METAMAZE-EXCLUDED), ETTh1's sealed G5-DIV A node STOP and the existing S13 deviation into the deviations table and claim sheet. All three stopped nodes supply zero labels. Keep Forest Cover's results blank while pending and describe it as a 1GC sibling conditional on clean sealing. The applicable partial-T1 rule requires disclosure of labelled-node coverage. [Signed PLAN][plan] · [MetaMaze STOP][meta] · [ETTh1 reviewed seal][etth]
- **Compute running elsewhere.** Last reported at 12:43:44 UTC in round 17, Forest Cover `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1` from `f96069d0df2633a35402dd5dc85abf1f8885a6b3`, completed instance 1 and started instance 2. TASL-2 session `g5-add4-gc7rc-forestcover-c1-20261203`, runner PID `2027032`; TASL-7 session `g5-add4-gc7rc-forestcover-server-20261203`, proposer PID `3736190` and server PID `3736340`. Verify exit and seal before dispatching audits-wave1. No Paper B Ada or HTCondor job in the last snapshot. `760193.0` is the recorded Paper A route smoke, idle at 12:40 UTC. [Compute round 17][compute]
- **Next and Local idle.** `local/20261130-10` waits for the final Forest Cover disposition, applicable run-receipt digests and K = 10 / server-span / remote-claim checks, accepted P11 C15 assembly and release coverage, and the published frozen tails amendment. The coordinator and Compute should settle the authorized C15 rehearsal path and sequencing if needed. Local then binds the verified roster and digests for exact-package tier-E review and author signature. The coordinator publishes the author row. A3 and P.4 phase 2 wait for the T1 release receipt, D.3b waits for arms freeze and same-job smoke, and D.3c / HPO-REF have their own launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition. [T1 procedure][procedure]

| Artifact | SHA-256 |
| --- | --- |
| T1 release checklist | `284312374fd58fb31bf3075bf0c573deb1bae572f51bdea55b823638ffa846fa` |
| T1 release bindings and procedure | `d46d5a50c5bb4206fbd8f2e6c98e6589d60d944fbb0e0778eb45ce5510c40bf3` |
| Unsigned tail-law amendment | `b6342ae8429f17945e315757fd0be15e0615895ec630e807a0ad1bc68b0afabb` |
| Post-G.5 readiness update | `068236a294591ebe48436be8dca6dc357edce17422e9191a2e4c77d06c8c94ca` |
| Independent review | `7f35fcac449fc77b2d99562effa8cc6fbbdac08015ad0d96be0833f109818fa0` |
| Titanic node receipt / committed ledger | `ba43c0084aba6ec2528f08f173f99cc66b233c21d14d3f15682cf699186c2080` / `d166b1fb13014ee349b9dba94d9603c76e594fab2833645222c883bae3c713af` |
| MetaMaze attempt / node receipt | `57eebb7185f1179d6b038401453545a3659be53da781e8a5d1c3fce9b9e0ebe2` / `97c26b1eb3310720a31eef4e13fb72d91733ecfa66c49420053a9bfb94fde7a6` |
| ETTh1 STOP check / committed ledger | `4ffaae55d99c07e9b1d74f9d086a1c137d0758a35d290bd009b58ca82f1bb6fd` / `ee1a45845848a9d643e7d2140887259af19769fd8d416599798951c9fdd990be` |
| Forest Cover signed note / spec | `085126933b9cc013f159d76ba7010f9d11acaf9252704554eabea6f8923f0e12` / `2834327aac53e5172cef3dce4aafd4f646903c0c3f4af7dc86adfbc7551b1a78` |
| Paper C E2 a03 signed note | `11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree because the shared `FETCH_HEAD` was read-only. Verified that all 16 pre-existing research edits match the published expansion unit at `1afa7d62`. Used Compute's committed metadata and label-free checks. No sealed payload was opened and no job was submitted.

**Queue after delivery.** `b6f1c38cd8b99a90491a1f49499390d1f1d25add`. Houseprice `local/20261126-01` and `local/20261127-27` are already published. The existing `for: compute` handoff has the exact rerun command and accepted full-suite comparison. `tasl2-cpuset-mlgym_houseprice-20261128` recorded PASS for all three sealed attempts. The published E2 a03 note and `compute/20261203-03` supersede the earlier pending-signature status. Compute should check the recorded a02 seal, the a03 journal/path and a Paper B-safe load and lease window before its one launch of `20261201T1430Z-a03`. The latest Compute report predates that card and recorded no a03 process. [Houseprice handoff](20261127-27-houseprice-two-attempts.md) · [Compute launch card][a03]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/b6f1c38cd8b99a90491a1f49499390d1f1d25add/tasks/local/20261203-02-t1-release-metamaze-excluded.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/b28e7d7d49e1e3063cab33aa190400ba3e8b0e80
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/b28e7d7d49e1e3063cab33aa190400ba3e8b0e80/docs/r1/reviews/T1_RELEASE_STOP_ROSTER_REVIEW_20261203.md
[procedure]: https://github.com/dowlingwong/Agent_paper_B/blob/b28e7d7d49e1e3063cab33aa190400ba3e8b0e80/docs/r1/proposals/T1_TRAINDEV_RELEASE_BINDINGS_DRAFT_20261130.md
[plan]: https://github.com/dowlingwong/Agent_paper_B/blob/e62be027a32dc8a831db056be54c2dfec6821793/docs/r1/PLAN.md#10-open-decisions
[meta]: https://github.com/dowlingwong/Agent_paper_B/blob/25bb569d3146848467de6f59f851700889039199/reports/20261203-06-round.md#finished-deliverable--metamaze-addendum-2-stop-and-node-seal
[etth]: https://github.com/dowlingwong/Agent_paper_B/blob/0c9fcc8e73b345c878ef125781df73652521e2e5/docs/r1/reports/g5_t1_release_inputs_addendum_3_20261203/RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/9eb089a1983371c76ffe868d5c8cefbd01434f8a/reports/20261203-17-round.md
[a03]: https://github.com/dowlingwong/Agent_paper_B/blob/b6f1c38cd8b99a90491a1f49499390d1f1d25add/tasks/compute/20261203-03-e2-a03-launch.md
