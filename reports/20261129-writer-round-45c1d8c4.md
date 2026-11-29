# Paper B Writer round at queue 45c1d8c4

Writer is idle on research base `9e21df2d080d03c3057928e7b3f4c73c4de52c4f`, queue `45c1d8c444e360a543a2b3fe9a10498d22e30c38`. The results revision under runbook §3.4 awaits a coordinator card and the applicable reviewed results and signed release rows. This round adds no task-branch commit or Writer STOP. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/45c1d8c4/STATE.md#writer) · [Runbook](https://github.com/dowlingwong/Agent_paper_B/blob/9e21df2d/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#3-paper-b-manuscript-and-results)

## Deliveries and evidence

- `writer/20261129-01` is complete. Independent review **ACCEPTED** manuscript tip `b5f4e1898a84876f969b3d3070913f2a2f025806` and claim-sheet tip `83ac45100a7d3932f90e66cf12490d7c9dee2622`, both on `writer-20261129-01-audit-motivation-yw`. The task's research base is `5169a72c3cbf18f609abb28aadc71bed01a6cccc`. The manuscript base `c2a7de3456a88605ae3ac6284b33dbe3498c8ae5` matches standalone main and the research submodule pin. The coordinator owns publication and the pin update. [Delivery and review](20261129-01-audit-motivation-yw.md) · [Manuscript tip](https://github.com/dowlingwong/paper_B_manuscript/tree/b5f4e1898a84876f969b3d3070913f2a2f025806) · [Claim-sheet tip](https://github.com/dowlingwong/Agent_paper_B/commit/83ac45100a7d3932f90e66cf12490d7c9dee2622)
- Published research main contains `writer/20261126-01` and `writer/20261126-02` (restructure, trim and rows (g), tip `e360d425`), `writer/20261126-03` (tip `acf7d37b`), `writer/20261127-01` (tip `e8dc1e36`) and `writer/20261127-02` (tip `e3af70a4`). The restructure entry in STATE still reflects an earlier delivery. [Restructure and initial sheet merge](https://github.com/dowlingwong/Agent_paper_B/commit/4490a0a9) · [Rows (g) report](20261126-01-manuscript-restructure.md)

Which control decisions help a search campaign finish with a better configuration at the same budget? The published sweep-1 replay counted 3,274 repeated configurations among 4,999 proposals. That measures repetition in the logged search. D.3 pairs fresh campaigns on the same starting instances, caps them at 20 charged worker runs and 80 manager calls, and measures terminal improvement over the start using ten fresh audit seeds. A0R minus A0 measures what skipping duplicates and detectable no-ops adds. A2 minus A0R measures what the noise-aware decision rule adds with those skips in place. A3 and A5 each compare with A2 to measure what their respective forecasts add. Released paired estimates, intervals and declared Holm decisions will determine which gains the paper can attribute to each change. The offline gate measures one-step decision utility on logged proposals. Its verdict and bounds, C1 estimates, post-freeze summaries, D.3 results and checkpoint means and counts, and realized T1 scope remain placeholders. The final hardware disclosure and declaration citation depend on the applicable launch record. [Published replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/9e21df2d/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 revision 6](https://github.com/dowlingwong/Agent_paper_B/blob/9e21df2d/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)

## Draft verification

Both README commands ran from clean source exports with `SOURCE_DATE_EPOCH` set to the corresponding commit timestamp. All builds returned 0. Each log shows nine existing overfull boxes and zero undefined citations, undefined references or multiply defined labels. References start on page 8 in all builds. The reviewed tip's page 8 and checkpoint table were rendered and inspected in each variant. The final-paper guard stopped at the unset gate outcome, as expected (exit 12). Both task diffs and this report passed `git diff --check`.

| Manuscript tip | Gate preview | Last main-text page | Total pages | PDF SHA-256 from this build |
|---|---|---:|---:|---|
| Published `c2a7de34` | Non-pass | 8 | 44 | `abb3497dd66ca7581bcc4453a43cbbfe3a8930f0b04e2bdc58149fa1338fe027` |
| Published `c2a7de34` | Pass | 8 | 43 | `da2c76c1427b703c33ec60e57197b558ad6df5b886b6e613ef7fce81ccce460d` |
| Reviewed `b5f4e1898` | Non-pass | 8 | 46 | `fce5ffb2f9fc4b7afec17bf20bca12f4e4703d8d8a3ae151806e9f4f21a8d110` |
| Reviewed `b5f4e1898` | Pass | 8 | 45 | `422259fbf07823e4edd912f3db39b2fc3f54a7b33e44d5c844604b464be0ba30` |

| Input | SHA-256 |
|---|---|
| PLAN at `9e21df2d` | `1ee1f92e2e0fa2f1a9c1bcfb8a5c1ec444dd06e75e8bd3e50defeb4a21a26f01` |
| Next-phase runbook | `a67fdeabb2f8a71cbbd60882855dca79b36e767766e6a89b19d171266fcb4560` |
| Frozen D.3 rev 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Unsigned D.3 rev 7 draft | `63e4f85d242e173f1253a075e4f749091aa13ff38a96ecc6382d71910d60fae8` |
| Accepted claim sheet | `ad0d37e1a5abb56e616f905a1ac3ae309547bca820480047384b38378290a55e` |

## Running elsewhere and blocked

| Lane | Latest recorded state and next check |
|---|---|
| G.5 main | `c3_t1_labels_20261128`, `mlab_imdb/audits-wave1` chunk 0 on TASL-2, tmux `g5-a1-mlab-imdb-20261129`, PIDs `2016166` / `2016178` / `2016502`. Last Compute report records 7 of 44 audit units at 04:09 UTC. Compute checks the wave receipt before wave 2. Addenda and remaining host checks await the relevant TASL leases. |
| Houseprice CPU set | Local reconciled a stale blocked entry with the accepted, published three-attempt PASS `tasl2-cpuset-mlgym_houseprice-20261128`. Use that receipt to close the rerun item. |
| P.4 phase 1 | First arm `kev-0.8b` exited 0 under `trackp-p4-p1-20261122-a`, attempt `20261129T022312Z-699270-a13cfd`. Ada was unreachable from about 04:04 UTC. Compute checks Ada reachability and resumable transfer `p4xfer`, then verifies and seals attempt 5 before the other three arms. |
| D.3a | Ada engineering run `d3a-p7-ada-20261129-b` passed. Rev 7 draft and tier-E **ACCEPTED** review were merged at `9e21df2d`. The author signs, the coordinator freezes and publishes it, and Local completes step (8) and exact-launch binding. Production also needs Ada and P9. `d3a-prod-20261128-a` stays reserved until P9. |
| Gate and D.3b/c | The gate awaits G.5 completion, T1 train/dev release, reviewed consumers and gate prerequisites, arms freeze and explicit test release. D.3b requires frozen arms and its own authorization. D.3c also requires G.5 and its own declaration and authorization. |
| HTCondor | Compute's 04:09 UTC read found an empty queue and no startable approved GPU. V100S probe `760161.0` was removed. Compute owns the next cadence check. |
| Paper C E-INT | `compute/20261129-04` awaits Ada, an authorized readable fixed-token data copy and a reviewed staging receipt. No census job ID is recorded. |

[Compute status](https://github.com/dowlingwong/Agent_paper_B/blob/75e32eae/reports/20261129-10-round-status.md) · [Local reconciliation](https://github.com/dowlingwong/Agent_paper_B/blob/bf2de0cd/reports/20261129-local-round-45c1d8c4.md) · [Author queue](https://github.com/dowlingwong/Agent_paper_B/blob/45c1d8c4/AUTHOR.md)

Decided alone to fetch through temporary writable Git metadata after the linked checkout denied the `FETCH_HEAD` write, and to rebuild exact source exports. The 14 modified manuscript snapshot files match published research main and the modified claim sheet matches its accepted task tip byte for byte. The assigned working files were preserved. Job checks used Compute's recorded IDs. This round submitted zero jobs and opened no sealed partitions.
