# Batch integration `local/20261213-12` + `compute/20261213-12` — joint delivery

**Task.** `compute/20261213-12` (joint card, `origin/coord/coordinator`). Base
`origin/main` `28fdef104daaacc4d9dbd919e8ead3bf230672d2`. This is inert
integration code; it enables no stage and reads no evidence.

## What Compute changed

| Card unit | Where | What |
|---|---|---|
| 1 one unit per Local root | `r1/batch/interop.py:project_local_manifest` | The generator projects each accepted Local root to exactly one Compute root and binds the Local root verbatim in `roots[].local`.  No `child → command` mapping exists. |
| 2 one canonical ledger | `r1/batch/interop.py:snapshot_for_local` | Compute's event log is the only durable ledger.  Local's `validate_receipt` reads a projected `{intents, receipts, closes, halts}` snapshot; nothing writes a Local ledger. |
| 4a Local receipt fields | `r1/batch/interop.py:local_receipt_for_unit`, `r1/batch/wrapper.py` | The unit driver writes `local_receipt.json`; the wrapper hashes and records it; the monitor merges the process fields (`owner`, `job_ids`, `charges`, charge verdict) and calls Local's validator before the unit is verified. |
| 6 boundaries and batch close | `interop.batches/close_batch`, `ledger.record_batch_close`, `monitor._close_ready_batches` | `batch.boundaries: ["task"]`, refill stops at an unclosed batch, and each batch seals a hash-linked `r1.batch.batch-receipt/v1` after `jobs/leases/billing/artifacts` reconcile empty.  The final short batch closes as-is. |
| 9 independent charge and minors | `r1/batch/charge.py`, `manifest.py`, `monitor.py`, `wrapper.py`, `gpu.py` | Host-counter charge source sampled while the child is alive, with `observed_utc` and a freshness cap; m1 refuses any root inside a Git work tree or containing `r1/c3`; m2 clears an inherited `CUDA_VISIBLE_DEVICES`; m3 runs the GPU probe on the target host and adds a post-spawn occupancy probe; m4 adds per-arm/worker/token/device-hour/USD caps, accounting freshness and a liveness timeout.  A Local-carried manifest is refused without Local's validator, and a batch close refuses unresolved Local missingness. |

The unit driver's sidecar is deliberately not produced by Compute.  Its fields
are the scientific admission contract: `status`, `start_hash`, `restore_hash`,
`run_ids`, `job_ids`, `seed_sets`, `checksums`, `resources`, `missingness`,
`aa`, `failure_cause`.

## What Local changed

The Local half is implemented on the joint branch:

- moved `r1/c3/batch.py` to `r1/batch/policy.py` and updated every import;
- added the tested `project_compute_manifest` entry point and made the projection
  validate the complete Local manifest before Compute validation;
- fixed L1 with `RetryDecision.ALLOW/HOLD/DENY`; Compute now calls this single
  decision point for Local-carried roots;
- fixed L2 with stage-scoped reference-ledger halts and L3 with a deterministic
  stage owner;
- fixed L4 with an additive `reference_run` block for empty Q2 roots, included in
  accounting, duplicate-ID checks and close validation;
- fixed L5 with ASCII-only Local identifiers plus Compute's command/path
  validator, and L6 with the module move;
- added Local-owned status mapping and hash-linked batch-close builders.

## Joint acceptance run

`e2e_integration.py` (this directory) is the integrated synthetic run. It uses
`SyntheticAdapter` only, no scheduler, no host, no evidence input. It covers:
two lanes and a short final batch; a monitor restart under a new identity;
a lost acknowledgement reconciled without a duplicate; a two-distinct-root
infrastructure streak that freezes; an empty Paper C Q2 root with zero
resources and a declared reason; and the batch-close hash chain. Local's own
`validate_receipt` is the validator in every completed-root scenario.

## Tests

```
PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py
```

The joint batch suite currently has **316 passing tests**. In addition to the
Compute integration tests, Local adds regressions for the generator entry point,
no-retry projection, excluded commands, retry-gap HOLD, stage-scoped halts,
stable ownership, Unicode confusables, empty-Q2 reference cost, status mapping
and close-payload validation.

## Delta after the first re-review (B6–B8)

The first delta review (`review-20261213-12-batch-integration` @ `f51aae9c0`)
returned CHANGES REQUIRED on three paths.  This delta closes them:

- **B6 — live host sample is a partial counter.**  The monitor now samples the
  host immediately after submit *and* on every running poll; the ledger stamps
  each sample with its attempt and clears it on a new attempt.  At collect, the
  last live sample is reconciled as a **lower bound**: a terminal wrapper charge
  at or above it is accepted and the sampling gap is recorded; a terminal charge
  below it freezes.  The `reconcile_charge` argument order is corrected
  (N11).  A final scheduler report remains the preferred source when available.
- **B7 — infrastructure failure with no driver sidecar.**  When the adapter
  reports an infrastructure terminal and the driver wrote no
  `local_receipt.json`, Compute synthesizes an `infrastructure_stop` receipt
  from the adapter evidence: zero started children, every unstarted child
  declared, a manifest-allowlisted `failure_cause`, and `resolved` missingness
  only when the charge position reconciles (otherwise `unknown_billing` and a
  freeze).  Local's validator checks it before the retry.
- **B8 — lost-ack retry cannot close.**  Positive absence now records a zero
  reconciled charge and the same adapter-verified `infrastructure_stop` receipt
  for attempt 1.  A successful retry therefore closes with attempt sequence
  `[1, 2]` and both receipt hashes in the batch receipt.

Four regressions cover the three paths:
`test_partial_live_sample_is_a_lower_bound`,
`test_terminal_charge_below_a_live_sample_freezes`,
`test_infrastructure_failure_without_a_driver_sidecar_retries` and
`test_lost_ack_retry_records_absent_attempt_and_closes`.

## Local review delta

The fresh Local review of `02a80ac8e` returned CHANGES REQUIRED. The follow-up
fixes: constrain driver statuses to adapter truth; enforce stage-wide run/job-ID
uniqueness before verification; enforce Local accounting caps before dispatch;
reject Unicode command text and excluded operation arguments; scope invalid
receipt halts to the manifest stage; convert Local close refusals into durable
freezes; require the predecessor close in Local's builder; and update the
handshake. A second review added immediate `policy_stop` freezes, full
Local/Compute manifest binding before dispatch, Local cap-breach STOPs,
predecessor-close digest validation (including the reference-ledger string key),
and compact operation-prefix refusals. The final review added authorization
note/hash/row and arm-roster binding. The focused suite has 316 passes and the
e2e remains `ok: true`.

## Known limits

- `gpu.remote_occupancy` asserts the admitted UUID is visible on the target; a
  unit may not have allocated memory yet at the instant the submit returns, so
  it does not assert a memory figure.  This is a visibility guard, not a
  memory-attribution proof.
- Local's `retry_decision` is now the single decision point for Local-carried
  roots; Compute retains its non-Local reference path.
- The host-counter source is not a scheduler invoice; a backend with a real
  scheduler report should inject that instead.  The live sample is a lower
  bound, not an equality proof: the monitor records the sampling gap and freezes
  only when the terminal charge is below the observed bound.  A unit that
  finishes before any host observation (the immediate post-submit sample is the
  first opportunity) has no independent figure and the stage freezes rather than
  inventing one.

## Not claimed

No production stage, scheduler, lease, GPU/CPU host job or evidence read.  The
host-counter charge source is not a scheduler invoice; a backend with a real
scheduler report should inject that instead.  The tmux/ssh backend is exercised
only through its synthetic command construction in this round.
