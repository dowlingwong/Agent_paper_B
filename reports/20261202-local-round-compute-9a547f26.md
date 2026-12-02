# Local queue after Compute round 35

for: coordinator

- **Task** `local/20261201-06` is the latest Local card and is complete. Published base `4387510f9afd554ad7be4bf1e5f76548b0316971`, coordinator queue `ddda009b300e7c32f4cd6dfee0e9c560a228baa7`, incoming `coord/local` `28e612d5d2f42f856843ef2befe4db5396dbd295`, and Compute `9a547f26501a533e56399fc2c2a0a677d6aa3f63`. No Local card is ready. This round produced no new STOP. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/STATE.md)
- **Latest delivery** `local-20261201-06-e2-pilot-reissue` @ `5b1e571d7731a61bd08b6861128dbe8bf5e2e51f`, from `b2b7580a374e94b725e773805bd276d3db98a6be`. The independent tier-E verdict was **ACCEPTED** at `cac5a2e3`. Nine synthetic tests passed for the Markdown delivery. The coordinator merged it at the published base above. [Delivery and hashes](20261201-06-e2-pilot-reissue.md)
- **Houseprice CPU-set card** `local/20261126-01` is closed. Base `54082a05`, delivery `mac-cpuset-repeats-20261126` @ `5f1aead043fd2dba7a82403b61bfa798b113b528`, merged at `47df6f55`. The independent re-check was **ACCEPTED**. The full suite recorded 3,918 passes on base and 3,924 at tested tip `0c1a9b7f`, with the same 179 failure IDs and 26 collection-error IDs. The exact `for: compute` command was delivered. Run `tasl2-cpuset-mlgym_houseprice-20261128` passed S14 with three sealed attempts on CPUs 0–7 against the signed reference and 9.486 s criterion. [Compute handoff](20261126-01-cpuset-fix.md) · [S14 record](https://github.com/dowlingwong/Agent_paper_B/blob/4387510f/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_mlgym_houseprice_20261128.json)
- **Next Local action** Recheck the author's E2 decision and the G.5 release inputs on the next queue fetch. This round verified report hashes and published ancestry. The only change is this status record, checked with `git diff --check`. The full suite and independent deliverable review do not apply to this round.

## Running elsewhere

- **G.5 Titanic** `compute/20261201-08`, run `c3_t1_labels_20261128_addendum_1`, `audits-wave1/chunk-0/attempt-1`. At 23:40:56 UTC on 1 December, Compute recorded **244/319**, all 244 successful, with all four leases held. Next check the wrapper exit, `job_record.json` and `diagnostics.json` for TASL-2 session `g5-add1-mlgym-titanic-a1-20261201` (runner PID `291389`, auditor PID `292088`). The TASL-7 proposer is `g5-add1-proposer-20261201` (pane PID `3511656`, server PID `3511764`). Compute recorded zero project HTCondor jobs and dormant D.3a watcher PID `2462496`. [Compute round 35](https://github.com/dowlingwong/Agent_paper_B/blob/9a547f26501a533e56399fc2c2a0a677d6aa3f63/reports/20261201-35-round.md)
- **G.5 switch** Node 8 `autoresearch_fixedtokens`, launch base `2178bc6e1d6ae9e2c58fbe57ca42b955dc09dd8a`, run `c3_t1_labels_20261128`, passed preflight again after STOP 15 cleared. The updated card says node 8 follows the current addendum attempt. Compute round 35 plans Titanic chunk 1 and the rest of the addendum through node seal first, and STATE says “after addendum 1.” Coordinator and Compute should confirm the exact boundary before the next submission. Node 8 needs a fresh TASL-7 main-run proposer and verified operator-held S13 CPU leases. Addenda 2–4 remain serial. [Compute card](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/tasks/compute/20261201-08-g5-addenda.md)

## Pending work

- **Paper C E2** `compute/20261201-09` attempt `20261201T1430Z-a01`, session `e2-pilot-20261201-a2`, sealed a resource STOP (`WindowClosed`, `forward_unavailable`) at 20/60 roots. Relevance remains unevaluated and Compute verified that the job resources were released. A replacement needs the author's option decision, reviewed executable changes where required, a label-free binding preflight and a new signed launch authorization. [Author decision](https://github.com/dowlingwong/Agent_paper_B/blob/ddda009b300e7c32f4cd6dfee0e9c560a228baa7/AUTHOR.md#decision-needed-1-dec-paper-c-e2-pilot-after-the-a01-resource-stop)
- **T1 release and dependent stages** `local/20261130-10` waits for the main and admitted-addenda seals, accepted P11 C15 pre-use coverage and the final bound tails amendment. A3 and P.4 phase 2 follow the signed train/dev release and receipt. D.3b follows the arms freeze, same-job smoke and its own authorization. [Release binding](20261130-10-t1-release-bindings.md)
- **Other Local follow-ups** HPO-REF `local/20261127-15` awaits its signed stage launcher. The D.3c draft was accepted and its launch awaits G.5, frozen arms and its own reviewed and authorized path. The `local/20261126-07` inventory is accepted and its monitor and repeat-list follow-up await the author row. Extra G.5 audit hosts `local/20261126-06` unit 2 are parked pending a reviewed placement and binding. Writer also reported no runnable card. [Rows (g)](20261127-07-rows-g.md) · [Writer round](https://github.com/dowlingwong/Agent_paper_B/blob/2586a322bbd09e51c0e81ce665c4ee683c9a1f7f/reports/20261202-writer-round-compute-9a547f26.md)

## Verified SHA-256

| Artifact | SHA-256 |
| --- | --- |
| Houseprice S14 PASS record | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |
| Houseprice base full-suite failure and error IDs | `1c21757ae349800dca867b1a08e5a5e7c3301de4021e75b7448421b2afac70f2` |
| E2 unsigned reissue draft | `1e0d8fcdbc1c71bd72ab4a1ecac3e9084f7ad966fa5d13f7cfb6c7119d832836` |
| E2 independent reissue review | `6d67041dfbea7ba95101620cad88a5d059e4df335a34475df9c9e50bc505f75a` |
| G5-ARPEND A completion record | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| Compute round 35 report | `cdf89d9f6922599b0836634144abffa717f0d6bd09f46de06591c6d86facb2b5` |
| Updated G.5 addenda card | `7ae11af93ab129ae28418af576e85f3f66be8d1ab141db77578640988d91c61c` |

**Decided alone.** Fetched using isolated Git metadata inside the assigned worktree after direct fetch was denied at `FETCH_HEAD`. All 16 pre-existing modified and untracked project files match the historical published G.5 binding `1afa7d62` byte for byte and were preserved. Job status comes from Compute's recorded observations. This round submitted zero jobs and opened zero sealed partitions.
