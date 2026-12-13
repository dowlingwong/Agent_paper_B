# local/20261213-09 — D.3c X3 fault-prior fix

for: coordinator

**Task ID.** `local/20261213-09`  
**Base SHA.** `31d574636d58b815de6787d6174a93a0d761a32e`  
**Deliverable branch.** `local-20261213-09-d3c-x3-fault-prior` @ `3388f7471a6abf3f32cfa514de693ebc8b2f1a4f`  
**Review branch.** `review-20261213-09-d3c-x3-fault-prior` @ `6b05b3e86281e4ae3a54ad5112ff950986de7b55`  
**Queue read.** `origin/coord/coordinator` `ad729970f14442806b700b7dba10707cc382e199`; `origin/main` `9e44891ca0d98675095dc4ad465e47160c8616fe`.

## Result (five lines)

- X3 is fixed: `_fault_forecaster` returns the real `forecast_online(deployment, prior, online)` callable plus the pinned A1 fallback; `exercise_sidecar_faults` uses that fallback for all four stub replies.
- The new regression calls the real `forecast_online` against the loopback stub with no composition mock and verifies the malformed-reply fallback version/digest are the pinned A1 prior.
- `_prior_constants` transposes the smoke's node-keyed constants to the D.3 adapter's arm-keyed contract at all three prior-build sites; without it both A1 and A2 raised `KeyError` after fault injection.
- Focused `r1/tests/test_d3c_smoke.py`: **40 passed, 1 skipped**. All `r1/tests/test_d3c_*.py`: **202 passed, 3 skipped**. `git diff --check` is clean.
- Fresh-agent review: **FINAL VERDICT: ACCEPTED**, no blocking findings. No live smoke, host job, lease, model run, sealed/test/evaluation read or remote submission was performed.

## Deliverables and hashes

| Item | SHA-256 / commit |
|---|---|
| Base | `31d574636d58b815de6787d6174a93a0d761a32e` |
| Final deliverable tip | `3388f7471a6abf3f32cfa514de693ebc8b2f1a4f` |
| Review tip | `6b05b3e86281e4ae3a54ad5112ff950986de7b55` |
| `r1/c3/d3c_smoke.py` | `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4` |
| Independent review record | `68575b9cd547b5950cc762a40512f71d188228b76f0438418e44dc0225a239fb` |

Evidence and exact commands are under `docs/r1/reports/d3c_x3_fault_prior_20261213/` on the deliverable branch.

## Review trail

Fresh reviewer `d3c-x3-reviewer` independently reproduced **40 passed / 1 skipped** and **202 passed / 3 skipped**, checked the real prior-binding guard, and confirmed the constants transpose is necessary at the A1 fallback, A2 controller and fault-injection sites.

## What happens next

1. Coordinator performs the X3 diff check against `e06a6d6f` and fills the smoke draft's driver pin.
2. The coordinator assembles the D.3c signature packet for the author; no smoke starts before the separate signature and launch card.
3. At launch, Compute regenerates the final-fixture receipt and runs the M9 matched full suite against the exact launch commit.

**Decided alone:** kept the fix on a new task branch from the accepted X1 tip, added the minimal constants-contract adapter required by the real prior builder, and used synthetic loopback fixtures only.
