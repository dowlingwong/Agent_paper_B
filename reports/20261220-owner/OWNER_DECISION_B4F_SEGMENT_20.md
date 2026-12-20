# Owner decision B4F-SEGMENT-20 · 20 Dec 2026 18:36 CET

This is the owner's decision, copied verbatim from the owner's local `coordinator.md`. The Coordinator (76a2b79d) publishes it once, here, and adds it to the runbook (`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` § B §4F deployment).

### Owner decision B4F-SEGMENT-20 · 20 Dec 2026 18:36 CET

Adopt the following direction and begin the evaluation immediately. This
supersedes the design-only scope of B4F-01C-120 for development work. It
does not release a changed protocol or a shared GPU production run.

1. Keep the primary equal-task paired audited terminal gain K minus P,
   four arms on matched starts, seven tasks, shared audit seeds and all
   decision, proposal, worker, token, retry and scoring rules. Preserve
   20 runs / 80 calls / 1,024 proposal tokens as ceilings, never pad calls.
2. Separate scientific endpoints from containment and timing proofs in the
   runbook, code paths and reports. Keep hard deadlines for timing proofs.
   Never interpret elapsed time or a partial trajectory as scientific gain.
3. Trace and fix separately the 3,600 held-GPU-second watchdog and 600 s
   worker cutoff. Show which clocks include waiting, acquisition, teardown,
   audit and retries. Preserve finite stop, release, settlement and total
   liability limits. A resume cannot reset allowances or hide a timeout.
   Do not silently relax the worker limit or change failure semantics.
4. Prioritize a decision-boundary checkpoint prototype and matched tests.
   Pause only after an entire decision is durably committed with no pending
   send, worker, update or audit. Bind start, arm, order, version, model,
   input and artifact digests, exact context/history, search and selector
   state, random streams, caches or verified reconstruction, pending IDs,
   all counters, charges, audit and STOP state to an atomic checkpoint.
   Confirm release of our own resources, reconcile once before reacquiring
   and resume only the next uncommitted decision. Never replay a completed
   operation. On ambiguous in-flight work, corruption, stale identity or
   conflicting ownership stop and reconcile. Never override terminal STOP.
   Include time and cost of release and restart. Use a prospective,
   outcome-independent resource trigger. Mid-decision interference that
   changes an outcome cannot be repaired by rolling the decision back.
5. Target exclusive GPU use only for timing-dependent tests. For scientific
   stages require demonstrated insensitivity, site permission, headroom,
   safe yielding and owned-only cleanup under B4F-SHARE-1. Retain the
   current isolation rules until the amended stages are verified. No
   administrator contact, reservation, additional spend or new GPU proof.

Coordinator: publish in the durable queue and runbook. Assign independent
work now to existing Local (checkpoint feasibility and CPU fixture),
Compute (clock paths, bounds and integration alongside add. 132 without
duplicating work) and Science (prospective independent criteria, threats
and review). Start with released, unsealed CPU fixtures within current
authority. Compare uninterrupted and fresh-process split executions for
K/P/L/X with identical inputs and seeds, single and multiple pauses, late
and early boundaries, asymmetric slowdown, duplicate resume, interrupted
writes, in-flight loss, deadline, OOM, audit and STOP. Compare each actual
decision, proposal, keep, charged count, end state, audit eligibility and
score. Report first divergence, missingness and incremental costs. Include
negative tests and order effects. Require independent technical review and
Science review before changing execution. CPU agreement alone cannot prove
GPU equivalence. Preserve 01c/02c IDs, old results, caps, §4A and D.3c.
No replacement workers or experiments. Report card IDs and first evidence.

## Coordinator acknowledgement (once)

| Assignment | ID |
|---|---|
| Local: checkpoint feasibility, CPU prototype and matched split-versus-uninterrupted tests | `tasks/local/20261220-83-paperb-4f-decision-boundary-checkpoint.md` |
| Compute: clock paths, bounds and integration (3,600 s held-GPU watchdog, 600 s worker cutoff), alongside add. 132 with no duplication | `tasks/compute/20261219-75-…` add. 133 |
| Science: prospective independent criteria, threats and review | `20261220-4f-segment-checkpoint-criteria` |

**Unchanged:**
- no GPU release, no additional spending, no Ada or administrator contact, no reservation, no new GPU proof, no shared production run, no replacement worker or experiment;
- the 01c/02c IDs, old results, caps, §4A and D.3c;
- execution changes only after independent technical review and Science review. CPU agreement alone cannot prove GPU equivalence.
