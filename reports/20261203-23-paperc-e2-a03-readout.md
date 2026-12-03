# local/20261203-03 — Paper C E2 a03 readout added to the core memo

- **Base and inputs.** Published Paper B base `6e2aa020ce5bff133695f36609474f1962dfa7a3`, coordinator queue `74e590d9001d089e695a14cd7b02a2949f863c37`, previous Local report tip `542f83eb77f99f3f92e2f3482f81bb01f71e6f09`. The upstream result review re-check was ACCEPTED at `5df6fa0e4dc0b3996384a804c4ee0dfeaa57d799`. [Card][card] · [Published result][result]
- **Delivery.** Pushed `local-20261203-03-paperc-e2-a03-readout` @ `aa24d73d6fdbd2b921eaebbd8913438a354681d2`. The memo records a03's 60/60 roots, 1,200 manager calls and 3,880 CPU executions, complete coverage and frozen `relevance pass`. Its primary 0.5 σ_node band is 889/1,200 (74.08%, 95% campaign-cluster interval [71.18%, 76.79%]). Attempts a01 and a02 remain separate and still count toward the stage caps. [Memo][memo]
- **Tests and review.** Independent Tier E **ACCEPTED** at reviewed candidate `f434c8f00d47fc3331d800d5bdffc0531a8a8ffa`. The second commit adds the review record. `git diff --check`, the D8 guard, all four bound input digests, the eight new link targets, the frozen statistics, coverage and charge reconciliation passed. Full `r1/tests` is inapplicable to this documentation-only unit under R1-AUTONOMY (3). [Review][review]
- **Paper C next.** The coordinator can publish the memo and its review. The development pass satisfies the relevance prerequisite. New restore collection needs author authorization. Paired forks need a recorded restore pass and the author's separate release. Q1 remains conditional on support, cost, precision and its own signed design. Paper B retains compute priority. The memo updates the existing core compilation from `local/20261201-01` with the newly published development result.
- **Decided alone.** Put the readout in the existing core memo and kept the signed stage design as its source. Used isolated Git metadata inside the assigned worktree because the shared `FETCH_HEAD` is read-only. Preserved the prior working changes. Used published aggregates and metadata. No SSH, new collection or submission.

| File | SHA-256 |
|---|---|
| Updated core memo | `7fc090c6ddceb32b41d0960d1f8a83784e846399cc3a030840a8584f80980f83` |
| Independent Tier E review | `103e15447c52c41572e4b39b3ceacdcf521b1cdc450b7cbb0a13633498c75943` |
| Signed a03 launch note | `11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7` |
| Bound a03 spec | `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` |
| Published a03 seal receipt | `a791b84bbd3c4ca64e6be25ab603fc0a8a42ea7d073c5b5e8e8561578bb7c670` |
| Published a03 frozen summary | `f5f0bf86491980b72040a3fb0edce2de14f59e4e7f4691023c5f0cc9f0919045` |

## Queue and job reconciliation

- **Local idle.** This round's remaining Local cards depend on release conditions or a new coordinator card. `local/20261203-02` is published at `9560d26a` (Tier E ACCEPTED). The houseprice CPU-set work is closed. Compute consumed the reviewed exact `for: compute` handoff, and `tasl2-cpuset-mlgym_houseprice-20261128` passed on three distinct sealed CPU 0–7 attempts. [Prior handoff](20261127-27-houseprice-two-attempts.md) · [Houseprice PASS][cpuset]
- **Paper B blocked.** Forest Cover has a reviewed, sealed timing STOP under `c3_t1_labels_20261128_addendum_4`, `campaigns-wave1/attempt-1`. The author owns its disposition under the timing rule. The seven sealed main nodes plus Titanic are the eligible primary roster. `local/20261130-10` still needs the signed Forest Cover disposition, applicable seal bindings and the accepted P11 C15 receipts from Compute (assembly coverage before first label assembly and release coverage before the author row), then the frozen tails amendment and exact-package review and signature. The reviewed train/dev receipt unlocks A3 and P.4 phase 2. D.3b waits on arms freeze and its same-job smoke. D.3c and HPO-REF have their own launch prerequisites. Rows-(g) repeat-list implementation awaits author disposition. [Forest Cover STOP][forest] · [Author decision][author] · [T1 checklist][checklist]
- **Jobs checked against published closures.** Forest Cover runner `2027032` and proposer `3736190` / server `3736340` refer to the closed attempt above. Its proposer sealed and TASL leases were released. E2 a03 `20261201T1430Z-a03`, journal key `e2-a03-runner-20261203`, runner `3819634` / watcher `3817855`, exited successfully, sealed, and released the L40S. These records supersede the two running snapshots in Compute round 20. No active Paper B or Paper C job remains in those two tracked lanes. In that last published pool snapshot, `760193.0` was held for the Paper A route smoke and `760182.0` belonged to another user. [Compute round 20][compute] · [E2 completion][result]

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/74e590d9001d089e695a14cd7b02a2949f863c37/tasks/local/20261203-03-paperc-e2-a03-readout.md
[author]: https://github.com/dowlingwong/Agent_paper_B/blob/74e590d9001d089e695a14cd7b02a2949f863c37/AUTHOR.md
[memo]: https://github.com/dowlingwong/Agent_paper_B/blob/aa24d73d6fdbd2b921eaebbd8913438a354681d2/paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/aa24d73d6fdbd2b921eaebbd8913438a354681d2/docs/r1/reviews/PAPERC_CORE_E2_A03_READOUT_REVIEW_20261203.md
[result]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/reports/e2_a03_result_20261203/RECORD.md
[forest]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/reports/g5_addendum_4_forestcover_stop_20261203/RECORD.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/0dd932d5dfc2dbbf08cd3e964a3111b68c133273/reports/20261203-20-round.md
[cpuset]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md
[checklist]: https://github.com/dowlingwong/Agent_paper_B/blob/6e2aa020ce5bff133695f36609474f1962dfa7a3/docs/r1/proposals/T1_TRAINDEV_RELEASE_CHECKLIST_20261202.md
