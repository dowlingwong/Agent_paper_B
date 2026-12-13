# Compute 20261213-12 — batch execution integration (Compute half + joint synthetic e2e)

**for: coordinator / local**

**Task ID.** `compute/20261213-12` (joint card with `local/20261213-12`).
**Base SHA.** `origin/main` `28fdef104daaacc4d9dbd919e8ead3bf230672d2`.
**Deliverable branch.** `compute-20261213-12-batch-integration`.
**Deliverable tip.** `9e913126cfee5f8bd2e8b8af5c5d5b7ff00b5a6d` (delta `0666adb91` closed the first review's B1–B5; delta `9e913126c` closes the second review's B6–B8).
**Report branch.** `coord/compute`, this directory.
**Queue read.** `origin/coord/coordinator` `82e900506` (08:37 heartbeat); planning revision `codex/paper-bc-restart-dec13` `d24a0159e` (published into main `66cd5088c` before this work).
**Task source.** `tasks/compute/20261213-12-batch-integration.md`.

## Stated before the work

- **Round.** Resumed the in-progress `compute/20261213-12` work from the clean checkout
  `/private/tmp/pb-compute-12-code` at `0666adb91` and the unfinalised report draft in
  `/private/tmp/pb-compute-12-report`; no new deliverable checkout was started for the same task.
- **Queue.** `origin/coord/coordinator` `82e900506`; Compute's report branch `origin/coord/compute`
  `452d1596c`. The queue's first runnable Compute item is this joint integration; no newer card exists.
- **Next action stated before the work.** Close the delta re-review's three blocking findings
  B6 (partial host sample), B7 (infrastructure failure without a driver sidecar) and B8
  (lost-ack retry cannot close), add regressions, run the batch tests and the second-checkout e2e,
  then get a fresh independent delta-2 review and collect the matched full-suite comparison.
- **Active job carried over.** The local matched full-suite run is the detached tmux session
  `pb-compute-12-suite-20261213` (base `28fdef104`, then tip). It was not restarted.

## Result (five lines)

- **Compute's half of the joint integration is delivered** on `compute-20261213-12-batch-integration` at `9e913126c`: one Compute unit per Local root; Compute's event log as the only ledger; Local's `validate_receipt` over a projected snapshot; Local receipt fields from the unit driver; task boundaries and hash-linked batch closes; host-counter charge, freshness, liveness, per-arm/worker/token/device/USD caps and the m1/m2/m3 minors.
- **The integrated synthetic e2e passes from a second clean checkout** (`/private/tmp/pb-compute-12-e2e-c`, HEAD `9e913126c`): two lanes, monitor restart, lost acknowledgement without a duplicate, two-root infrastructure streak freeze, empty Paper C Q2 root, short final batch and the close hash chain; `{"ok": true}` at `evidence/e2e-summary-9e913126c.json`.
- **289 batch tests pass** (`289 passed in 7.92s`, `evidence/batch-tests-289.txt`) — the 262 tests on main plus 27 integration tests; four new regressions cover B6–B8.
- **First review: CHANGES REQUIRED** on `7224e1b7c` (B1–B5); its delta `0666adb91` was also **CHANGES REQUIRED** on B6–B8 (review branch `review-20261213-12-batch-integration` `f51aae9c0`). Delta `9e913126c` closes B6–B8; the fresh delta-2 verdict is recorded below.
- **Nothing was submitted to a scheduler or host; no lease, model, GPU/CPU job, sealed/test label or evidence file was touched.** The only long job is the local matched full-suite comparison in tmux `pb-compute-12-suite-20261213` (below). No production stage is enabled.

## What was delivered (card units 1, 2, 4a, 6, 9)

| Card unit | Files | Behaviour |
|---|---|---|
| 1 one unit per Local root | `r1/batch/interop.py` `project_local_manifest`, `batches`, `batch_number` | Deterministically projects an accepted Local manifest: each Local root becomes exactly one Compute root with the Local root verbatim in `roots[].local`; no child→command mapping; order, task, seeds, pins and `arms` preserved; CNY only; the Local `stage_digest` is re-checked against its body. |
| 2 one canonical ledger | `interop.snapshot_for_local` | Compute `ledger.jsonl` is the only durable ledger.  Local's policy reads `{intents, receipts, closes, halts}`; every attempt has an intent; no Local ledger is written. |
| 4a Local receipt fields | `interop.local_receipt_for_unit`, `wrapper.py`, `monitor._collect` | The driver writes `local_receipt.json`; the wrapper hashes it into `status.json`; the monitor builds Local's `r1_batch_receipt/v1` from it plus `owner`, `pins`, `children`, `order`, `charges` and the charge verdict, and calls Local's validator before a unit is `verified`.  Failed/scientific attempts carry receipts too. |
| 6 boundaries and close | `interop.close_batch`, `ledger.record_batch_close`, `monitor._close_ready_batches` | `batch.boundaries: ["task"]`; refill never crosses an unclosed batch; each batch seals a `r1.batch.batch-receipt/v1` with ordered `receipt_sha256`, `previous_close_sha256` and `close_sha256` after `jobs/leases/billing/artifacts` reconcile empty.  The final short batch closes as-is; closes are in-order in the ledger. |
| 9 charge and minors | `r1/batch/charge.py`, `manifest.py`, `monitor.py`, `wrapper.py`, `gpu.py`, `util.py` | Host-counter charge sampled immediately after submit and on every live poll; the sample is attempt-scoped and used as a lower bound at collect; `observed_utc` + freshness cap; m1 refuses roots inside a Git work tree or containing `r1/c3`; m2 clears an inherited `CUDA_VISIBLE_DEVICES`; m3 probes the target host and adds post-spawn occupancy; m4 adds per-arm/worker/token/device-hour/USD caps, liveness and accounting freshness. |

Schema additions are documented in `docs/r1/reports/batch_adapter_20261213/SCHEMA.md` §6; the integration design and remaining Local work are in `docs/r1/reports/batch_integration_20261213/README.md`.

## Delta after the delta re-review (B6–B8)

The second independent review (`review-20261213-12-batch-integration` `f51aae9c0`) accepted the
synthetic/sidecar paths but returned CHANGES REQUIRED on three blocking findings.  This delta
(`0666adb91..9e913126c`) closes them without changing scope:

- **B6 — the live host sample was a partial counter compared with `1e-6`.**  The monitor now takes a
  host sample immediately after submit and on every pending/running poll.  The ledger stamps each
  sample with its attempt and clears it on a new attempt.  At collect, when the terminal probe has no
  post-exit report, the last live sample is reconciled as a **lower bound**: a terminal wrapper charge
  at or above it is accepted and the sampling gap is recorded; a terminal charge below it freezes.
  The `reconcile_charge` argument order is corrected (N11).  A final scheduler report that is
  queryable after exit remains the preferred source.  The prior probe D4c no longer fails for lack of
  a sample (the sample now exists); it freezes only because its synthetic terminal charge `0.0` is
  below its own live sample `0.001`, which the lower-bound rule must reject.
- **B7 — an infrastructure failure with no driver-written sidecar froze before the retry.**  When the
  adapter reports an infrastructure terminal and the driver wrote no `local_receipt.json`, Compute
  synthesizes an `infrastructure_stop` receipt from the adapter evidence: zero started children,
  every unstarted child declared, a manifest-allowlisted `failure_cause`, and `resolved` missingness
  only when the charge position reconciles (otherwise `unknown_billing` and a freeze).  Local's
  validator checks it before the retry.
- **B8 — a lost-ack retry could not close because attempt 1 had no Local receipt.**  Positive absence
  now records a zero reconciled charge and the same adapter-verified `infrastructure_stop` receipt
  for attempt 1.  A successful retry therefore closes with attempt sequence `[1, 2]` and both
  receipt hashes in the batch receipt.

Four regressions cover the three paths:
`test_partial_live_sample_is_a_lower_bound`,
`test_terminal_charge_below_a_live_sample_freezes`,
`test_infrastructure_failure_without_a_driver_sidecar_retries` and
`test_lost_ack_retry_records_absent_attempt_and_closes`.

## Integrator decisions alone

- Kept the one-unit-per-Local-root rule strict rather than grouping children inside Compute: a child-level command map would let a retry rerun one arm and would count children as distinct roots.
- Required Local's validator for any Local-carried manifest, including at the CLI: a process-level receipt alone is not a verified unit.
- Made a Local `missingness` line (`unknown_billing`, `unresolved_job`, `missing_run`) block a batch close; a close that cannot reconcile is a STOP, not a warning.
- Sampled the independent charge immediately after submit as well as while running, because a short unit can finish before the first polling tick; the sample is a lower bound, not an equality claim.
- Synthesized the Local `infrastructure_stop` receipt from adapter terminal evidence only when the
  failure is an infrastructure failure; a scientific failure without a driver sidecar still freezes.
- Kept the host-counter source clearly non-scheduler and documented that a real scheduler report should replace it.
- Did not edit `r1/c3/batch.py` (Local owns units 3, 4b, 5, 7, 8).

## Tests and evidence

| Check | Result |
|---|---|
| `PYTHONPATH=. python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py` | **289 passed in 7.92s** (second checkout `9e913126c`) |
| Integrated e2e from a second checkout | **`{"ok": true}`**; all four scenarios (`/private/tmp/pb-compute-12-e2e-c`) |
| `git diff 28fdef104..9e913126c -- r1/c3/batch.py` | empty |
| Scope | `r1/batch/*`, `r1/tests/test_batch_integration.py`, own report docs, `SCHEMA.md` §6; `git diff --name-only` outside these is empty |
| Matched full suite | detached tmux `pb-compute-12-suite-20261213` finished `2026-12-13T08:29:15Z`; base `28fdef104`: **147 failed, 5862 passed, 183 skipped, 25 errors**; tip `9e913126c`: **147 failed, 5889 passed, 183 skipped, 25 errors** (+27 integration tests).  Failure-and-error IDs: 172 base / 172 tip, **0 new / 0 missing** (`evidence/suite-compare.txt`).  Captures `suite-base.txt` sha256 `aa81b103…`, `suite-tip.txt` `60ab956b…`. |

## Independent review

- **First review** (`review-20261213-12-batch-integration` `50372c69a`, reviewer did not write the code): **CHANGES REQUIRED** on `7224e1b7c`.
  - B1 Local validator optional → units verified and batches closed without it.
  - B2 scientific failures froze at batch close (no receipt record).
  - B3 batch close ignored unresolved Local missingness.
  - B4 host charge sampled only after the child exited.
  - B5 `per_arm` unreachable because projected roots had `arm="default"`.
- **Delta** `0666adb91` closed B1–B5 plus N3 (naive timestamps), N4 (in-order closes), N5 (retry/non-Local receipts in the close hash), N6 (`LedgerError` catch), N7 (Local digest/caps validation), N8 (no fabricated child job ids).  Regression tests are in `r1/tests/test_batch_integration.py`.
- **Delta re-review** (`review-20261213-12-batch-integration` `f51aae9c0`): **CHANGES REQUIRED** on B6–B8 (above).  Residual non-blocking conditions: N1 remote occupancy asserts visibility rather than a memory figure; N2 Local's `_retry_allowed`/`_halt_after_receipt` are still Local unit 5; N9 driver-declared status vs process state; N10 CLI Local-manifest binding; N12 module location; N13 caller-supplied caps bypass cap derivation.
- **Delta-2 review** (fresh independent reviewer, branch `review-20261213-12-batch-integration-delta2` `05339b1c4`, checkout `/private/tmp/pb-compute-12-review-delta2`): **ACCEPTED WITH MINORS.**
  - B6, B7 and B8 are **closed**; the reviewer reproduced D4b (`verified`, sample 0.001 vs terminal 0.002), D8 (attempt 2, no freeze) and D11 (attempt 2, `attempt_receipts [1]`, batch close with two hashes).
  - D4c still freezes, but on `terminal charge cpu_hours 0.0 is below the host-observed lower bound 0.001`; the reviewer judged this **correct** under the lower-bound rule and did not relax the probe.  New probe X4 shows a short unit with a consistent terminal charge verifies; X5 shows no observation at all still freezes.
  - **N14 (new, non-blocking):** B7 synthesis is broader than the documented "no driver sidecar" case: a present-but-unprojectable sidecar is replaced by the synthesized no-child stop.  Recommendation: synthesize only when `status.local_receipt` is absent and freeze on a present-but-invalid sidecar, or carry the sidecar's declared children/resources into the stop.  Not required for this synthetic integration; do it before a live stage if the coordinator wants strict evidence preservation.

## Hashes

| Item | sha256 |
|---|---|
| Branch tip | `9e913126cfee5f8bd2e8b8af5c5d5b7ff00b5a6d` |
| Delta-2 review branch tip | `05339b1c4c9d453c27816ffa661302f86ff4764f` |
| `r1/batch/interop.py` | `86f11f2fdcb3896b0f3cf674c6b6a04514aeb93820f9a6ee810e23771b510ce9` |
| `r1/batch/charge.py` | `e1260e13a0445e744e1f6aa5df24523f9252dd35b710888cbaa54c54b4415d39` |
| `r1/batch/monitor.py` | `6791c5ff7ceff76dda1a3ac14cd9af8041b7fa6bf66afac7e5935e36987f6592` |
| `r1/batch/ledger.py` | `5cf278fa7bb12708a65c002cf86992bdf0510a2c8f64a888af9f9f2d43b95e72` |
| `r1/batch/receipts.py` | `a46f99ee962e6b9b54e47282d1adc94ea580bfdce36634fd95e6f4d617027bae` |
| `r1/batch/manifest.py` | `37f02fcdbac0bf1d203f04fd214e8bc086a6fce869d6e1a9bc3819938d28c3e6` |
| `r1/batch/adapter.py` | `a2952d4a4082f56915199bea1e27c34e16b837a6fb0641bae31d21806ee54e6c` |
| `r1/batch/gpu.py` | `e15165294fdb76d28964e2ab78275481c0647296a4a33658f049f4be2790908a` |
| `r1/batch/wrapper.py` | `1d0f6c8126969008030ed516660ea929fe536c982a0edb7e8949c4885a405b16` |
| `r1/tests/test_batch_integration.py` | `e1f3c406bdfdc13bf28bb2b5c530f5ca1299877ac16a4c3c6a6ce5865a8763a0` |
| `evidence/e2e-summary-9e913126c.json` | `b0dfea20d95294df94ce8ac49809776b2bab3fc60d43a2d55981d7384cd5c89c` |
| `evidence/batch-tests-289.txt` | `edd19633fa93a6f98c63e80c7dcecc449e7ecc427f3b6bf3a8717bdd4906cb50` |
| `evidence/code-sha256-9e913126c.json` | see the file; it hashes the 14 changed files at the tip |
| `evidence/suite-base.txt` | `aa81b10321fe097a510c5b512e42272be863cf1b121cc8d93c1091b396809ff1` |
| `evidence/suite-tip.txt` | `60ab956bf879d131907508a39e0a0183803d98e4941fc5b129c7a1254b3e3e6d` |
| `evidence/suite-compare.txt` | `70e1abf6ee4c842f4b8f541de67ebf2645eb1fbb3e0587a3190f35fc48fded23` |

## What happens next

1. **This round's closing check is clean.** The delta-2 review is ACCEPTED WITH MINORS and the matched full suite finished with **0 new / 0 missing** failure-and-error IDs (tip `9e913126c`, `evidence/suite-compare.txt`).  The branch is ready for the coordinator's tier-E review and merge as inert code; the coordinator decides whether N14 must be hardened before a live stage.
2. **Local `20261213-12` is still pending.** It must accept the schema additions, own the tested generator entry point, wire `validate_receipt` into the joint acceptance path, fix L1–L6 and move the module out of `r1/c3`. Compute's `interop.project_local_manifest` is the reference implementation, not an ownership transfer.
3. **No production enablement.** The first real use remains the D.3c engineering smoke only after its signature and a separate coordinator enablement line.
4. **Nothing is running on a remote host.** The local matched-suite tmux session `pb-compute-12-suite-20261213` finished at `2026-12-13T08:29:15Z`; no HTCondor/tmux host job, lease or scheduler intent was created this round.
