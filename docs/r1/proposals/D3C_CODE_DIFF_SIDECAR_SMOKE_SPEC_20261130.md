# D.3c code-diff sidecar engineering smoke specification

`local/20261130-04` · Tier E draft · `approved: false` · `ENGINEERING_ONLY`.
Companion to the [D.3c draft](../authorizations/D3C_PREDECLARATION_DRAFT_20261130.md).
This specifies checks and receipts for a separate engineering authorization.

| Field | Draft requirement |
|---|---|
| Roster | A0, A2, A3 and A5 on `mlgym_fmnist`, both proposed smoke seeds 79,001 and 79,002, eight campaigns. Match the production start and engine semantics with the engineering seed block. Check these IDs against all published namespaces. Verify seeds 79,201–79,520 in two 160-seed blocks follow the production indexing law. |
| Pins before start | Exact paper, harness, dataset and start snapshots, proposer file/server/schema, environment, A2 constants, A3 and A5 frozen entries, sidecar adapter/head/calibration digests, worker/runtime and fixture digests. Record benchmark-worker runtime and CPU and GPU leases. |
| Device and host | TASL-7 RTX 4090 proposer; TASL-2 RTX 4090 worker with reviewed CPU affinity excluding 8–11. Test A5 sidecar on TASL-2 with reserve from measured free memory, per-card ownership, concurrent GPU process count and memory, and a verified endpoint GPU UUID. |
| Budget | 20 total charged worker runs and 80 proposer calls per campaign, including verify charges and with signed infrastructure accounting. One shared start measurement per seed has a separate receipt and resource charge. Keep the evidence paths sealed. Use validation runner status and accounting with fixture-only audit-pair logic and no Y estimation. |
| Scope checkpoint | Conduct after G.5 releases the pair and the arms-frozen record is available. Separate reviewed engineering note, unique attempt ID and fresh directory. |

## Acceptance checks

1. Run a fixed fixture through diff parse, apply check, equivalent no-op and
   duplicate handling, E1 decision, verify and E2 decision. Assert that A0
   executes an applicable duplicate and that controlled arms account for skips
   and two verify pairs (candidate and incumbent, four worker charges if all run).
   Confirm fixed start, shared baseline receipt and actual post-edit state hashes.
2. Construct a fixed code-diff T1 feature and prompt from the same audited-free
   fixture through offline and online paths. Require byte identity of features,
   excerpt, model input and cache key under the D.3c 80-call horizon. Check
   calls 20, 21, 79 and 80; the first previously out-of-support index must
   follow the same mapping. Keep the harness measurement import
   closure and the T0 loop comparison green.
3. Verify health and identity on the same A5 serving path used by the live loop.
   Require the exact pins, 12 finite calibrated bin probabilities with the
   expected normalization and consistent output identities on the fixture.
   Inject malformed response, mismatched digest and disconnect against a stub
   endpoint before the live campaigns. Check fallback logging, protocol STOP
   and infrastructure preservation against the reviewed handler. Await the
   approved treatment of these cases before launching any evidence.
4. Require a sealed completion receipt for each of the eight campaigns. Every
   arm must reach the intended controller path with at least one valid worker
   execution. A5 must exercise the real sidecar with an accepted response
   and matching calibration identity on both seeds. Check runtime and ledger
   consistency, all worker outcomes and reasons, per-reason charges, no
   negotiated limits and no foreign-process budget decision. If the route
   fails a check, seal it and leave evidence unresolved.
5. Measure proposal overhead, worker runtime, call/run ratios, sidecar memory
   peak/overlap and charges, and re-project the 144-campaign layout. Validate
   the intended free-memory admission under co-residence. If it cannot fit
   under the reviewed memory check, evaluate placement by a separately bound
   smoke before recommending it. CIFAR-10 and Breakout each need their
   own bound preflight of worker and sidecar memory/runtime suitability.

Seal the manifest, hashes, fixture and identity checker outputs, ledger
roster and counts, launcher and runtime records, device/lease evidence,
per-path timing and resource charges, and exact failure or PASS record.
Publish the reviewed engineering summary and seal digest before the
author considers the D.3c evidence note. Evidence analysis refuses smoke seeds.
