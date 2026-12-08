# D.3b smoke NaN-serialization and admission fix: independent review (Claude, tier E)

Code-Commit: 8ab31934011ce59cecda374b0f4a47cf2acb5854
Verdict: ACCEPTED WITH MINORS

**Reviewed.** `local-20261208-05-d3b-smoke-nan-fix` @ `8ab31934011ce59cecda374b0f4a47cf2acb5854`. It is one commit on
main `59c34d2b` ("Fix D.3b smoke reference serialization and admission checks").

The diff against main touches exactly five files:
- `r1/c3/d3/d3b_smoke.py`;
- `r1/c3/d3/d3b_smoke_cases.py`;
- `r1/c3/d3/d3b_smoke_fixture.py`;
- `r1/tests/test_d3b_smoke.py`;
- `docs/r1/proposals/d3b_same_job_smoke_20261208/PROTOCOL.md`.

These are unchanged: `d3b_launch.py`, `learned.py`, `run.sh`, `fixture.json` (so the fixture SHA-256 is the same),
`staging.json`, and the launch-prep manifest and deployment drafts.

**Context.** Compute report 110 is on record branch `compute-20261208-d3b-smoke` @ `e2fb1614`.
- Attempt a: a foreign PID appeared on card 0 between the 17:00:16Z preflight and the 17:00:47Z startup check.
- Attempt b: `a3_reference` produced the 30-column feature row with NaN at columns 19–20. The strict writer raised at
  `d3b_smoke.py:294`.

This is m1 of my earlier review (`07d57e42`), which found that the first execution of the host path is the smoke
itself.

**Method.**
- I read committed bytes only, in a scratch clone, with a clean harness clone at `9bb41680`.
- I used Anaconda Python 3.11, with no torch or lightgbm locally.

## Checks

1. **The NaN encoding applies to the diagnostic row only.** It is explicit, documented, and leaves the booster input
   unchanged.
   - In `a3_reference`, `booster.predict(matrix)` runs before any encoding, on the original float matrix with NaN.
   - Only a `tolist()` copy (`features_row`) has `None` at `np.flatnonzero(np.isnan(matrix[0]))`, recorded as
     `nan_columns` (zero-based, indexed against `feature_order`).
   - `probs` is computed from the unmodified booster output.
   - `_write_json` still uses `allow_nan=False`, and so do `append`, the receipt and the P.4 reference.
   - `PROTOCOL.md` documents the encoding.
   - The production A3 path (`LGBMPrior.predict_raw` → `feature_matrix`) also passes NaN to LightGBM, so the
     reference and production see the same input.
2. **New test, simulated end to end.**
   - `test_ada_startup_writes_strict_a3_reference_before_rechecking_card` runs the real `AdaSmoke.startup()` with
     the real fixture, the real `featurize_view`/`proposal_row`/`feature_matrix` and the real `a3_reference`.
   - Only the booster, the subprocesses and the probes are faked.
   - It asserts that the booster received shape `(1, 30)` with NaN at 19–20 for both views.
   - It asserts that `a3-reference.json` parses with `parse_constant=fail`, that `features` holds `null` exactly at
     `nan_columns`, and that `probs` is normalized with bin 0 equal to 0.
   - This is the attempt-b path, now executed in a test.
   - `json.loads(..., parse_constant=fail)` also shows the fixture row contains no ±inf.
3. **Admission.**
   - `require_empty_card(phase)` raises `SmokeAdmissionRefusal`, a `LaunchStop` subclass. The supervisor calls it at:
     - `admit()`, after the lease check;
     - `startup()`;
     - "before offline A5 reference", immediately before the CUDA reference subprocess;
     - "before proposer start".
   - Inside `admit`, `main` writes FAIL with `case: 0` and the exception name.
   - Inside `startup`, `Smoke.run` maps it to `failure.case = 0` and appends no case row. The receipt stays FAIL with
     `cases_passed == []`, and `validate` is never reached.
   - The new test covers a card taken during `p4-entry-import` and during `a5-offline`. It asserts the refusal
     happens before the proposer starts, and that the receipt is FAIL, `case 0`, with empty `cases` and
     `SHA256SUMS` written.
4. **There is still no false-PASS path.**
   - `status="PASS"` is still assigned only after nine returned cases, `finish()` and the launcher's
     `verify_receipts`.
   - The new branch can only change the failure's case number. It cannot change the status.
5. **The torn-line fix (my earlier NIT n4).**
   - The sidecar runtime receipt is now parsed only when a full `\n`-terminated line starts with `b'{"digest":'`.
   - The new test writes a partial line first, then the complete line, and asserts that exactly one record is
     accepted.
6. **Tests.**
   - `test_d3b_smoke.py`: **19 passed** (15 earlier plus 4 new), 0 skipped.
   - All `test_d3*.py`: 603 passed, 9 failed, 4 skipped. The failure IDs are identical at base `59c34d2b`: 8 in
     `test_d3_gate_output.py` and 1 in `test_d3_hpo_runner.py`, from my local environment.
   - Skipped as before: the torch test in `test_d3_learned.py`, the /proc endpoint guard, and the HPO tests.

## My own sweep of the m1 host paths

I looked for non-finite values, missing keys and type errors.

- **Strict writers.** I checked every strict-JSON sink and what it holds:
  - receipt, `lease.json`, `manager-usage.json`, `a3-reference.json`, attempt journals and seals;
  - `gpu-samples.jsonl`, the sidecar metrics and the P.4 `a5-reference.json`.
  - Controller details pass `t_star` and `V` through `control._f`, which turns non-finite values into `None`.
  - `pi`/`mu`/`tau`/`probs` derive from validated 12-bin forecasts.
  - The FakeAda tests already serialize real controller details strictly, for the real fixture views, on both the A3
    and A5 controller types.
  - No case result carries the A3 feature row.
  - CUDA-event seconds and allocator peaks are finite numbers or ints.
- **A5 logits.** `a5_reference` writes `logits`. `belief_logits_from` returns native logits (`softmax12`), a linear
  head, or `log(p + LOG_EPS)`. The Kev pointer mask uses `-1e4`, not `-inf`. All are finite by construction. A
  non-finite value from the model would raise in the writer, which gives FAIL.
- **Missing keys and types.** I rechecked the route, deployment, environment-receipt and `parse_gpu` keys against
  the committed drafts and found no change. `run.sh`, `MeasuredLoader` and `serve_a5 --engineering-metrics` are
  unchanged and reread clean.

## Findings

**BLOCKING.** None.

**MAJOR.** None.

**MINOR m1 — a job-owned leftover CUDA context is now filed as an admission refusal.**
- The removed check "offline A5 CUDA context did not unload before service start" is now covered by
  `require_empty_card("before proposer start")`.
- `cotenants()` counts as "own" only the proposer and sidecar.
- So a CUDA context left behind by the job's own offline P.4 reference would be filed as a `case 0` admission
  refusal, as if another user's process were present.
- The refusal message records count and memory, but not PIDs or job-tree membership.
- **Recommendation:** record PIDs and whether each is in the job tree, and treat a job-tree PID as a case-1 FAIL.
  Until then, Compute should resolve PIDs by hand, as it did in report 110.
- Neither branch can produce PASS.

**MINOR m2 — Local's sweep is not documented.** The card asked Local to read every m1 host path. The commit fixes the
torn line and adds the exception name to the admission receipt. It records no list of what was read and what was
found. My own sweep (above) found no further defect of this class. The coordinator should ask Local for a short
sweep note, or accept this review's sweep in its place.

**NIT n1.** `nan_columns` uses `isnan`. A ±inf feature would still raise in the writer, which fails closed. The fixed
fixture contains none (the test proves it). `~np.isfinite`, with the value class recorded, would be more general.

**NIT n2.** `admit()` now calls `job_gpu.check_cpu_binding(route)` directly, and `verify_campaign_environment` already
ends with the same call. The duplicate is harmless.

**NIT n3.** Some race windows remain:
- between the last empty-card check and the proposer's context creation;
- between the proposer start and the sidecar start. Later co-tenants are recorded, not refused, which is consistent
  with the spec.
Compute should still choose an idle card and record co-tenants in the capacity report (earlier m6).

## Launch and command impact

- **What changes for the launch.** No production or launcher file changes. The `r1/` changes are limited to the three
  smoke modules and their test.
- **What needs redoing after the merge.**
  - The merge creates a new `CODE_COMMIT`, which the smoke's `paper_commit` and the launch note must both bind.
  - The launch-commit review must be redone for that commit.
  - Earlier m7 still applies: any later code change needs a new smoke.
- **The smoke commands are unchanged except for `CODE_COMMIT`**, and the run ID: use a fresh `d3b-smoke-eng-*`. This
  covers `run.sh`, its arguments, the environment exports, the pre-checks, `fixture.json` and `staging.json`.

FINAL VERDICT: ACCEPTED WITH MINORS (NaN encoding limited to the diagnostic feature copy with nan_columns, booster input unchanged, strict JSON elsewhere; empty-card re-checks before the offline reference and the proposer, refusals stay FAIL case 0; no false-PASS path; 19/19 smoke tests, D.3 failure IDs unchanged vs 59c34d2b) @ 8ab31934011ce59cecda374b0f4a47cf2acb5854
