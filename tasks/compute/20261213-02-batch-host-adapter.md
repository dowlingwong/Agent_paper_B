# compute/20261213-02 — P1 production batch host adapter, monitor and recovery (engineering, non-evidence)

Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa: docs/r1/runbooks/BATCH_EXECUTION.md §§2–5 (Compute row of §5),
runbook §7 "Bounded multi-root execution". Synthetic reference only: `codex/paper-bc-batch-simulation-dec12` 461c572e7f7cd164b17edfb8571156732ca7b8d1
(its passing checks are NOT production acceptance). Pair with Local card local/20261213-03 (manifest, ledger, validator); agree the
receipt/ledger schema with Local through reports (`for: local`). Depends on compute/20261213-01.

Build and demonstrate on **non-evidence fixtures only** (no sealed input, no test seed, no signed-note campaign):
1. Host adapter + independent 60-second monitor process on the authorized host (not the LLM idle timer); durable stage ledger with one
   fenced writer; intent written and synced before submission; idempotency key; job ID recorded durably; restart recovers by key.
2. Isolation tests, serial and two-lane overlapping: distinct ownership tokens, request IDs, scratch/output paths, caches, ports and service
   contexts; GPU visibility before spawning a server and actual device occupancy after; cancelling one test request cannot stop its sibling;
   a sentinel written in one lane is invisible to the other; A/A restore of the same expected state twice.
3. Orphan detection, lost-acknowledgement recovery (no duplicate submission), charge reconciliation (GPU-h, CPU-h, CNY/USD where relevant),
   disk-space admission (remaining reserved writes + candidate peak + 5 GiB), freeze-on-exception, single allowlisted infrastructure retry
   with the two-distinct-roots streak rule.
4. Interruption: kill the monitor and the adapter mid-batch, restart from a different checkout, show zero duplicates and a clean reconciliation.

Resource scope (engineering, coordinator Level 1 under the author's 13 Dec authorization of engineering implementation): CPU fixtures on
deepthought within its limits; GPU isolation probes only with tiny non-evidence workloads, only on empty cards or within R1-CARD-SHARE memory
rules, never touching another owner's process, total ≤ 2 GPU-hours (report at once if reached). No proposer campaign, no gate/release/C1/
scoring path may be reachable from the scheduler (BATCH_EXECUTION §1 exclusions) — include a negative test.

Done when: branch + report with the test matrix (serial, two-lane, interruption, lost ack, orphan, charge mismatch, disk shortfall, retry
streak), raw receipts, actual GPU/CPU-hours, and a fresh-agent review. Enabling any production stage remains a separate coordinator step.
