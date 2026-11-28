# Paper B Writer round at 8ca2c86c

**Writer is idle.** Research base `8ca2c86cfb354974fdcaebc71ca2f96c2c6d95bf`,
coordinator queue `9c9607f32a8d418862c47136313a40d023263a95`, and report parent
`030c28d32fade0c99a613a6c61e0b14d63ed28fc`. The next Writer work is the result
tables under runbook §3.4, pending an evidence release and a card.
[Writer queue](https://github.com/dowlingwong/Agent_paper_B/blob/9c9607f32a8d418862c47136313a40d023263a95/STATE.md#writer)

| Task ID | Delivered branch and tip | Review on record |
|---|---|---|
| `writer/20261126-01` and `writer/20261126-02` | `writer-20261126-01-manuscript-restructure` at `e360d425752334c56cfaba8ff9499315ca15ea8e` | Tier D re-check ACCEPT WITH MINOR, corrections applied. The subsequent title and trim have no separate verdict. |
| `writer/20261126-03` | `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` | Tier S ACCEPT WITH MINOR, corrections applied. |
| `writer/20261127-01` | `writer-20261127-01-sources-and-27nov-rows` at `e8dc1e36a09b61e9410132f23551064f1661e769` | Tier D re-check ACCEPTED. |
| `writer/20261127-02` | `writer-20261127-02-codex-manuscript-edits` at `e3af70a495816c3d107f013b9ee2c17593600bae` | Tier D re-check ACCEPTED. |

All four tips are ancestors of the research base. The 15 modified files in the
assigned worktree match the published research versions byte for byte, and
`git diff --check` passes. This was a verification round with no manuscript
change or new review verdict.

## Question, measurement and claim

Which decisions improve the final configuration when every campaign has the
same budget? The published sweep-1 replay found that 3,274 of 4,999 proposals
repeated a configuration that had already been evaluated. That count shows
how often the proposer repeats itself in that sweep. D.3 asks whether skipping
repeats and detectable no-ops pays off, whether a noise-aware rule adds gain,
and whether forecasts that vary by proposal improve on the fixed forecast.
The campaigns share starting instances, 20 charged worker runs and a cap of
80 manager calls. Each terminal evaluation measures final-versus-start
improvement on ten fresh seeds. A0R − A0 measures the rule layer, A2 − A0R
measures the added one-step rule, and A3/A5 − A2 measure the added learned
forecasts. The claims await paired effects, 95% intervals and the declared
Holm decisions. The offline gate measures one-step utility on logged proposals
at its declared run price.
[Sweep-1 replay counts](https://github.com/dowlingwong/Agent_paper_B/blob/8ca2c86c/docs/r1/reports/b2_audit_20261119/counts.json) · [Frozen D.3 rev 5](https://github.com/dowlingwong/Agent_paper_B/blob/8ca2c86c/docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261128_R5.md)

## Builds and checks

[Published manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/c2a7de3456a88605ae3ac6284b33dbe3498c8ae5)
`main` and the research submodule pin both resolve to
`c2a7de3456a88605ae3ac6284b33dbe3498c8ae5`. Both README commands ran in a
clean scratch clone with the commit timestamp as `SOURCE_DATE_EPOCH`.
Ghostscript confirmed the counts and rendered pages 1, 7 and 8 for visual
inspection. References start on page 8 in both drafts.

| Preview | latexmk exit | Last main-text page | Total pages | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Gate non-pass | 0 | 8 | 44 | `5915fdde0b34d0b9c1f416930a319b38da362a5092165f496fc72899d7b37eeb` |
| Gate pass | 0 | 8 | 43 | `37f4b7af10fa8a646e7b535da483a250444ccac516145ca691899570a76aed82` |

Both logs have nine existing overfull boxes and zero undefined references,
undefined citations or multiply defined labels. The final-paper build
exited 12 on the unset gate switch, as expected. Placeholders remain for C1
rates, the gate estimates and verdict, audited D.3 effects and intervals,
realized T1 scope, and author wording. The appendix cites rev 4. Update that
citation in the next assigned manuscript revision once the applicable
frozen revision and launch binding are settled.

| Input at the research base | SHA-256 |
|---|---|
| PLAN with §10 | `33587c266f61f83764ea26f0cba95b5f8e5133790b47d499a4d28b3693540a26` |
| Claim-to-table sheet | `23e9ca0b410c7db1ca46554b9cffbb59f5f6592feef061d56264176ccb6ce9c7` |
| Frozen D.3 rev 5 | `700d93cac277a23f527f20a49f8606987e63f615547b435cf924b2706ec778ad` |
| D.3 rev 6 draft | `f4114d372c153fd3daf31819cf157adb9c9dc4df1d82538ec0597a77db5027e7` |
| Sweep-1 replay counts | `568c44dd101d57b7efa3b6577a426e4a9dd7a270a6e69a5f7c6eada1e9cb5e85` |
| G.5 primary launch note | `4000c1dbe0ff4930dde80ef1c5e822dc37be5b8dc9692a8784560b40203b4f59` |
| Published P.4 phase-1 note | `2e4db121f53f8e725addca1db2404df4ea3c2e600c635992f0b92a37f0962615` |

## Running elsewhere and pending

| Lane | Latest record and next check |
|---|---|
| G.5 main | Run `c3_t1_labels_20261128`, launch `2178bc6e`. `mlab_cifar10/campaigns-wave1/attempt-1` passed and sealed at 21:08:58 UTC. TASL-2 `audits-wave1/chunk-0/attempt-1` was running from 21:10 UTC, wrapper PID `1777327`, engine PID `1777659`. TASL-7 proposer PID `3096456`. Compute checks the audit, then starts wave 2 if clean. |
| G.5 addenda | Titanic, MetaMaze, ETTh1 and Forest Cover await TASL-2 CPU sets and leases. Launch bases `88edb84f`, `4ee43037`, `e9441f03` and `f96069d0`. No attempt IDs recorded. |
| P.4 phase 1 | Authorization published in `8ca2c86c`, bound to signed spec `fcfd63f3f6e57c64c7f9c5a233a937dbfbbf6576` (SHA-256 `d9ab62698828adc459c8084c17e2ffd4ae000df71957a155d9e0cb83bf6d5ca6`). Compute `20261128-25` checks `trackp-p4-p1-20261122-a` against the ledger, validates the launch pin and checks the Ada lease. No training process ID in the current receipts. |
| D.3a | `d3a-prod-20261128-a` is allocated and unused per the Local ledger. Rev 6 draft is on main, tier E ACCEPTED, awaiting the author's signature on the diff. Then come freeze, step (8), exact-launch P10/P11, P9 and publication. |
| D.3 batch, b and c | Recheck 7 found `Start=false` on both candidate HTCondor routes, so it created no job ID. Compute owns the next pool check. D.3b needs frozen arms and its own authorization regardless of the offline verdict. D.3c also needs G.5 completion and its own authorization. |
| Gate and Writer | G.5 labels, T1 train/dev release, reviewed consumer and preregistration bindings, proof checks, arms freeze and explicit test release precede the gate read. Writer checks the queue for the C1, gate and audited D.3 releases. Populate only the fields covered by the release and card, then rebuild and obtain fresh review for coordinator publication. |

[Compute job receipts](https://github.com/dowlingwong/Agent_paper_B/blob/d6c6e8813477db89e115303d392ae45c60d7cc13/reports/20261128-44-g5-progress.md) · [P.4 launch card](https://github.com/dowlingwong/Agent_paper_B/blob/9c9607f32a8d418862c47136313a40d023263a95/tasks/compute/20261128-25-p4-phase1-launch.md) · [Author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/9c9607f32a8d418862c47136313a40d023263a95/AUTHOR.md)

Decided alone to use temporary writable Git metadata for fetch and reporting
because the assigned linked worktree's `FETCH_HEAD` is write-restricted.
Writer submitted zero jobs and opened no sealed partition.
