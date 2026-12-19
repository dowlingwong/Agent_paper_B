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


## Revision 2 · 03:10 CET 19 Dec · Coordinator blocker 3 (Science REVISE r2)

**Publication.**
- **Public eligibility.** Only material that is publicly eligible under R8 and canon is published: aggregate per-node results, contrasts, coverage, failures, STOPs and resources. Raw receipts that hold sealed or non-public material (validation partitions, labels, paths to sealed data) are kept privately, on the hosts and in a private evidence directory with digests. Only their digests are published.
- **The R8 STOP rule governs.** If the stage stops or is incomplete, the report gives **coverage and resources only**: completed units, failures, STOP reason, GPU-h and CPU-h. It reports no contrasts or effect estimates.

**Before analysis, bound now.** Two things must happen before the analysis code runs on real rows:
1. **Independent sensitivity-code review.** Local reviews the analysis and sensitivity code: the five within-node contrasts, C7 and the 15 sharing-sensitivity rows. The review checks boundary fixtures for zero pairs, all-failed arms, ties, a single eligible start and nonfinite inputs, and must PASS.
2. **Independent recomputation.** The Coordinator independently recomputes the summaries from the raw rows, as the first revision states, and compares them field by field.


## Revision 3 · 05:15 CET 19 Dec · answer to Science REVISE r2, blocker 1 (the enforceable bound and its independent check)

- **The guard.** Compute's enforceable 128 GPU-h guard and audit isolation: branch `compute-20261219-76-d3c-budget` @ `c13afdfe0`, stage record revision 3 (`coord/compute` 5c97b5636).
- **Local's first review** (`local/20261219-79`, c6d270449) was **NOT ACCEPT**. It found five blocking defects:
  - future or skewed telemetry suppressed the hard deadline;
  - a stop-hook exception left the STOP unpersisted;
  - a scientific outcome could be assigned after a deadline stop;
  - NaN or inf telemetry crashed before the STOP was saved;
  - nested audit keys bypassed history isolation.
- **Compute's fix.** Compute fixed all five, plus two non-blocking items: attempt-bound audit reuse and a charge clamped at the cap with the overrun visible. It merged Local's attack tests byte-identical.
- **Tests.** 30/30 pass. The Coordinator re-ran them independently at c13afdfe0 in the pinned venv: OK.
- **Local's re-check** (cc5b3ca4d) is **ACCEPT WITH MINORS**. The one minor is that the guard has zero tolerance for future skew, so a millisecond telemetry skew causes an immediate persistent STOP. That is fail-safe, never an overrun, but an operational risk.
  - **Coordinator binding:** before any D.3c launch, Compute sets a bounded future-skew tolerance of ≤ 2 s. A timestamp within that tolerance is clamped to `now`; anything beyond it stays untrusted and STOPs.
  - **Gate:** Local re-checks the change with one test. This is a launch condition, not a new design item.

## Revision 4 · 07:07 CET 19 Dec · answer to Science REVISE r3 (`D3C_144_STAGE_R3_SCIENCE_RULING.md`)

- **Compute revision 4** (`coord/compute` d07dd849f, `reports/20261219-76-addendum-12-revision4.md`):
  - the ≤ 2 s skew tolerance;
  - an enforced per-unit interruption cap with feasible admission per task;
  - independent dead-man release of the lease, with its detection latency;
  - an uncapped actual-cost ledger;
  - cleared extracts;
  - campaign- and attempt-bound isolation integrated at the actual search, cache and history consumers;
  - storage that includes partial audits, with a space check before each attempt.
- **Local's check of revision 4** (`coord/local` 0fafe1800) was **NOT ACCEPT**:
  - fresh telemetry that undercounts could pass the per-unit cap and still receive an outcome;
  - the dead-man timer was armed but never started.
- **Compute revision 5** (`coord/compute` c3ef1f94d; branch @ `fb31ff281`) fixes both:
  - counted card-seconds are floored by the held-card wall time, so an undercount gives a STOP with the outcome withheld;
  - `admit()` starts the dead-man timer.
  - 50/50 tests pass.
- **Local's re-check of revision 5** (`coord/local` de1942665) is **ACCEPT**. An extra undercount variant was also refused.
- **Launch condition (unchanged).** `D3CBudgetGuard`, `DeadmanLeaseRelease` and `D3CStorageGuard` are not yet called from `d3c_production.py` or `tools/d3c_production_wrapper.py`. Local listed the six call sites; their wiring is a **reviewed launch binding** with an integration test, checked by Local before any admission. The isolation consumers are already integrated.

## Revision 5 · 07:12 CET 19 Dec · Coordinator item 2 of Science REVISE r4 (`D3C_144_STAGE_R4_SCIENCE_RULING.md`): one authoritative admission rule

**This rule supersedes** every earlier form, wherever it appears: the "projected U + R" wording, the single-card release wording, and the per-recovery variants. It applies to **every admission, first attempt and recovery alike**:

1. **Projected cost.** The unit's projected worst-case cost must be **≤ U_max = 4.6556725833 GPU-h**, from the task-feasibility table in revision 4.
2. **Balance.** `B = 128 − S − Q` must be **≥ 9.3446785 GPU-h**, where `9.3446785 = U_max + R + H`:
   - R = U_max is the recovery reserve;
   - H is the release reserve for **both** hosts, 2 × 60 s.
3. **What S and Q count.**
   - **S** is the **cumulative actual uncapped spend** across **all attempt directories** of the stage, failed, interrupted and recovered ones included. It is read from the durable cost ledger, which is reconciled against the scheduler or lease records before each admission.
   - **Q** is the worst-case remainder of every outstanding unit.
4. **Refusals.** A failed check, or any unknown, ambiguous or unreconciled ledger state, refuses admission. A recovery passes the same check; R is not a separate allowance on top.
5. **One authority.** Compute implements this one predicate in `d3c_budget.py` and quotes it verbatim in the stage record, `budget.json` and the launch binding. **No other admission wording remains in force.**
