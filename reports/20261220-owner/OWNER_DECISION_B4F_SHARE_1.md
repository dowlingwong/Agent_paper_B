# Owner decision B4F-SHARE-1 · 20 Dec 2026 15:24 CET

The owner's directive, copied verbatim from the owner's local `coordinator.md`. It is published once here by the Coordinator (76a2b79d). It supersedes item 3 of B4F-2B-180 (blanket exclusivity, no shared fallback) for non-time-sensitive §4F work, prospectively only.

### Owner decision · 20 Dec 2026 15:24 CET · B4F-SHARE-1

Effective prospectively for §4F. This replaces blanket exclusivity, mandatory
idle-only entry, automatic failure on co-tenancy and whole-card idle at exit
for stages cleared for sharing. Keep §4A, D.3c, existing budgets, prior
outcomes, debits, STOPs and attempt limits intact. Keep 1b as recorded and
2b failed. No new retry beyond the already authorized unique 2c.

1. Prefer fully idle GPUs. Allow controlled sharing on permitted capacity
   with verified headroom. Never preempt, displace, signal or wait for other
   users to exit to claim release. Respect reservations and site rules.
   Allow other users to arrive during shared work. Continuously record GPU
   utilization, memory use, occupancy, coverage gaps and affected intervals
   without collecting other users' payloads. Yield our work safely if needed
   to prevent interference. Unknown ownership never authorizes cleanup.
2. Verify release of our processes, descendants, CUDA contexts, allocations
   and leases using positive attribution. Unrelated residual activity alone
   cannot fail shared-work cleanup. Require verified exclusivity for timing-
   sensitive work, including performance comparisons and deadlines affecting
   outcomes. Keep timing-specific isolation evidence separate from cleanup.
3. Flag affected or uncertain timings and exclude them from performance
   comparisons. Retain unaffected decision evidence under the approved rule.
   Before exposure freeze identical cross-arm handling of altered decision
   opportunities, timeouts, OOM, monitoring gaps and uncertain impact.
   Preserve incidents, denominators, charges and paired accounting. Apply
   applicable STOPs. Never selectively rerun, replace or discard results.
4. Coordinator: publish this decision and update active Compute and Local
   cards now. Send the existing Science role a stage-by-stage review before
   formal execution. Trace actual timeouts, global deadlines, token/call/
   worker caps, truncation, audit eligibility and failure handling across
   all four arms. Test whether slowdown can change effective decision
   budgets or scoring with matched inputs and delay/failure fixtures.
   Explicitly classify proofs (including 2c), calibration, rehearsal,
   qualification and production by timing sensitivity. Keep unresolved
   stages off shared execution. Reserve only where needed.
5. Reconcile rev 3 invalidation, resource guards, monitoring, missing-data
   rules, PLAN and tests with Science's ruling before use. Verify shared
   co-tenancy with unaffected budgets, owned leaks, timing contamination
   and symmetric failure cases. Continue independent preparation now.
   No duplicate worker or job, new spending, external request or waiver
   of existing release checks. Report publication and Science disposition.

## Coordinator acknowledgement

- **Published once** on the coord/coordinator branch. Active cards updated: Compute -75 add. 123, Local -80 add. 44.
- **Science request** `20261220-4f-share1-timing-sensitivity`: a stage-by-stage timing-sensitivity and effective-decision-budget review before any formal execution.
- **Unchanged:**
  - §4A, D.3c, the budgets (§4F engineering cap 64.062778 GPU-h, headroom 90.746 GPU-s), prior outcomes, debits, STOPs and attempt limits;
  - 1b PASS as recorded and 2b FAIL;
  - the only new attempt is `proof-02c-t95-external`.
- **No external send:** the Ada reservation request draft is not sent. A reservation is pursued only for stages Science classes as timing-sensitive.
- **No duplicate worker or job, no new spending, no retroactive change.**
