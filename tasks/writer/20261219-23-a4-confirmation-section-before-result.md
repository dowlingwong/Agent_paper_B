# writer/20261219-23 — P0 · Paper B: the §4A confirmation section, written before the result (tier 2, no outcome)

for: writer · written 00:37 CET 19 Dec · the confirmation is running (results expected about 21 Dec).

From released files only: research main `36bf9ed9e` (PLAN row R1-B-4A-CONFIRMATION; `reports/20261218-4a-confirmation-stage-v1..v3/`, `prediction.json`, `analysis-config.json`) and the pilot result `reports/20261218-4a-pilot-result/`. On a manuscript branch from main `2e94972ef`:

1. Write the setup and method paragraphs of the confirmation (population of 329 fresh starts on seven tasks, arms F, X, L, budget per campaign, audit with ten paired seeds, primary F−X equal-task mean of normalized gain, Welch–Satterthwaite interval, ±0.20 interpretation band, conditional Holm F−L, frozen bootstrap and deletion sensitivities, exposure map, prediction published before the run) exactly as frozen; cite the prediction digest.
2. Put every number the analysis will produce behind a `\TBD{…}` macro named after the export field it will come from; no guessed value.
3. Write the three interpretation paragraphs in advance, each tied to the frozen rule: F−X interval above +0.20; inside ±0.20; below −0.20 (plus the inconclusive case of an interval crossing a band edge). Only one will be kept; mark them clearly.
4. One-line pointer in the introduction and abstract to the confirmation, with `\TBD` for its result clause.

No §4A campaign, ledger, audit or forecast file is to be opened; no outcome exists in released files yet. Both anonymous builds must pass. Report on `coord/writer`.
