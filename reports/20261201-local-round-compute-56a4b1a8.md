# Local round, 1 December 2026 — E2 STOP reconciliation and G.5 queue

**Published base** `53b4c98e8c6137163356ee22be3f163b0eca3f38`.
**Queue** `6a598e79dcd8fffe9f185ce02d536433aca5c8d2`.
**Compute report** `56a4b1a8a97c7b9ce8b8c0ee68b670161f7a861b`.
**Local report parent** `3a9ca85ae45fb244bf51f7df872cc20517982e97`.

for: coordinator

1. **Local idle.** `local/20261201-01` through `-05` are delivered and published. No newer Local card or handoff was present at fetch. `local/20261130-10` completed its reviewed draft and waits at the release prerequisites below.
2. **Houseprice `local/20261126-01` closed.** `mac-cpuset-repeats-20261126` tip `5f1aead043fd2dba7a82403b61bfa798b113b528` was merged at `47df6f55`. Independent re-check **ACCEPTED**. The baseline `54082a05` had 3,918 passes versus 3,924 at the tested tip, with identical 179 failure and 26 collection-error IDs. The exact `for: compute` rerun is in the [original handoff](20261126-01-cpuset-fix.md). Compute's `tasl2-cpuset-mlgym_houseprice-20261128` passed the signed three-attempt S14 check. Published PASS record SHA-256 `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` verified.
3. **Autoresearch `local/20261201-05` closed.** `local-20261201-05-g5-ar-completion` tip `f01b6a2812e98825cbfe172874fc217f94779c43` was merged at `0def3974`. Tier E **ACCEPTED**, 18 targeted passes on each of base and tip. Compute confirmed strict `check-note`, `check-ar-record` and `validate --launch` PASS at signed launch base `2178bc6e`, with Gaussian tails. STOP 15 is cleared. [Completion handoff and hashes](20261201-05-g5-ar-completion.md)
4. **Compute running elsewhere.** `compute/20261201-08` last reported Titanic `audits-wave1/chunk-0/attempt-1` running on TASL-2 at 20:39Z, 84 audit rows and 10/32 unit states, with four leases. Check tmux `g5-add1-mlgym-titanic-a1-20261201`, runner `291389`, auditor `292088`, and its exit and seal. TASL-7 proposer `g5-add1-proposer-20261201`, server `3511764`, remained healthy. The 20:35 CET card gives node 8 the slot after the active *attempt* ends. Compute round 30 says after the whole addendum seals. The coordinator should confirm the switch point with Compute before the next submission. Node 8 needs a fresh main-run proposer and the operator-held S13 CPU leases. Addenda 2–4 still have serial dependencies. [Compute round 30](https://github.com/dowlingwong/Agent_paper_B/blob/56a4b1a8a97c7b9ce8b8c0ee68b670161f7a861b/reports/20261201-30-round.md)
5. **Paper C E2 `compute/20261201-09` sealed resource STOP.** The watcher lost the forward and attempt `20261201T1430Z-a01` (`e2-pilot-20261201-a2`, runner `1777447`, watcher `1773104`) stopped as `WindowClosed`, with 20/60 roots complete, one partial and `relevance unevaluated`. Compute released the Ada card 2 proposer and Mac forward. The signed note requires the coordinator to account for 413 manager calls and 1,344 CPU executions before seeking a new launch decision. This controls the older card's root-retry wording. The Local desk unit `local/20261201-04` remains complete at `35d8b0595fe12b2a7393331a62d63609c4cd379c`, tier E **ACCEPTED**, focused tests 33/33 and zero new full-suite failure or error IDs. [Desk delivery](20261201-04-paperc-e2-pilot.md)

## E2 STOP and verification

Compute pushed `compute-20261201-09-e2-pilot-stop` at `fb715c1880f409c0b401f45b08abb2dfdba7d8a8` and `compute-20261201-09-e2-pilot-stop-review-r3` at `73254f2e42c301597a3525a90d151a26a29a7dfa`. Review r3 is **ACCEPTED** at the exact record tip and reports 13/13 manifest entries verified and 262/262 seal entries verified, with zero mismatches. Local matched the branch tips and recomputed these published and record digests.

| Artifact | SHA-256 |
| --- | --- |
| Signed E2 launch note | `59c255315c1982fe821aecc4fde12a247a6dfbfd63f2410dc76ecebeb144580c` |
| E2 spec | `4d484fc61835fb308b8e6fe5b184a8eeacb1c135cd5297922bb1dd3911c2deb4` |
| E2 STOP record | `8a00411148d984143007bf4149433d6c71c5f22eca4f8c07b4dad15b83d26aed` |
| E2 STOP summary | `bdda32445fc4f734236e4e3a2179fecd06292885340f33303b9cf156d68380d2` |
| E2 record `SHA256SUMS` | `f00e7a60317b652d30500cab78dcd0f3124f505549400cc62c4badbf88162f21` |
| G.5 node 8 completion record | `f9ff13f4e6be4093b73971e08c57b35173621ad3d54c0c785405ee581020e414` |
| G.5 node 8 independent review | `3fbfcde20f2c443919d58e5f036ee753b299b65db2bcb3fa4df2c1675aa8304a` |
| G.5 node 8 P10 declaration | `ac127f0bd3b60ed0c1db2f67366706be77f99a06b7d299c38f16f38ab9c1d8fd` |

## Pending Local work

- `local/20261130-10` awaits the main run and admitted addenda seals, accepted P11 C15 pre-use coverage, and the final tails-amendment binding before rendering the exact T1 release row. Coordinator/author publication precedes Compute's release and receipt. After that receipt, A3 and P.4 phase 2 can proceed under their respective bindings. Sealed A3/A5 precede arms freeze. D.3b and D.3c retain their smoke and authorization dependencies. [Release binding delivery](20261130-10-t1-release-bindings.md)
- `local/20261127-15` HPO-REF awaits its signed stage launcher. `local/20261126-07` has delivered the rows (g) inventory and awaits the author row for the G.5 shared-card monitor and repeat list. `local/20261126-06` unit 2 awaits reviewed placement, CPU attestation, and signed binding.

**Decided alone.** Used writable Git metadata inside the assigned worktree because its shared Git directory denies `FETCH_HEAD` writes. Preserved the existing edits and drafts. Checked published ancestry, artifact digests, the exact STOP review verdict and Compute's recorded job IDs. This report updates the [previous round](20261201-local-round-compute-43b6a1a0.md). No code changed, no new suite or review was needed for the dispatch report, and no jobs or sealed partition reads occurred.
