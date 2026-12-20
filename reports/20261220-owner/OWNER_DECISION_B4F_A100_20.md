# Owner decision B4F-A100-20 · 20 Dec 2026 18:45 CET

This is the owner's decision, copied verbatim from the owner's local `coordinator.md`. The Coordinator (76a2b79d) publishes it once, here, and adds it to the runbook.

### Owner decision B4F-A100-20 · 20 Dec 2026 18:45 CET

Effective now. Publish once to the durable queue and runbook. Dispatch in
parallel through the existing roles. This replaces the single-lane-only
placement restriction for independent starts. Retain the scientific target,
decision budgets, order balancing and B4F-SEGMENT-20 recovery criteria.

1. Compute: advance TOpAS HTCondor A100 migration now via the DeepThought
   submit route, while retaining the Ada path and collecting its existing
   CPU check. Use a short separate work item alongside the clock fixes.
   The host verified read-only collector access at 18:42 via deepthought,
   pool c03-001-140.gridka.de, nodes 167/175/179 (no spare A100 then).
   Do not assume the worker has the same access. Resolve access via the
   existing authorized submit path. Prepare device assignment and isolation,
   pinned runtime, accounting, watchdog, eviction and hand-back checks.
   Reuse applicable evidence. Do not carry Ada-specific proofs across
   platforms or duplicate single-use attempts. Keep Ada available as fallback.
2. Local: continue -83 checkpoint prototype and fresh-process comparisons
   independently, without waiting for pool availability. Test single ownership
   across lanes, crash and eviction reconciliation and aggregate admission.
3. Multiple cards may process distinct starts concurrently. Keep all four
   arms of a start matched on the same validated hardware and runtime.
   Prebind assignment independently of outcomes. Do not pool platforms
   without Science acceptance of comparability. Use one durable atomic claim
   per start across both routes. Reconcile queues, pending submissions,
   leases, receipts and charges before any recovery or route switch.
4. No budget increase. Enforce each existing cap globally across all lanes
   and sites (engineering 64.096111 GPU-h displayed, exact seconds govern,
   production 260 GPU-h, refits 2 GPU-h, audits 48 CPU-h). Atomically reserve
   worst-case outstanding liability including queued work, startup, pauses,
   restore, eviction and hand-back before dispatch. Count actual charges
   once. No new retry, double reservation of the same work or borrowing.
   Use only eligible capacity without displacing users. Protect §4A jobs,
   services, storage, relay and transfer headroom. No administrator contact.
5. Science: review migration, multi-card allocation and recovery in parallel.
   Distinguish design review from actual stage acceptance. Once the applicable
   stage passes Science and existing technical, PLAN, resource and isolation
   checks hold, launch immediately within scope without another routine owner
   vote. Refill eligible lanes as capacity permits. Never bypass a STOP.
6. On the first scheduled Coordinator review on 24 Dec 2026 (Europe/Berlin),
   record an internal checkpoint even if blocked. Report accepted vs open
   tests, actual starts and rate, billed and reserved balances, blocking
   dependencies, revised completion dates and owner decisions. If not ready,
   identify deferrable engineering and a manuscript fallback without §4F.
   This is a review, not a stop or a change to the primary analysis.
   Register it with the existing review loop. Acknowledge queue, owner
   assignments and checkpoint tracking. No duplicate workers or experiments.

## Coordinator acknowledgement (once)

| Assignment | ID |
|---|---|
| Compute: TOpAS HTCondor A100 migration, a short separate work item alongside the clock fixes; Ada kept as fallback, with its CPU check collected | `tasks/compute/20261219-75-…` add. 135 |
| Local: -83 checkpoint and fresh-process comparisons continue independently, plus single ownership across lanes, crash and eviction reconciliation, and aggregate admission | `tasks/local/20261220-83-…` add. 2 |
| Science: design review of the migration, multi-card allocation and recovery (design review ≠ stage acceptance) | `20261220-4f-a100-multicard-review` |
| 24 Dec checkpoint (first scheduled Coordinator review on 24 Dec 2026, Europe/Berlin) | `reports/20261224-checkpoint/CHECKPOINT_REGISTRATION.md` |

**Global caps, unchanged, enforced across all lanes and sites (exact seconds govern):**
- engineering 64.096111 GPU-h displayed;
- production 260 GPU-h;
- refits 2 GPU-h;
- audits 48 CPU-h.

**Also unchanged:** no budget increase, retry, double reservation or borrowing. §4A and every other user are protected. No administrator contact. The 01c/02c IDs are Ada-specific and are not carried across platforms.
