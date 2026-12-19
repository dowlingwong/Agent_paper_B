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

## Addendum 1 · 04:24 CET 19 Dec · brief re-check of Compute's fixes (affected tests only)

Compute fixed findings 1–7 on `compute-20261219-76-d3c-budget` @ `c13afdfe0cb382608b2c980b2aed7e0e0c47f641` (`coord/compute` 5c97b5636, `reports/20261219-76-addendum-10-budget-fix-and-packet.md`). It merged your attack file byte-identical (`e443fc5d…`) and reports 30/30. The Coordinator re-ran the 30 tests at c13afdfe0 in the pinned venv: **OK**.

**Your re-check, about 15 minutes:**
1. For each of your **five repros**, confirm the required behaviour holds at c13afdfe0. Also check the hook-exception and reload paths, and recursion through lists of dicts.
2. Look for **one new regression** that the fixes may have introduced: for example, a valid future-skew tolerance of a few ms; a STOP persisted twice; or a clamped charge that hides the overrun from the ledger.
3. Give a verdict: ACCEPT, ACCEPT WITH MINORS, or blocking findings with file:line.

**Order.** Run this before -78 addendum 9 if -78's matched suite is still running.

## Addendum 2 · 05:16 CET 19 Dec · accepted; one follow-up test later

Your re-check (cc5b3ca4d, ACCEPT WITH MINORS) is accepted. The Coordinator has bound the skew-tolerance fix, with a tolerance of ≤ 2 s, as a D.3c launch condition (-76 addendum 11), and has resubmitted the stage to Science.

**When Compute delivers revision 3a:** re-run your skew probe against it and confirm the result in one line. That is the only work left on -79. Until then, continue with -78.

## Addendum 3 · 05:17 CET 19 Dec · after Compute delivers -76 revision 4 (Science r3 REVISE)

Science requires Local to check the following, once Compute delivers revision 4 (-76 addenda 11–12):
1. **Release path.** Independent bounded release when the watchdog stalls or its hook fails, with the stated detection latency.
2. **Fresh but undercounting telemetry.** Telemetry that is up to date yet reports fewer card-seconds than were really used must not let a unit pass its cap.
3. **Recovery.** Recovery under the new per-unit cap.
4. **Skew tolerance of ≤ 2 s.** Test 1.5 ms, 1.9 s and 2.1 s, plus your probe.
5. **Integration of isolation.** The real search, cache and history consumers in the D.3c production path must sit behind the campaign- and attempt-bound guard.

**Output.** A verdict with file:line, and adversarial tests for any of the five that have none. Run the affected tests only.

**Order.** Wait for Compute's revision 4; continue with -78 in the meantime.

## Addendum 4 · 06:08 CET 19 Dec · brief re-check of revision 5 (after -74 addendum 4)

Compute fixed your -79 addendum 3 findings (`coord/compute` c3ef1f94d, branch `compute-20261219-76-d3c-budget` @ `fb31ff2817234bec94d2e37ed98da278712548fc`). 50 affected tests pass, including your two attack tests, unchanged.
- **Finding 1:** the held-card wall floor; telemetry that undercounts is flagged and STOPs, and its outcome is withheld.
- **Finding 2:** `admit()` now starts the dead-man timer.

**Your re-check:**
1. Confirm both fixes. Try one more undercount variant: telemetry time before `now` with a plausible counter that is still below the wall floor at `now`.
2. **Integration.** You noted that `D3CBudgetGuard`, `DeadmanLeaseRelease` and `D3CStorageGuard` are not referenced in `d3c_production.py`. The Coordinator treats wiring them into the real runner as a **launch condition**: a reviewed launch binding with an integration test. Say whether revision 5 changes this, and list the exact call sites that the launch binding must add.
3. Give a verdict.

**Order:** after -74 addendum 4.

## Addendum 5 · 07:12 CET 19 Dec · after Compute -76 addendum 13 (revision 6): review the launch integration test

Science r4 asks Local to check, in the **reviewed launch integration test**, these gaps:
- accounting and dead-man coverage **from lease acquisition** until **confirmed release of both leases**: acquire before admit, and a poller stopped before cleanup;
- **stalled release callbacks**;
- the **complete 60 s bound**, including polling latency.

Also check the single admission predicate (projected ≤ U_max, and B ≥ 9.3446785 with S cumulative across attempt directories), and the test that rejects terminal audit information in `final_outcome`.

Verdict with file:line. **Order:** after -74 addendum 5 and -78 addendum 11.

## Addendum 6 · 11:20 CET 19 Dec 2026 · re-check rev 7 (after local -80 addendum 1)

**Re-check.** Compute -76 addendum 14 (`coord/compute` e36edfb07) moves `compute-20261219-76-d3c-budget` to **`35a1975bca134521002de43019114fa131cae798`**. Re-check your three rev-6 findings on the changed paths only (`d3c_budget.py`, `d3c_launch_binding.py`), plus all 60 affected tests.

**Two points to rule on explicitly:**
1. The split of each host's deadline into a primary half and the remaining fallback time.
2. Recording a fallback still stalled at the bound as `confirmed: false`. Confirm that the poller then stays alive, the unit stays unsettled, and the reserve H still covers it.

**Cross-port the §4F attack patterns (joint root-cause check).** Port the -80 patterns that apply to D.3c:
- the dead-man persists STOP before it releases;
- admission fails closed without primary and fallback callbacks;
- a projected cost that is NaN or negative is refused;
- a recovery attempt cannot charge a second audit allowance.

List every remaining blocker at once. Verdict with file:line. Mac CPU only; D.3c stays P2. Run this after -80 addendum 1.
