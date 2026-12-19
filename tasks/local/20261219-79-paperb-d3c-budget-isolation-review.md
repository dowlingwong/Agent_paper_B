# local/20261219-79 · Paper B D.3c · review the 128 GPU-h budget guard and audit isolation (Science REVISE r2 blocker 1)

for: local · from: coordinator · 03:25 CET 19 Dec 2026 · tier 2 (code review and affected tests; Mac CPU only)

**Why.** Science's REVISE r2 on the D.3c 144-campaign stage (`reports/20261219-sci-packets/D3C_144_STAGE_R2_SCIENCE_RULING.md`, blocker 1) requires that **Local checks the overrun, lost-telemetry and recovery cases** of Compute's enforceable budget guard. Compute delivered the guard in `coord/compute` c6acc638b (`reports/20261219-76-d3c-stage-r2.md`).

**What to review.** Branch `compute-20261219-76-d3c-budget` @ `1610e277897d941a79d480956ffb61f7c729409e`, with parent research main 542ccbe21:
- `r1/c3/d3c_budget.py` and `r1/tests/test_d3c_budget.py`;
- `r1/c3/d3c_audit_isolation.py` and its tests, at the paths given in that report.

**Review against Science's blocker 1.**
1. **Admission.** No unit is ever admitted whose worst-case cost could overrun the remaining balance: admission requires B = 128 − S − Q ≥ U_max + R + H. Check how U_max = 4.6557 GPU-h is derived (stress, with audits inside), and that R (recovery) and H (release of both hosts) are each counted exactly once.
2. **Stall.** A stalled unit with no telemetry is stopped safely, through the controlled stop and release hook, before the allowance is exhausted, at the hard held-card-second deadline.
3. **Lost or uncertain telemetry** counts as spent.
4. **Recovery** respects the reserve gates, and a STOP persists and refuses any further admission.
5. **Interrupted units** get no scientific outcome.
6. **Isolation.** Later campaigns and retries cannot consume earlier audits through files, caches or histories.

**Write the missing tests.** For any of the six with no test, add your own adversarial test, for example a clock skew, a negative or duplicated heartbeat, an overflow, or a stop during release.

**Output.** Report on `coord/local` with:
- a verdict: ACCEPT, ACCEPT WITH MINORS, or a list of blocking findings with file:line;
- the tests you ran and added, and their results;
- any defect, with a minimal reproduction. Do not fix Compute's code yourself unless the fix is a one-line test; Compute owns the fix.

**Order.** Run this after -78 addendum 9 (still pending) and in parallel with the -78 matched suite. Affected tests only.
