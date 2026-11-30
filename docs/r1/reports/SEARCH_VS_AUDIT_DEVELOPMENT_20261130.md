# Search-minus-audit gain on development traces

Task `local/20261130-06` · base `7bfa1c902d9a6054e45117faa1e98e24a88551ed`.
**Result: zero verified eligible trace sources at this base.** No gain was
aggregated and checkpoint coverage is undefined. The check used published
authority, run reports, schemas and release metadata.

| Candidate | Comparison and disposition |
|---|---|
| D.3a exact-runtime and Ada P7 campaigns | These engineering campaigns establish liveness, worker failure rate and cost. Frozen D.3 rev 7 §4.1 assigns them to engineering and excludes Y audits. Search records have no admitted matched fresh-seed terminal or checkpoint gain. [Exact-runtime P7](d3a_p7_exact_20261128/D3A_P7_EXACT_RUNTIME_20261128.md) · [Ada P7](d3a_ada_20261129/ENVIRONMENT.md) · [Frozen rev 7](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md) |
| 27 Nov D.3 engineering smoke | The recorded G6 smoke work conflicts with the signed smoke scope. The coordinator recorded that no Y value was used. The fix `345f4c97d` refuses smoke seeds for Y. [Engineering scope deviation](d3_smoke_20261127/D3_SMOKE_ENGINEERING_20261127.md) · [Coordinator record](https://github.com/dowlingwong/Agent_paper_B/blob/a6cd95872769e73f3b74f928fc42d8b58a01b322/STATE.md) |
| Authorized 13 Oct DT4/E1b PILOT | Campaigns have fresh evaluation of final versus default on seeds 5001–5006, but no observed search score for that same default. The historical collector at `63778d35c` copies the default and starts from an empty ledger without an initial incumbent score. Harness `9c4902d0` accepts the first valid candidate unconditionally. The first keep is a different start, and using the audit score as the missing search baseline would mix estimands. [DT4 pilot record](HEADROOM_PILOT_20261013_llm.md) |
| Sweep 2 / Sweep 1 train/dev receipt and source trajectories | Search trajectories and a per-proposal audit can align at an individual edit. The release metadata certifies proposal-level train/dev label blocks, with zero evaluation rows. It does not certify a campaign's initial and checkpoint incumbent audited together on a common independent seed set. Summing available proposal deltas could skip unaudited edges and add values on different seed bases. No gain or coverage is inferred from proposal counts. [Sweep 2 receipt](release_20261122/S2_TRAINDEV_RELEASE_20261122.md) · [Sweep 1 compatibility release](release_20261122/SWEEP1_TRAINDEV_RELEASE_20261123.md) |
| Track S pilots | R1-TRACKS-STOP4-END limits their disclosure to the appendix explanation of the Track S STOP. They are outside this diagnostic's authorized readout. [Track S review basis](TRACKS_S05_SUMMARY_20261115.md) |
| 19 Oct offline C3 pilot | The archived DI-based inputs track proposal-local paired increments for a small selected sample. They supply no aligned campaign checkpoint comparison and R1-H8-SPLIT-MAPPING limits the table to a read-only test fixture. [C3 offline pilot](C3_OFFLINE_PILOT_20261019.md) |
| G.5 P11 engineering matrix | The published seals, repeat receipts and release-negative control attest engineering checks at proposal audit granularity. They do not release row metrics or certify a fresh paired start-to-checkpoint metric on this trace population. [P11 record](g5_p11_engineering_20261128_rerun/G5_P11_ENGINEERING_RERUN_20261128.md) |

For a future eligible record, the unit is a root and its incumbent at the same
charged-run checkpoint or keep index. Require matching node, run and root,
starting and checkpoint state hashes, metric definition, orientation and units.
Take the within-search gain from the logged scores and the within-audit gain from
the mean of same-seed differences on independently chosen joint seeds. Subtract
the latter from the former in metric units, or divide both by the same declared
node scale before subtracting. Report complete pairs over eligible roots for each
checkpoint, with every exclusion reason and denominators. Comparing caps would
require a separately authorized independently assigned cap experiment.

**Next dependency.** A released, approved development cohort with exact search
state and paired fresh audits of the same start and incumbents. The separate
Paper C measurement (a) could produce useful structural inputs once authorized
and reviewed. It is outside this task until the coordinator establishes the
reuse scope and checkpoint coverage.
