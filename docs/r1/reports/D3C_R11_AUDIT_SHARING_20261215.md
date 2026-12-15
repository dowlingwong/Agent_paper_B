# Does the driver remember GPU sharing through the last audit?

Writer check for `writer/20261215-01` · 15 December 2026 · synthetic inputs only

**Six of twelve cases at [Local’s R11 candidate](https://github.com/dowlingwong/Agent_paper_B/commit/7be7d860b2534aedb947fb8c6d5c48d85cb0f050) disagree with [unsigned R6 §8.2](https://github.com/dowlingwong/Agent_paper_B/blob/10088a0003ce8eb82f97c85136b6404aa0ff342e/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md#L748-L780).** A sighting on the first or last audit did not change the completed campaign’s exclusive flag. A timeout or out-of-memory error after an earlier sighting reached the audit caller without a shared-resource classification. These discrepancies remain after the [R11 review against R5](https://github.com/dowlingwong/Agent_paper_B/blob/4a9557fe48558258c16cc1e149360bd2d9eca7ae/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R11_20261215.md).

D.3c asks how much each policy improves a starting program on ten fresh paired seeds. Under the [author’s decision](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310), a completed campaign stays in the full comparison even if it shared the GPU. The [proposed sensitivity analysis](https://github.com/dowlingwong/Agent_paper_B/blob/10088a0003ce8eb82f97c85136b6404aa0ff342e/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md#L592-L620) excludes the affected pairs. For example, five eligible pairs plus one wrongly marked exclusive would produce an interval where R6 calls for the mean alone. A resource loss during a shared campaign requires reconciliation of that campaign and its audits. These fixtures measure neither gain nor how often the problem would arise in production.

## Observations

Each row starts a fresh fixture. Audit numbers start at one. “Caller” means the wrapper returned the failing result, the fixture refused it, the classification list was empty and the loss type was null. “Shared loss” means the driver recorded `infrastructure_loss` with reason `shared_card_resource_loss`. No failing audit produced a completed campaign.

| Where a second process appeared | Audit fault | Monitor rows for audits | Observed | Required by R6 |
|---|---|---:|---|---|
| Nowhere | None | 20 | Exclusive | Exclusive |
| Audit 1 | None | 20 | **Exclusive** | Shared |
| Audit 20 | None | 20 | **Exclusive** | Shared |
| Search only | None | 20 | Shared | Shared |
| Nowhere | Timeout on 2 | 2 | Caller | Exclusive failure |
| Audit 1 | Timeout on 1 | 1 | Shared loss | Shared loss |
| Audit 1 | Timeout on 2 | 2 | **Caller** | Shared loss |
| Search only | Timeout on 1 | 1 | **Caller** | Shared loss |
| Nowhere | Out of memory on 2 | 2 | Caller | Exclusive failure |
| Audit 1 | Out of memory on 1 | 1 | Shared loss | Shared loss |
| Audit 1 | Out of memory on 2 | 2 | **Caller** | Shared loss |
| Search only | Out of memory on 1 | 1 | **Caller** | Shared loss |

## How to reproduce

1. Use driver `7be7d860b2534aedb947fb8c6d5c48d85cb0f050`, harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` and the [R11 admission-refusal fixture](https://github.com/dowlingwong/Agent_paper_B/blob/7be7d860b2534aedb947fb8c6d5c48d85cb0f050/r1/tests/test_d3c_production.py#L2371-L2440). Keep A0, CIFAR-10, seed 71001 and distinct start and final trees. Match all 20 executed search IDs to monitor rows and worker intervals. For search-only sharing use `_monitor_row(run_id, foreign=True)` for each ID, with campaign `foreign_seen=True`, `card_to_itself=False` and `runs_seen=20`. Otherwise use the exclusive fixture.
2. Follow the [earlier synthetic procedure](https://github.com/dowlingwong/Agent_paper_B/blob/394dd994e27f7568b1986aadf57dfa619fe7c42b/docs/r1/reports/D3C_R6_AUDIT_SHARING_CHECK_20261215.md#reproduce-with-synthetic-inputs). Pass the driver’s own audit records and state to the actual monitored runner. Use one fresh fake monitor per call, no sidecar, zero foreign count at both ends, and exactly one middle sample. On the specified audit only, set that sample to one process at 512 MiB and set matching peaks and foreign flag. Check sighting counts and both endpoint counts in the serialized records.
3. For a timeout set `record.process.timed_out` on the selected call. For an out-of-memory case write `CUDA out of memory` to that stub run’s `run.log` and leave the timeout flag false. Use the driver’s own log detector. If the wrapper returns a fault, refuse it at the synthetic caller. For successful campaigns refuse admission before A2. Check that the exported campaigns in `analysis-inputs.json` agree with the synthetic STOP record. Inspect `audit_co_tenancy`, `resource_classifications` and `loss_type` there.
4. Compare the entries with the last column above. The controls separate sensing a concurrent process from remembering an earlier sighting. The [audit loss check](https://github.com/dowlingwong/Agent_paper_B/blob/7be7d860b2534aedb947fb8c6d5c48d85cb0f050/r1/c3/d3c_production.py#L3130-L3162) passes the current audit’s flag. The [campaign export](https://github.com/dowlingwong/Agent_paper_B/blob/7be7d860b2534aedb947fb8c6d5c48d85cb0f050/r1/c3/d3c_production.py#L3491-L3529) uses the worker records while the audit records are held separately.

Before rebinding, check all twelve cases on the corrected integration. Also check the unchanged-tree path with ten physical audits, missing and contradictory audit records, preservation of completed flags on recovery and reset at the next campaign. Preserve the existing admission and exclusive-failure rules. This note grants no access, retry or launch.
