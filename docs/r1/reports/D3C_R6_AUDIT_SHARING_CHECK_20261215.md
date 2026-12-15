# Does a shared audit change which campaigns count as exclusive?

Writer check for `writer/20261215-01` · 15 December 2026 · synthetic fixtures only

**Two of five cases disagree with [unsigned R6 §8.2](https://github.com/dowlingwong/Agent_paper_B/blob/10088a0003ce8eb82f97c85136b6404aa0ff342e/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md#L748-L780).** At Local's candidate `3a8a6e36bb22790c29a5d1c816e176d75024f6fe`, the monitor saw a second process during the first audit. The driver still exported the completed campaign as exclusive. In a separate attempt a timeout during the next audit reached the caller without a shared-resource classification.

D.3c asks how much each policy improves a starting program, measured on ten fresh paired seeds. Under the [author ruling](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310), a completed shared campaign stays in the full analysis. The [R6 sensitivity comparison](https://github.com/dowlingwong/Agent_paper_B/blob/10088a0003ce8eb82f97c85136b6404aa0ff342e/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md#L590-L620) excludes its start only from contrasts involving that campaign. An incorrect flag can change the number of eligible pairs, their mean and whether an interval is reported. This check measured software behaviour only. No campaign gain or incidence of misclassification in production was measured.

## Observations

Each row starts with a new fixture. The second process, when present, appears only at the middle sample of audit 1. The start and end counts are always zero. The search runs all show exclusive use.

| Second process | Timeout | Audit records | Observed export or loss classification | R6 check |
|---|---|---:|---|---|
| None | None | 20 | A0 exclusive | Pass |
| Audit 1 | None | 20 | A0 exclusive despite one shared audit | Fail. A0 should be shared |
| None | Audit 2 | 2 | Timeout reached caller, no shared loss | Pass |
| Audit 1 | Audit 1 | 1 | Infrastructure loss, `shared_card_resource_loss` | Pass |
| Audit 1 | Audit 2 | 2 | Timeout reached caller, empty `resource_classifications`, null `loss_type` | Fail. The earlier sighting still counts |

## Reproduce with synthetic inputs

1. Use the candidate above and harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`. Start with [the refusal-before-A2 fixture](https://github.com/dowlingwong/Agent_paper_B/blob/3a8a6e36bb22790c29a5d1c816e176d75024f6fe/r1/tests/test_d3c_production.py#L2195). Keep A0 on CIFAR-10 seed 71001, twenty matching ledger, worker and monitor IDs, `runs_seen=20`, both flags true and no foreign worker samples. Use distinct starting and final trees.
2. Remove the injected audit runner factory. Substitute a desk adapter for `_default_audit_runner` that passes the driver's own audit list and state to [`_MonitoredAuditRunner`](https://github.com/dowlingwong/Agent_paper_B/blob/3a8a6e36bb22790c29a5d1c816e176d75024f6fe/r1/c3/d3c_production.py#L3028-L3131). For each requested seed run the wrapper once with a fresh fake monitor and a stub worker result. Number the run IDs from `audit-0`. Use the fixture's deterministic audit metrics for successful calls.
3. Keep the wrapper's start and end probes. Add sample 2 inside the stub worker. For a sighting set `foreign_seen=true`, one foreign sample at index 2, time 0.1 s, count 1 and memory 512 MiB, and matching peaks. Otherwise leave the sample list empty and peaks zero. Use the real `_CoTenancyMonitor.record` serializer. Set `record.process.timed_out` only as shown above. If the wrapper returns a timed-out result, raise a fixture refusal at the caller. This isolates the wrapper's classification from any later failure handling.
4. For a completed A0, refuse the next admission before A2 and compare `analysis-inputs.json` with the analysis object in the synthetic `STOP.json`. Read the audit list, classifications and loss type in that same fixture. No interrupted case should export a completed A0. The injected refusals serve only to capture records.

## What to check in the next candidate

The [export](https://github.com/dowlingwong/Agent_paper_B/blob/3a8a6e36bb22790c29a5d1c816e176d75024f6fe/r1/c3/d3c_production.py#L3431-L3494) takes its worker records before the audits. The audit list is saved separately. The [audit loss check](https://github.com/dowlingwong/Agent_paper_B/blob/3a8a6e36bb22790c29a5d1c816e176d75024f6fe/r1/c3/d3c_production.py#L3100-L3129) passes `card_to_itself=not foreign` for the current run.

Carry sharing from search through every physical audit and reset only at a new campaign attempt. Verify audit IDs separately against the C6 execution record, including ten physical runs when the final tree reuses the start. Recheck the five cases above, a worker-only sighting followed by an audit loss, OOM, missing or contradictory audit rows, and retained flags after recovery. Keep completed units immutable. Any recovery still needs reconciliation and authorization. This note grants neither.
