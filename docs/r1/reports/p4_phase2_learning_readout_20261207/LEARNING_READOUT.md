# P.4 phase-2 learning curves — sanitized readout

Cells: **72/72**. Dev roster n_dev: [371]. Cost: **4.9208 step GPU-h / 10.2449 held device-h**.

Aggregate dev `rps_skill` (positive = better than the task-mean reference) at 250 / 500 / 1,000 training rows; mean over seeds 0–2 (sd in parentheses). The `full` column is the full-fold selection `score` from `selection/full/selection.json` (same metric, rates, seeds and 371-row dev roster), not one of the 72 learning cells; the full counts are 1,904 rows (`pooled`) and 1,311 (`sweep2_only`).

## pooled

| arm | 250 | 500 | 1000 | full | n1000−n250 (paired) |
|---|---:|---:|---:|---:|---:|
| kev-0.8b | -0.150 (0.020) | -0.059 (0.010) | -0.020 (0.039) | +0.096 | +0.1293 |
| kev-4b | -0.281 (0.317) | -0.009 (0.048) | -0.037 (0.129) | +0.147 | +0.2445 |
| qwen3.5-0.8b-base | -0.145 (0.032) | -0.127 (0.022) | -0.191 (0.128) | -0.014 | -0.0455 |
| qwen3.5-4b-base | -0.179 (0.041) | -0.111 (0.097) | -0.077 (0.177) | +0.118 | +0.1014 |

## sweep2_only

| arm | 250 | 500 | 1000 | full | n1000−n250 (paired) |
|---|---:|---:|---:|---:|---:|
| kev-0.8b | -0.067 (0.043) | -0.079 (0.066) | +0.038 (0.065) | +0.056 | +0.1056 |
| kev-4b | -0.088 (0.063) | -0.023 (0.048) | +0.159 (0.049) | +0.075 | +0.2471 |
| qwen3.5-0.8b-base | -0.110 (0.022) | -0.134 (0.031) | +0.002 (0.122) | -0.012 | +0.1115 |
| qwen3.5-4b-base | -0.143 (0.103) | -0.139 (0.089) | +0.041 (0.136) | +0.009 | +0.1831 |

The net paired 250→1,000 change is positive in 7 of 8 arm–variant pairs; 4 of 8 are non-monotone across 250/500/1,000. The `pooled`/`kev-4b` change rests largely on one seed at 250 rows (SD 0.317). The variant ordering by point is not constant: `sweep2_only` is higher at 250 and 1,000 rows for all four arms, `pooled` at 500; at full training `pooled` leads for three arms and is essentially tied for `qwen3.5-0.8b`. These are descriptions of the exported aggregates, not an arm-selection recommendation.

## Paired arm contrasts vs kev-4b (same seed and point)

| variant | point | contrast | mean paired difference | per-seed |
|---|---:|---|---:|---|
| pooled | 250 | kev-0.8b - kev-4b | +0.1315 | -0.0136, -0.0979, +0.5061 |
| pooled | 250 | qwen3.5-0.8b-base - kev-4b | +0.1359 | +0.0009, -0.0570, +0.4637 |
| pooled | 250 | qwen3.5-4b-base - kev-4b | +0.1025 | -0.0692, -0.1359, +0.5127 |
| pooled | 500 | kev-0.8b - kev-4b | -0.0500 | -0.0191, -0.0937, -0.0371 |
| pooled | 500 | qwen3.5-0.8b-base - kev-4b | -0.1183 | -0.0694, -0.1622, -0.1232 |
| pooled | 500 | qwen3.5-4b-base - kev-4b | -0.1016 | -0.1641, -0.1577, +0.0169 |
| pooled | 1000 | kev-0.8b - kev-4b | +0.0163 | +0.1121, -0.0802, +0.0170 |
| pooled | 1000 | qwen3.5-0.8b-base - kev-4b | -0.1542 | +0.0939, -0.4081, -0.1482 |
| pooled | 1000 | qwen3.5-4b-base - kev-4b | -0.0406 | -0.0504, -0.1982, +0.1269 |
| sweep2_only | 250 | kev-0.8b - kev-4b | +0.0206 | -0.0607, +0.0074, +0.1150 |
| sweep2_only | 250 | qwen3.5-0.8b-base - kev-4b | -0.0220 | -0.0817, +0.0162, -0.0005 |
| sweep2_only | 250 | qwen3.5-4b-base - kev-4b | -0.0546 | -0.2368, +0.0615, +0.0115 |
| sweep2_only | 500 | kev-0.8b - kev-4b | -0.0563 | -0.0640, -0.0797, -0.0253 |
| sweep2_only | 500 | qwen3.5-0.8b-base - kev-4b | -0.1116 | -0.0653, -0.0900, -0.1794 |
| sweep2_only | 500 | qwen3.5-4b-base - kev-4b | -0.1162 | -0.1408, -0.1479, -0.0598 |
| sweep2_only | 1000 | kev-0.8b - kev-4b | -0.1209 | -0.1100, -0.1398, -0.1130 |
| sweep2_only | 1000 | qwen3.5-0.8b-base - kev-4b | -0.1576 | -0.2252, +0.0287, -0.2765 |
| sweep2_only | 1000 | qwen3.5-4b-base - kev-4b | -0.1187 | -0.0054, -0.1618, -0.1888 |

Small n (3 seeds per point); this is a development diagnostic, not a confirmatory test. No interval or verdict is claimed.
