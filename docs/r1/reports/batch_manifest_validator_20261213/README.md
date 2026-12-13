# Batch manifest/ledger/validator evidence

This directory contains synthetic-only evidence for `local/20261213-02`. No scheduler, host, evidence partition, label, test value or evaluation value is used.

## Implementation

- `r1/batch/policy.py` (moved from `r1/c3/batch.py` by `local/20261213-12`) parses and validates the stage manifest, including policy exclusions, pins, ordered roots/children, task boundaries, retry policy, terminal statuses and accounting formulas.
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

The matched full-suite command and environment are in `command.txt` and `environment.json`; `summarize.py` compares failing IDs from the valid base and tip checkouts. Base `70ba7fce`: **94 failed / 5,597 passed / 179 skipped / 28 errors**. Tip `e927870f8`: **94 failed / 5,737 passed / 179 skipped / 28 errors**. The **122 FAILED/ERROR IDs are identical** (SHA-256 `977cf014e1c7f33bd1e022f704437326c55fb5f222e385aae1c8f99ae742282f`), with zero new and zero missing IDs; the 140 additional passes are the batch tests. See `suite-summary.json`, `base-full.log`, `tip-full.log` and the failure-ID lists.

Fresh independent review: **FINAL VERDICT: ACCEPTED** at candidate `e927870f856e3e6cc455b6b511109d3ccc32a671`, review branch `review-20261213-02-batch-manifest-validator` @ `7395adf84a85b3e4f574f38384a80412058462be`; review record SHA-256 `041cb77c6705ede116a7df2826f1a7206777a41a6b594111681a57fe88725ae2`. The reviewer reproduced 140 focused tests and all bypass/order/retry/currency/boundary probes. Process note: an earlier review update used a lease-checked force-with-lease; this is disclosed as a process incident. The accepted update was a normal fast-forward commit.

`SCHEMA_HANDSHAKE.md` records the Local/Compute manifest, ledger and receipt mapping and the remaining coordinator integration decision. The two current physical ledger schemas are not interchangeable and no production stage is enabled.
