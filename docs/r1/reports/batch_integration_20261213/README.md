# Batch integration `compute/20261213-12` — Compute half and joint e2e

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

## Compute-side acceptance run

`e2e_integration.py` (this directory) is the integrated synthetic run.  It uses
`SyntheticAdapter` only, no scheduler, no host, no evidence input.  It covers:
two lanes and a short final batch; a monitor restart under a new identity;
a lost acknowledgement reconciled without a duplicate; a two-distinct-root
infrastructure streak that freezes; an empty Paper C Q2 root with zero
resources and a declared reason; and the batch-close hash chain.  Local's own
`validate_receipt` is the validator in every completed-root scenario.

## What is still Local's half

The card assigns these to `local/20261213-12`; Compute has not edited
`r1/c3/batch.py`:

- the tested generator entry point that calls `interop.project_local_manifest`
  with the Coordinator's commands and digests (Compute's function is the
  reference implementation, not the ownership transfer);
- Local's acceptance of the schema additions in `SCHEMA.md` §6;
- Local's `validate_receipt` callable wired into the monitor for the joint
  acceptance run (Compute can inject it read-only today);
- L1–L6 fixes and the module move out of `r1/c3` (Local unit 8);
- the status mapping surface: Compute emits Local's `status` values, but Local
  owns the policy that accepts an `empty`/`infrastructure_stop` receipt.

Until Local's -12 lands, the joint card is **not fully done**: Compute's half is
delivered and the integrated run passes with Local's current validator, but the
second owner must confirm the generator ownership and the module move before a
coordinator tier-E review can accept the whole card.

## Tests

```
PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py
```

The new file is `r1/tests/test_batch_integration.py` (15 tests).  It covers the
projection, one-unit-per-root counts, Local validation over the Compute ledger,
the empty Q2 root, lost-ack, restart, retry streak, batch-close refusal, the
Git-work-tree refusal, the cleared GPU environment, the per-arm cap, the
liveness timeout, charge freshness and the remote GPU probe parser.

## Known limits

- `gpu.remote_occupancy` asserts the admitted UUID is visible on the target; a
  unit may not have allocated memory yet at the instant the submit returns, so
  it does not assert a memory figure.  This is a visibility guard, not a
  memory-attribution proof.
- Local's `_retry_allowed`/`_halt_after_receipt` are not yet the decision point;
  Compute holds its own retry/streak policy and Local owns unit 5 of the joint
  card.  Until Local -12 lands, the two policy surfaces must be reconciled.
- The host-counter source is not a scheduler invoice; a backend with a real
  scheduler report should inject that instead.

## Not claimed

No production stage, scheduler, lease, GPU/CPU host job or evidence read.  The
host-counter charge source is not a scheduler invoice; a backend with a real
scheduler report should inject that instead.  The tmux/ssh backend is exercised
only through its synthetic command construction in this round.
