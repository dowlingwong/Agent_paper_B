# D.3c engineering-smoke package: combined tier-E review (2026-12-13)

**FINAL VERDICT: CHANGES REQUIRED.** There are two blocking items, both small and both about consistency between documents and code:

- **X1 (Local, code).** The driver cannot accept a note signed the way the draft says it will be signed.
- **X2 (Writer, draft text).** The draft promises 29 byte-identical pins, and the driver changes two of them.

Neither item is a safety defect in the smoke itself. After the fixes, the coordinator needs only a diff check of the two items. **No new worker recheck loop is needed.** Every other finding is a minor that does not block signature.

Classification: `ENGINEERING_ONLY` review. I read no label, test-partition, evaluation-value or credential file. I touched no host, lease, GPU, model server or remote machine. Everything I ran was local: pytest on synthetic fixtures, git and hashing.

## Inputs reviewed (all fetched from origin on 2026-12-13)

| Unit | Branch @ tip | Notes |
|---|---|---|
| Smoke driver (S2) | `local-20261212-d3c-s2-smoke-driver` @ `9fa56be7d4b95689790bacf5e1aba9b377b59c2e` (tree `94c9a766…`) | Base `33e4625f6`; Local report `7b0b45787` (`reports/20261212-d3c-s2-final-fix.md`); rechecks r1–r7 (r7 = `84b56eccf`) |
| Smoke authorization draft | `writer-20261212-03-d3c-smoke-review-fixes` @ `d9adc780192d0b75357ab302331e9f592ec4a2d1` | `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` SHA-256 `42927511a001016d4acd7fcebe3aac3fbd6908cb7a6560f856e1d88960255cc5` |
| Pre-declaration R2 | `local-20261212-d3c-b3-rebind` @ `8a1bf8ced1098e8bcc480a815be67ee62c6c712b` | Accepted as a draft by its independent R2 review; it is signed after the smoke |
| Final-fixture receipt (S3) | `local-20261212-d3c-s3-final-fixture` @ `982a1779bd50599fb3e0120563c7f978daab90a5` | Receipt candidate `181f1a8cc`, harness `100dd560` |
| Prior conditions | `bdcf0de7` (S1–S8, P1–P5), `529d7ff8` (bundle B1/B2) | PLAN §10 R1-D3C-SCOPE-Q1-Q8, R1-D3C-POLICIES, R1-CARD-SHARE, R1-NO-TIMEOUT |

## Blocking items

### X1: the driver refuses every note signed as the draft prescribes (owner: Local)

**What the draft says (§2).** The signed copy "changes only `approved`, `signed_by` and `signed_utc`". After that, the coordinator completes `launch_spec_sha256`, `independent_review_commit` and `launch_id_and_fresh_attempt_root` in a separate launch-binding addendum. Coordinator review S1 required exactly this.

**What the driver does instead:**

- `load_signed_note` (`r1/c3/d3c_smoke.py:357-359`) refuses a `<pin>` in any of these three fields.
- `validate_bindings` (`:868-870`) requires each of them to be equal in the note and in the addendum.
- The test at `r1/tests/test_d3c_smoke.py:420` asserts this refusal.

**Observed.** I took the draft bytes at `d9adc780`, applied only the three-field signature change, and called `load_signed_note`. Result: `SmokeStop: the signed note has an unresolved launch_spec_sha256`.

**Why the draft procedure cannot be changed to fit the driver.** Filling the three fields before the author signs does not work either:

- The launch spec binds `smoke_runtime_sha256`.
- The runtime binds `proposer_attestation_sha256`.
- `validate_bindings` requires that attestation's `observed_utc` to be no earlier than the note's `signed_utc` (`:876`), and no more than 24 h old at launch.

The attestation therefore has to be created after the signature, while its hash has to be inside the signed note. No honest timestamp satisfies both. In addition, every R1-CARD-SHARE retry gets a new attempt root and a new spec hash, so the author would have to sign again for each retry. That contradicts the draft's retry rule.

**Why this blocks.** The author would sign a note that can never launch. The only ways around that are a second signature or editing the signed note after signature.

**Fix.**

1. In the note, accept these three keys only as the literal `<pin>`. Optionally also accept a resolved value, which must then equal the addendum.
2. Take the values from the addendum. The addendum already binds `note_sha256`.
3. Keep the `signed_utc` lower bound on the attestation.
4. Add a regression test that loads the exact draft bytes after the three-field signature change and passes `validate_bindings`, with an attestation dated after `signed_utc`.

### X2: the draft's "29 pins byte-identical" condition is false for the driver (owner: Writer; or Local)

**What the draft says (§2).** The launch commit must "carry all 29 pinned files byte-identical to `8d7b1a3e` and add only the … smoke driver and final fixture units".

**What I found.** I recomputed all 33 pre-declaration pins. All 29 paper pins match at `8d7b1a3e`, at `origin/main` and at the S3 tip. The 4 harness pins match at `100dd560`. At the driver tip, however, two pinned files differ:

| File | Pinned hash | Hash at `9fa56be7d` | What changed |
|---|---|---|---|
| `r1/c3/d3c_runner.py` | `6cdd7e86…` | `e71b294856151965b3049bd7af8be1b5be539cf46c141a1f349296d07cdcc375` | Additive, default-preserving keyword arguments `tree_copier`, `max_infra_reruns` and `stop_on_record` |
| `r1/tests/fixtures/d3c_fixed_smoke/SHA256SUMS` | `bcc3a240…` | `8b1840a50d0dc738083bc0660bf2da7f0b9c70efb9af0fd20d5c0d137329fd2d` | Adds `e1_record.json` (`f9948ba0…`) |

The driver needs the runner change, so any launch commit has to carry it. I reviewed that diff. With the defaults, behaviour is unchanged: `T.copy_tree`, no `max_infra_reruns` forwarded, no stop hook.

**Why this blocks.** Compute's check before the lease, as the draft wrote it, would fail. Alternatively, the author would sign a condition that the launch violates.

**Fix (Writer, preferred).** Restate the condition as:

- 27 pins byte-identical to `8d7b1a3e`;
- `d3c_runner.py` re-pinned to `e71b2948…` and `SHA256SUMS` re-pinned to `8b1840a5…`;
- new files `r1/c3/d3c_smoke.py` `3d90057326d30f551b0e84f1981ed83a3c472f58afd0f92ba11cfe595d6afaa0` and `r1/c3/d3c_control.py` `9fe873d44b29f75ee8bd0f5c97d6a002051d6f7c606523d8e72f744d2ee827f3`, at driver `9fa56be7d`.

Also state the fixture-manifest hash for the launch.

**Alternative (Local).** Move the three hooks into `d3c_smoke.py`, and keep `e1_record.json` out of the pinned `SHA256SUMS`.

## Checks requested by the coordinator

1. **Pins.**
   - Harness `100dd560` has tree `43d9078b…`.
   - Main `8d7b1a3e` has tree `671e3c26…`.
   - The following match: spec `7db7efe3…`, `DEPLOYMENT_PINS` `8f507a54…`, `a1_a2_constants` `6cb2199b…`, the arms-frozen record `4818c70b…`, and the A3 `0f54e1ae…` / `dcc60720…` and T1 receipt `aa65bceb…` hashes as listed in the arms-frozen record.
   - Every 40-hex commit cited in the draft resolves. The three harness review commits are on GitHub harness branches `review-20261211-d3c-c1-r4`, `-c2` and `-c3`.
   - The only mismatch is X2.
   - The S3 receipt binds candidate `181f1a8cc`. The driver requires the launch commit and tree, so the receipt must be regenerated. I did this at a simulated merge of driver and S3 (detached, scratch only): `tools/d3c_final_fixture_receipt.py` gave PASS with 2 passed, 0 skipped, 11 and 6 worker runs.
2. **Signed policies.**
   - `counted_in_w`: C7 `_account_campaign` reconciles the baseline inside W.
   - `per_call`: verify pairs are checked against `spec.verify_seeds(seed, step)`. A0 cannot verify.
   - W = 20 and 80 calls per campaign; 160 runs and 640 calls in aggregate.
   - Seeds 79001/79002; Fashion-MNIST only; arms A0, A2, A3, A5; history memory; thinking off; temperature 0.2.
3. **Engineering-only.**
   - The driver accepts only stage `d3c_smoke`. The note must read `ENGINEERING_ONLY`.
   - C7 refuses smoke seeds. The driver validates a copy that uses a production seed, without writing anything.
   - Each attempt root is fresh, exact and bound by the addendum, and it is never resumed.
   - Note and addendum must sit outside the checkout. Protected test, eval and label paths are refused.
   - Nothing writes a production declaration.
4. **Device isolation (S5) and R1-CARD-SHARE.**
   - Admission before and after the sidecar starts, and at the end of each campaign, uses `max_foreign_processes = 0` and refuses a foreign process with unknown memory.
   - Placement checks free memory against worker reserve + sidecar peak + headroom, and checks that the UUIDs agree.
   - A co-tenancy monitor runs during each worker run. A timeout or OOM with a foreign process present becomes an infrastructure loss and STOPs the attempt.
   - The own sidecar counts as an own PID, which matches the S5 reading.
   - CPU set excludes 8–11; cgroup `memory.max` equals the limit; swap is 0.
5. **Charges and STOP rules.**
   - Every campaign's ledger and accounting are sealed. Timing intervals for forecast, worker and proposer are recorded, as are lease seconds and A5 forecast/fallback counts reconciled with the ledger.
   - STOP fires on: more than 1 % fallbacks, zero A5 forecasts, a forecast overlapping a worker run, any infrastructure failure, a shared-card loss, or a cleanup failure.
   - A PASS is invalidated on a late failure.
6. **Real-worker gate (the D.3b PATH lesson).**
   - Each of the 8 campaigns charges its own baseline. Harness `campaign_v2_diff.py:889-899` STOPs when the baseline has no `ok` run.
   - `ok` requires a finite validation metric and reaching the 9,380-step budget (`outcome.classify_run`), so a run that fails in under 1 s cannot pass. A launch error or kill is an infrastructure failure, and `max_infra_reruns=0` turns it into an attempt STOP.
   - The driver also requires the executed-run count to equal the charged `worker_runs`, and at least 1 per campaign.
   - The first campaign's baseline is therefore a real canary on the production path, at a cost of one run. I do not require a separate pre-launch canary. M1 makes the check explicit.
7. **Tests.** See the next section.

**Pre-campaign STOP residual (from the Local report).** Accepted. An attempt that STOPs before any campaign completes carries no evidence. The retry's hardware is attested live by the new attempt.

## Tests (macOS, Python 3.11.5, fresh TMPDIR, `COPYFILE_DISABLE=1`, no bytecode)

| Lane | Harness | Result |
|---|---|---|
| `test_d3c_smoke.py`, `test_d3c_smoke_harness.py`, `test_d3c_runner.py` | `100dd560` | **59 passed, 1 skipped**: the Linux-only `/proc` test |
| `test_d3c_fixed_smoke_fixture.py` (static lane) | `0af0a49c` | **5 passed, 0 skipped** |
| `test_d3c_per_call_integration.py` (launch lane) | `100dd560` | **1 passed, 0 skipped** |
| All `r1/tests/test_d3c_*.py` | `100dd560` | **196 passed, 3 skipped**: 2 expected fixture-lane skips plus the Linux-only test |
| `test_d3c_final_fixture_receipt.py`, at a simulated driver+S3 merge | `100dd560` | **2 passed, 0 skipped** |

I did not run the matched full suite. The driver requires its `base_commit` to equal the note's `paper_commit` (`8d7b1a3e`). Local's comparison used base `33e4625f6`, so the suite must be rerun at launch against `8d7b1a3e` (M9).

## Minors (none blocks signature)

- **M1 (Local).** In `validate_smoke_campaign`, explicitly require the baseline entry to have `decision == "baseline"` and an `ok` outcome. Record per-campaign counts of ok, divergent and infrastructure runs, and the minimum worker duration, in the summary.
- **M2 (Local).** The stub fault check uses a uniform `_FallbackPrior`. `_fault_forecaster` builds the A1 prior but never uses it. Use the pinned A1 prior, so that the receipt shows the bound fallback.
- **M3 (Local).**
  - Add `classification: ENGINEERING_ONLY` and `evidence_authority: false` to the summary and the STOP record.
  - Refuse an `out_root` inside the paper checkout, the harness or the node tree.
- **M4 (Writer).** §3 says "wait for a busy card". In the driver, the lease is non-blocking and a failed admission STOPs the attempt. Reword: the operator waits before starting, and a busy card at admission STOPs the attempt.
- **M5 (Writer).** Disclose the driver's retry and snapshot behaviour:
  - `max_infra_reruns=0`: any infrastructure loss STOPs the whole attempt. The retry is a fresh eight-campaign attempt with a prior-attempts receipt. In-campaign reissue accounting is exercised only by the fixtures.
  - The 600 s LLM transport timeout leads only to an infrastructure STOP and never to an outcome (R1-NO-TIMEOUT).
  - Snapshots use the code-only copier under the bound snapshot policy.
- **M6 (Writer).**
  - Give the `signed_utc` format as `YYYY-MM-DDTHH:MM:SSZ`.
  - Replace the "Pending" driver and final-fixture rows with `9fa56be7d` and `982a1779b`, plus this review.
  - Say that the launch fixture receipt is regenerated at the launch commit.
- **M7 (Writer).** Define the launch commit's allowed delta from `8d7b1a3e`: the driver and S3 units, plus published main commits that touch neither the D.3c import closure nor any pin, such as the G.5 `release*.py` commits. `r1/c3/release*.py` are not imported by any D.3c module.
- **M8 (Compute).** The 6.2 GPU-h reporting threshold is tracked outside the driver. The driver times only the worker-card lease; the TASL-7 proposer lease is attested but not timed. Log both cards across all attempts.
- **M9 (Coordinator).** At launch, rerun the matched full suite with base `8d7b1a3e` and tip = the launch commit. The receipt `command` must literally be `python -m pytest …`.
- **M10 (Local, pre-declaration).** When the pre-declaration is rebound after the smoke, re-pin `d3c_runner.py` and `SHA256SUMS` and add the driver pins.
- **Carried r7 residuals (accepted):**
  - per-call provider rows are filtered rather than rejected;
  - duplicate or unknown JSON keys are accepted;
  - the port check runs only before start;
  - `stop()` signals only the direct child, mitigated by `PR_SET_PDEATHSIG`;
  - proposer intervals time the transport only;
  - matched-suite environment fields are not checked for meaning.

## The seven worker rechecks: blocking versus polish

**Genuinely blocking, and correctly fixed:**

| Round | Items |
|---|---|
| r1 | B1 (worker resources not bound); B3 (namespace and suite gates skipped); B4 (no real A5 fixture POST); B5 (PASS survives an infrastructure or cleanup failure); B6 (data copied or hashed into snapshots); M2 (no co-tenancy monitoring); M3 (shallow campaign checks); M4 (zero A5 forecasts fail open) |
| r2 | R1 (valid smoke verify blocks rejected); R3 (PASS beside STOP); R4 (data snapshots) |
| r3 | N1 (infrastructure failures could PASS); N2 (cgroup bytes compared with MiB); N7 (unknown sidecar memory failed open) |
| r6 N1 / r7 R1 | Feasibility defects that the driver's own receipt schema had introduced |

**Polish or hardening (receipt-of-receipt validation):**

- r2: R5, R10
- r3: N3–N6, N8, N9
- r5: R1–R3
- r6: N2, N3
- r7: R2–R4

The per-unit loop never caught X1 or X2. Both only show when the driver is read next to the draft.

## Pins the author would sign (after X1 and X2)

- **Draft:** `D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` at its post-X2 SHA-256. The current `42927511…` must not be signed.
- **Paper commit:** `paper_commit: 8d7b1a3ebfb9b378a9dc4f162754dc1f9419c9e4` (tree `671e3c268189aa21bb50940ccde5af531eafadc5`).
- **Harness commit:** `harness_commit: 100dd560a3819853aebe2d366eca581e0bd3014a` (tree `43d9078b2fa514efc3c1a982073d196cffd855aa`).
- **Code pins:** 27 pins unchanged. `d3c_runner.py` `e71b2948…` and `SHA256SUMS` `8b1840a5…`. Driver `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`: `d3c_smoke.py` `3d900573…` and `d3c_control.py` `9fe873d4…`. Final-fixture unit `982a1779bd50599fb3e0120563c7f978daab90a5`.
- **Policies:** `baseline_policy: counted_in_w`; `verify_seed_policy: per_call`.
- **Seeds:** 79001 and 79002; verify seeds 79201–79520.
- **Roster:** A0, A2, A3 and A5; 8 campaigns; W = 20; ≤ 80 calls per campaign.
- **Placement:** Q6(a) on TASL-2 with TASL-7 as proposer; `max_foreign_processes = 0`.
- **GPU-h:** 6.2 held GPU-h, a reporting threshold only.
- **Reference digests:**

  | Item | SHA-256 |
  |---|---|
  | Smoke specification | `7db7efe3…` |
  | `DEPLOYMENT_PINS` | `8f507a54…` |
  | A5 composite | `a27ed3f1…` |
  | Arms-frozen record | `4818c70b…` |
  | A1/A2 constants | `6cb2199b…` |
  | A3 checkpoint | `0f54e1ae…` |
  | A3 calibration | `dcc60720…` |
  | T1 release receipt | `aa65bceb…` |
  | Seed-namespace PASS record | `ca8bdb13…` |

- **Coordinator-completable by addendum only:**
  - `launch_spec_sha256`, `independent_review_commit` and `launch_id_and_fresh_attempt_root`;
  - the regenerated final-fixture receipt, the matched-suite receipt and the prior-attempts receipt;
  - the snapshot policy;
  - the A5 serving image and host/runtime pins;
  - the launch paper commit.

FINAL VERDICT: CHANGES REQUIRED (X1 Local, X2 Writer; minors M1–M10 non-blocking) @ driver `9fa56be7d4b95689790bacf5e1aba9b377b59c2e`, draft `d9adc780192d0b75357ab302331e9f592ec4a2d1`

---

## Diff check of the X1 and X2 deliveries (2026-12-13)

**Result: X2 closed. X1 closed. M1, M3 and M4–M7 closed. The M2 change introduced one new blocking defect, X3 (owner: Local).** I did not create the coordinator branch that fills the driver slot, because the driver hash it would pin is broken.

**X1 delivery: `local-20261213-08-d3c-x1-driver-signature` @ `31d574636d58b815de6787d6174a93a0d761a32e`.**

- **Scope.** The diff from `9fa56be7d` touches only `d3c_smoke.py`, `test_d3c_smoke.py`, one signed-note fixture and evidence/review documents. Every change in it is X1, M1, M2 or M3.
- **The regression really uses the draft.** The fixture is the real draft at `d9adc780` with only the three signature fields changed.
- **The current draft also loads.** I applied the same three-field change to the X2 draft (`56ccbbe5…`) and loaded it with `load_signed_note`: it is accepted, and the three launch fields are returned as `<pin>`.
- **Tests (harness `100dd560`):**
  - focused lane: 65 passed, 1 skipped;
  - all `test_d3c_*`: 202 passed, 3 skipped.

**X3, new blocking defect (Local).** The M2 change makes `_fault_forecaster` return `lambda _prior: forecast_online(deployment, A1_prior, online)`.

- `forecast_online` refuses any prior that is not a `D3SidecarPrior` named A5 and bound to the deployment (`d3c_sidecar.py:240`).
- I ran it: `exercise_sidecar_faults(dep, lambda _p: forecast_online(dep, a1, None))` raises `D3CSidecarError: D.3c A5 prior is not bound to this deployment`.
- Consequence: on the live path every smoke STOPs at fault injection, before the lease is taken. This fails closed, but nothing can launch.
- The new test does not catch it, because it monkeypatches `forecast_online`.
- **Fix:**
  1. Keep `lambda prior: forecast_online(deployment, prior, online)`.
  2. Pass the A1 prior into `exercise_sidecar_faults` as the `D3SidecarPrior` fallback, in place of `_FallbackPrior()`.
  3. Add a test that uses the real `forecast_online` against the stub.

  After the fix, `d3c_smoke.py` gets a new hash, which goes into the draft's driver slot.

**X2 delivery: `writer-20261213-02-d3c-smoke-draft-x2` @ `ca52f5b18f29a42774ddd70339af269a940f9733`, draft SHA-256 `56ccbbe572bf828f2d52e47b543a8bff6c1853768ef89edc4ba186c717c76031`.**

- **Pins.** At `31d57463`, 27 of the 29 pins are unchanged. `d3c_runner.py` `e71b2948…`, `SHA256SUMS` `8b1840a5…`, `e1_record.json` `f9948ba0…` and `d3c_control.py` `9fe873d4…` all match the draft.
- **Signature procedure.** Draft and driver now agree: the author changes only the three signature fields, and the coordinator supplies the rest in the addendum.
- **M4–M7** are present.
