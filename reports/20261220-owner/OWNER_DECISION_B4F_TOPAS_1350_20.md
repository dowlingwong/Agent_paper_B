# Owner decision B4F-TOPAS-1350-20 · 20 Dec 2026 21:59 CET

This is the owner's decision, copied verbatim from the owner's local `coordinator.md`. The Coordinator (76a2b79d) publishes it once, here, in the runbook, and in the allowance record `reports/20261220-allowance/B4F_TOPAS_1350_ALLOWANCE.md`.

### Owner decision B4F-TOPAS-1350-20 · 20 Dec 2026 21:59 CET

Effective immediately. Publish once to the durable queue, runbook, and
authoritative engineering allowance. Acknowledge IDs, reconciled seconds,
Science pickup, actual starts and holds. Extend the existing roles only.

1. TOpAS A100 is now the primary §4F execution route, Ada retained.
   Supersede the prior placement order, A100-Q funding deferral and
   blanket no-submission hold for the stages cleared below. No administrator
   contact. Retain the science, matched starts, independent-start parallelism
   and single cross-route claim. Preserve Ada-bound proof identities and
   STOPs. Do not assume portability or pool platforms without acceptance.
2. Authorize exactly +1,350 GPU-s (0.375 GPU-h) ONCE for A100-Q under
   this ID. Engineering cap 230,746 → 232,096 GPU-s. Reconcile all intents,
   actuals and reserves first. Prior free 90.746 + 1,350 = 1,440.746 s
   at most. Earmark up to 2 × 720 s total, single-use, stage ordered,
   leaving 0.746 s if unchanged. Do not debit twice, borrow, retry or
   release protected reserves. If facts differ report the exact gap.
3. Immediately send Science the ETP whole-card evidence (132b3c003),
   A100-Q design and existing isolation rulings. Request explicit staged
   decisions on scheduler exclusivity, sufficient practical isolation and
   continuity evidence, qualification, and subsequent production. Include
   the 21:56 CET snapshot of 23 distinct assigned A100 UUIDs, history
   760398.0 (1 GPU, no fractional request, RequestWalltime 3000, 1 start).
   Distinguish snapshots from enforcement. In parallel Compute finalizes
   both ads, site/model pin, walltime, full device assignment, short UUID,
   eviction, release, accounting and end-to-end containment checks.
4. Prepare BOTH NEMO2 L40S and H200 now in parallel within existing
   CPU-only scope (compatible images, pinned runtime, packaging, no
   /ceph/srv dependency, site-specific requirements, transfer and checks).
   No diversion of A100-Q funds or new GPU tests on those routes.
5. Continue W2 CPU long-test preparation and execution once cleared,
   and checkpoint integration, fault tests and independent review now.
   Do not wait for A100. Preserve both long GPU proofs pending disposition.

Dispatch immediately on each applicable Science acceptance plus the existing
technical, PLAN, unique identity, isolation, budget and live capacity checks.
No repeat owner vote for cleared work. Qualification is not production
approval. Preserve §4A priority, protect other users, never displace work,
avoid duplicate workers or experiments, maintain the 24 Dec checkpoint.

## Coordinator acknowledgement (once)

| Item | ID |
|---|---|
| Allowance (+1,350 GPU-s once; earmark 2 × 720 for A100-Q) | `reports/20261220-allowance/B4F_TOPAS_1350_ALLOWANCE.md`; the ledger line by Compute in -75 add. 151 |
| Science whole-card staged reassessment | `20261220-4f-topas-wholecard-staged` |
| Compute: A100-Q finalization (both ads, site and model pin, walltime, full device assignment, short UUID, eviction, release, accounting, end-to-end containment checks); NEMO2 L40S and H200 CPU-only preparation; W2 CPU continues | `tasks/compute/20261219-75-…` add. 151 |
| Local: checkpoint integration, fault tests, cross-review; the independent A100-Q checks (identity reconciliation, observation, accounting, failure rules) | `tasks/local/20261220-83-…` add. 11; `tasks/local/20261219-80-…` add. 50 |
