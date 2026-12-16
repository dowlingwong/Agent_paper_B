# local/20261216-07 — P0 FIRST · §4A donor support counts (tier 2, counts only)

The 16 Dec addendum of local/20261216-01 (GROUPS/SUPPORT) is still open: the delivered audit counts roots, not donor cells. This decides the §4A comparison and is now the critical path. Design: reports/20261216-4a-design-ruling.md §3 and §9.

1. Collector on the same cleared reader (allowlist before decode, full clone). For the 181-row, 21-start Sweep 2 development roster: rows and distinct parents per cell task × proposer/decoding × memory mode × structural/local × worker half (1–10, 11–20 from actual
   preceding charges), zeros included; the same after collapsing halves; the hold-one-parent-out check (≥ 2 remaining parents for every held-out lookup, all modes and descendants of the parent removed); every legally reachable live cell (append-only summary
   memory only) with its parent count, and the rule used to call a cell reachable. Reconcile 757/42 training and 181/21 development rows, and the two different 371-row populations.
2. Two layers, reported separately. UPPER BOUND: counts before the vector binding to parent 114ed39e…. Binding can only remove rows, so if the bound already fails both tests (fine and collapsed), M fails whatever Ada returns. If the bound passes, say "unverified until bound".
3. History features for X: availability of masked dropped-line counts and every field of the context predictor on the 757 training rows; decide full or reduced X by availability only.
4. No gain, no label value, no forecast value, no ranking in any output. Synthetic tests with planted zero cells, a parent shared by both modes, and a bound that passes before and fails after collapse.
Push code + tests, hand the exact command to Compute (compute/20261216-06) at once; the run itself is minutes.

**Then, in this order:** finish -04 → **-08 scoring code for LeadingOnes B**, below → -03 A fold builder (next section) → -05 report.

## 20261216-08 (same file) — LeadingOnes B scoring code, fixtures and development lengths only
Write the scorer of the pinned B draft (0cdeba2d, "Exact test") as a separate module: exact integration over both offers, seven price tags, primary at the exact mean price, 32-refit bootstrap with `interval` seeds, replay of 49,152 offers as a path check, both verdicts always reported.
Use only fit lengths and synthetic forecasts. Never evaluate lengths 16/32 and never read a stored prediction file. It must refuse to start without the prediction commit, its digests and an explicit clearance record. Required contents: the scoring paragraph of reports/20261216-leadingones-b-fit-stage/SCIENCE_RULING_V1.md, in full.

## 20261216-03 A, next part — fold refits for Kev-Pred vs Kev-Decision
-06 (54403c743): technically ACCEPTED; merge follows the matched suite. Build the per-fold SFT, early-stopping and calibration inputs for the three grouped folds (folds.json 88c52535…): six roots fit, the held-out three only scored, nothing about them in normalization, stopping or calibration.
Fixed Kev-4B base and recipe, five-epoch budget, learning rates {1e-5, 3e-5, 1e-4} × seeds {0,1,2} = 27 fits. Where the fitting roots are split again for stopping and calibration, do it by root and state the counts. Include training-prior and history-only baselines.
Leakage tests first. Exploratory (tier 1); hand to compute/20261216-07.
