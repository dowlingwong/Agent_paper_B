# D.3c 144-campaign stage · Coordinator note for the corrected record (19 Dec 2026)

This note accompanies Compute's corrected record (`coord/compute` 1911ca870, `reports/20261219-76-d3c-stage-record/D3C_STAGE_RECORD_20261219.md`). It covers ruling item 4 and gives the Coordinator's operational bindings for the OPEN items that are execution matters. The scientific OPEN items are left to Science.

## Ruling item 4 · timestamp reproduction and fixtures

- **The change is in the test only.** `git diff a9d93b127 e5f6413b9` changes only `r1/tests/test_t1_g5_job.py`, so no production or recovery code changed between the failed Linux base and the candidate.
- **The false positive.** The prior Linux STOP came from the timestamp check in this test. Codex reproduced it synthetically (`coord/infra` 58db41113): the original assertion fails on the exact deadline `1797391240.8114018`.
- **The corrected test.** It compares nested JSON structurally (numeric values, keys and embedded text) and tells digests apart from timestamp fragments. All three JSON files from the reproduction pass. The positive and negative fixtures, including ones with planted leaks, pass.
- **Linux receipt.** Linux attempt c (`d3c-prod-r18-linux-receipts-20261219c`, TASL-7, exit 0, DONE) passed the six focused commands with no skips, the roster probe (36 starts, 144 entries) and the watchdog probe. Its matched suite (`180e474c…`) shows zero new failure IDs. The documented race exclusion is the M9 rule carried from attempt b, and it is retained as recorded.
- **Effect on recovery.** The shared `test_t1_g5_job` failure was a test artefact of timestamp matching. It does not touch the D.3c driver, the recorder or the recovery paths, so recovery is unaffected.
- **Merge.** Codex's merge check gives a clean tree, `1f4593be…`, with all 37 pins unchanged. Technical acceptance of the candidate is recorded here, conditional on publication of the exact merged candidate before launch.

## Coordinator bindings for operational OPEN items (record §2.1)

| # | Binding |
|---|---|
| 4 | **Permitted and sealed path lists.** Compute writes them into the launch-spec addendum from the cleared smoke authorization and canon lines it already cites. The driver refuses any path outside the allowlist. They are bound before launch. |
| 5 | **Publication manifest.** Every R8 reporting field, every campaign receipt, the failure and STOP records, the attempt and cost ledger, the pins and the verification outputs are published whatever the result, with no selection. |
| 6 | **Mechanical 128 GPU-h cutoff.** A wrapper outside the cleared driver sums the held card-seconds of both leases from the lease and heartbeat logs. It refuses to admit the next unit unless B = 128 − S − Q ≥ U + R, and after the current complete unit it stops admitting work when the balance cannot cover the next unit. It never kills a running unit. Compute implements it, with a synthetic test; Local reviews it. Uncertain consumption counts as spent. |
| 7 | **Independent recomputation.** Before any interpretation, the Coordinator recomputes the final per-node summaries from the raw released rows with an independent script and compares them field by field. |
| 8 | **Launch-time values.** Per-node `start_code_sha256`, `worker_cpu_list` (excluding TASL-2 CPUs 8–11), the `torch312` preallocate flag, paths and PIDs are bound in a launch-spec addendum after TASL-2 returns and before the live two-host rehearsal. They are verified by the launch checks. |
| Storage | Each host needs at least twice the projected D.3c output and tree storage, plus 5 GiB, free at admission and at every unit boundary, or admission stops. Compute computes the projection from the smoke trees. |

**Left to Science:** items 1 (whether a directional prediction artefact is required), 2 (any cross-node pooled estimator) and 3 (the D.3c training-divergence rule).
