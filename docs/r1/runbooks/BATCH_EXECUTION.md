# Batch execution and automatic collection for Papers B and C

**Standing policy for prospective work · 12 December 2026.** Obtain one stage authorization covering
the complete roster and its conditions. Compute runs a bounded queue and verifies each completed unit.
The Coordinator reviews batch receipts and intervenes on exceptions. Normal batches under the same
authorization can follow each other without a human acknowledgement per start. This document grants
no experiment, release, resource increase, retry of a stopped stage or access to evidence.

[Work order](AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership) ·
[Decision register](../PLAN.md#10-open-decisions) · [Hardware](../../../canon/COMPUTE.md)

[R1-BC-THREE-TIERS](../../../canon/SCIENTIFIC_AUTHORITY.md) governs work here. During the owner pause, preserve independent health monitoring and stop all dispatch, refills and retries. Apply evidence authorization only to tier 3. Tier 1 and 2 retain resource, safety and any binding smoke conditions. Science owns the single stage record and released interpretation.
The Coordinator may accept completed units and issue approved retries inside the signed envelope.
No per-root scientific review. An altered comparison, frozen rule or read needs its own applicable decision.

[R1-BC-CONTINUOUS-DISPATCH](../../../canon/SCIENTIFIC_AUTHORITY.md#continuous-dispatch) applies
within each authorized stage. A missing charge or unverified lease holds the affected work. More
verbose logging can follow separately. At a required first-pair pause, verify technical records
without inspecting outcomes. If the stage permits continuation and checks pass, resume the approved
batch immediately. Never carry pilot authority or its protected reads into confirmation.

[R1-BC-EXPERIMENT-TIME](../../../canon/SCIENTIFIC_AUTHORITY.md#protect-experiment-time)
Use an authorized isolated case to check the actual deployment path early. Match component
proofs by dependency hash and verify each required root. Preserve lease checks and first-pair stops.

## 1. Scope and units

The signed note, pinned launcher, stage-specific stop rules and original experimental design take
precedence. Apply these defaults only where batching and automatic transitions are permitted. Resolve
differences before launch. Do not change already frozen chunks, randomization, execution order or
attempt limits. Never reopen a closed campaign.

| Prospective stage | Indivisible scheduling unit | Default batch | Initial concurrency |
|---|---|---:|---:|
| B, T0 live ablation or budget block | One task and start with every assigned policy, cap and required audit | 8 roots within task | Up to 2 roots |
| B, T1 code edits | One task and start with all paired arms and its specified baseline and verification | 4 roots within task | Up to 2 roots |
| B, D.3c engineering smoke | Two specified FashionMNIST starts × four arms = eight campaigns | One special engineering block | Follow the smoke driver and separate approval. No automatic transition to evidence. |
| C, Q2 digits E2 | One reference root, preselected point, both forced actions, all repetitions and audits under the same continuation | 4 roots | Up to 2 roots |
| C, future Q1 or Q3 | One complete paired root with all locked policies and audits | 4 roots | Up to 2 roots |

Batch size counts **roots**, never arms, seeds, forks or manager calls. Split the immutable ordered roster
at task and stage boundaries. A final short batch closes as-is. Example layouts are 8+8+2 for 18 T0
roots, 4+4+4 for 12 T1 roots and 24 or 48 batches for 96 or 192 Q2 roots. These illustrate scheduling,
not new sample sizes. No borrowing, replacement or optional stopping. Keep assigned order inside each
root. One active root per proven independent lane, at most two across this stage and fewer when required
by the shared resource ledger. Do not run competing queues against the same leases.

**Explicit exclusions.** No generic automation around test release, one-write or one-read exports,
preregistered gate, C1 chain rebind or formal reads, arm/model freezes, blinded scoring, analysis,
publication, or any STOP. No automatic retraining, re-selection or switching from development to test.
A local replay and a numerical check use their own authorized inputs and groups. Never give the
scheduler access to sealed content, answer keys, payoff values or a decision about which outcomes to keep.

**Scope of the stage approval.** Under [R1-BC-STAGE-SCOPE](../../../canon/SCIENTIFIC_AUTHORITY.md#what-a-stage-approval-covers)
the stage record names scoring, specified reads, analysis, report and publication once, and the author is not asked
again for normal results. The exclusions above still keep these steps out of the generic scheduler: the Coordinator
starts each one after its checks pass. Earlier STOPs and consumed reads stay closed.

## 2. Admission and isolation

Coordinator records one reviewed manifest, its digest, stage ID, roles, approved note and scope,
preflight checks, code and environment pins, ordered root IDs, task and assigned seeds, arms, budgets,
audit policy, batch boundaries, concurrency, retry permission and the exact stopping conditions.
Keep separate B and C test seed registries. Define the valid terminal statuses and accounting formulas
before collecting results. Confirm the current coordinator holder, working Git links, origin/main pins,
signed launch checks, worker health and absence of conflicting active jobs.

Local supplies the manifest validator, per-unit verification and a synthetic failure replay. Compute
tests each adapter in a separately authorized non-evidence environment. Require all of the following.

1. Restore the same expected state on two A/A runs. Snapshot the pre-action ledger, pending action,
   RNG, configured seeds, model version, budgets and caches. A sentinel written in a sibling must be
   invisible. Only documented immutable inputs and paired random numbers may be shared.
2. Prove service independence in both serial and overlapping trials. Bind distinct ownership tokens,
   request IDs, scratch/output paths, mutable caches, ports and service contexts. Check GPU visibility
   before spawning a server and actual device occupancy afterwards. No cache or conversation carryover
   between branches, no duplicate training, no spill to another experiment's card. Verify that cancelling
   a test request cannot stop its sibling. Never stop another owner's process.
3. Check all signed placement, CPU, GPU, determinism and lease limits. Shared hardware requires the
   original memory and liveness checks. A shared mutable endpoint without proven isolation permits
   only an independently cleared serial route. Observed cross-talk is a STOP even in serial mode.
4. Reserve worst-case in-flight and proposed charges before admission, including audit and retries where
   applicable. Require free space on each affected volume for remaining reserved writes plus the
   candidate's estimated peak plus **5 GiB**. Enforce hard stage, per-arm, worker, manager, token,
   device and monetary caps in their own units. Missing or stale accounting blocks admission.
   GPU-hour reporting thresholds remain notifications where the approved policy says so. Carry no
   dollar caps or throughput claims from another paper. A reporting threshold is reported once at crossing.

## 3. Execution loop

Use one durable stage ledger shared across checkouts and one fenced writer. Each root has a stable key
(stage digest, task, root ID), with arm, cap, action, repeat and seed child keys. Use an attempt suffix
for the physical run. Job ID, intent key and charge receipt must point to a unique owner and unit.

1. **Reconcile before dispatch.** Acquire the lock. Compare the ledger to the resource manager, remote
   journal, artifacts and billing. Handle unfinished intents before any new work. A lost acknowledgement
   is an unknown submission until proven otherwise. Never assume that a missing local file means idle.
2. **Reserve and dispatch.** In roster order write and sync the intent and reservations before submission.
   Use an idempotency key and unique attempt directory. Record the returned job ID durably. A restart
   recovers the existing job by key. Keep every within-root dependency and seed assignment unchanged.
3. **Observe.** Poll active jobs every **60 seconds** and on completion events. Use an independent
   process on the authorized host, not the LLM's idle timer. Faster mandatory health probes remain in
   force. Slow progress never determines a scientific outcome. Poll all active roots before refilling.
4. **Collect and verify.** Retain raw receipts. An independent checker matches expected and actual
   children, pins, start/restore hashes, run IDs, seed sets, order, A/A checks, terminal markers,
   artifact checksums, resource counters, charges, and explicit missingness codes. For sealed artifacts
   check only the allowed metadata and hashes. Verify the complete paired unit even if one arm finishes
   early. Commit one reconciliation receipt per attempt before releasing only the resources owned by it.
   Replaying an identical receipt changes nothing. Conflicting receipts halt the stage.
5. **Refill.** After a verified terminal unit, immediately fill a free slot from this batch if every
   admission check still passes. No manual wait for each normal root. Never fill through a pending STOP.
6. **Close.** Reconcile the entire batch to the manifest and cumulative ledger. Require zero missing
   receipts, unknown jobs, orphan leases, unresolved cost differences and duplicate children. Seal one
   hash-linked batch receipt and notify the coordinator via the existing report route. Advance only
   within the same authorized manifest if its automatic handoff condition passes. Final closure waits
   for coordinator review before any separate analysis or release.

For Q2, a root with no eligible point gets the declared empty-root receipt and zero branch runs.
Record the reason without replacement or imputation. A charged scientific failure, tie, bad score,
negative gain or unsuccessful matching is retained as specified. None is a reason to retry. An invalid
measurement, undeclared missing branch or signed STOP cannot be recoded as a scientific failure.

## 4. Exception policy

Freeze new submissions and preserve evidence on any scope or pin mismatch, intervention leakage,
wrong assignment, cross-device spill, duplicate intent or charge, service interference, ambiguous job
state, missing required receipt, checksum failure, unresolved accounting, storage shortfall, forecast
hard-cap breach or signed stop. Continue read-only reconciliation of existing jobs. Drain or cancel
only under their active note. Alert the Coordinator with affected IDs, exact reason, last known state,
charges, outstanding reservations and next safe action. A stop shared across lanes freezes those lanes.

A single automatic infrastructure retry is allowed only if the stage explicitly permits it, the old job
has a verified terminal state, work and charges reconcile, the cause is allowlisted, no outcome-based
selection is possible and a fresh attempt fits all caps. Keep the same unit, command, seeds, assignment
and pins, retain the old attempt and use a new directory. Without these conditions stop. Operator mistakes,
a refused invocation and uncertainty about whether a command ran are ineligible. A second failure on the
same unit stops. Two consecutive **distinct roots** with an infrastructure failure also stop before a
second-root retry. Track first-attempt failures by manifest order across batch boundaries, including
recovered failures. Do not let completion order or a successful retry erase a streak. Resolve any
out-of-order gap before authorizing a retry that could cross the limit.

### CPU admission retry

**R1-BC-CPU-ADMISSION-RETRY · future B and C operations.** For an eligible new tier 3 stage,
include the following in the original Science decision and manifest by default. This is the
only exception here to the exclusion of refused invocations. It covers a single CPU operation
even outside a multi-root batch. No change to existing stages, tier 1 or 2 development rules,
the two-root stop rule or any stronger restriction.

> One initial start plus one conditional CPU admission retry for this logical operation.
> At most two starts, one scientific execution, no other retries. Charge both to the same budget.

**Scope.** One serial CPU lane, at most 15 planned CPU minutes for the operation, zero GPU,
model or paid calls. The failed admission consumed at most 60 CPU seconds including children.
These are eligibility limits. Keep all existing caps and stop conditions. Record the shared
operation key, retry allowance, permitted checks and the point of first scientific access in
the stage record. A missing allowance, an explicit zero or an incompatible launcher blocks use.

**Before retry.** Compute preserves the failed intent, terminal receipt and log. The Coordinator
can clear the retry immediately on the same card only when all checks below pass.

1. The first job and all children have exited. Reconcile IDs, intent, attempt history, leases,
   charges and quota. The logged guard and its code path prove the failure occurred before
   any study input was opened or generated, scientific RNG draw, offer, fit, prediction or
   measurement. Only environment metadata and administrative records may exist. Zero output
   bytes alone do not prove zero access.
2. The sole cause is a stale local ref, missing pinned dependency or cache, unavailable mount
   or path, or a representation-only mismatch of identical environment metadata. Restore
   the approved state. For unordered lists compare every field, binary digest and multiplicity.
   Run the affected check without study data and retain its passing receipt. Never suppress
   a guard, accept a different binary, or substitute a host, data, method, seed or assignment.
3. Keep the approved command and pins. If the admission wrapper itself must change, retain
   both versions, test the delta and obtain Science confirmation of the changed binding only
   before dispatch. Preserve all unaffected approvals. A code revision confers no new attempt.
4. Verify the holder, unpaused queue and remaining resources for the full rerun. Under the
   existing ledger lock, debit the sole retry and persist a new intent before submission.
   Use an exclusive fresh directory and unique job key linked to the original. Never reset
   the count by changing a manifest, task ID, root, worker or session. Retain both receipts
   and report reason, costs, checks and result together.

**Stop instead** on unknown exposure or job state, any substantive pin or checksum mismatch,
operator error, scientific failure, evidence incident, or a second failure. No retry under this
rule for protected or single-use operations, validation, scoring, analysis, publication,
release or a signed irreversible STOP. Never combine this allowance with another retry path.

**Example.** Reversed enumeration of the same two BLAS records can qualify on a future
eligible operation. A changed library hash cannot. LeadingOnes B v2 and v3 are already
governed by their own decisions. This rule grants neither a v3 retry nor a third fit start.

## 5. Handoff and acceptance

| Owner | Deliverable before enabling production |
|---|---|
| Coordinator | Verify restored repository, current holder and launch scripts. Issue a single scoped card for each deliverable, record accepted pins and stage manifest, confirm who can resume after a stop. |
| Local | Implement manifest parsing, persistent reservations, independent validation, replay and restart tests. Demonstrate duplicate rejection and protection of one-time operations using synthetic fixtures. |
| Compute | Bind the approved host adapter and monitor. Demonstrate the serial and two-lane isolation tests, orphan detection, lost acknowledgement recovery, charge reconciliation and clean handoff using non-evidence fixtures. |
| Science / Writer | Preserve preassigned units, stage-specific eligibility and missingness, statistical denominators and separate accounting of audit, retry and deployment costs. Read only released aggregates. |

For every batch report the stage and manifest digest, previous receipt hash, batch number, expected,
completed, empty, failed, retried and blocked root IDs, ordered child receipts, actual versus reserved
charges, live jobs, resource ownership, isolation results, check version, stop reasons and next state.
Use actual time from first admission to verified closure, completed paired roots/hour, utilization,
verification delay and intervention count to compare serial and two-lane performance on equivalent
engineering work. Quote a speedup only after measurement.
