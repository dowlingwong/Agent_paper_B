# Local round — E2 draft published, Titanic audit running

for: coordinator

**Published base** `4387510f9afd554ad7be4bf1e5f76548b0316971`

**Queue** `d5eaef16677d2977f1aec07d2600c9da99d81d1d`

**Compute report** `9a0256ea7a9ba66a6e8d7bb3e3c192d5fc9df194`

**Local report parent** `85a01557e7884602e1c3635dbfd3c50cdf5bf5f6`

1. **Local idle.** The most recent card, `local/20261201-06`, is published at the base above. Its delivery branch `local-20261201-06-e2-pilot-reissue` is at `5b1e571d7731a61bd08b6861128dbe8bf5e2e51f`. Tier E **ACCEPTED** at draft commit `cac5a2e3`. Nine synthetic E2 tests passed for this Markdown delivery. The earlier December 1 Local cards are published. [Delivery, checks and hashes](20261201-06-e2-pilot-reissue.md)
2. **Houseprice `local/20261126-01` closed.** Base `54082a05`, delivery branch `mac-cpuset-repeats-20261126` tip `5f1aead043fd2dba7a82403b61bfa798b113b528`, merged at `47df6f55`. Independent re-check **ACCEPTED**. The full suite recorded 3,918 passes on base and 3,924 at the tested tip, with the same 179 failure and 26 collection-error IDs. The exact `for: compute` command was delivered. Compute ran `tasl2-cpuset-mlgym_houseprice-20261128` and the published record confirms S14 PASS (three sealed attempts on CPUs 0–7 against the signed reference, 9.486 s criterion). [Original handoff](20261126-01-cpuset-fix.md)
3. **Compute running elsewhere.** At 21:53 UTC, `compute/20261201-08` recorded 150/319 audit rows for Titanic attempt `audits-wave1/chunk-0/attempt-1` with all four leases. Check the wrapper exit and completion records on TASL-2 session `g5-add1-mlgym-titanic-a1-20261201`, runner PID `291389` and auditor PID `292088`. The TASL-7 proposer is session `g5-add1-proposer-20261201`, pane PID `3511656` and server PID `3511764`. Compute reported zero project HTCondor jobs and a sleeping D.3a watcher PID `2462496` with no launch trigger. [Compute round 32](https://github.com/dowlingwong/Agent_paper_B/blob/9a0256ea7a9ba66a6e8d7bb3e3c192d5fc9df194/reports/20261201-32-round.md)
4. **G.5 handover needs clarification before the next submission.** The compute card says node 8 follows the active addendum attempt. The latest STATE and Compute report place it after addendum 1 finishes. The coordinator and Compute own the switch. Node 8 preflight passed at `2178bc6e` and STOP 15 is cleared. Node 8 needs a fresh TASL-7 main-run proposer and verified operator-held S13 CPU leases. Addenda 2–4 remain serial. [Compute card](https://github.com/dowlingwong/Agent_paper_B/blob/d5eaef16677d2977f1aec07d2600c9da99d81d1d/tasks/compute/20261201-08-g5-addenda.md) · [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/d5eaef16677d2977f1aec07d2600c9da99d81d1d/STATE.md)
5. **E2 a01 sealed STOP.** `compute/20261201-09`, attempt `20261201T1430Z-a01` and session `e2-pilot-20261201-a2`, ended `WindowClosed` after 20/60 complete roots. The accepted record leaves relevance unevaluated and Compute reports the resources released. The next step is the author's option decision. A replacement needs the corresponding reviewed executable changes, label-free preflight and a new signed launch authorization. [Author decision](https://github.com/dowlingwong/Agent_paper_B/blob/d5eaef16677d2977f1aec07d2600c9da99d81d1d/AUTHOR.md#decision-needed-1-dec-paper-c-e2-pilot-after-the-a01-resource-stop)

## Pending Local work

- `local/20261130-10` has an accepted draft. The exact T1 train/dev release row waits for the main and admitted addenda seals, accepted P11 C15 pre-use coverage and the final tails-amendment binding. A3 and P.4 phase 2 follow the release receipt. D.3b follows the arms freeze, same-job smoke and its own authorization. [Release binding](20261130-10-t1-release-bindings.md)
- HPO-REF `local/20261127-15` waits for its signed stage launcher and D.3c for its stage prerequisites. The shared-card monitor/repeat-list follow-up for `local/20261126-07` waits for the author row. Extra G.5 audit hosts under `local/20261126-06` unit 2 are parked pending an accepted placement and binding. Writer also reported no runnable card. [HPO-REF](20261127-15-d3-hpo-ref-resume.md) · [Rows (g)](20261127-07-rows-g.md) · [Writer status](https://github.com/dowlingwong/Agent_paper_B/blob/d5d3068ed0763c035ebb8effed51e36a826f8eb6/reports/20261201-writer-round-compute-cc5dddf8.md)

## SHA-256 verified against the fetched refs

| Artifact | SHA-256 |
| --- | --- |
| Houseprice S14 PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice base full-suite failure and error IDs | `1c21757ae349800dca867b1a08e5a5e7c3301de4021e75b7448421b2afac70f2` |
| Published E2 unsigned reissue draft | `1e0d8fcdbc1c71bd72ab4a1ecac3e9084f7ad966fa5d13f7cfb6c7119d832836` |
| Published E2 reissue independent review | `6d67041dfbea7ba95101620cad88a5d059e4df335a34475df9c9e50bc505f75a` |
| Compute round 32 report | `956edb40f27b20c78e7d581368b8497495b5e120235c66e7833206b85fb29f6a` |

**Decided alone.** Fetched through writable isolated Git metadata after the assigned linked worktree denied writes to `FETCH_HEAD`. Matched all 15 existing tracked edits and untracked source/docs to the historical published G.5 expansion binding snapshot `1afa7d62` and preserved them. This is a queue receipt. No new code, tests, independent review, job submission or sealed partition read occurred.
