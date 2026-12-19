# local/20261219-65 — P0 · Paper B: loss profile of the 520 P3 acceptances (tier 1, records only)

for: local · written 01:04 CET 19 Dec · first in Local's queue.

Rules for every card of this round (author decision relayed 19 Dec): the §4A confirmation and its audit have absolute priority; compute -63, its locks, budget, blinding, analysis, resources and watch stay exactly as they are; no file of the running confirmation is touched and no closed read is reopened; no B GPU or B host CPU is used. Released or permitted development records only; descriptive only; no new data collection. Canonical files, runbook §4I, PLAN and Paper C's outline/LaTeX are being edited by Codex: do not edit them.

1. Locate in released/permitted development records the 520 P3 acceptances (keeps). Reported split 188 / 162 / 170 is **to be verified**: state where each count comes from (commit, path, filter) and whether they sum to 520 under one definition. Keep them separate from C1 throughout; any C1 or sealed/test row stays closed — if a count needs one, say so and stop that part.
2. Classify each acceptance by its realised effect in raw units and in task noise units σ: positive; zero; slight loss; severe loss (state the cut points before computing, e.g. |Δ| < 0.1σ zero, 0.1–1σ slight, > 1σ severe; report sensitivity to ±50 % of the cuts).
3. Report counts and shares per class, per task and per split; cumulative loss (sum of losses, raw and σ) and its concentration (share of total loss carried by the worst 1 %, 5 %, 10 % of acceptances, a Lorenz-type table, and by task).
4. Where an effect cannot be computed from released records, count it as not comparable; never impute.

Report on `coord/local`: table, sources with commits and digests, the script digest.

## Addendum 1 · 01:05 CET 19 Dec · author's detail on the original proposal (relayed); -63 untouched

**Replaces item 2.** The main analysis uses the source's own pre-existing positive threshold δ_n (the original raw threshold of each record; cite where it is defined), **five classes**: Δ ≤ −δ; −δ < Δ < 0; Δ = 0 exactly; 0 < Δ < δ; Δ ≥ δ. Small values are never treated as zero; "zero" means exactly zero. My σ cut points become a secondary view at most.
**New item:** separately list the rejections (discards/skips) and missed gains that have an **independent label** (a realised outcome not used to make the decision), and report utility = benefit − harm − cost per class and in total, with sources.
Keep any result already produced under the earlier wording, labelled as such; use new results only within existing permissions; do not widen any read.

## Addendum 2 · 01:06 CET 19 Dec · source corrected (relayed); supersedes "keep separate from C1" and item 1

**The 520 acceptances are the published C1 Sweep 2 summary over the seven main tasks** (P3 is the split), see `docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md` §3.1 on main and manuscript `generated/c1-pooled.tex`. **Use only these published summaries; no C1 read, no reopening of any C1 file.** Published counts: 188 accepted with Δ ≤ 0; 350 − 188 = 162 with small positive Δ (0 < Δ < δ); 520 − 350 = 170 at or above the threshold (Δ ≥ δ). Rejections: 1,695, of which 617 have Δ > 0, including 174 at or above the threshold. Z = 1,446 / 2,215 is a pooled denominator: it does not split the accepted Δ ≤ 0 into exact zero and negative tail.

Therefore: report the five classes and the cumulative loss **as far as the published summaries identify them**, and mark the rest **not identifiable** (e.g. Δ ≤ −δ vs −δ < Δ < 0 vs Δ = 0 within the 188). You may give **lower and upper bounds** on the severe-loss count from the published per-node FKδ, MKδ and Z, with the derivation, marked for Science to check. An independent development sample may be used **only as a separate demonstration with its own denominator**, never mixed with the C1 counts. No §4A resource. Results produced under the earlier wording stay, labelled superseded.
