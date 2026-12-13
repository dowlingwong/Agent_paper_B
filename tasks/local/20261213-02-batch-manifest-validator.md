# local/20261213-02 — P1 batch manifest, durable reservations, independent validator and replay tests

Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa: docs/r1/runbooks/BATCH_EXECUTION.md (Local row of §5; §§2–4), runbook §7.
Review and reuse what fits from the synthetic simulation `codex/paper-bc-batch-simulation-dec12` 461c572e7f7cd164b17edfb8571156732ca7b8d1 —
its success tests examples only and is not production acceptance. Pair with compute/20261213-02 (agree ledger/receipt schema in reports).

Deliver in a new branch from origin/main 70ba7fce (code under r1/ or tools/, not the 11 pinned files):
1. Manifest schema + parser: stage ID, digest, approved note/scope, roles, code/env pins, immutable ordered root IDs, task/seeds, arms,
   budgets, audit policy, batch boundaries, concurrency (≤ 2), retry permission, stop conditions, valid terminal statuses, accounting formulas.
2. Durable keyed reservations (stage digest, task, root ID → arm/cap/action/repeat/seed children; attempt suffix), shared across checkouts,
   one fenced writer; replaying an identical receipt changes nothing; conflicting receipts halt.
3. Independent receipt validator: expected vs actual children, pins, start/restore hashes, run IDs, seed sets, order, A/A, terminal markers,
   checksums, resource counters, charges, explicit missingness codes; batch close requires zero missing/unknown/orphan/duplicate.
4. Synthetic crash and policy tests: re-entry from a different checkout, concurrent isolation, lost acknowledgement, unknown billing,
   scientific failures retained (no retry), retry limits incl. the two-distinct-roots streak across batch boundaries, short final batch,
   empty Q2 root receipt, and refusal of any one-shot path (gate, release, C1 formal read, scoring, analysis).
Full `r1/tests` suite base vs tip (0 new failure IDs), fresh-agent review until accepted, report on coord/local.
