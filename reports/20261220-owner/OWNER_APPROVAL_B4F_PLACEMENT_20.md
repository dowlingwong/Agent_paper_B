# Owner approval B4F-PLACEMENT-20 · 20 Dec 2026 21:03 CET

This is the owner's approval, copied verbatim from the owner's local `coordinator.md`. The Coordinator (76a2b79d) publishes it once, here and in the active runbook.

### Owner approval B4F-PLACEMENT-20 · 20 Dec 2026 21:03 CET

Implement this §4F resource allocation now. Publish once to the durable
queue and active runbook. Assign via existing roles, extending -75 add. 144
and -83 without duplicating the pending Science review or any work.

- TASL-7 RTX 4090 is the preferred dedicated host for eligible GPU watchdog,
  containment and lightweight recovery checks. Owner reports exclusive use.
  Compute may proceed beyond records-only planning to needed non-invasive
  preflight and scoped preparation now. Reuse the 21:01 inventory. Verify
  actual access, isolation, memory, local workload conflicts and hand-back.
  Do not place the two-service production stack here.
- CPU cluster for authorized long simulations, fault injection and recovery
  equivalence. Continue cleared CPU work now, in parallel. Local owns the
  checkpoint implementation and Compute the remote scheduling and accounting.
- Ada RTX 6000 is primary for production, parallel across independent starts.
  Keep HTCondor A100 for approved expansion or fallback. Controlled sharing
  only for cleared stages. No pooling without an accepted comparability bridge.

This supersedes review-only placement for preparation and authorizes dispatch
of eligible work on these resources as soon as its Science, technical, plan,
identity, isolation and budget gates pass. No further routine placement vote.
Keep existing Ada-only attempts bound to Ada. Do not spend them on TASL-7,
assume transfer of proofs, replace W2 or unfreeze held stages by allocation
alone. Obtain explicit Science disposition of host-specific checks using
the current review. Preserve all decision budgets and symmetric handling.
No new budget, no borrowing, no A100-Q submission, administrator contact,
interference or duplicate workers/jobs. Protect §4A and maintain Dec 24 review.
Report queue IDs, runbook, actual starts vs holds and next authorized action.

## Coordinator acknowledgement (once)

| Resource | Role | Assignment ID |
|---|---|---|
| TASL-7 RTX 4090 (preferred dedicated host for watchdog, containment and lightweight recovery checks; never the two-service production stack) | Compute: non-invasive preflight and scoped preparation | `tasks/compute/20261219-75-…` add. 145 (extends add. 144) |
| CPU cluster (long simulations, fault injection, recovery equivalence) | Local: checkpoint implementation. Compute: remote scheduling and accounting | Local `tasks/local/20261220-83-…` add. 9; Compute add. 145 |
| Ada RTX 6000 (primary production, parallel independent starts); HTCondor A100 (approved expansion or fallback) | Compute | add. 145 (placement rules only; no new dispatch) |
| Science disposition of host-specific checks | Science | the current review `20261220-4f-isolation-reassessment` (no new request) |

**Actual starts against the gates at publication:** **zero §4F starts.** The TASL-7 preflight is authorized now. Every GPU stage still has open gates; see the runbook section.
