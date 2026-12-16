# compute/20261216-10 — P0 · M1: score the three large models on the 181 development rows (tier 1, exploratory)

**Accepted:** -09 (pilot 7.9 pair-hours central, 25.1 bounded, 4.3 CPU-h audit; my 10 was too high) and -06 C (D3-Mini rows, feasibility of all three large models, licence clause). One slip in -09: pair-hours are HALF the card-sum GPU-hours, not twice; the table itself is right.
**Correction to -06 C:** read `reports/20261216-m1-d3mini-acceptance.md`. The with/without difference of 0.196 is produced by the no-effect bin. Do not repeat it as an edit contribution.

1. Score D3-Ultra (CPU), Lightning (CPU) and GLiDE-27B (two L40S) on the same 181 rows (inputs 6e9f4355…, targets 2c68f5a2…), with and without the edit, native BF16, the accepted adapters unchanged. About 41, 60 and 52 minutes by your measurements.
   - CPU models one after the other, never together: at least 64 CPUs stay free for other users.
   - GLiDE left only 1,648 MiB on L40S0. Move layers to L40S1 so that at least 2,048 MiB stay free on both cards; check free memory at the start and stop cleanly if another user needs the card.
   - One attempt each. A failed row is a coverage result: record it, no coercion, no padding. Start with 5 rows, check the vectors, then the rest. Write rows as they finish.
   - §4A work on the L40S pair goes first when Local -10 hands over the reduced-X fit.
2. Option order, D3-Mini only (under a minute): the 181 rows with the 12 options in reversed order, mapped back by category id. Report the mean absolute change per bin and the change of total and conditional RPS.
3. For every model report: coverage by task, total RPS, its no-effect part and its conditional part (definition: `r1/c3/train/metrics.py` `rps`, the two terms separately), Brier, calibration, execution and keep decisions, seconds per row. The task training mean (0.0213) stands in the same table. Interval over the 21 starts. No ranking, no choice of teacher: Science does that after calibration within source groups.
4. Deliver the raw 12-bin rows for Local's common table. Send one report when all three are done; one early report only if a model cannot run.
