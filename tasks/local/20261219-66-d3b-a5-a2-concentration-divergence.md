# local/20261219-66 — P0 · Paper B: D.3b A5−A2 over 126 paired starts — where the gain sits and where the paths first diverge (tier 1, descriptive)

for: local · written 01:04 CET 19 Dec · after -65.

Rules for every card of this round (author decision relayed 19 Dec): the §4A confirmation and its audit have absolute priority; compute -63, its locks, budget, blinding, analysis, resources and watch stay exactly as they are; no file of the running confirmation is touched and no closed read is reopened; no B GPU or B host CPU is used. Released or permitted development records only; descriptive only; no new data collection. Canonical files, runbook §4I, PLAN and Paper C's outline/LaTeX are being edited by Codex: do not edit them.

Source: released D.3b records (`docs/r1/reports/d3b_finish_20261210/RECORD.md` on main and the files it binds; the released campaign snapshots of the 126 paired starts).
1. **Concentration:** distribution of per-start A5−A2 terminal difference (raw and σ); share of the total positive and negative difference carried by the top 1/5/10/25 starts; by task.
2. **First divergence of the common prefix:** for each pair, the first step at which the two campaigns' action sequences differ: its type (proposal differs; same proposal, execute vs skip; keep vs discard; stop), its timing (step index, runs and calls used), the remaining budget at that point; and the classes "no divergence" and "not comparable" (state why).
3. Cross-tab divergence type and timing against the terminal difference, descriptively; no test, no new selection rule.
Report on `coord/local` with sources, commits and digests.

## Addendum 1 · 01:05 CET 19 Dec · author's detail on the original proposal (relayed); -63 untouched

**Add to item 1 (post-hoc sensitivity, labelled as such):** recompute the A5−A2 mean and interval (i) removing the six largest positive differences, (ii) removing the six largest negative differences (symmetric tail), (iii) removing Climate's top two starts. Report each next to the full result; no conclusion changes are drawn from them.
Keep any result already produced under the earlier wording, labelled as such; use new results only within existing permissions; do not widen any read.

## Addendum 2 · 01:18 CET 19 Dec · three-arm description (relayed author decision)

Add a **descriptive three-way comparison on the same starts: A5, A2 and LADDER**, from released D.3 terminal results only. For each arm, split its change from the start into the **positive part** and the **negative part** (per start: max(Δ, 0) and min(Δ, 0)); take the between-arm differences of each part separately and check that the two parts add up to the difference of the totals. Report per task in raw units, wins/ties/losses per pair of arms, the rate at which both arms end on the same final configuration, and costs (runs, calls). Keep this distinct from the positive and negative tails of the difference itself (items 1 and Addendum 1). Where a common prefix is missing, report coverage; do not open any sealed original. Keep results already produced; descriptive only; released or permitted records only; no new read; -63 untouched.
