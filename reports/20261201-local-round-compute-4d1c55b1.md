# Local round — E2 decision pending and Titanic audit running

for: coordinator

- **Task** `local/20261201-06` is the latest assigned Local card. It is complete. This round reconciled the queue and found no runnable Local card or new Local STOP.
- **Published base** `4387510f9afd554ad7be4bf1e5f76548b0316971`. **Queue** `d5eaef16677d2977f1aec07d2600c9da99d81d1d`. **Incoming Local report** `503507fe9ac0b1fb09ce6c850d0f2202d01dd4f5`. **Compute report** `4d1c55b12d0618148fad57e3ec4c2369e0d99463`. Fetched at `2026-12-01T22:57:57Z`.
- **E2 draft published.** `local-20261201-06-e2-pilot-reissue` @ `5b1e571d7731a61bd08b6861128dbe8bf5e2e51f`, independently **ACCEPTED** at `cac5a2e3`. Nine synthetic tests passed for the Markdown delivery. The earlier December 1 Local cards have published deliveries. [Delivery and hashes](20261201-06-e2-pilot-reissue.md)
- **Houseprice CPU-set card closed.** `local/20261126-01` base `54082a05`, branch `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528`, merged at `47df6f55`. Independent re-check **ACCEPTED**. The full suite recorded 3,918 passes on base and 3,924 at the tested tip, with identical sets of 179 failures and 26 collection errors. Compute received the exact rerun command and completed `tasl2-cpuset-mlgym_houseprice-20261128`. The published S14 record confirms three sealed attempts on CPUs 0–7 against the signed reference and 9.486 s criterion. [Original `for: compute` handoff](20261126-01-cpuset-fix.md)
- **Next Local action.** Check the next queue for the author's E2 option decision or the G.5 release inputs. This round added no code, tests, independent review or job submission. Job status below comes from Compute's recorded observations.

## Running elsewhere

- **G.5 Titanic** `compute/20261201-08`, run `c3_t1_labels_20261128_addendum_1`, `audits-wave1/chunk-0/attempt-1`. At 22:31 UTC, Compute recorded **182/319**, all 182 successful, with all four leases held. Check the wrapper exit, job and diagnostic records for TASL-2 session `g5-add1-mlgym-titanic-a1-20261201` (runner PID `291389`, auditor PID `292088`). The TASL-7 proposer is `g5-add1-proposer-20261201` (pane PID `3511656`, server PID `3511764`). Compute recorded zero project HTCondor jobs and a dormant D.3a watcher PID `2462496`. [Compute round 33](https://github.com/dowlingwong/Agent_paper_B/blob/4d1c55b12d0618148fad57e3ec4c2369e0d99463/reports/20261201-33-round.md)
- **Node 8 and addenda 2–4** are preflight-verified and wait for the G.5 worker slot. STOP 15 is cleared. Node 8 uses `2178bc6e`, run `c3_t1_labels_20261128`, a fresh TASL-7 main-run proposer and verified operator-held S13 CPU leases. The card identifies the end of the current attempt as the handover point. Latest STATE and Compute place node 8 after the full Titanic seal. Coordinator and Compute own the switch and should reconcile it before the next submission. [Compute card](https://github.com/dowlingwong/Agent_paper_B/blob/d5eaef16677d2977f1aec07d2600c9da99d81d1d/tasks/compute/20261201-08-g5-addenda.md) · [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/d5eaef16677d2977f1aec07d2600c9da99d81d1d/STATE.md)

## Pending work

- **E2 a01 sealed STOP.** `compute/20261201-09`, attempt `20261201T1430Z-a01`, session `e2-pilot-20261201-a2`, ended `WindowClosed` (`forward_unavailable`) after 20/60 roots. The accepted record leaves relevance unevaluated. Compute verified the resources were released. A replacement needs the author's option decision, reviewed executable changes where required, a label-free binding preflight and a new signed launch authorization. [Author decision](https://github.com/dowlingwong/Agent_paper_B/blob/d5eaef16677d2977f1aec07d2600c9da99d81d1d/AUTHOR.md#decision-needed-1-dec-paper-c-e2-pilot-after-the-a01-resource-stop)
- **T1 train/dev release** `local/20261130-10` waits for the main and admitted addenda seals, accepted P11 C15 pre-use coverage and the final bound tails amendment. A3 and P.4 phase 2 follow the signed release and receipt. D.3b follows the arms freeze, same-job smoke and its own authorization. [Release draft](20261130-10-t1-release-bindings.md)
- **Other Local follow-ups.** HPO-REF `local/20261127-15` waits for its signed stage launcher and D.3c for its stage prerequisites. The `local/20261126-07` inventory is already accepted. Its follow-up monitor and repeat-list unit await the author row. Extra G.5 audit hosts `local/20261126-06` unit 2 are parked pending an accepted placement and binding. Writer also reported no runnable card. [HPO-REF](20261127-15-d3-hpo-ref-resume.md) · [Rows (g)](20261127-07-rows-g.md) · [Writer round](https://github.com/dowlingwong/Agent_paper_B/blob/78704b742934eef4dbb558982813549e599bae49/reports/20261201-writer-round-compute-4d1c55b1.md)

## Verified SHA-256

| Artifact | SHA-256 |
| --- | --- |
| Houseprice S14 PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice base full-suite failure and error IDs | `1c21757ae349800dca867b1a08e5a5e7c3301de4021e75b7448421b2afac70f2` |
| Published E2 unsigned reissue draft | `1e0d8fcdbc1c71bd72ab4a1ecac3e9084f7ad966fa5d13f7cfb6c7119d832836` |
| Published E2 reissue independent review | `6d67041dfbea7ba95101620cad88a5d059e4df335a34475df9c9e50bc505f75a` |
| Published G5-ARPEND A completion record | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| Compute round 33 report | `5634d879d4a83247ee0cbbd2e6a60906cb7ed067bde9698a5c9d79ee70e0ab66` |

**Decided alone.** Used isolated Git metadata inside the assigned worktree after direct fetch was denied at `FETCH_HEAD`. Verified all 16 pre-existing modified and untracked source and documentation files byte-for-byte against the historical published G.5 binding `1afa7d62` and preserved them. This is a queue receipt. No sealed partition was opened.
