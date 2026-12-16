# M1 utility: independent recomputation (Coordinator, 16 Dec 2026, tier 1, development data)

Compute -18 (d4ff65ae1) is technically ACCEPTED. `recompute.py.txt` uses its own formulas for actions, utility and task-equal means, reads the cleared development files directly, and gives the same estimate to six digits for supervised Kev, the six unadapted model rows and run-all. Intervals and calibrated rows were not recomputed.

181 edits, seven tasks, price 0.1 noise units per run. Utility = price part + retained part.

| Policy | Utility | Price | Retained | Runs | Kept (truly better / worse) |
|---|---:|---:|---:|---:|---|
| skip all | 0 | 0 | 0 | 0 | |
| supervised Kev | −0.0661 | −0.0907 | +0.0246 | 159 | 33 (19 / 10) |
| d3-mini, with edit | −0.0914 | −0.1000 | +0.0086 | 181 | 72 (28 / 27) |
| d3-ultra, with edit | −0.0376 | −0.0713 | +0.0337 | 126 | 32 (15 / 9) |
| GLiDE CPU, with edit | −0.0573 | −0.0914 | +0.0341 | 161 | 33 (19 / 8) |
| run all, keep if measured better | −0.0799 | −0.1000 | +0.0201 | 181 | 36 (24 / 12) |
| perfect screen, keep if measured better | +0.0364 | −0.0216 | +0.0580 | 42 | 16 (16 / 0) |
| perfect foresight | +0.0895 | −0.0216 | +0.1111 | 42 | 42 |

Readings that the numbers allow:
- No forecast has a positive estimate. The estimates that differ from zero do so because most rows are run and paid for, not because kept edits are bad on balance.
- 42 of 181 edits improve by more than the price. The most a screen can gain with the present keep rule is about 0.036 noise units per edit, so this table has little room to separate forecasts.

Limits: these 181 edits were used in earlier selection. One price. Each edit is valued alone; what a run teaches for later edits is not counted. "Truly better" means the sign of the audited increment, which has its own noise. No model or teacher choice follows from this. Science reads M1 once, together with the selector after 27 fits.
