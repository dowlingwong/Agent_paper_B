# D.3a mechanism coverage and Writer handoff

Task `local/20261201-02`. Card evidence base `b17e5aa8d49f1fc3bdfb5989c616c54595c11368`, branch base
`d21e297ff5d4a3fe75864ee1e963a2b7043a1bcf`, and signed campaign code
`421559da246170f3dcc53a815f5151b58821d6fb`. R1-D3A-READING-B and R1-D3-OUTCOMES2 govern this readout.

## Duplicate flags

The pinned adapter sends A0 through the harness's `ContinueController`. That controller returns an empty detail,
so its E1 events give no duplicate flag. FIXR3 and EGATE use the separate G1 replicate loop. That loop emits
proposal events and decision events without E1 rule detail. In the G1 summarizer, `_flags` looks for
`control_decision` at E1 with `detail.rule`. `mechanism_counts` treats an absent flag as false for the count,
and explicitly permits missing E1 flag records on executed trials for those three arms. G7 carries forward
the summary counts. The published analysis averages them across the 126 campaigns per arm.
[Adapter](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/r1/c3/d3/adapter.py#L358) ·
[Summary](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/r1/c3/d3/summary.py#L50) ·
[Replicate loop](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/r1/c3/d3/replicate_campaign.py#L288) ·
[G7 record](d3a_g7_20261201/RECORD.md)

| Arm | E1 duplicate field in the pinned path | Logged proposed / executed totals | Manager calls, total (mean) | Charged worker runs, total (mean) |
|---|---|---:|---:|---:|
| A0 | Absent | Unmeasured / unmeasured | 2,555 (20.28) | 2,520 (20.00) |
| A0R | On featurized E1 proposals | 226 / 0 | 2,781 (22.07) | 2,520 (20.00) |
| A1 | On featurized E1 proposals | 178 / 178 | 2,672 (21.21) | 2,520 (20.00) |
| A2 | On featurized E1 proposals | 628 / 0 | 3,360 (26.67) | 2,500 (19.84) |
| FIXR3 | Absent | Unmeasured / unmeasured | 882 (7.00) | 2,268 (18.00) |
| EGATE | Absent | Unmeasured / unmeasured | 378 (3.00) | 2,520 (20.00) |
| LADDER | On featurized E1 proposals | 487 / 487 | 2,549 (20.23) | 2,520 (20.00) |

A0R and LADDER use `RuleLayerController` to emit the flags, including for LADDER with filtering disabled.
A1 and A2 use `RuleController`, which also emits those flags on successfully featurized proposals.
The summarizer accepts explicit `no_features` or `featurize_failed` rows as empty detail.
A missing E1 record on a non-running trial likewise contributes zero. The public aggregates do not retain
the number of featurized E1 proposals or those exceptions. The table therefore reports **logged counts**.
A0R and A2 had zero flagged duplicates executed, with 226 and 628 flagged duplicates proposed respectively.
The zero-valued duplicate fields for A0, FIXR3 and EGATE arise from absent instrumentation.
[Rule-layer controllers](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/r1/c3/d3_controllers.py#L123) ·
[RuleController](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/r1/c3/control.py#L295)

## Reconstruction disposition

The released G7 table contains aggregates and start/final file hashes. It lacks the chronological proposal,
incumbent, and prior metric-availability records needed to establish an E1 duplicate. Worker-run or proposal
totals and distinct-config counts therefore cannot recover either duplicate count. Under the pinned featurizer,
an incumbent repeat or inactive edit can be a no-op even when file bytes differ. A duplicate is a **non-no-op**
whose effective configuration already has a metric in the campaign's pre-decision history. Failures and skips
do not enter that history as successful observations. The first trial and trials with no incumbent metric have
no feature result. [Pinned features](https://github.com/dowlingwong/Agent_paper_B/blob/421559da/r1/c3/features.py#L391)

Keep the three arms' duplicate fields unmeasured. If the coordinator wants recovery, route an author decision
for a separately labeled secondary projection from the original **a02** seal, limited to effective edits or
configurations, trial order, incumbent transitions, precondition and execution status, metric availability,
and existing E1 flags. The operator should bind the 49 original chunk manifest digests via the admission
receipt and verify actual per-campaign input hashes before any authorized projection. For harness arms,
the expected sources are the signed harness's initial editable files, and sealed campaign `ledger.jsonl`
for ordered structured edits and incumbent/metric status with `events.jsonl` for proposal and decision joins.
Trial/variant association must be validated, with no assumptions about a missing edit or control event.
The replicate path needs a separate inventory. Its emitted proposal event contains the step and call count,
and its ledger lacks the manager structured edit. Its full trial-config capture is held in memory when the
summary is produced. Check whether persisted worker attempts, snapshots and configuration material actually
resolve every accepted and rejected proposal before claiming any coverage; hashes alone cannot establish
effective identity or separate a no-op. A missing input leaves the relevant count unmeasured.

A proposed pass covers 126 campaigns per arm and reports, separately, total manager proposals, the number
reaching an eligible E1 decision, actual joins, explicit ineligible cases, missing or unresolvable proposals,
and executions. If eligibility or capture differs by path, state the path and denominator rather than
assuming every manager call reached E1. The pre-agreed parity check should use all A0R campaigns,
compare every available `noop` and `duplicate` flag and candidate-run join, reproduce the logged 226
proposed and 0 executed flags, and account for every fallback and precheck outside that denominator.
Evidence-scope approval belongs to the author via the coordinator, and Compute owns any sealed-source
projection. Independent Tier E acceptance precedes manuscript use of a recovered record. This check used
published records, so reconstruction parity and exact event-level coverage remain pending.
[Original chunk admission and digests](d3a_a02_admission_20261201/ADMISSION.json)

## Writer copy and provenance

> A2 averaged 26.67 manager calls and 19.84 charged worker runs per campaign, compared with 20.28 and
> 20.00 for A0. The A2 controller flagged 628 proposed duplicates across 126 campaigns and executed
> zero flagged duplicates. Duplicate proposals and executions are unmeasured for A0, FIXR3 and EGATE.

Use `usage["D.3a"]` for calls, charged runs and ending reasons, and
`secondary["D.3a"]["compute_and_mechanisms"]` for the logged descriptive mechanism fields.
Report rule and value skips as recorded actions. A rule skip can be a duplicate or no-op.
Distinct configurations executed count captured file configurations and have their own meaning.
`mean_last_improving_run` uses campaigns with an improving keep; carry `campaigns_with_improving_keep`.
Keep these diagnostics descriptive under rev 7 §7.5.

For the budget curve use `secondary["D.3a"]["budget_curve"][arm][node][w]` verbatim with `mean`, `n`
and `missing_w`. Report the mean audited gain in units of σ_node among campaigns reaching the checkpoint.
The denominator in each arm × node cell is 18. At w = 15, A2 tabular_mlp is 17/18. At w = 20,
A2 openml_climate is 17/18, A2 tabular_mlp is 14/18, and every FIXR3 node is 0/18 with a null mean.
All other cells have 18/18. Five A2 campaigns ended on the call cap. All FIXR3 campaigns ended when no
candidate was fundable. Carry the `complete` field wherever using published runs-to-match and mark `complete: false` as incomplete.
[Published secondary results](d3a_analysis_20261201/d3_analysis_20261201.json) ·
[Frozen outcome definitions](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#75-secondary-outcomes-r1-d3-outcomes2-descriptive-no-p-value-no-verdict)

| Published input | SHA-256 |
|---|---|
| D.3a analysis JSON | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| G7 outcome table JSON | `85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0` |
| a02 admission receipt | `6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a` |
| Frozen rev 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |

Read-only verification used a standard-library projection of the public JSONs. It checked the source
hashes, 882 unique complete campaign keys, all 49 debits against admission, the published usage and the
selected mechanism totals against G7, all 196 `Y(w)` cells including coverage, and equality of reached
`Y(20)` with the primary campaign outcome. The one authorized analysis was never invoked. The delivery
changes documentation only, so the repository test suite was not run.
