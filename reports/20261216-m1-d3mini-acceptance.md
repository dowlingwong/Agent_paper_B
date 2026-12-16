# M1 · D3-Mini development screen: accepted as data, headline corrected · 16 Dec 2026

Compute `8bbe73f39`, 181 of 181 Sweep 2 development rows, 21 starts, exploratory. Recomputed by the Coordinator from the delivered rows and the pinned targets (2c68f5a2…) with the definition in `r1/c3/train/metrics.py`; script `20261216-m1-d3mini-check.py.txt`. The reported totals reproduce exactly.

The score has two parts: one for the no-effect bin and one for the conditional forecast over the 11 bins. All 181 edits are material, so the target of the no-effect bin is zero.

| Forecast | Total RPS | No-effect part | Conditional part |
|---|---:|---:|---:|
| D3-Mini with edit | 0.0344 | 0.0014 | 0.0330 |
| D3-Mini without edit | 0.2302 | 0.2046 | 0.0256 |
| Task mean of the 757 training rows | 0.0213 | 0 | 0.0213 |

1. **The reported "edit contribution" of 0.196 is not evidence that the edit helps.** It comes from the no-effect part alone: without an edit in the prompt the model puts 63 % on "no effect".
2. On the conditional part the forecast is better WITHOUT the edit: difference (without - with) -0.0074, 95 % interval over starts [-0.0104, -0.0040], the same direction in all seven tasks.
3. D3-Mini with the edit, as released and uncalibrated, is worse than the task training mean: +0.0131 [0.0092, 0.0166]. For reference, the published value of fine-tuned Kev-4B on the same 181 rows is 0.0241.

Limits: zero-shot, no calibration, three starts per task, development rows with known selection overlap. This says nothing yet about the larger models or about D3-Mini after calibration. No paper text uses 0.196.
