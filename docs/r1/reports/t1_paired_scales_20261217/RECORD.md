# T1 paired noise scales by task (17 Dec 2026)

Engineering values, descriptive. No test and no verdict.

- **Definition.** R1-T1-FEAT-DECISIONS, D6 A and D6-sigma B: sigma_node is the median paired SD over material edits, or over all edits if none is material. delta_n follows D18: max(0.002, 0.25 x median paired SD).
- **Function and input.** `sweep2/t1_tasl/g5_noise.py:derive` on the published G.1b copies that the T1 train/dev release row cites, with the Titanic addendum. All hash, seed and count guards were active. No label, outcome or sealed file was read.
- **Scope.** The eight tasks of the release row. The four stopped tasks have no value.
- **Run.** `recompute.py` (its header names the call) writes `result.json`.

| Task | sigma_node | delta_n | Material edits | Scale from |
|---|---:|---:|---|---|
| mlab_cifar10 | 0.02126 | 0.005316 | 4 of 4 | material edits |
| mlab_imdb | 0.003978 | 0.002 (floor) | 2 of 4 | material edits |
| mlab_ogbn_arxiv | 0.0622 | 0.01555 | 4 of 4 | material edits |
| mlgym_breakout_minatar | 8.439 | 2.23 | 3 of 4 | material edits |
| mlgym_cifar10 | 0.009362 | 0.00234 | 4 of 4 | material edits |
| mlgym_fmnist | 0.004376 | 0.002 (floor) | 4 of 4 | material edits |
| mlgym_houseprice | 7354 | 2136 | 2 of 4 | material edits |
| mlgym_titanic | 0.01512 | 0.003779 | 0 of 4 | all edits |

Each row is in the units of that task's metric, so rows cannot be compared. The T1 search comparison (D.3c) did not run; these scales support no T1 result.
