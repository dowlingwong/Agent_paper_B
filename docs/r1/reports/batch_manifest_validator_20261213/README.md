# Batch manifest/ledger/validator evidence

This directory contains synthetic-only evidence for `local/20261213-02`. No scheduler, host, evidence partition, label, test value or evaluation value is used.

## Implementation

- `r1/c3/batch.py` parses and validates the stage manifest, including policy exclusions, pins, ordered roots/children, task boundaries, retry policy, terminal statuses and accounting formulas.
- `BatchLedger` uses an exclusive `flock`, monotonic writer fences, append-and-fsync records and directory fsync. Reservations and receipts are keyed by `(stage digest, task, root id, attempt)`; identical replays are no-ops and conflicts halt the ledger.
- Admission enforces strict roster order, the declared concurrency (`<= batch.size`), mandatory task splitting, preceding-batch closure and cumulative worst-case accounting. A normal concurrency refusal does not halt; an order/batch-boundary violation does.
- Receipt validation checks children, pins, hashes, owner, unique run and job IDs, seed sets, order, A/A, terminal marker, checksums, resources, charges, missingness, failure cause and reconciliation state. Partial stops retain completed children and account for every unstarted child.
- Batch close requires explicit empty job/lease/billing/artifact reconciliation, no unresolved intents, exact ordered receipt hashes, unique run/job IDs, cumulative stage accounting, zero unresolved missingness and a `previous_close_sha256`/`close_sha256` chain.
- Retry policy uses only the six Compute-compatible infrastructure reasons, enforces one retry, second-failure stop and the fixed two-distinct-root streak across batch boundaries; a successful retry does not erase the first-attempt streak. Operator errors and refused invocations are ineligible.
- All roots in a stage share one accounting currency; mixed-currency monetary totals are refused.
- Protected-stage tokens are refused in stage IDs, note paths, authorization rows, roles, root/task/arm/action identifiers, not only in `scope.stage_type`.

## Focused tests

```bash
TMPDIR=<fresh> AR_HARNESS_ROOT=<pinned-harness> COPYFILE_DISABLE=1 \
  PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  <python> -m pytest -q -p no:cacheprovider -rfE r1/tests/test_batch_execution.py
```

Result: **140 passed**. Log: `focused.log`.

The matched full-suite command and environment are in `command.txt` and `environment.json`; `summarize.py` compares failing IDs from the valid base and tip checkouts.

`SCHEMA_HANDSHAKE.md` records the Local/Compute manifest, ledger and receipt mapping and the remaining coordinator integration decision. The two current physical ledger schemas are not interchangeable and no production stage is enabled.
