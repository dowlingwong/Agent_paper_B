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

---

## Launch-commit acceptance (2026-12-13)

**Verdict: ACCEPT `coord-20261213-d3c-launch-r2` @ `e277cf48dbfa0ea811329f457e19ee3ff13c19b7` (tree `6126764e5e650c7cba17ffc1589fc5f2bfd16075`) as the D.3c smoke launch paper commit**, under the launch-commit rule of the signed note.

### Composition

- **Merges.** `e277cf48` is main `80431e48` plus two merges: X3 `3388f7471` and S3 `982a1779b`.
- **Delta from the previously checked candidate.** I first checked `5060e41b`, built on main `9ba9d52de` with the same two merges. `git diff 5060e41b e277cf48` touches only four documentation files: `docs/r1/PLAN.md`, `coordinator.md`, `canon/README.md` and `canon/agents/coordinator/SOUL.md` (21 insertions, 2 deletions).
  - None of the four is a Python file, a pinned file or a file in the D.3c import closure.
  - Every check below therefore carries over from `5060e41b`.
- **R1-COORDINATOR-EXPERIMENT-AUTHORITY** does not change this smoke, which the author signed directly.

### Checks

**1. Launch-commit rule.**
- **Pins.**
  - 27 of the 29 research pins are byte-identical to `8d7b1a3e`.
  - The five replaced or added pins match the signed draft: `d3c_runner.py` `e71b2948…`, `SHA256SUMS` `8b1840a5…`, `e1_record.json` `f9948ba0…`, `d3c_control.py` `9fe873d4…` and `d3c_smoke.py` `d44cb10f…`.
  - The 4 harness pins match at `100dd560` (tree `43d9078b…`).
- **Main changes since `8d7b1a3e`.** I walked the full static import closure of the D.3c modules, function-local imports included (92 files).
  - The only main-changed files inside it are `r1/c3/release.py` and `release_prerequisites.py`.
  - These are reachable only through lazy imports inside non-smoke functions, for example `offline_eval.guard_raw_label_path` and `audit`.
  - The signed note names them as qualifying: "The unrelated G.5 `r1/c3/release*.py` changes qualify".
  - I checked at runtime that importing `r1.c3.d3c_smoke` and running the full synthetic smoke suite loads no `r1.c3.release*`, `r1.batch*`, `r1.c3.batch` or `r1.c3.d3_gate_output` module.
  - `r1/batch/*`, `r1/c3/batch.py` and `r1/c3/d3_gate_output.py` are outside the closure.
  - **This corrects M7.** release*.py is reachable through lazy imports, but it is never loaded on the smoke path.

**2. Signed note.**
- I copied `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md` (SHA-256 `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`) outside the checkout.
- It differs from the `62a9431d` draft only in `approved`, `signed_by` and `signed_utc` (`2026-12-13T11:06:17Z`).
- `load_signed_note` at the launch commit accepts it. The three launch fields read `<pin>`.
- **Minor.** The note is also committed on main, so a copy sits inside the launch tree. The driver reads only the path it is given and refuses a path inside the checkout. Compute must therefore pass the outside copy. The bytes are identical.

**3. Tests.** All runs used harness `100dd560`, from a fresh GitHub clone at `~/.paperb-coordinator/rev-harness-100dd560`. The earlier Local scratch harness checkouts had been removed by someone else.

| Lane | Result |
|---|---|
| Focused: `test_d3c_smoke.py`, `test_d3c_smoke_harness.py`, `test_d3c_runner.py` | **65 passed, 1 skipped** (Linux-only test) |
| All `r1/tests/test_d3c_*.py` | **204 passed, 3 skipped** (2 expected fixture-lane skips plus the Linux-only test) |

**4. Matched full `r1/tests`.**
- Setup:
  - serial runs, a fresh TMPDIR for each lane;
  - `COPYFILE_DISABLE=1` and one-thread BLAS;
  - `AR_HARNESS_ROOT` = harness9b `9bb41680`, the same for both lanes;
  - `--continue-on-collection-errors`.
- Results:

  | Lane | Failed | Passed | Skipped | Errors |
  |---|---|---|---|---|
  | Base main `9ba9d52de` | 80 | 5,934 | 180 | 27 |
  | Tip `5060e41b` | 80 | 5,974 | 183 | 27 |

- **FAILED/ERROR IDs: 107 = 107, with 0 new and 0 missing.**
- **Note.** The driver's matched-suite receipt contract requires `base_commit` = the note's `paper_commit` = `8d7b1a3e`, and `tip_commit` = the launch commit. Compute's M9 receipt must therefore be produced with base `8d7b1a3e` and tip `e277cf48`. The comparison above answers the coordinator's question, but it is not that receipt.

### 5. What the launch-binding addendum must contain

The addendum is the last fenced JSON block of a Markdown file kept outside the checkout. It must have **exactly** these keys, with schema `r1_d3c_launch_binding/v1`:

- **`note_sha256`:** `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440`.
- **`launch_spec_sha256`:** the SHA-256 of the `r1_d3c_launch/v1` launch spec. The spec has:
  - stage `d3c_smoke`;
  - `paper_commit` = `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`;
  - `harness_commit` = `100dd560…`;
  - `counted_in_w` / `per_call`;
  - pins `a2_constants`, `a3_model`, `a5_model`, `analysis`, `arms_frozen_record`, `dataset`, `sidecar`, `start_code` and `worker_runtime`;
  - in `notes`: `smoke_runtime_sha256`, `independent_review_commit` and `launch_id_and_fresh_attempt_root`.
- **`independent_review_commit`:** the commit that records this section on `review-20261213-d3c-combined-claude`. It must equal `spec.notes`.
- **`launch_id_and_fresh_attempt_root`:** `"<launch_id>:<resolved absolute out_root>"`.
  - The root must not exist yet.
  - It must lie outside the paper checkout, the harness and the node tree.
  - It must equal `spec.notes`.
- **`driver_sha256`:** `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4`.
- **`final_fixture_receipt_path` and `final_fixture_receipt_sha256`:**
  - Compute regenerates the receipt with `tools/d3c_final_fixture_receipt.py` at `e277cf48`, tree `6126764e…`, on harness `100dd560`.
  - The receipt must be PASS, with 0 skips.
- **`matched_suite_receipt_path` and `matched_suite_receipt_sha256`:** the M9 receipt.
  - Schema `d3c_s2_matched_full_suite/v1`.
  - Base `8d7b1a3e`, tip `e277cf48`.
  - Exact command: `python -m pytest -q -p no:cacheprovider -rfE --continue-on-collection-errors r1/tests`.
  - Five `focused_checks` evidence files: `fixture`, `feature_bytes`, `noise_floor_import_closure`, `t0_loop_identity` and `audit_readiness`.
  - The `fixture` evidence has two lanes:

    | Lane | Harness | Expected | Log |
    |---|---|---|---|
    | static | `0af0a49c` | 5 passed | path and SHA-256 recorded |
    | launch | `100dd560` | 1 passed | path and SHA-256 recorded |

- **`prior_attempts_path` and `prior_attempts_sha256`:** for attempt 1, `{"schema":"d3c_prior_attempts/v1","current_attempt":1,"attempts":[]}`.
- **`paper_file_pins_sha256`:** the canonical hash of the runtime `paper_file_pins` map. The map must include `d3c_smoke.py`, `d3c_control.py` and `d3c_runner.py`.
- **`harness_file_pins_sha256`:** the canonical hash of the runtime `harness_file_pins` map. The map must include `campaign_v2_diff.py`.
- **`snapshot_policy_path` and `snapshot_policy_sha256`:** a `d3c_snapshot_policy/v1` file with:
  - `code_only_snapshot`, `data_symlink` and `external_symlinks` all `true`;
  - `dataset_manifest_sha256` = `spec.pins.dataset`;
  - a 40-hex `approved_review_commit`.

**Host and runtime pins.** These live in the runtime JSON (`d3c_smoke_runtime/v1`), whose hash is `spec.notes.smoke_runtime_sha256`:
- worker host, GPU UUID and model;
- CPU list without CPUs 8–11;
- `worker_memory_limit` equal to cgroup `memory.max`, with swap 0;
- `lease_paths`, including the placement lease;
- Q6(a) placement request;
- sidecar URL, command and runtime;
- `interpreter`;
- `own_pids`, with `worker_pids` empty;
- the A3 and A5 artifact paths;
- proposer identity, and a TASL-7 attestation that has a different GPU, is dated after `2026-12-13T11:06:17Z` and is no more than 24 h old at launch;
- the run-budget basis;
- the fixed E1 fixture path and SHA-256.

---

## Health adapter and Compute launch pin map (2026-12-13, evening)

### 1. Local health adapter: **ACCEPT**

**What was reviewed.**
- Branch `local-20261213-22-d3c-health-adapter` @ `7492984277ddccee75229339d6c8bce87bbf59f1`.
- `tools/d3c_health_adapter.py`, SHA-256 `02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d` (recomputed).
- Worker review: `1a1232d4c` (ACCEPTED). Local report: `443918402`.

**`/health` behaviour.**
- It is computed live on every request. Nothing is cached or hard-coded.
- Each request checks all of the following:
  - the `/proc/<pid>/exe` basename is `llama-server`;
  - the PID in `stat` matches;
  - there is exactly one IPv4 listener on `127.0.0.1` or `0.0.0.0` port 8095, and that socket inode is among the server's file descriptors;
  - the server holds an exclusive whole-file `FLOCK WRITE` on the lease file, with device and inode matching the lease path;
  - `nvidia-smi` reports exactly one GPU UUID for the PID;
  - upstream `/health` returns `200` with `{"status":"ok"}`, framed unambiguously, with no duplicate keys and at most 64 KiB.
- The identity tuple is captured before and after the upstream call and must be unchanged.
- Any failure returns `503`.

**`/v1/*` relay.** Requests go only to `127.0.0.1:8095`. Entity bytes are relayed exactly. Chunked and streaming bodies are preserved, and only hop-by-hop headers are reframed. Paths outside `/v1` get `404`.

**Tests.** Harness `100dd560`, fresh clone:
- `test_d3c_health_adapter.py` together with `test_d3c_smoke.py`: **64 passed, 1 skipped** (Linux-only test).
- The test exercises the real `d3c_smoke._validate_live_proposer` through the adapter, with no mocking of the driver. A matching attestation is accepted. A changed PID, GPU or lease is rejected with "health identity differs".

**Where the adapter's pin goes.**
- The driver's `proposer_identity` schema has exactly eight keys, so an adapter key cannot go there. `server_build_sha256` stays the digest of the llama-server binary.
- `base_url` in the identity, the attestation and `runtime.proposer` must be the adapter's `/v1` URL. That is the network endpoint the note binds.
- Bind the adapter as an extra runtime-JSON key. `validate_runtime_files` checks required keys only, so extra keys are allowed. Suggested key: `proposer_adapter: {path, sha256 02e74522…, commit 7492984, argv}`. Also bind the full llama-server argv, which covers the note's "flags".
- The chain runtime hash → `spec.notes.smoke_runtime_sha256` → addendum `launch_spec_sha256` then binds both.
- **Compute must rehash the adapter file before attestation and again before launch.** This check is procedural; the driver does not verify it.
- This is consistent with the signed note's "proposer file/server/flags/schema and network endpoint". No change is needed to the note or the driver.

### 2. Compute pin map proposal (`0e8536d31`): **REJECT as proposed — three blockers.** Every proposed value that I could check is correct.

**Values I recomputed or verified:**

| Item | Value | How verified |
|---|---|---|
| `a3_model` | `a5ca8500…` | `sha256(ckpt‖calib)` matches the `learned.py:197` construction |
| `start_code` | `f2823aaf…` | `_node_code_manifest` on the fresh `100dd560` node: 17 files |
| `timeout_basis` | `7ff3c95b…` | file hash at the launch commit; FMNIST `slowest_census_seconds` 40.795 → 3× = 122.385 s, which matches the G.1b note |
| `dataset` | `24cb3448…` | the G.1b census-erratum value |

The `analysis`, `a2_constants`, `a5_model` and `arms_frozen_record` pins equal the signed values. The placement terms sum to 19,600 ≤ 24,564 MiB.

**Blockers:**

- **P-1 `sidecar_command` (Local + Compute).** No reviewed D.3c A5 launcher exists.
  - `serve.py --torch` uses `TorchLoraLoader`.
  - `learned.serve_a5` accepts only a D.3b stage-b manifest.
  - **Fix.** Write a small reviewed launcher outside the launch tree that:
    - runs `bind_d3c_a5(...)` → `d3c_sidecar.serve(...)` → `start` on a loopback port;
    - exits with rc 0 on SIGINT;
    - requires `CUDA_VISIBLE_DEVICES` to be the TASL-2 UUID;
    - sets `PYTHONPATH` to the launch checkout.

    Set `sidecar_runtime_path` to that launcher file and `pins.sidecar` to its SHA-256, so the driver checks the launcher's hash. The note leaves the serving runtime pin to be completed.
- **P-2 worker interpreter (Compute).**
  - The run budget of 122.385 s, the node spec and the census all come from the G.1b FMNIST environment `torch312` on TASL-2. `trackp-gpu` is needed only by the driver, for A3/`lightgbm` and A5.
  - **Fix.** Set `interpreter` and the `worker_runtime` record to the G.1b `torch312` environment. Run the driver itself under `trackp-gpu`, or show that `trackp-gpu` runs the FMNIST worker the same way.
- **P-3 host name (Compute).**
  - `LocalHostProbe` records `socket.gethostname()`.
  - C8 `admit` refuses unless `request.host == host` (`d3c_placement.py:223`).
  - **Fix.** `worker.host` and `placement.host` must be the literal output of `socket.gethostname()` on TASL-2. Check this before publishing. If it is not `TASL-2`, the name-based guard for CPUs 8–11 will not fire, but the proposed CPU list already excludes them.

**Still to complete before the runtime and the launch spec are hashed:**

- **Launch-spec node fields.** `node_spec_path` and `node_spec_sha256` must name the isolated FMNIST spec: `isolation` not null, `val_accuracy`, a 9,380-step budget. Also `gpu_models` exactly as `nvidia-smi` prints it, and `metric_directions`.
- **Node directory.** Stage `node_dir` with `data` as an external symlink.
- **Worker cgroup.** `worker_cgroup_parent` must be a delegated cgroup v2 subtree used only by worker runs: `-p Delegate=yes`, `memory.max` = `8G`, `memory.swap.max` = 0. The driver and the A5 sidecar must not run inside that 8 GiB limit.
- **Process lists.** `own_pids`; `worker_pids` = `[]`; `unisolated_reason`.
- **Proposer block.** The adapter `base_url`, `gemma4_31b`, `max_tokens`, temperature 0.2, `cache_prompt` false. The identity has `context_tokens` 32768 and `thinking` false; both match the llama-server argv.
- **Fixture.** `fixture_e1_record` path and hash (`f9948ba0…`).
- **File-pin maps.** `paper_file_pins` must include `d3c_smoke`, `d3c_control` and `d3c_runner`. `harness_file_pins` must include `campaign_v2_diff`.
- **Placement figures.** `required_worker_mib` = 8192 is a conservative bound taken from the cgroup, not a measured GPU peak. `required_sidecar_mib` = 9360 is the measured peak from Ada in D.3b. Both are acceptable for the engineering smoke if disclosed. The TASL-2 peak is recorded at first admission.

---

## P-1 A5 sidecar launcher (2026-12-13, late)

**Verdict: ACCEPT** `local-20261213-23-sidecar-launcher` @ `1aa56d377973e7e456f94a04ec83e626c36cbb06`. File: `tools/d3c_sidecar_launcher.py`, SHA-256 `ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857` (recomputed). Worker review: `e2b6cf986` (ACCEPTED).

**Tests.** Harness `100dd560`: `test_d3c_sidecar_launcher.py`, `test_d3c_sidecar.py` and `test_d3c_placement.py` give **64 passed**.

### What the launcher checks before it serves

**Interpreter flags.** It requires `-I -B`. Its own `sys.orig_argv` must equal `runtime.sidecar_command` exactly.

**Launch spec, runtime and its own file.**
- The launch spec must be `d3c_smoke` at `e277cf48`, with harness `100dd560`.
- The runtime must hash to `spec.notes.smoke_runtime_sha256`.
- `sidecar_runtime_path` must be the launcher's own file, and its bytes must equal `pins.sidecar`. These are the same pins the driver checks at `e277cf48`.

**Deployment pins.**
- `DEPLOYMENT_PINS` must hash to `8f507a54`.
- All five code pins in it must match the paper checkout, `serve.py` `70062c60…` included.
- The arms-frozen record and the host configuration `bb0c7251` must match.
- `pins.a5_model` = composite digest = `placement.deployment_digest`.
- `bind_d3c_a5` must yield the pinned digest. That covers the base model `1001bb4d`, the frozen checkpoint and the temperature.

**Checkouts.** The paper and harness checkouts must be clean and at their exact commits.

**Placement (Q6(a)).**
- `CUDA_VISIBLE_DEVICES` = the TASL-2 UUID.
- `host` = `socket.gethostname()`. This also enforces P-3.
- `max_foreign_processes` = 0, and the card has no compute process at all.
- Free memory ≥ worker + sidecar + headroom.
- The parent driver holds the exclusive flock on `gpu0.lock`; this is checked in the parent's fdinfo.

**Ownership and record.**
- A fresh 64-hex owner token.
- A free loopback port equal to `sidecar_url`.
- An exclusive intent record (`d3c_sidecar_intent/v1`) holding PID, parent, GPU, the command and the admission figures.

**Service lifecycle.** It runs `d3c_sidecar.serve` and then checks `/health`. If the parent or the listener is lost, it exits with an error. SIGINT stops it cleanly with exit code 0, which is what `ProcessSidecar.stop` requires. The CUDA context belongs to the launcher's own PID, which is the PID the driver's `LocalHostProbe` looks for.

### Values Compute binds

| Field | Value |
|---|---|
| `pins.sidecar` | `ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857` |
| `sidecar_runtime_path` | `/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/d3c_sidecar_launcher.py`: a byte copy of the file at `1aa56d377`, rehashed on the host |
| `sidecar_command` | the Local argument vector (trackp-gpu `python3 -I -B <launcher> --launch --runtime --paper --record --owner --port`) |
| `sidecar_env` | `{"CUDA_VISIBLE_DEVICES": "GPU-4d623e76-7587-ee15-a633-46f60d220d94"}` |
| `sidecar_url` | `http://127.0.0.1:<port>` |

### Post-load admission risk: confirmed, and a launch blocker under the current pin map

**Why it fails.**
- After `sidecar.start()`, and again before and after each campaign, the driver calls `_admissions` with the sidecar resident (`d3c_smoke.py` around lines 1986–1991, and `_run_campaigns`).
- C8 `_evaluate` still requires `memory_free_mib ≥ worker + sidecar + headroom`. It does not credit the sidecar's own resident memory.
- With Compute's `8192 + 9360 + 2048 = 19,600` and the sidecar resident at about 9,360 MiB, free memory is about `24,564 − 394 − 9,360 ≈ 14,810` MiB. The first post-load admission fails every time, and the attempt stops before any campaign.

**What Compute must do before staging.**

1. **Use a measured worker reserve.** Replace `required_worker_mib = 8192` with the *measured* FMNIST worker GPU peak on TASL-2. The signed note §3 asks for "the measured worker reserve", so a cgroup bound does not qualify. Take it from existing G.1b or census TASL-2 records if they logged GPU memory. Otherwise it needs a separately authorized non-evidence measurement.
2. **Check feasibility on paper.** Confirm that `24,564 − idle_used − sidecar_resident ≥ worker + sidecar_peak + headroom`. With a sidecar of 9,360 MiB and headroom of 2,048 MiB, this means the worker must need at most about 3,400 MiB. Record the arithmetic in the launch card.
3. **If it does not fit, do not launch under Q6(a).** There are two compliant routes:
   - the note's Q6(d) addendum (fixed alternate A5 card, its free-memory receipt and revised GPU-hour figures; coordinator publishes it after tier-E); or
   - a ruling to credit the sidecar's own resident memory in the post-load admission.

   The second route is a C8/driver code change and needs a new launch commit. It also touches the signed placement rule, so it goes to the author.
4. **Do not shrink the margins to fit.** Do not lower `headroom_mib` or `required_sidecar_mib` to make the numbers work.

Launching only to watch it fail is allowed: the note says to seal a failed co-resident fit. It would, however, spend a staging session for nothing.

---

## Pin map r3: diff-only recheck (Compute `9bfcaa1ff`, worker peak `85ab1b0a3`)

**Verdict: ACCEPT, with one mandatory correction before the runtime is hashed.**

### Mandatory correction (R3-1, Compute)

- The bound host draft `runtime.json` (`4bbdd989…`, evidence copy) has **no `sidecar_env` key**. Report §2 lists it, but the file does not contain it. Local `8e8f4c146` flagged the same thing.
- Without it, the launcher's `admit` requires `CUDA_VISIBLE_DEVICES == GPU-4d623e76…`, which fails. The sidecar would exit, and the driver would STOP at `wait_healthy`/`stop`.
- **Fix:** add `"sidecar_env": {"CUDA_VISIBLE_DEVICES": "GPU-4d623e76-7587-ee15-a633-46f60d220d94"}` before the step-3 hash. Verify it in the final diff.

### Minor (Compute)

- The hash-bound extra key `worker_reserve.measured_source` cites the census host RSS (912 MiB, `TRACKG_U4_CENSUS`).
- Point it instead to the GPU measurement in `reports/20261213-10-workerpeak.md` (`85ab1b0a3`): 990 MiB whole-process `nvidia-smi` peak and 92.4 MiB torch allocated, over 3 full 9,380-step runs on TASL-2 under `torch312`.

### P-1, P-2 and P-3: closed

| Item | What the drafts now bind |
|---|---|
| P-1 | `pins.sidecar` = `ac192057…`; `sidecar_runtime_path` = the host launcher copy; `sidecar_command` = the accepted `trackp-gpu -I -B` argv, with `--launch`, `--runtime`, `--paper`, `--record` (fresh path, parent created), `--owner` and `--port 8765`, matching `sidecar_url` |
| P-2 | `interpreter` = `torch312`; `pins.worker_runtime` = `ede7ef63…`; `driver_interpreter` = `trackp-gpu` |
| P-3 | `worker.host` = `placement.host` = `TASL-2` = `socket.gethostname()` |

### Is the 1,024 MiB worker reserve legitimate?

**Yes.** It is the signed note's "measured worker reserve":

- **How it was measured.** The real frozen FMNIST worker ran the full 9,380-step budget three times on the target card and environment. The whole-process GPU peak was 990 MiB in every run, CUDA context included, and was rounded up to 1,024.
- **Nothing else was reduced.** The sidecar reserve (9,360) and headroom (2,048) are unchanged.
- **The post-load inequality holds:** 24,564 − 394 − 9,360 = 14,810 ≥ 1,024 + 9,360 + 2,048 = 12,432, leaving 2,378 MiB spare.

Disclosures:
- The reserve is the baseline code's peak. Edited proposals may use more. Headroom covers that, and an OOM on our own card is a proposal failure.
- The 9,360 MiB resident sidecar figure was measured on Ada. If the sidecar's actual resident size on TASL-2 exceeds about 11.7 GiB, admission seals a STOP under the note's co-resident-fit rule.

### Other changes checked

- `worker_scope` is a delegated (`Delegate=yes`) `MemoryMax=8G`, `MemorySwapMax=0` scope, and creating a child cgroup inside it was verified. The driver and the sidecar stay outside it.
- The proposer block points at the adapter `http://100.106.74.51:8096/v1`. The adapter (`02e74522…`) and the llama-server binary and model argv are in extra runtime keys.
- `notes.independent_review_commit` = `fe1af60f`.
- `paper_file_pins` includes `d3c_smoke`, `d3c_control` and `d3c_runner`. `harness_file_pins` includes `campaign_v2_diff`.
- The remaining placeholders are the step-2 and step-3 values only.

---

## Gate B: D.3c attempt 3 (2026-12-14)

**Verdict: ACCEPT** the exact bytes below, **with one mandatory text-only fix to addendum D** (G-1).

| File | SHA-256 |
|---|---|
| `runtime-03` | `9b02cf10…` |
| `launch-03` | `815c0734…` |
| `prior-attempts-v3` | `fa957de4…` |

Evidence: `21f29016`. I re-hashed every file listed in this section myself.

### (a) Independent diffs and stale paths

I compared the files leaf by leaf with my own script against the launch-02 evidence (`dfa99e54a`: runtime-02 `39839dfe`, launch-02 `1a4cecbe`) and prior-attempts-v2 (`dc6fbf8d4`).

- **runtime-02 → runtime-03:** exactly `sidecar_command[5]` (`--launch` value), `[7]` (`--runtime` value), `[11]` (`--record` value) and `[13]` (`--owner` value).
- **launch-02 → launch-03:** exactly `attempt` 2→3, `notes.launch_id_and_fresh_attempt_root` (`launch-02`→`launch-03`) and `notes.smoke_runtime_sha256` (→ `9b02cf10`).
- **prior-attempts v2 → v3:** adds the attempt-2 row (TASL-2, `GPU-4d623e76`, RTX 4090, seal `9b26a1f3`, which equals the sealed launch-02 `SHA256SUMS`) and sets `current_attempt` 3.

**Stale paths.** No string in runtime-03 or launch-03 names `runtime.json`, `runtime-0[12]`, `launch-0[12]` or an old intent. The only references to old attempts are the two `prior_attempts` roots, which is correct.

**Minor (not blocking).** The extra key `runtime-03.proposer_adapter.argv` still records `--bind 100.106.74.51` and `--pid <LLAMA_PID>`. The live endpoint is `proposer.base_url` `http://100.106.74.50:8096/v1`, and the driver's live check of the proposer passed. The driver never reads this record, but it is wrong as provenance.
- Record the real adapter command line (`/proc/3323580/cmdline`) in the launch-03 report.
- Correct the key at the next runtime change.
- Do not rehash now.

### (b) Retry clause

The procedure follows the signed note:
- Earlier IDs and seals are verified: the driver's `_validate_prior_attempts` passed for both STOPs (0 campaigns, no failed unit, runtime attestation on TASL-2).
- The `d3c_prior_attempts/v1` receipt is bound by SHA-256.
- The spec, attempt and fresh root are new.
- The roster is unchanged, so all eight campaigns rerun.
- The hardware class is the same.
- `own_pids` `[1184172]` is unchanged from launch-02 and passed the driver's relative-PID check there. It is the long-lived tmux server, so launch-03 must start from the same tmux server.

Launch-01 (`lightgbm` missing in the wrapper's venv, plus an extra `.cache/` in the A5 base) and launch-02 (stale sidecar `--runtime`) are **binding defects, not infrastructure losses**. The note's retry clause is written for infrastructure losses. The basis for this retry is therefore the coordinator's authority over a pre-campaign STOP with no outcome, using the note's retry procedure. It should be recorded that way (G-1).

### (c) Addendum D (`e3b605cf…`, identical on `2c3b3c9a` and in the evidence)

**The JSON is correct.**
- It has exactly 16 keys.
- `launch_spec` = `815c0734`, `prior_attempts` = `fa957de4`, `note` = `519ff57e` and `driver` = `d44cb10f`.
- `independent_review_commit` = `fe1af60f`, which equals `launch-03.notes`.
- I recomputed `paper_file_pins_sha256` `20ca7054…` and `harness_file_pins_sha256` `77475347…` from runtime-03.

**G-1, mandatory (Compute or coordinator; prose only).** The prose says "after the attempt-2 **infrastructure** STOP". That is wrong, and it contradicts the next sentence. Fix the prose:
- call launch-02 a binding-defect STOP;
- add launch-01's cause (`lightgbm` / A5 base `.cache`);
- state that the retry basis is the coordinator's authorization;
- state the held time so far across attempts (TASL-7 staging sessions plus worker-lease seconds; about 2.1 GPU-h is reported), counted under §3.

Only the addendum hash changes, so `ADD_SHA` changes and Gate A must be rerun on the published bytes, as the report already requires.

### (d) Gate A (`gate-a-launch-03.py`, `66ee3b38…`)

The checks are real.
- Each named file is hashed and compared with an independently bound hash: addendum → launch → runtime → attestation, the paper, harness and A5 code pins, and the 13-file A5 base. A file with no bound hash only produces a warning.
- The A5 base must contain exactly 13 entries, which catches the launch-01 `.cache` defect.
- It recomputes the node-spec canonical digest and `start_code` with the real loader functions.
- The sidecar-argv checks compare each flag's value with the expected launch-03 file. That would have caught launch-02.
- It calls the real launcher `verify()`. That hashes the file named by `--runtime` against `launch.notes.smoke_runtime_sha256` and also checks the launcher pin, which is exactly the check that stopped launch-02.

The only tautology is that `verify()` receives `runtime.sidecar_command` as the command. That is harmless, because the driver `Popen`s exactly that list.

Gate A does not cover the proposer-adapter record or the `base_url` and attestation endpoint. The separate dry validation covers the latter, through `_validate_live_proposer`.

---

## Launch-fixture fix for launch-04 (`compute-20261214-10-launch-fixture` @ `8b7ba65f`, driver `101d4bb3…`)

**Verdict: CHANGES REQUIRED.** The option-A change is correct. There are two mandatory items before addendum E:
- M-1 is a code fix. Without it, launch-04 STOPs every time.
- M-2 is a recorded re-pin of a signed pin.

### (1) Scope

- **Files.** The diff (`e277cf48..8b7ba65f`, +163/−13) touches only `r1/c3/d3c_smoke.py` and `r1/tests/test_d3c_smoke.py`. Of these, only `d3c_smoke.py` is a pinned file (`d44cb10f` → `101d4bb3`, recomputed).
- **What the code change does:**
  - adds `LAUNCH_FIXTURE_*`;
  - adds two `ADDENDUM_KEYS`;
  - adds `_validate_launch_fixture_receipt`, which binds `record_sha256` to `runtime.fixture_e1_record_sha256` and `model_digest` to `pins.a5_model`;
  - adds `_check_launch_fixture`, which checks identity first and then the four digests;
  - refactors the code into `_fixed_fixture_parts` and an offline builder entry point;
  - removes the like-for-unlike comparison against `focused_outputs["feature_bytes"]`.
- **What is unchanged.** Every other gate, and the C5/C7/C8 and harness pins.

**M-2 (coordinator record).** The signed note's §2 table pins `r1/c3/d3c_smoke.py` = `d44cb10f…` and limits the launch-commit delta to "S2 including X1", plus S3, plus qualifying main changes.
- A new driver hash and a new launch commit change a signed pin. The addendum can fill blank pins, but not change one.
- Record a supersession, under R1-COORDINATOR-EXPERIMENT-AUTHORITY or by the author, naming:
  - `d44cb10f` → `101d4bb3`;
  - the new launch commit, which is `e277cf48` plus this fix (plus M-1);
  - the reason: launch-03 STOPped on a like-for-unlike digest comparison.
- Do this before addendum E. Addendum E alone is not enough.

### (2) Receipt content

The builder and the live path share `_fixed_fixture_parts`, which uses the same E1 record, A2 sigma, A5 digest and tokenizers. On the host, the receipt (`b5e55cae…`) reproduces the sealed launch-03 `real_sidecar_fixture` digests `57417df4`, `029f4bac`, `c59ee40a` and `e5839b7b`. I could not rerun this: the tokenizers are not on the desk. It is expected by construction.

The identity fields are the right ones:
- `call_index` = `record["step"]` = 21;
- `record_sha256` is the bytes the runtime pins;
- `sigma_node` comes from the pinned constants;
- `model_digest` = `a5_model`.

Together these are the inputs that decide which fixture is built. The tokenizer and transformers versions are not identity fields, but drift in them shows up as a digest mismatch.

### (3) Tests

- **New tests.**
  - `call20` against `call21` STOPs at `call_index`.
  - Matching identity passes, and a changed digest STOPs.
  - The receipt is refused when it binds a different record or a different A5 digest.
  - All three call the real functions; there are no mocks.
- **My desk run (harness `100dd560`):** focused lane **68 passed, 1 skipped** (Linux-only test).
- **Compute's host results:** focused lanes passed with 0 skipped. The matched suite, base `8d7b1a3e` against tip `8b7ba65f`, had 0 new FAILED/ERROR IDs on the `-b` run of record. The `-a` run's two new IDs were explained by the environment: a `/proc` race and a missing ref.
- I accept the reviewer's minors 1–5. For minor 2, a stronger test would change a digest as well, so that the identity-first order is actually exercised.

### (4) What the check catches and what it misses

**It catches:**
- a wrong fixture, record, sigma or A5 digest, through identity;
- drift in the code, tokenizer or transformers version between building the receipt and launching;
- a different HF cache;
- a change in `d3c_features` behaviour.

**It misses:**
- a feature-construction bug present on both sides. The C4 offline/online byte-equivalence tests guard against this (calls 20, 21, 79, 80), and they stay in the focused lanes.
- proof that the sidecar consumed those exact bytes. It returns only digest and version. `forecast_online` checks the bytes in the same process.

So it is a reproducibility and version-skew check plus a binding check, which is what option A asked for.

**Condition:** build the receipt at the launch commit with the driver's interpreter (`trackp-gpu`), on the launch host.

### (5) Re-pin consequences and M-1

**M-1, mandatory code fix (Compute or Local), a launch blocker.** `_validate_prior_attempts` requires every prior STOP's `paper_commit == spec.paper_commit` (`d3c_smoke.py:723`; also `:746` and `:792`).
- launch-01, launch-02 and launch-03 recorded `e277cf48`, while launch-04 must run at the new commit, so the driver will STOP at prior-attempt validation before it creates the root.
- **Fix:**
  - let a prior-attempts row carry an explicit `paper_commit`, which must equal the terminal record and be an ancestor of `spec.paper_commit`;
  - keep `harness_commit`, `pins`, `launch_id` and the hardware fields equal;
  - add a regression test with a cross-commit prior STOP.
- Starting a new `launch_id` with no prior attempts would get round the check, but it would drop the note's machine-checked retry history. Do not do that.

**Rebinding for addendum E (launch-04, attempt 4):**
- `driver_sha256` = the final hash after M-1.
- `paper_file_pins_sha256` recomputed. The figure `f98967b8…` is for `101d4bb3` only.
- Two new keys: `launch_fixture_receipt_path` and `launch_fixture_receipt_sha256`.
- `launch_spec_sha256` with `paper_commit` = the new launch commit.
- The final-fixture receipt regenerated at the new commit and tree.
- The matched-suite receipt: base `8d7b1a3e`, tip = the final launch commit; rerun after M-1, together with the five focused evidence files and their fixture-lane logs.
- `prior-attempts-v4`: rows 1–3, with `paper_commit`.
- `independent_review_commit` = the review that accepts the final commit, replacing `fe1af60f`. That review accepted `d44cb10f`.

**Unchanged:** the signed note `519ff57e`, harness `100dd560`, the `sidecar`, `a5_model` and the other `spec.pins`, and the A5 launcher `ac192057`. The runtime changes only where it names the new checkout and launch files.

---

## M-1 diff check (`2bd42a46` on `8b7ba65f`)

**Verdict: ACCEPT.** The final driver is `r1/c3/d3c_smoke.py` SHA-256 `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d`, which I recomputed. This is the hash for the M-2 supersession (`d44cb10f` → `83d68cce`), at launch-fixture commit `2bd42a46`.

### What the diff changes

The diff touches only `_validate_prior_attempts`, plus tests:

- **Row field.** Each row must now carry a 40-hex `paper_commit`.
- **Ancestor check.** `_git_ancestor(row.paper_commit, spec.paper_commit)` must pass.
- **Record comparisons.** The terminal STOP, the smoke summary and the completed campaign `run.json` are compared with the row's commit, where before they were compared with `spec.paper_commit`.
- **Everything else is unchanged:**
  - schema, stage, `launch_id` and attempt number;
  - `harness_commit` and `pins` against the spec;
  - hardware;
  - the exact ordered 1..n−1 coverage;
  - the seal checks;
  - the admission checks.

### Is the retry guard still sufficient?

**Yes.** A row cannot bind an unrelated commit.

- The row's commit must equal the `paper_commit` written inside that attempt's own sealed terminal record. The seal SHA-256 is bound in the receipt and checked against the preserved root.
- That record must have the same `launch_id`, stage, `harness_commit` and pins as the current spec. Only a real earlier attempt on this launch line can produce such a record.
- The ancestor check stops a sibling or forked commit. A test builds a synthetic non-ancestor commit to show this.
- No attempt can be dropped, because coverage stays exact and ordered.

A prior attempt is allowed to have run a different driver. That is the purpose of M-1, and the M-2 record must state it.

### Tests

Harness `100dd560`, my desk run: focused lane **71 passed, 1 skipped** (Linux-only test). The three new tests run the real validator:
- an ancestor passes;
- a non-ancestor STOPs;
- a row without `paper_commit` STOPs.

### Minors (non-blocking)

- No test yet has a row whose commit is an ancestor while its terminal record names a different commit. Add one later.
- The new code comment says the driver pin is "superseded by the addendum". It is in fact superseded by the M-2 supersession record.

### Requirements that follow for launch-04

- `prior-attempts-v4` rows 1–3 must carry `paper_commit` `e277cf48dbfa0ea811329f457e19ee3ff13c19b7`.
- The matched suite and the other receipts must be regenerated at the final launch commit.

---

## Launch-04 preparation, revision B (`compute-20261214-10-launch04-prep` @ `52648c40`)

**Verdict: ACCEPT revision B** with three mandatory items (L4-1 to L4-3). All three belong in the single change set that refreshes the proposer attestation before launch. That change set then needs a diff-only check of the final bytes.

### (1) Launcher

The candidate `d3c_sidecar_launcher.py` (`42086633…`) differs from the accepted `1aa56d377` file in exactly one line: `PAPER = "e277cf48…"` → `"2bd42a46…"`.

The launcher's other constants are still correct:
- `HARNESS` `100dd560`
- `GPU` `GPU-4d623e76…`
- `LEASE` `gpu0.lock`
- `MANIFEST` `8f507a54`. `DEPLOYMENT_PINS` at `2bd42a46` still hashes to `8f507a54`.

### (2) Diffs, compared leaf by leaf with my own script

**runtime-03 → runtime-04b:**
- every checkout path moves from `launch-r2/{paper,harness}` to `launch-04/{paper,harness}`;
- `paper_file_pins["r1/c3/d3c_smoke.py"]` changes from `d44cb10f` to `83d68cce`;
- `sidecar_runtime_path` and `sidecar_command[3,5,7,9,11,13]` change: launcher, launch-04b, runtime-04b, paper, fresh intent, fresh owner;
- nothing else changes.

**launch-03 → launch-04b:**
- attempt 3 → 4, and fresh root `launch-04`;
- `paper_commit` → `2bd42a46`;
- `pins.sidecar` → `42086633`;
- `notes.independent_review_commit` → `1b3900b4`;
- `notes.smoke_runtime_sha256` → `4b2a50e2`.

**prior-attempts v3 → v4:**
- rows 1 and 2 gain `paper_commit` `e277cf48`;
- row 3 is added for launch-03: TASL-2, `GPU-4d623e76`, RTX 4090, seal `19b6a505`, `paper_commit` `e277cf48`;
- `current_attempt` → 4.

**Receipts:**
- final fixture: candidate `2bd42a46`, tree `33efee4c`, which equals `git rev-parse 2bd42a46^{tree}`; harness `100dd560`; 0 skipped;
- matched suite: base `8d7b1a3e`, tip `2bd42a46`, the exact command, `new_failure_error_ids` = `[]`;
- launch fixture: `b5e55cae…`.

### (3) Addendum E2 (`d65250bd…`)

**What is correct.** The JSON block has exactly 18 keys. It binds:
- launch commit `2bd42a46` (through `launch_spec` `a363c92e`), driver `83d68cce`, and the launch-fixture receipt `b5e55cae`;
- the final-fixture, matched-suite and prior-attempts receipts;
- `independent_review_commit` `1b3900b4`, which equals `launch-04b.notes`;
- the attempt root, which equals `launch-04b.notes`;
- pin-map hashes that I recomputed from runtime-04b (paper `e5c32b48`, harness `77475347`).

The prose names both review commits and the sidecar `42086633`. It also states the limitation: the check "guards against version drift and the wrong fixture, not against defects shared by the builder and the sidecar".

**L4-1 (mandatory, text).** The paragraph that begins "This addendum binds a fresh attempt `launch-04`…" is left over from revision A. It says `--launch launch-04.json` and `--runtime runtime-04.json`, and it says the launcher stays byte-identical. Both statements contradict revision B, which uses `launch-04b.json` and `runtime-04b.json` and a new launcher. Correct that paragraph in the refreshed addendum.

### (4) Other hard-coded commits or hashes

I grepped everything in the bundle for `e277cf48`. It appears only in prose and in the prior-attempt rows, both of which are correct.

- The adapter (`02e74522`) has no commit constant, only the upstream port.
- The worker runtime record and the node spec carry no commit.
- The snapshot policy's `approved_review_commit` `fe1af60f` is checked only for format. It is acceptable because the policy itself is unchanged.

**L4-2 (mandatory).** There is no launch-04b wrapper in the bundle. `run-launch-03.sh` hard-codes `PAPER=…/launch-r2/paper`, `launch-03`/`runtime-03` paths and their hashes. It would fail closed, but it cannot launch attempt 4. Include a `run-launch-04b.sh` in the final change set that has:
- `PAPER=…/launch-04/paper` and `HARNESS=…/launch-04/harness`;
- `LAUNCH`, `RUNTIME` and `ADD` set to the final bytes, with their SHA-256s;
- `OUT=…/launch-04`.

It must be checked in the same diff.

**L4-3 (mandatory, launch-time liveness).** The proposer attestation `2a538b5f` is stale: the proposer was released at `2026-12-14T00:38:53Z`. Refresh it as planned, changing only `proposer_attestation_sha256` and the hashes derived from it. If the new llama PID, adapter bind address or adapter PID differ, also correct the extra-key `proposer_adapter.argv` record, which is still stale (`.51` / `<LLAMA_PID>`).

Before submitting, confirm all of the following:
- the worker scope `d3c-smoke-worker-d3c-smoke-20261213b` still exists, since it was created with `sleep 86400`;
- `own_pids` `1184172` is still the live tmux server that will launch the run;
- `launch-04/paper` and `launch-04/harness` are clean at `2bd42a46` and `100dd560`.

If any of these changed, recreate it and bind the new value in the same change set.

---

## Consolidated binding fix (`c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`, tree `626c37d7…`)

**Verdict: ACCEPT, with one mandatory test-only item (C-1).** C-1 changes no byte that the launch binds. I also add two Gate B rules.

### (a) Launcher

I compared the deployed copy `docs/r1/reports/20261214-10-consolidated/evidence/d3c_sidecar_launcher.py` (`d62fa66a…`) with `42086633`. Only two things change:

- the `PAPER` constant is removed;
- `verify` now requires `spec.paper_commit` to be 40-hex, and `main` checks that the live `--paper` HEAD equals `spec.paper_commit` and that the checkout is clean.

Nothing else is weakened. Every other check is still in place:
- `HARNESS`, `GPU`, `LEASE` and `MANIFEST`;
- its own file hash against `pins.sidecar`;
- the runtime hash against `notes.smoke_runtime_sha256`;
- `sys.orig_argv` equal to `sidecar_command`;
- the `DEPLOYMENT_PINS` and code pins, `bind_d3c_a5`, admission, and the lease held by the parent.

**What now anchors the commit.** The launcher no longer has an independent anchor for the commit. It relies on two things:
- the driver-verified chain (addendum → launch-spec hash → runtime hash → `sidecar_command`);
- the `--launch` path in that argv being the same file the driver loaded. Gate A checks that today.

**Hardening at the next driver change (minor):** the driver should assert that `sidecar_command`'s `--launch`, `--runtime` and `--paper` resolve to its own launch path, runtime path and repository. That would close the launch-02 class of defect inside the code.

### (b) `pin_supersessions`

**What the code checks:**
- the map's shape is exact;
- `from_sha256` and `to_sha256` are 64-hex;
- every key must be a launch-spec pin, and `to_sha256` must equal that pin;
- a prior record's pins must cover exactly the spec's pin keys, and may differ only at listed keys with an exact from/to.

**What it cannot do.** It cannot touch `paper_commit` or `harness_commit`. Those are not pins:
- `paper_commit` is handled by M-1 (ancestor, plus the row's commit);
- `harness_commit` is still compared for equality.

**Gaps:**
- `plan_row` is checked only as a non-empty string. It is not checked against PLAN.
- Any spec pin can be listed, including the scientific ones (`a2_constants`, `a3_model`, `a5_model`, `analysis`, `arms_frozen_record`, `dataset`, `start_code`).

Under the signed note, changing a scientific pin is an author item, not a retry. Because the addendum is coordinator-published, hash-bound and reviewed at Gate B, I make these procedural rules now rather than demand another code loop:

- **Gate B rule 1.** Refuse any addendum whose `pin_supersessions` lists a key other than `sidecar` or `worker_runtime`.
- **Gate B rule 2.** `plan_row` must name a published PLAN §10 row that records the exact from/to.

At the next driver change, encode rule 1 as a code allowlist, with a test.

### (c) Tests

- The four new tests (allowed transition, unlisted pin, `from` mismatch, `to` mismatch) call the real `_validate_prior_attempts`.
- My desk run (harness `100dd560`): focused lane **75 passed, 1 skipped** (Linux-only test).

**C-1 (mandatory, Local, test-only).** The launcher's accepted test suite (`r1/tests/test_d3c_sidecar_launcher.py` at `1aa56d377`) uses `L.PAPER`, which no longer exists. So the new launcher bytes `d62fa66a` have not been exercised by tests. Before Gate A on launch-04c:
- adapt that suite so the expected commit comes from the spec;
- add a test showing that a spec `paper_commit` different from the live `--paper` HEAD refuses;
- run it against `d62fa66a`.

The suite lives off the launch tree, so no launch hash changes.

### (d) Hard-coded commits

At `c2bdf9aa`:
- the driver hard-codes only the two fixture-lane harness commits (`0af0a49c` and `100dd560`);
- the launcher hard-codes only `HARNESS` `100dd560` and `MANIFEST` `8f507a54`.

Both are signed and unchanged. No `e277cf48` or `2bd42a46` remains in code. `e277cf48` is an ancestor of `c2bdf9aa`, so the M-1 prior-attempt rows stay valid.

### (e) Supersession records the coordinator must write

1. **Driver.** `r1/c3/d3c_smoke.py`: `83d68cce061b2e7d9c6a3cc79e85b8f4cec98d9c3621bda2eb5618ac52dbbd7d` → `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525`. The new launch commit is `c2bdf9aa8d2b6072f76d903c53140727d22e0ed5`. The signed origin is `d44cb10f…`. This goes in the PLAN row; the driver does not use the addendum map for it.
2. **Sidecar.** `sidecar`: `ac192057befe2d2ebf10f6af03e02ab121bc35cdcb901f18b1fc248de0106857` → `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851`.
   - Record it in a PLAN row.
   - Also put it in the addendum: `"pin_supersessions": {"sidecar": {"from_sha256": "ac192057…", "to_sha256": "d62fa66a…", "plan_row": "<that row id>"}}`.
   - `42086633` never ran an attempt. Launch-04b stopped before its root existed, so it does not appear.

All of the following must be regenerated or rebuilt at `c2bdf9aa` for launch-04c:
- `paper_file_pins_sha256`;
- the final-fixture and matched-suite receipts, with base `8d7b1a3e`;
- the launch-fixture receipt (expected to match `b5e55cae` again);
- the runtime and the launch spec;
- the wrapper.

---

## Gate B: launch-04c (diff-only, evidence `6326335b`)

**Verdict: ACCEPT.** I re-hashed every file in the change set myself:

| File | SHA-256 |
|---|---|
| runtime-04c | `4098dd57` |
| launch-04c | `6bfa55f6` |
| addendum E3 | `19323800` |
| `run-launch-04c.sh` | `becee074` |
| launcher | `d62fa66a` |
| final-fixture receipt | `4d80dc97` (candidate `c2bdf9aa`, tree `626c37d7`, 0 skipped) |
| launch-fixture receipt | `b5e55cae` |
| matched-suite receipt | `a3d63c54` (base `8d7b1a3e`, tip `c2bdf9aa`, 0 new) |
| prior-attempts | `0f9d8f46` |

### (1) Diffs against revision B

I compared every field one by one.

**runtime-04b → runtime-04c:**
- the checkout paths move from `launch-04/` to `launch-04c/`;
- the `d3c_smoke.py` pin changes from `83d68cce` to `95aeb575`;
- the launcher, launch-file, runtime-file and paper entries of `sidecar_command`, and `sidecar_runtime_path`, now point at `launch04c`;
- the proposer identity changes to `3ef1bbfd` and the attestation to `222e220d`;
- two values inside the `proposer_adapter.argv` extra key change (see the note below);
- the intent path and owner stay the launch-04b values. Launch-04b stopped before the sidecar ran, so they were never used.

**launch-04b → launch-04c:**
- `paper_commit` → `c2bdf9aa`;
- `pins.sidecar` → `d62fa66a`;
- review commit → `a3ab0f61`;
- runtime hash → `4098dd57`.

**prior-attempts-v4:** unchanged.

### (2) Addendum E3: what it binds

- **Size and supersession.** The JSON has 19 keys. `pin_supersessions` lists **only** `sidecar`, `ac192057…` → `d62fa66a…`, with `plan_row` `R1-D3C-PIN-SUPERSESSION-2`. That row is on `origin/main` §10. This satisfies Gate B rules 1 and 2.
- **Pin maps.** I recomputed the paper and harness pin-map hashes, and they match.
- **Review commit and root.** Both equal `launch-04c.notes`.

### (3) Addendum E3: is the prose accurate?

- **History.** It describes launch-01, -02 and -03 with their seals.
- **Launch-04 and -04b.** It says both were binding or pin defects that stopped before a root existed, and that neither is a prior attempt.
- **Limitation.** It keeps the sentence on what the launch-fixture receipt checks.
- **Supersessions.** It names the driver and sidecar supersessions.

### (4) Wrapper (`becee074`)

- `PAPER` and `HARNESS` point to `launch-04c/`. `LAUNCH` and `RUNTIME` are the `launch04c` files, with hashes `6bfa55f6` and `4098dd57`.
- `OUT` is `…/launch-04`. That root is absent, and the launch file binds it.
- It requires `ADD_SHA`.
- The launch, runtime and paper paths equal the sidecar argv entries `[5]`, `[7]` and `[9]`.

### (5) C-1

- **Base.** `9390348c` adds only `r1/tests/test_d3c_sidecar_launcher.py` on top of `c2bdf9aa`.
- **What it tests.** The tests load the launcher copy at `d62fa66a` and assert its hash. They include `test_main_refuses_commit_head_mismatch`, which runs a real `main()` and expects "wrong launch checkout".
- **Results.** **25 passed** on my desk; the launcher bytes are unchanged.

### Non-blocking note (record only)

The informational extra key `runtime-04c.proposer_adapter.argv` is now **wrong**. It reads `--bind 100.106.74.51 --port 3429128 --pid 3405543`. The values were patched into the wrong positions, and the bind address is stale. The true command line is bind `100.106.74.50`, port `8096`, pid `3429128`; the adapter's own PID is `3429223`.

The driver never reads this key. `base_url`, the attestation and the live `/health` check all bind the real endpoint, and Gate A's live proposer walk passed. Required:
- the launch-04 report quotes the true adapter command line from the host's `adapter-argv.json` (`3d2a50b3…`);
- the key is corrected at the next runtime revision.

Do not re-hash now.

---

## Gate B: launch-05 (evidence on `coord/compute` `935e7660`/`cff52e3c`)

**Verdict: ACCEPT**, with one mandatory text-only fix (F-1) and one operational requirement. I re-hashed every file:

| File | SHA-256 |
|---|---|
| runtime-05 | `c857b71b` |
| launch-05 | `6ffe7c33` |
| prior-attempts-v5 | `72e5d632` |
| addendum F | `56767c69` |
| `run-launch-05.sh` | `9a22efe4` |

The final-fixture (`4d80dc97`), launch-fixture (`b5e55cae`) and matched-suite (`a3d63c54`) receipts are unchanged.

### Placement ruling: Compute's sibling-scope reading is accepted, and it is the correct reading

**Why the literal wording would be wrong.** Putting the driver inside the 8 GiB worker scope would put the driver and the A5 sidecar, which is a child of the driver, under the worker's host-memory cap. That breaks the requirement I set in the pin-map r1 review: the driver and sidecar must stay outside the 8 GiB limit.

**What the two sibling delegated scopes under the user-writable `app.slice` preserve:**

- **Worker memory cap and swap 0.** `memory.max` (8 GiB) and `memory.swap.max` (0) are set on the worker scope. Each per-run cgroup is created as its child, so both limits apply to it through the hierarchy. `_validate_live_runtime` reads exactly that parent (`8589934592`, swap `0`).
- **CPU set.** It is enforced per run by the harness `ResourceLimits.cpu_list` (CPUs 0–7, never 8–11). The driver's affinity must cover that list, and its scope has no CPU restriction. Neither scope changes this.
- **Driver and sidecar outside the cap.** Both live in the uncapped driver scope.
- **Join permission.** cgroup v2 migration needs write access to the common ancestor of source and destination. That ancestor is now `app.slice` (`dowling`-writable), so the fault behind the launch-04c `EACCES` is removed. The fork+join probe exercised it: it used the same `join_cgroup_preexec` path, created `ar_probe-launch05_…` under the worker scope, reported `PROBE PASS`, and then removed it.
- **Co-tenancy accounting.** `_CoTenancyMonitor` still counts the per-run child cgroups as our own processes.

No code or pin changes.

### Diffs against launch-04c (leaf by leaf)

**runtime-04c → runtime-05:**
- `own_pids` `1184172` → `2125973`: the `tmux -L d3c-l05` pane in the driver scope;
- `worker_cgroup_parent`, `worker_scope.unit` and `create_argv` point at the new worker scope;
- a new `worker_scope.driver_scope` record;
- the identity and attestation files and hashes: `f2a4558f`, pid `3443900`;
- the `proposer_adapter` path and argv are corrected: port `8096`, pid `3443900`, bind `.51` as the host's `adapter-argv.json` records it, routable base `.50`;
- the sidecar launcher, launch, runtime and intent paths now point at `launch05`. `pins.sidecar` is unchanged (`d62fa66a`), and Gate A re-hashed the copy.

**launch-04c → launch-05:** attempt 4 → 5, root `launch-05`, runtime hash. Nothing else.

**prior-attempts v4 → v5:** row 4 added (launch-04, `paper_commit` `c2bdf9aa`, seal `5408cb73`, TASL-2, `GPU-4d623e76`, RTX 4090); `current_attempt` → 5.

**Addendum F JSON.**
- It has 19 keys. `launch_spec`, `prior_attempts` and the runtime chain match the files.
- I recomputed the pin-map hashes, and they match.
- `pin_supersessions` lists only `sidecar` (`ac192057` → `d62fa66a`), citing row `R1-D3C-PIN-SUPERSESSION-2`.
- The review commit `a3ab0f61` equals `launch-05.notes`.

**Wrapper.** Paths and hashes are launch-05 (`PAPER`/`HARNESS` under `launch-04c/`, `OUT` `launch-05`).

### F-1 (mandatory, text only)

Addendum F's prose has dropped the limitation sentence that E2 and E3 carried: "The receipt guards against version drift and the wrong fixture, not against defects shared by the builder and the sidecar." Restore it in the published addendum. This changes only the addendum hash (`ADD_SHA`). Re-run Gate A's addendum check on the published bytes.

### Operational requirement

`own_pids` = `[2125973]`. The driver must be a descendant of that pane, so submit `run-launch-05.sh` inside `tmux -L d3c-l05` session `main` (the driver scope). Do not run it from the old staging tmux server, or the relative-PID check STOPs before the root is created.

---

## Route analysis for attempt 6: `pin_tree` against the external data link (design, no code)

Sources read: the driver at `c2bdf9aa` (`d3c_smoke.py`, `d3c_runner.py`, `d3c_tree.py`); the harness at `100dd560` (`campaign_v2_diff.py`, `controller_v2_diff.py`, `runner.py`); the launch-05 STOP report and the attempt-6 diagnosis (`49475a48`).

### (1) Where the pinned tree comes from

`R.HarnessCampaign` passes `Path(runtime["node_dir"])` as `kit_dir`. That is the single staged node tree, shared by all eight campaigns. When a controller is present, `run_v2_diff_campaign` pins trees at these points:

- `d3c.pin_tree(kit_dir)` at step 0, before the baseline (`campaign_v2_diff.py:884`). This is the first failure point.
- `pin_tree(base_result.code_dir)` (`:905`). The runner's `run_dir/work` and `run_dir/code` are `copytree(node_root, symlinks=True)` copies (`runner.py:202`, `:282`), so they also carry the `data` symlink.
- `prepare_e1` makes `runs/<step>_e1/{incumbent,candidate}` with `copytree(symlinks=True)` and pins both (`controller_v2_diff.py:686–698`).
- `execute_runner` makes a temporary private copy and pins it (`:675`).
- The promoted tree after a keep (`:1033`).

`_tree_manifest` refuses any symlink that resolves outside the root (`:569–570`).

**The C5 copier is not in this path.** `tree_copier`/`_copy_smoke_code_tree` writes only the C5 sealed snapshots after each run, and it already drops the top-level `data` entry. So a copier or snapshot-policy change cannot put materialized data into the harness workspace while the staged tree keeps its symlink. The harness pins whatever `node_dir` it is given, and every copy it makes inherits that.

### (3) Why A0 passes, and A3/A5

- **A0** has `controller=None`. It takes no `pin_tree` at all. The plain runner copies the symlink and binds `data.resolve()` read-only into the sandbox (`runner.py:436–437`). That is why both A0 campaigns completed.
- **A2, A3 and A5** all build a `D3CController`. They therefore hit the same `pin_tree(kit_dir)` at step 0, before any arm-specific code. A3 and A5 would have STOPped at the same place.

### What materializing the data really costs

These costs follow from the code, not from guesswork:

- **Copies.** Every harness copy above would carry the roughly 54 MB data directory: about 20 runs × (work + code), plus up to 80 calls × 2 preflight snapshots, plus verify runs, in each controlled campaign. That is on the order of 200 copies × 6 campaigns, about **60–70 GB per attempt**. Attempt roots are never deleted.
- **Test partition.** `test_x.npy` and `test_y.npy` would be copied and hashed (`pin_tree`, `T.seal`) in all of those copies. Recheck r1 treated test-data copying and hashing as blocking (B6). The current design avoids it on purpose with the external link and code-only snapshots.
- **Future retries would break.** `T.seal` would then list `…/runs/…/data/*.npy` files. `_validate_prior_attempts` refuses any prior seal with a `data` path component, so any retry after a STOP in a controlled campaign would be refused. Today's seals are unaffected, because `rglob` skips the symlink.
- **Production does not scale.** At 144 campaigns, with CIFAR-10 data larger, the copy volume grows by about 24 times. The smoke would also be testing a path that production cannot use.

### (2) Routes, ranked

1. **Harness data-link exception (recommended).**
   - **The change.** `pin_tree` / `_tree_manifest` accept exactly one top-level `data` symlink. Its resolved directory must match a declared data-manifest hash. The manifest records `{kind: data_link, target, data_manifest_sha256}`, and `verify()` re-checks the manifest.
   - **What it keeps.** The driver, the snapshot policy `cf5a3d38`, `start_code`, the node spec and B6 all stay as they are. Nothing is copied. Retries keep working. It is also the route production needs.
   - **What it costs.** One harness engine file plus tests, and a new harness commit. Check the import closure of `noise_floor` again; `controller_v2_diff` is not in it. The driver compares `spec.harness_commit` with the signed note's `harness_commit`, so this needs either an author re-sign of that one field, or a small driver change that accepts a harness supersession recorded in the addendum (the same pattern as `pin_supersessions`).
2. **Driver accepts materialized data (smoke-only fallback).**
   - **The change.** Materialize `data/` in the staged tree. `_validate_staged_node_tree` accepts it only if it matches the pinned manifest `24cb3448` file for file and holds nothing else. A new snapshot policy (`data_symlink: false`) is bound by the addendum.
   - **Also mandatory.** `_validate_prior_attempts` must exempt only the manifest-identical `runs/**/data/<file>` seal lines.
   - **What it needs.** A disk budget proven before launch, and an explicit recorded ruling that reverses B6 for the harness workspace (the C5 snapshots stay code-only). There are fewer signed-field changes than route 1, but it costs a lot of disk, copies the test partition, and must be undone before production.
3. **Driver stages a materialized per-campaign copy.** Dominated by route 2: same costs, more code, no benefit.
4. **An in-tree relative symlink.** Not viable. `pin_tree` resolves strictly and requires the target inside the root, so this is the same as materializing.

### (4) Value-free rehearsal before any lease

Use the final bytes, no GPU, no model and no lease. Use a stub worker command so that no training happens, run A0, A2, A3 and A5 for each seed, and exercise:

- **Workspace pins.** `pin_tree(kit_dir)`; one runner `run` (work and code copies) followed by `pin_tree(code_dir)`; `prepare_e1` with a synthetic diff (incumbent and candidate snapshots plus pins); the `execute_runner` private copy with its pin and hash comparison; a promoted tree after a forced keep.
- **Sealing.** The C5 `SnapshotRecorder` copy, then `T.seal` over the rehearsal root, then the prior-attempt seal scan applied to that seal, so that retries are proven possible.
- **Placement.** The run-cgroup create and join probe.
- **Route 1 only.**
  - A tampered data file must make `verify()` fail.
  - A second, undeclared escaping symlink must still be refused.
- **Route 2 only.**
  - Count the bytes per copy and the copy count.
  - Confirm that no test file appears in any C5 snapshot.

---

## Route 1 tier-E: harness `51c4a169` (data link) and driver `53a37b47` (effective-harness resolver)

**Verdict: CHANGES REQUIRED.** The harness change is ACCEPTED as it stands. Two mandatory items remain in the launch chain; without them attempt 6 STOPs every time. There is also one condition: both matched suites, still running in job `d3c-route1-b2-suites-20261214b`, must finish with 0 new FAILED/ERROR IDs.

**My desk runs:**
- harness `tests/trackg/test_trackg_d3c_c1.py` at `51c4a169`: **68 passed**;
- driver focused lane plus `test_d3c_per_call_integration.py`, with `AR_HARNESS_ROOT` set to `51c4a169`: **85 passed, 1 skipped** (Linux-only test).

### (1) The harness data-link exception cannot be abused

**Scope of the exception.**
- It applies only to the entry whose relative path is exactly `data`, and only when a data pin is supplied.
- A nested `x/data`, or any other escaping link, is still refused.
- With a pin supplied, `data` must exist and be a symlink (B-1). A real directory there is refused.

**What the target must satisfy:**
- it resolves outside the tree;
- it is a directory;
- its `data_manifest.json` is checked with `lstat`, so it must be a regular file inside the target and not a link, and its bytes must hash to the pin;
- the declared paths are sanitized: no `..`, nothing absolute, and the manifest cannot list itself;
- a walk with `lstat` refuses nested symlinks and special files;
- the set of files present must equal the declared set plus the manifest, with nothing extra;
- every file's size and SHA-256 must match.

**Target swap.**
- The tree manifest records the link's `target` string, so re-pointing the link changes the tree digest.
- `TreeSnapshot.verify()` re-runs the full target validation, so any edit to the target content fails `verify()`.

**Time-of-check to time-of-use.**
- The target is checked again at each `verify()`: before and after each private execution copy, around E1, and at promotion.
- The frozen worker also checks its four data files by hash as it runs.
- The remaining risk is a change that is made and then undone while a run is in progress. That is acceptable for a smoke that faces no adversary.
- A hard link inside the target is not refused, but any change made through it alters the hash, so it is caught.

**Cost.** Every pin and every `verify()` re-hashes about 54 MB. Over about 80 calls that is roughly a minute per campaign. Accept it, and record it in the timing figures.

### (2) The test split is never copied

On this route nothing writes data into the outputs:
- the link is copied as a link (`copytree(symlinks=True)`);
- the C5 copier drops the top-level `data` entry;
- `T.seal`'s `rglob` skips symlinks.

Pinning reads the bytes of `test_x.npy` and `test_y.npy` in place, to hash them. That is the same access the frozen worker already makes.

Driver side: `HarnessCampaign` passes `data_manifest_sha256` = `pins.dataset` (`24cb3448`) only when `node_dir/data` is a symlink. `_validate_staged_node_tree` still insists on the symlink. A materialized tree therefore cannot reach the harness.

### (3) The resolver fails closed

`effective_harness_commit` STOPs in each of these cases:
- the note's commit is invalid;
- the supersession's `from` differs from the note's commit;
- no harness checkout is available;
- `to` is not a descendant of `from` in that checkout, or the object is missing;
- the `plan_row` does not match `R1-…`;
- the key is outside the allowlist {`sidecar`, `worker_runtime`, `harness_commit`}.

Its result must also agree everywhere:
- `spec.harness_commit` must equal the resolved commit in `validate_bindings`, in the matched-suite launch lane and in `_validate_prior_attempts`;
- `_check_pin_supersessions` requires `to` = `spec.harness_commit`;
- the live harness HEAD check is unchanged;
- each prior attempt's harness must be either the resolved commit or the recorded `from`.

The static fixture lane stays on `0af0a49c`. That is intended: it is the reviewed golden reference.

### (4) Commit literals still hard-coded in the launch path: two blockers

**RT-1 (mandatory, launcher).** The deployed launcher `d62fa66a` still has `HARNESS = "100dd560…"`.
- `verify()` requires `spec.harness_commit == HARNESS`, and `main()` checks harness HEAD against `HARNESS`.
- With harness `51c4a169`, the sidecar would refuse with "wrong launch" or "wrong launch checkout".
- This is the same trap as `PAPER`, which was removed at `c2bdf9aa`.
- **Fix:** read `spec.harness_commit` (40-hex, from the hash-bound spec) and check the live harness HEAD against it. Change no other constant. Rerun the adapted launcher tests and add a test where the harness commit and HEAD differ.

**RT-2 (mandatory, driver).** After RT-1, the sidecar pin has three historical values:

| Attempts | Sidecar pin |
|---|---|
| launch-01 to -03 | `ac192057` |
| launch-04c and -05 | `d62fa66a` |
| attempt 6 | the new launcher |

`_require_prior_pins` accepts a prior pin only if it equals the current pin or the single recorded `from_sha256`. Attempt 6 would therefore STOP in `_validate_prior_attempts` before its root exists, whichever single `from` is recorded.

**Fix:** allow an ordered supersession chain per allowlisted key. For example, `from_sha256` may be a list of earlier values, each one recorded in a PLAN row, and the list must end at `to`. A prior pin must then be a member of that chain. Add a test with prior rows that carry two different earlier sidecar pins.

`harness_commit` has only one earlier value (`100dd560`) in all five prior attempts, so it does not need a chain.

### (5) Supersession records to write once RT-1 and RT-2 are in

- **Harness.**
  - `harness_commit`: `100dd560a3819853aebe2d366eca581e0bd3014a` → `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`;
  - `controller_v2_diff.py`: `dd5bfbd2…` → `3be5418ab4edc8d5ea0757ed06ca315b8f9925f0126aa669bfac1815cb747f6d`;
  - `campaign_v2_diff.py`: `f9b63777…` → `2abe6e06905c74a81372ceab8fddfcb60df5e6e7b8e867af90dfa0a433e57b74`.

  The runtime `harness_file_pins` must carry the two new file hashes. Recheck that the import closure of `noise_floor` is unchanged.
- **Driver.** `r1/c3/d3c_smoke.py`: `95aeb575…` → the post-RT-2 hash. `53a37b47` gives `dfb80d041212e99e16983f4d2a26fce1164e182fda06a4f56d95e898ba2337f3`, which is not final.
- **C5 runner (signed pin).** `r1/c3/d3c_runner.py`: `e71b2948…` → `01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0`.
- **Sidecar.** `d62fa66a…` → the post-RT-1 launcher hash. The chain is `ac192057` → `d62fa66a` → new.

`tools/d3c_final_fixture_receipt.py` (`1a55d64f…`) now takes the harness from the bound spec. It is not in `paper_file_pins`.

---

## RT-1 and RT-2 diff check (`d50ef40e` on `53a37b47`)

**Verdict: ACCEPT.** One condition remains: the matched suites at the final commits must finish with 0 new FAILED/ERROR IDs.

### RT-1: launcher, now `feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c`

- The diff removes only `HARNESS`.
- `verify()` now requires a 40-hex `spec.harness_commit`, and `main()` checks the live harness HEAD against it. This mirrors the `PAPER` fix.
- The remaining constants are `GPU`, `LEASE` and `MANIFEST` `8f507a54`; all three are signed and unchanged.
- New tests cover a badly formed harness commit and a harness HEAD that does not match.

### RT-2: driver, now `c03b6dd9ce2473a9304b33432557c50d93eb1649d0db2c9c01a22d6ccca80687`

- **Format.** Each allowlisted key takes either one transition or an ordered list of transitions.
- **Per-link checks.** Each link uses exactly the three fields, has a valid hash format and an `R1-…` `plan_row`, and must not be a no-op.
- **Shape of the chain.** It must be linear: each `from` equals the previous `to`. The size of the set of distinct values must be length + 1, which rules out cycles and repeats.
- **End of the chain.** The final `to` must equal the spec value.
- **Prior attempts.** A prior pin must be one of the chain's `from` values.
- **Harness links.** Every link is checked for ancestry. Prior harness values must be the resolved commit or one of the chain's `from` values.

### Desk run

Harness `51c4a169`: driver, launcher, harness-smoke and runner tests give **116 passed, 1 skipped** (Linux-only test).

### Literal sweep

The only 40-hex literal left in the launch path is the driver's `STATIC_FIXTURE_HARNESS_COMMIT` `0af0a49c`, the reviewed static fixture lane. The only 64-hex literal is the launcher's `MANIFEST`.

### Gate B rule 3

The code does not require a chain to start at the signed value. Gate B therefore refuses any chain whose first `from` is not the value in the signed note or the published launch spec. Expected chains for attempt 6:

| Key | Chain |
|---|---|
| `sidecar` | `ac192057…` → `d62fa66a…` (`R1-D3C-PIN-SUPERSESSION-2`), then `d62fa66a…` → `feb9e250…` (new row) |
| `harness_commit` | `100dd560…` → `51c4a169…` (new row) |

### One combined supersession row

| Item | From | To |
|---|---|---|
| harness commit | `100dd560a3819853aebe2d366eca581e0bd3014a` | `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09` |
| `src/autoresearch/trackg/controller_v2_diff.py` | `dd5bfbd2e1524530e2c9f3ffcfe2c7447eea2059bf3bc2983147489f3025c746` | `3be5418ab4edc8d5ea0757ed06ca315b8f9925f0126aa669bfac1815cb747f6d` |
| `src/autoresearch/trackg/campaign_v2_diff.py` | `f9b637770d7d1d957c1ba1e8bb95439e72f7d1e216245233bbd5c4a4e6d650e9` | `2abe6e06905c74a81372ceab8fddfcb60df5e6e7b8e867af90dfa0a433e57b74` |
| `r1/c3/d3c_runner.py` | `e71b294856151965b3049bd7af8be1b5be539cf46c141a1f349296d07cdcc375` | `01dbac1380350e405aeccb9c6707a2ccd800a24c387888916e2b30ee3fabecd0` |
| `r1/c3/d3c_smoke.py` | `95aeb575913005ec4b42add79f16e74fbb2542b286e3b48ccb0fb0b07594b525` | `c03b6dd9ce2473a9304b33432557c50d93eb1649d0db2c9c01a22d6ccca80687` |
| sidecar launcher | `d62fa66a0885fd25458c41353fc7c4ef1f55115dfce509a3868a415f52dd5851` | `feb9e25097e7434d0c682d267d89ac37992700d6cf85c60cb89009182696622c` |

The paper launch commit becomes `d50ef40e1d9d2dd39d7559a68fbf8d7e24f3059e`.

---

## Gate B: launch-06 draft (evidence `b316b2d0` on `coord/compute`)

**Verdict: ACCEPT the draft.** It carries three mandatory items (G6-1 to G6-3). Launch commit `d50ef40e`, harness `51c4a169`. I re-hashed every file:

| File | SHA-256 |
|---|---|
| runtime-06 | `7444eebb` |
| launch-06 | `c061c881` |
| prior-attempts-v6 | `425a555e` |
| addendum G | `5a388239` |
| launcher | `feb9e250` |
| final-fixture receipt | `e5397adb` (candidate `d50ef40e`, harness `51c4a169`, 0 skipped) |
| launch-fixture receipt | `b5e55cae` |
| matched-suite receipt | `361eb8c4` (base `8d7b1a3e`, tip `d50ef40e`; 65 = 65 IDs; no new, missing, excluded or observed-new IDs) |

### (1) Diffs against launch-05 (leaf by leaf)

**runtime-05 → runtime-06:**
- checkout paths move from `launch-04c/` to `launch-06/`;
- `harness_file_pins`: `controller_v2_diff.py` → `3be5418a`, `campaign_v2_diff.py` → `2abe6e06`;
- `paper_file_pins`: `d3c_runner.py` → `01dbac13`, `d3c_smoke.py` → `c03b6dd9`;
- `own_pids` and the driver/worker scope units and cgroups move to `launch06`: pane `2663295`, `tmux -L d3c-l06`;
- the proposer identity and attestation paths point at `.launch06.draft` files;
- the `sidecar_command` and `sidecar_runtime_path` entries point at `launch06`.

**launch-05 → launch-06:**
- attempt 5 → 6, fresh root `launch-06`;
- `harness_commit` → `51c4a169`;
- `paper_commit` → `d50ef40e`;
- `pins.sidecar` → `feb9e250`;
- review commit → `e9323516`;
- runtime hash.

Nothing else changes.

### (2) prior-attempts-v6

- Rows 1–3 carry `paper_commit` `e277cf48`. Rows 4–5 carry `c2bdf9aa`.
- The new row 5 is launch-05: seal `9e39a4d9`, TASL-2, `GPU-4d623e76`, RTX 4090.
- Harness and sidecar values per attempt come from the sealed records, not from the rows:
  - harness `100dd560` for all five;
  - sidecar `ac192057` for attempts 1–3 and `d62fa66a` for 4–5.
- Each of these is a `from` value in its addendum chain, and the driver checks that. Gate A's dry walk ran `_validate_prior_attempts` over [1..5] and it passed.

### (3) The chains start at the signed values

| Key | Chain |
|---|---|
| `sidecar` | `ac192057` (the first published launch-spec value) → `d62fa66a` (`R1-D3C-PIN-SUPERSESSION-2`) → `feb9e250` (`R1-D3C-ROUTE1-SUPERSESSION`) |
| `harness_commit` | `100dd560` (the signed note) → `51c4a169` (`R1-D3C-ROUTE1-SUPERSESSION`) |

Both are linear, and both end at the launch-06 values. Gate B rule 3 is satisfied.

### (4) The rehearsal runs the real controller pin path

`rehearse_arms_06.py` builds the real `S.build_campaign_factory` and calls `HarnessCampaign.campaign` → `run_v2_diff_campaign`.
- It replaces only `WorkingCopyRunner.run`, the first worker run.
- For A2/A3/A5, the harness's own `pin_tree(kit_dir, data_manifest_sha256=24cb3448)` at step 0 runs unmocked before that call. That is exactly the point where launch-05 stopped.
- Reaching `PRE_WORKER_SETUP_PASS` for A2, A3 and A5 on both seeds therefore proves the fix on the real node.
- The stub also checks the real workspace copy and its pin (`1168c229`), the frozen pins, and a real cgroup create, join and remove.
- The rehearsal also confirmed that tampered data and an extra escaping symlink are refused.

The later pin sites have the same `symlinks=True` copies with the same link:
- the `code_dir` pin after the baseline;
- `prepare_e1`;
- the private execution copy;
- the promoted tree.

Two pieces of evidence cover them:
- the harness end-to-end test `test_declared_external_data_link_is_accepted_when_manifest_matches`, which runs `run_v2_diff_campaign` with a controller, verify seeds and the data pin;
- the launch-05 A0 campaigns, which really ran the runner copies, C5 snapshots and seal through the symlink.

That coverage is acceptable.

### (5) Receipts, publication and the proposer re-bind

**G6-1 (coordinator).** The driver's matched-suite contract binds only the paper pair. It is correct as is, and it has no harness field. The harness full-suite comparison (`100dd560` against `51c4a169`, 0 new FAILED/ERROR IDs) must therefore be recorded in the text of `R1-D3C-ROUTE1-SUPERSESSION`. Publish that row only then, and with exactly that id, because the chains' `plan_row` names it.

**G6-2 (Compute, then a diff-only Gate B).** After the proposer re-bind, only these items may change:
- the attestation path and SHA-256;
- the identity path and SHA-256;
- the `proposer_adapter` argv and PID record (now stale: pid `3443900`), plus `proposer.base_url` if the endpoint changes;
- the runtime hash, then `launch.notes.smoke_runtime_sha256`, then the launch hash;
- addendum G's `launch_spec_sha256`, and the addendum hash (`ADD_SHA`);
- `run-launch-06.sh` `LAUNCH_SHA` and `RUNTIME_SHA`.

Rerun Gate A (static plus dry walk) on the final bytes.

**G6-3 (operational).** Launch from `tmux -L d3c-l06` (`own_pids` `2663295`). The worker scope `d3c-smoke-worker-launch06-20261214a`, which runs `sleep 86400`, must still be alive. The attestation must be under 24 hours old.

**Minor.** The matched-suite `environment` field does not record `AR_HARNESS_ROOT`. Record it next time; it is not needed now.

---

## G6-2 diff-only Gate B (evidence `d479c986`)

**Verdict: ACCEPT.** I re-hashed the final files:

| File | SHA-256 |
|---|---|
| addendum G | `6c46ac53` |
| runtime-06 | `70e1f583` |
| launch-06 | `048e5323` |
| `run-launch-06.sh` | `d18985ad` |
| attestation | `34ba30ab` |

### runtime-06, draft → final (leaf by leaf)

Only these fields changed:
- `proposer_attestation_path` and `proposer_attestation_sha256` (`f2a4558f` → `34ba30ab`);
- `proposer_identity_path`, a rename only, so `proposer_identity_sha256` is unchanged;
- `proposer_adapter.path`, `argv[1]` and `argv[7]` (pid `3522285`).

`proposer.base_url` stays `http://100.106.74.50:8096/v1`, which equals the attestation's `base_url`. The attestation is from TASL-7: pid `3522285`, the same GPU and lease, the same model and build hashes, observed `2026-12-14T17:32:03Z`.

### Other files

- **launch-06:** only `notes.smoke_runtime_sha256` → `70e1f583`.
- **Addendum G:**
  - prose: the title, the status paragraph and the new G6-2 paragraph;
  - prose: the "placeholder" wording becomes the published row, and the final-binding hashes are updated;
  - JSON: only `launch_spec_sha256` → `048e5323`. The `pin_supersessions` chains are byte-identical.
- **Wrapper:** only `LAUNCH_SHA` and `RUNTIME_SHA`.

### PLAN row

`R1-D3C-ROUTE1-SUPERSESSION` (main `0c225866`, an ancestor of `origin/main`) records exactly what the chains cite:
- harness `100dd560` → `51c4a169`;
- harness files `controller_v2_diff` → `3be5418a` and `campaign_v2_diff` → `2abe6e06`;
- `d3c_runner` `e71b2948` → `01dbac13`;
- `d3c_smoke` `95aeb575` → `c03b6dd9`;
- sidecar `d62fa66a` → `feb9e250`, chained from `ac192057` through `R1-D3C-PIN-SUPERSESSION-2`;
- launch commit `d50ef40e`;
- the G6-1 harness matched suite, 0 new and 0 missing.

G6-3 still applies at launch: launch from `tmux -L d3c-l06`, with the worker scope alive and an attestation less than 24 h old (it expires `2026-12-15T17:32:03Z`).

---

## Bounded co-tenancy sample retry (`c4a3a538d4accf47fe0251a0c954635ed9ed3747` on `d50ef40e`)

**Verdict: ACCEPT.** There is one mandatory record item (MR-1), and the matched suite must finish with 0 new FAILED/ERROR IDs. The diff touches only `r1/c3/d3c_smoke.py` and its tests. The driver is now `a222895740dd6f5c8a111a6e29c60c247e3665262ec4c2d9b0009add9cb44015`, recomputed.

Desk run, harness `51c4a169`: focused lane **93 passed, 1 skipped** (Linux-only test).

### (1) A retry cannot hide co-tenancy

**What counts as a successful sample.** Only a successful sample adds to `samples`, `foreign_seen` and the peak values. A failed attempt is a gap and asserts nothing.

**How long a gap can be.** There are at most 3 retries per sample, after delays of 0.5, 1 and 2 seconds, and each attempt times out after 5 seconds. So the longest unobserved stretch per sample is about 23.5 seconds. On the fourth failure the run STOPs (`monitor.errors`).

**What else STOPs the run:**
- **Foreign process.** One seen in any successful sample, including a sample taken on a retry, STOPs the run. The monitor's loop also ends at once.
- **Bad output.** Output that cannot be parsed, or a PID that is not an integer, now counts as a failure that is retried and then STOPs. Before, such a row counted as an unknown foreign process.

`retry_count` and `retry_errors` (with foreign PIDs scrubbed) go into each run's co-tenancy record. So the unobserved time is bounded by count × 23.5 s, which keeps the isolation evidence valid.

**Minor, next change.** Also record the monotonic start and end of each retry episode. That would give measured gaps rather than only the bound.

### (2) The 5-second timeout adds no risk

Before this change, a hung `nvidia-smi` could block the monitor thread, and `stop()` would then hang the driver. Now a timeout kills only our own `nvidia-smi` child, and the timeout counts as a failed attempt.

`end` is taken before `monitor.stop()`, so worker-run durations are unaffected. The join can add up to about 24 seconds of wall time.

### (3) The tests are real

There are four new tests:
- a transient failure followed by success continues and is recorded;
- three failed retries STOP;
- unparsable output is retried;
- a foreign process seen on a retry STOPs.

They replace only `subprocess.check_output` and `time.sleep`. They drive the real `_CoTenancyMonitor.sample` and `_stop_or_reclassify_co_tenancy`.

### (4) Is a supersession note needed?

The signed note fixes three things:
- admission requires zero foreign processes;
- the R1-CARD-SHARE reading;
- foreign counts and memory are recorded at start and end.

It says nothing about how often the monitor samples or how it retries. A recorded retry therefore needs no change to the signed note.

The change also makes **any** foreign process during a run a STOP. Before, the run continued and was reclassified only on a timeout or OOM. This is stricter than R1-CARD-SHARE's "share and record". It is conservative, it decides no outcome, and it only produces a sealed STOP and a retry. It is acceptable under coordinator authority.

**MR-1 (mandatory, coordinator record).** The supersession row must state both rule changes in its text, and inform the author:
- the bounded retry and its maximum gap;
- STOP on a foreign process during a run.

### (5) Hashes for the row

- **Driver:** `r1/c3/d3c_smoke.py` `c03b6dd9ce2473a9304b33432557c50d93eb1649d0db2c9c01a22d6ccca80687` → `a222895740dd6f5c8a111a6e29c60c247e3665262ec4c2d9b0009add9cb44015`.
- **Launch commit:** `c4a3a538d4accf47fe0251a0c954635ed9ed3747`. It descends from `d50ef40e`, so attempt 6 stays a valid ancestor row.
- **Unchanged:** the spec pins and the chains.
- **Must be recomputed:**
  - `paper_file_pins_sha256` (only the driver entry changes);
  - the final-fixture and matched-suite receipts at the new commit;
  - prior-attempts-v7, which adds attempt 6 with `paper_commit` `d50ef40e`.

---

## Gate B: launch-07 draft (evidence `5f9882ce` on `coord/compute`)

**Verdict: ACCEPT the draft.** It carries two mandatory items (G7-1, G7-2). I re-hashed every file:

| File | SHA-256 |
|---|---|
| addendum H | `bb7a4b62` |
| runtime-07 | `f13442cc` |
| launch-07 | `8cd600a7` |
| prior-attempts-v7 | `08fe2d67` |
| final-fixture receipt | `3fb8bc5a` (candidate `c4a3a538`, tree `3845db60`, harness `51c4a169`, 0 skipped) |
| launch-fixture receipt | `b5e55cae` |
| matched-suite receipt | `e27e7893` |
| `run-launch-07.sh` | `6bcd19cb` |
| launcher | `feb9e250` |

The launch commit `c4a3a538` is on `origin/main`.

### (1) Diffs against the final launch-06 bytes (leaf by leaf)

**runtime-06 → runtime-07:**
- checkout paths move from `launch-06/` to `launch-07/`;
- `paper_file_pins.d3c_smoke.py` → `a2228957`;
- the driver and worker scopes and units move to `launch07`: `own_pids` and the pane are `2935598`, `tmux -L d3c-l07`;
- the identity and attestation paths point at the `launch07` draft files;
- the `sidecar_command` entries point at `launch07`, with a fresh intent and owner token `89411bb6…`.

**launch-06 → launch-07:**
- attempt 7, fresh root `launch-07`;
- `paper_commit` → `c4a3a538`;
- review commit → `d0428111`;
- runtime hash.

Harness, pins and the sidecar pin are unchanged. Nothing else changes.

### (2) prior-attempts-v7

- Rows 1–5 are unchanged.
- The new row 6 is launch-06: `paper_commit` `d50ef40e`, seal `4445c19b`, TASL-2, `GPU-4d623e76`, RTX 4090. The STOP record is `dc68f287` according to the addendum.
- Attempt 6's sealed records carry harness `51c4a169` and sidecar `feb9e250`, which equal the current values.
- Earlier attempts carry harness `100dd560`, and sidecar `ac192057` or `d62fa66a`. Each of these is a `from` value in its chain.

### (3) Chains

`pin_supersessions` is byte-identical to addendum G. Both chains start at the signed values:
- `sidecar`: `ac192057` → `d62fa66a` → `feb9e250`;
- `harness_commit`: `100dd560` → `51c4a169`.

The driver change (`c03b6dd9` → `a2228957`) correctly does **not** appear in `pin_supersessions`. The driver is not a spec pin and not in the allowlist, so the driver would refuse it there. It is bound instead by `driver_sha256` and by the PLAN row `R1-D3C-MONITOR-RETRY` (14 Dec (h)).

### (4) Matched-suite exclusion

- `excluded_ids` and `observed_new_ids` are both exactly `r1/tests/test_c3_a4_run.py::test_proc_reader_reads_live_linux_process`. That id is absent from both final ID lists (64 = 64). The tip counts reconcile, at 64 against 65 observed.
- `exclusion_basis` cites `R1-D3C-M9-RACE-EXCLUSION` and the 14 Dec (h) extension in `R1-D3C-MONITOR-RETRY`. That row names this exact id for the `8d7b1a3e`/`c4a3a538` pair. The receipt also carries the job c and job d compare hashes; job d had 0 new IDs.
- Neither the test nor `a4_run.py` differs between `8d7b1a3e` and `c4a3a538`. I checked with `git diff`.

### (5) Addendum H

- **JSON.** It has 19 keys. The `launch_spec`, `prior_attempts`, matched-suite and final-fixture hashes match the files. I recomputed the paper and harness pin-map hashes and they match. The review commit equals `launch-07.notes`.
- **Prose.**
  - It describes launch-06: STOP at 18:44:16Z on a SIGKILL of the `nvidia-smi` child at A2/s79002/s013, 3/8 campaigns done, STOP record `dc68f287`, seal `4445c19b`.
  - It explains the monitor-retry fix.
  - It gives the full history.
- **Wrapper.** It uses the `launch-07` paths and hashes.

### Mandatory items

**G7-1.** After the proposer re-bind, check by diff alone that only these change, then rerun Gate A on the final bytes:
- the attestation (now the stale `34ba30ab`) and identity paths and hashes;
- the `proposer_adapter` record;
- the runtime hash, then `notes.smoke_runtime_sha256`, then the launch hash;
- addendum H's `launch_spec_sha256` and prose;
- the wrapper hashes.

**G7-2.** Launch from `tmux -L d3c-l07` (`own_pids` `2935598`). The worker scope `d3c-smoke-worker-launch07-20261214a` must still be alive, and the attestation must be under 24 h old.

**Note.** On the next STOP, also look at the SIGKILL of the monitor child. With bounded retries, a repeat would now be recorded, not fatal, unless it recurs three times in a row.

---

## G7-1 diff-only Gate B (evidence `287588a9`)

**Verdict: ACCEPT.** I re-hashed the final files:

| File | SHA-256 |
|---|---|
| addendum H | `7d67e94d` |
| runtime-07 | `1c81e1fd` |
| launch-07 | `10f635c0` |
| `run-launch-07.sh` | `d48ada23` |
| attestation | `4890f2b2` |

### What changed against the accepted draft (leaf by leaf)

- **runtime-07:**
  - the attestation path and hash (`34ba30ab` → `4890f2b2`);
  - the identity path;
  - `proposer_adapter.path`, `argv[1]` and `argv[7]` (pid `3562378`, root `d3c_proposer_20261214e`).
- **launch-07:** only `notes.smoke_runtime_sha256`.
- **Addendum H:**
  - JSON: only `launch_spec_sha256`;
  - `pin_supersessions`: byte-identical;
  - prose: the title, the status paragraph, the new G7-1 paragraph and the final-binding hashes.
- **Wrapper:** only `LAUNCH_SHA` and `RUNTIME_SHA`.

### The new attestation

- Host TASL-7, the same GPU (`GPU-ab72fb4a…`), pid `3562378`.
- Its `base_url` equals `runtime.proposer.base_url`.
- Observed `2026-12-14T21:38:13Z`, so it **expires `2026-12-15T21:38:13Z`**.

### Final Gate A

Exit code `0`. It covers the static walk, the dry walk with the live proposer, the join probe (`PROBE PASS`), and the rehearsal seal reverification (`RC=0`).

G7-2 still applies: launch from `tmux -L d3c-l07`, with the worker scope alive.

---

## Foreign-share rule (`4e023faf137e3ca1904e14f2b6714bc34e4a4b20` on `c4a3a538`) and the proposer auto-release

**Verdict: ACCEPT the driver change.** There are three mandatory items before launch-08 (FS-1 to FS-3). The driver is now `r1/c3/d3c_smoke.py` `5fdb57445fe7dd15359174c0fe89b590a1e432aa27b6c9be334a5ace14082df5`, which I recomputed.

### The change

**What it does:**
- **Sampling continues after a foreign process.** The monitor's loop now stops only on errors.
- **Each sample with a foreign process is recorded:** the sample index, the monotonic and UTC time, the count, the memory, and how many entries had unknown memory.
- **The flag is set on each run.** The run record and `result.record` get `card_to_itself = not foreign_seen`.
- **The flag is set on each campaign.** `card_to_itself` is the AND over that campaign's co-tenancy records, and it is written into `smoke_validation` and the campaign record.
- **A foreign process with no loss no longer STOPs.** The earlier STOP-on-any-foreign-process is removed.

**What is unchanged:**
- `_apply_shared_resource_reclassification`: a foreign process together with a timeout or OOM still becomes an infrastructure failure, which sets `shared_resource_loss` and STOPs the attempt. That is the R1-CARD-SHARE loss.
- Three failed samples still STOP.
- The admission rule. `admit_worker_card` and C8 `admit` still require zero foreign processes before each campaign, after the sidecar loads, and at each campaign end.
- The budget rule. A run-budget timeout counts as a proposal failure only when no foreign process was seen; the reclassification still turns a shared-card timeout into infrastructure.

**One consequence to note.** A foreign process that is still present at campaign end, or at the next campaign's admission, still STOPs. This follows the signed admission rule. Admission does not wait for a busy card.

### Tests

There are four new tests:
- a foreign process seen on a retry continues, with `card_to_itself` false;
- a foreign process with an OOM still STOPs;
- the monitor keeps sampling after a foreign process;
- the campaign-level flag is set, and admission with a foreign process STOPs.

Desk run, harness `51c4a169`: focused lane **96 passed, 1 skipped** (Linux-only test).

### (A) The new matched-suite ID is a test flake

The ID is `r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks`. Compute's diagnosis is right that it has nothing to do with the driver. But it is a **per-run** flake, not a substring collision that is fixed for each commit:

- The `jspec` fixture writes `g5_spec.json` with `tmp_path` paths in it (`runs_root`, `sealed_root`, `base`, `harness_dir`).
- The refusal JSON carries `spec_sha256 = sha256(that file)`, and the `world` server record does the same.
- So the hash changes with each pytest temporary-path name, and so with TMPDIR and the run number.
- The test asserts that none of `7006`, `7007`, `7008` or `ar_u00` appears anywhere in the refusal. A random 64-hex digest contains one of those 4-digit strings with probability of roughly 2 % per run.
- The test file is byte-identical across base and tips (`8582768c…`), and it imports no D.3c module.
- On my desk the test **passes at both `4e023faf` and `c4a3a538`**.

**A documented exclusion of this one ID for this pair is sound**, provided it records:
- the mechanism: the hash depends on `tmp_path`, so this is a per-run flake;
- the byte-identity of the test file;
- a targeted rerun.

**FS-1 (mandatory, Compute).** On TASL-2, at tip `4e023faf`, in the same environment, rerun that single test about 20 times and record the passes. Then publish the exclusion row, citing this mechanism and that rerun. Raise a minor ticket to fix the assertion later: check the refusal's text fields, not its hash fields.

### (B) The proposer auto-release

It is **not** in the driver. It is a separate TASL-7 watchdog, `d3c_proposer_release_watchdog.py`, SHA-256 `747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209`.

**How it works:**
- It accepts a POST to `/release`, protected by a token, on the Tailscale interface.
- It sends SIGTERM to the pinned adapter and llama-server PIDs it reads from PID files, and SIGKILL only after a bounded wait.
- It writes `ended_utc` and `held_seconds` to the lease if the wrapper has not.
- It checks that `gpu0.lock` is free, and writes `release-record.json`.

It was tested with a dummy driver on TASL-2: released in 0.1 s for both rc 0 and rc 7, and the wrapper's exit code was preserved. The first dummy run failed one of its own assertions, and the second run fixed it.

**FS-2 (mandatory).** The watchdog is part of the launch machinery but is bound nowhere. For launch-08:
- bind its SHA-256 and argv in an extra runtime key, or in addendum I's prose;
- the wrapper (`run-launch-08.sh`) must POST `/release` on any driver exit, including a trap on signals, and keep the driver's exit code;
- Gate A must show the watchdog armed (its `GET /health`), with the token never written into any bound file;
- Gate B will check the wrapper's trap logic.

**FS-3 (mandatory).** The supersession row (`c4a3a538` → `4e023faf`, driver `a2228957` → `5fdb5744`) must:
- state that **R1-D3C-MONITOR-RETRY's STOP on any foreign process is withdrawn**, and replaced by "record, set `card_to_itself` false, continue";
- state that the loss STOP, the three-failure STOP and the zero-foreign admission rule all stay;
- inform the author, because this changes back a rule recorded hours earlier.

---

## Gate B: launch-08 draft (evidence `aa8acc7a`)

**Verdict: ACCEPT the draft.** It carries three mandatory items (G8-1 to G8-3). I re-hashed every file:

| File | SHA-256 |
|---|---|
| addendum I | `ee47d9d5` |
| runtime-08 | `6952c2c5` |
| launch-08 | `e0a74e78` |
| prior-attempts-v8 | `bfc53b0e` |
| final-fixture receipt | `b99e3a30` (candidate `4e023faf`, harness `51c4a169`, 0 skipped) |
| launch-fixture receipt | `b5e55cae` |
| matched-suite receipt | `8d269e14` |
| `run-launch-08.sh` | `5d8a8a9e` |
| watchdog | `747f7cc8` |
| launcher | `feb9e250` |

Final Gate A exited with `0`.

### (1) Diffs against the final launch-07 bytes (leaf by leaf)

**runtime-07 → runtime-08:**
- checkout paths move from `launch-07/` to `launch-08/`;
- `d3c_smoke.py` → `5fdb5744`;
- the driver and worker scopes move to `launch08`: `own_pids` and the pane are `3362352`, `tmux -L d3c-l08`;
- the identity and attestation paths point at the `launch08` draft files;
- the `sidecar_command` entries point at `launch08`, with a fresh intent and owner;
- a new extra key `proposer_release_watchdog` holds the schema, path, SHA-256 `747f7cc8`, argv, bind `100.106.74.51:8097`, the health and release URLs, the TASL-7 token-file path, and `token_in_bound_files: false`.

**launch-07 → launch-08:**
- attempt 8, fresh root `launch-08`;
- `paper_commit` → `4e023faf`;
- review commit → `39ce780d`;
- runtime hash.

The chains and pins are unchanged. Nothing else changes.

### (2) prior-attempts-v8

The new row 7 is launch-07: `paper_commit` `c4a3a538`, seal `8529284d`, TASL-2, `GPU-4d623e76`, RTX 4090. Rows 1–6 are unchanged.

### (3) FS-2: the watchdog and the wrapper trap

**Binding.** The runtime binds the watchdog by hash and argv. No token is written into any bound file.

**Wrapper.** `run-launch-08.sh` sets an EXIT trap, plus INT/TERM/HUP traps that call `exit 13x`, which in turn runs the EXIT trap. The trap POSTs `/release` with a 40 s timeout and then exits with the driver's return code. Gate A tested this for rc 0, rc 7 and SIGTERM (143): three POSTs received, return codes preserved.

Bash runs a trap only after the foreground command ends. So a signal sent to the wrapper alone releases the proposer only after the driver ends. That is correct: the proposer must stay up while the driver runs. On `tmux kill-session` the driver gets SIGHUP as well.

**Not covered: SIGKILL.**
- A SIGKILL of the wrapper or its whole session, a host loss on TASL-2, or a network partition means no POST is ever sent.
- The watchdog is passive: it acts only on a POST to `/release`. It has **no driver-liveness check and no heartbeat**.
- A SIGKILL from an unknown agent has already happened once, to the `nvidia-smi` child in launch-06. So this gap is real.

**Armed state.** Gate A reports `watchdog_armed: false` and `token_file_tasl2_present: false` because this is still a draft; neither has been started.

### (4) Matched-suite receipt

- `excluded_ids` is exactly `r1/tests/test_t1_g5_job.py::test_review_m2_start_of_job_and_before_tar_checks`. `observed_new_ids` is the same single id.
- The M9 race id is in `missing_failure_error_ids`: it **passed** at the tip, so it needs no exclusion. There is one exclusion here, not two.
- This exclusion is recorded in `R1-D3C-FOREIGN-SHARE` (on main, with the FS-1 rerun: 20/20 at tip, 20/20 at base), and addendum I's prose cites it.
- **Minor.** Unlike the launch-07 receipt, this one has no `exclusion_basis` field. Add it when the receipt is next regenerated. The driver does not read it.

### (5) Addendum I

- **JSON.** It has 19 keys. The `launch_spec`, prior-attempts, matched-suite and final-fixture hashes match the files. The pin maps match my recomputation, and the review commit equals `launch-08.notes`. The chains are byte-identical to addendum H.
- **Prose.**
  - launch-07: STOP at 22:28:23Z on a transient foreign process (1 process, 890 MiB) in A0/s79001/s012, STOP record `8ba0f774`.
  - The foreign-share rule, including the explicit withdrawal of the R1-D3C-MONITOR-RETRY STOP, citing `R1-D3C-FOREIGN-SHARE`.
  - The watchdog, the exclusion, and the full history.

### Mandatory items

**G8-1 (re-bind, diff-only).** After the proposer and watchdog start, only these may change:
- the attestation, identity and adapter records;
- the watchdog's runtime record, if its PID or argv changes;
- the hashes derived from them, and the addendum's launch spec hash and prose;
- the wrapper hashes.

The final Gate A must show:
- `watchdog_armed: true`, from `GET /health` only, without triggering a release;
- `token_file_tasl2_present: true`;
- no token in any bound file.

**G8-2 (the SIGKILL gap, before launch).** State the mitigation in the launch card, and run it:
- while launch-08 runs, Compute checks on every round that the wrapper and driver PIDs are alive on TASL-2;
- if both are gone and no `release-response.json` exists, it POSTs `/release` itself (or releases by hand on TASL-7) and records that it did;
- at the next watchdog change, add a heartbeat: the wrapper sends a keep-alive while it runs, and the watchdog releases on its own after 60–120 s without one.

**G8-3.** Launch from `tmux -L d3c-l08` (`own_pids` `3362352`). The worker scope must still be alive, and the attestation must be under 24 hours old.

---

## G8-1 diff-only Gate B (evidence `07928f9a`)

**Verdict: ACCEPT.** I re-hashed the final files:

| File | SHA-256 |
|---|---|
| addendum I | `97f360d3` |
| runtime-08 | `7d41d8b7` |
| launch-08 | `8833c884` |
| `run-launch-08.sh` | `2d3c040a` |
| attestation | `4c36d3f5` |

The `draft-v1` runtime equals the draft I accepted (`6952c2c5`).

### What changed against the draft (leaf by leaf)

- **runtime-08:**
  - the attestation path and hash (`4890f2b2` → `4c36d3f5`);
  - the identity path;
  - `proposer_adapter.path` and pid (`3606961`, root `d3c_proposer_20261215a`);
  - watchdog-derived fields: the `health_url` and `release_url` host moves from `.51` (the bind address) to `.50` (the routable address, the same pattern as the adapter's `base_url`), and three new fields are added: `pid` `3607513`, `token_file_present: true` and `token_file_mode 0o600`.
- **launch-08:** only `notes.smoke_runtime_sha256`.
- **Addendum I:** in the JSON, only `launch_spec_sha256` changes. The chains are byte-identical.
- **Wrapper:** `LAUNCH_SHA`, `RUNTIME_SHA`, and `RELEASE_URL` moved to `.50`.

### Final Gate A

Exit code `0`. The watchdog check reports `GET /health` `ok` (pid `3607513`, the pinned lease and proposer directory), `watchdog_armed: true` and `token_file_tasl2_present: true`. It shows no token value.

### The attestation

TASL-7, llama-server pid `3606961`, the same `base_url`. Observed `2026-12-15T01:58:39Z`, so it **expires `2026-12-16T01:58:39Z`**.

Still in force:
- **G8-2.** Compute checks the wrapper and driver PIDs on every round and POSTs `/release` itself if both have died.
- **G8-3.** Launch from `tmux -L d3c-l08`.

---

## Result validation: D.3c engineering smoke, attempt 8 (evidence `756d8c7a`)

**Verdict: VALID WITH GAPS.** The run itself is a valid engineering PASS. The note's acceptance record is not complete until the gaps below are closed.

### Hash checks

- The evidence `SHA256SUMS` verifies 25 of 25 files.
- My hashes match the remote root `SHA256SUMS`, which has 21,614 entries:
  - `smoke-summary.json` `c792f2d1…`;
  - `launch.json` `d9c43417…`;
  - `sidecar.log` `04d6ba0b…`.
- The remote seal check returned rc 0 (21,614 entries).
- Driver exit code `0`. The summary reads `verdict PASS`, `ENGINEERING_ONLY`, `evidence_authority false`.

### Acceptance criteria in note §4

1. **Fixed fixture. PASS.**
   - Evidence: `focused_checks` in `smoke-summary.json`; the final-fixture receipt at `4e023faf` on harness `51c4a169`, with two funded verify calls on distinct seed pairs plus the static path; the static lane at `0af0a49c`, 5 passed.
   - The note's "harness `100dd560`" is superseded by `R1-D3C-ROUTE1-SUPERSESSION`.
   - The start identity is shared across arms for each seed (`2ca31756`), and the driver checks this for each instance.
2. **Offline and live feature bytes at calls 20, 21, 79 and 80. PASS.**
   - Evidence: `focused_checks.feature_bytes.call_indices`, and `real_sidecar_fixture` at call 21, which matches launch-fixture `b5e55cae`.
   - **Gap (text only):** nothing yet records that "calls 21–80 are beyond the G.5 training index range".
3. **Live A5 and fault injection. PASS.**
   - Evidence: `real_sidecar_fixture.pass` with digest `a27ed3f1`.
   - `fault_injection`: a normal reply; a malformed reply giving `prior_unavailable` through the A1 prior; a digest mismatch giving a protocol STOP; a disconnect giving an infrastructure loss.
4. **Eight sealed completion receipts. PASS.**
   - Evidence: `smoke-summary.json` `campaigns` and `admissions` (8 each), plus the per-campaign `smoke_validation` blocks.
   - Every campaign: 20 runs, all ok (160 of 160), `ended_on: worker_runs`, at most 61 calls (cap 80).
   - Controller paths are confirmed by driver validation.
   - A5 has 47 forecasts and 0 fallbacks, with an accepted pinned response on both seeds.
   - Records and snapshots are covered by the seal.
5. **Desk margin-reference assessment. MISSING.** The report contains no such assessment.
6. **Seal and manifest with an explicit PASS. Partly met.**
   - The seal, namespace, fixture, identity and sidecar checks, the roster and ledger counts, and the host and lease records are all present.
   - **The resource projection and the margin assessment are not sealed or bound.**
   - The note also requires "the reviewed engineering summary and seal digest" to be bound before the author considers the production pre-declaration.

### Required reports (note §3)

**Present:**
- charged work: 160 runs and 263 calls;
- tokens: 474,019;
- worker seconds: 2,112 s;
- call/run ratio by arm: A0 0.95, A2 1.5, A3 1.5, A5 2.625;
- lease durations: TASL-2 4,865 s and TASL-7 7,458 s, so 3.42 GPU-h for attempt 8;
- sidecar peak memory: 9,338 MiB;
- `card_to_itself`: false for four runs in three campaigns; all admissions and end checks saw 0 foreign processes;
- monitor retries: 1.

**Missing or not stated explicitly. My figures, from `smoke-summary.json`:**
- **Proposal overhead:** 263 proposer transport intervals, 2,554 s in total, median 8.9 s.
- **Sidecar inference:** 48 forecast intervals (47 plus the fixture), 10.7 s in total, median 0.09 s.
- **Idle overlap:** `forecast_worker_overlap_count = 0`.
- **Active sidecar time:** separate from the lease, as the note asks.
- **Held time per attempt:** staging and attempts 1–8, giving the cumulative ≈12.94 GPU-h. The report gives only the total, plus a pointer to the attempt-7 report.

### Release-record defect

This is **a follow-up, not a STOP.**
- The release watchdog is launch machinery outside the note's STOP list, which covers pins, policy, seeds, data boundary, state, protocol, caps or accounting, fixture, and admission.
- It is bound only by an extra runtime key.
- The proposer processes were gone (`remaining_pids: []`) and the lease was later confirmed free.
- The cause is that the watchdog inherits fd 9 on `gpu0.lock`, so its own `flock` check reports the lock as held.
- Fix before the next use: close inherited file descriptors when spawning the watchdog (`close_fds`, or `exec` with fd 9 closed), or check `/proc/locks` excluding its own PID. Add the heartbeat from G8-2 at the same time.

### What the note requires next

1. **Close the gaps (Compute, then a tier-E check).** Write a reviewed engineering summary that contains:
   - the desk margin-reference assessment from note §4.5;
   - the figures listed above;
   - the line on calls 21–80;
   - per-attempt held GPU-h;
   - the smoke seal digest, `root-SHA256SUMS`.

   Bind it, for example in a PLAN row, together with the `smoke-summary` hash `c792f2d1…`.
2. **Update the 144-campaign projection** from these observations, plus the node-specific worker and sidecar preflights for CIFAR-10 and Breakout (note §3). Here FMNIST used about 0.43 held GPU-h per campaign across two cards, excluding staging. Q8 sets the production reporting line at the larger of 150 GPU-h and this smoke-backed projection. It must be reported to the author **before the production signature**.
3. **Author step.** The production pre-declaration must be rebound to the final commits: launch `4e023faf`, harness `51c4a169`, driver `5fdb5744`, runner `01dbac13`, launcher `feb9e250`, the data-link route, and the foreign-share rule. It then needs tier-E review and its own signature. A separate launch note follows. The smoke itself grants no evidence status and no automatic transition to production.
4. **Inform the author** that cumulative held time is ≈12.94 GPU-h, about twice the 6.2 threshold, which was reported at attempt 5.
