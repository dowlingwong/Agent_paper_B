# DRAFT for Science · §4F foreign-occupancy missing-data rule (ruling 20261220-4f-proof-2b-cotenant item 4)

Status: **draft by Compute, not in force.** Science fixes it before any timing-relevant run is exposed. Nothing
below authorizes a run, a retry or a replacement.

## Input (decided before any outcome is read)

- For each timing-relevant interval (one arm observation: placement start to end of the measured span), the
  monitor log (`b4f_occupancy.Monitor`, ≤ 1 s cadence) and `b4f_occupancy.occupancy_rule(log, interval)`.
- The rule reads only occupancy records: counts, memory and gaps. It never reads timings, scores or any other
  outcome, so the invalid/valid label cannot depend on results.
- `timing_valid` is false if the interval is not fully covered, any gap overlaps it, any sample in it failed or
  is missing, or any sample shows a foreign process, an unknown process, or unattributed memory above the fixed
  tolerance.

## Rule (symmetric, prospectively fixed)

1. **Unit.** The unit is the pre-registered comparison unit: every arm observation that one contrast pairs,
   for example the same instance, seed and block across all arms. This must be fixed in the stage record before
   exposure.
2. **Listwise within the unit.** If any arm observation in a unit is invalid, the **whole unit is missing for
   every arm of that contrast**. One arm is never dropped alone.
3. **No replacement.** An invalid unit is not rerun, re-seeded or replaced, either automatically or selectively.
   The planned denominator stays the reported denominator.
4. **Accounting.** Each invalid observation keeps its incident record: monitor log, rule output, settlement,
   and billing at the actual card-seconds under the existing ledger. GPU time spent on invalid units counts.
5. **Analysis.** Each contrast is estimated on complete units only. Report next to it:
   - planned, complete and missing units, for each arm and for each contrast;
   - a **bound**: the contrast with every missing unit set to the worst case for the claimed direction, and
     again to the best case, using the outcome's fixed range or the pre-registered cap.
6. **Not estimable.** If the missing share for a contrast exceeds **m** (Science fixes m; Compute suggests 10 %
   of planned units), report the contrast as *not estimable under co-tenancy*. Do not estimate it.
7. **Same rule for every arm, length and phase.** The long spans (F = t0 + 30,583 s) are more exposed. That is
   expected, and it is disclosed through the per-length missing counts. It is never corrected by selective
   reruns of long spans.

## What is not covered (needs Science)

- Whether occupancy found only by the post-release check, after the timed span ended, invalidates the unit.
  Compute proposes **no** for timing, because the timing interval is closed by then. The whole-card proof
  criteria stay binding either way.
- The value of m, and the outcome ranges used for the bound.
- Whether "unknown" occupancy should count as foreign for the bound, or be listed separately. Compute proposes
  to list it separately.
