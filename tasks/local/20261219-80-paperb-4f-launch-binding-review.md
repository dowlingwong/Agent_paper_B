# local/20261219-80 · Paper B §4F · review the launch binding and Science REVISE items (tier 2; Mac CPU only)

for: local · from: coordinator · 07:33 CET 19 Dec 2026

**Why.** The §4F stage is under Science REVISE (`reports/20261219-sci-packets/B4F_STAGE_SCIENCE_RULING.md`). Compute delivered two things:
- the launch binding, `compute-20261219-75-b4f-launch-binding` @ `ce20f5a167abf1800d1be3ddd37a221dd77c6414`, with the guards wired into `b4f_runner.py`, `tools/b4f_job_wrapper.py`, `tools/b4f_submit_deadman.py` and `b4f_consumers.py` (`coord/compute` a24f031cd and 35fffb294);
- stage record revision 2.

Adversarial review was the pattern that found real defects on D.3c (-79).

**Review.**
1. **Accounting and dead-man coverage.** Both must run from lease acquisition until confirmed release, including stalled release callbacks and the whole release bound with the polling latency included. Check both the in-job path and the submit-host path (`condor_rm`).
2. **Admission predicate.** Projected ≤ U_max = 1.0 GPU-h per start, and `B = 260 − S − Q` ≥ the reserve, with S cumulative across attempt directories. The same check must apply to the recovery of zero-exposure admission failures only (Coordinator note revision 1, item 6).
3. **Consumer isolation** at the actual search, cache, history, refit and audit consumers. Foreign, prior and sealed inputs must be refused. Baseline keys are accepted only at the scoring join, once -74 addendum 5 gives the baseline its own identity.
4. **Undercounting telemetry, NaN/inf, skew, and a STOP persisted before release.** These are the -79 attack patterns; re-use your attack tests where they apply.
5. **Enforced limits.** Refit and audit limits, eviction and removal preserving evidence, and storage checks against the actual retained outputs.

**Output.** A verdict with file:line, adversarial tests for any gaps, and the affected tests only.

**Order.** After -74 addendum 5, and before -79 addendum 5. Wait until Compute's -75 addendum 27 (one canonical isolation module) is delivered, so you review the final commit.
