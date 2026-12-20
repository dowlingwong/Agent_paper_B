# compute/20261219-75 add. 127 · SHARE-1 trace/fixtures r3: items 1–3 closed or named, two design findings escalated

CPU only. No GPU, no Ada contact, no submission, no external contact, no spending. Route B, every proof deadline,
the owner pause, 1b PASS, 2b FAIL/STOP, the unique 2c allowance and all holds are unchanged.
**No production limit or file was changed.**

- **Code:** tests only. The task branch `compute-20261219-75-b4f-launch-binding` moves from `5d415d16d` to
  `889b8d0ac`, adding `r1/tests/test_b4f_timing_fixtures_r3.py` (14 tests).
- **Tests.** The new module: 14 passed (`t-r3.log`). The full b4f suite on the final tree: **842 passed, 5 host-only skips, 0 failed**
  (`b4f-suite-final.log`). It ran on the working tree that was committed unchanged.

## Answers

1. **Cutoff versus unit (item 1).**
   - The coded U_max (3,600 held card-s) fires in the first 12–15 % of a priced 24,489–30,604 s unit. At the priced
     pace every production or rehearsal start would be lost before its audit.
   - Its charge-bound and scheduler terms belong to the HTCondor route and do not exist on route B.
   - Proposed: one ladder per span from its sealed (T, R): `U_stage = T − audit reserve − settlement reserve − 60 s`,
     F unchanged as the hard kill, per-stage admission reserve, one billing rule.
   - Durability: terminals, settlements and guard state are written without `fsync`. Arm seals live in memory until
     settlement. Nothing is relied on before settlement, so a kill or crash loses the whole start, never scores it
     wrongly. Proposed: fsynced writes and per-arm durable seal records. Existing limits are kept.
2. **Accounting (item 2).**
   - Both denominators are reported. On executable trajectories an unanswered call always ends the arm, so every
     scored arm has attempted = answered. The two differ by exactly one call, and only on an arm that ended on it.
   - **The "80 sends" was a reservation-only simulation** that kept sending after the refused retry. The executable
     arm ends at call 11 with 11 sends.
   - **Y ≤ 81,920 is hard. X ≤ 2,539,520 is a pricing assumption:** 2,560,000 and 2,621,360 are admitted within the
     modelled-time bound.
   - Prompt admission is not checked on the client. The server's handling of an overlong prompt is unverified.
3. **Records and boundaries (item 3).**
   - Per-arm records for 58 scenarios.
   - Demonstrated: order-dependent loss (the same hazard loses P or K depending on the row), paired omission,
     missing-primary suppression, incident retention with charges, and no replacement.
   - **Not demonstrable: the first-invalid-span STOP is not built (D13).**
   - New gaps: a start with no audit gets no analysis record, and no code writes one (D13). A deadline inside the
     audit still scores the start (D14). The dead-man overwrites the stop reason after a budget stop (D16).
   - **Correction to add. 124:** the arm-order cycle does not balance positions at N = 21 or 28. K runs before P in
     14/21 and 21/28 starts, and X runs last in all 21 starts at N = 21 (D15).
4. **Escalated design findings.**
   - Only K and P are exposed to sidecar failures. **Yes, an existing 8h r3 design asymmetry.**
   - The worker OOM that changed L's score is **not** L-specific. The rule (a charged failed run, no retry) is the
     same in every arm; the score changes only where that arm would have kept the run (shown for K and L).

## Files

| File | What |
|---|---|
| `RECONCILIATION.md` | item 1 clock table, mismatch, proposed ladder, persistence; item 2 denominators, the 80 sends, token totals, simulation vs executable; item 3 demonstrations, roster positions, boundary gaps; escalations; D10 extended, D13–D17 |
| `PER_ARM_RECORDS.md` | matched per-arm records (calls, charged runs, failed runs, forecasts and fallbacks, keeps, audit, changed decision fields) for all 58 four-arm scenarios |
| `fixture_results_r3.json` | every r3 scenario output (executable trajectories, analysis outputs, per-arm records) |
| `test_b4f_timing_fixtures_r3.py.txt` | the test module at `889b8d0ac` |
| `per_arm_table.py` | builds the per-arm table from the add. 124 and add. 127 outputs |
| `t-r3.log`, `b4f-suite-final.log` | the new module and the full b4f suite on the final tree |
| `SHA256SUMS` | digests of the files above |

## Next

- Science rules on the reconciliation (item 1 ladder and billing, D13–D17) and the two escalations.
- Local verifies deployed guards, occupancy enforcement, attribution, cleanup and release, as ruling item 3 requires.
- No code change until then.
