# local/20261213-05 — P1 matched information ablation: data inventory and frozen development spec (Design role)

Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa: runbook §4A "Development on common histories", PAPER_B_PLAN §1.
Arms: full frozen Kev distribution, shuffled Kev (whole predictive distributions within prespecified task/proposer/edit-class/budget strata,
seeded permutations, no self-matches, outcomes never shuffled), training task mean, history-only forecast, task-collapsed Kev, A2 registered
comparator, greedy and fitted LADDER for context.
1. Inventory first: proposal, pre-action ledger, forecast vector, execution, audit and valid counterfactual fields by split and model hash on
   authorized development data (Sweep 1/2 train/dev; nothing from test, gate or C1 material).
2. Freeze the common eligible set, score and prediction-to-action transform; state per arm which rule layer, prior, temperature, price and
   verification access are shared. Estimators: aligned-minus-shuffled utility, task-prior-minus-aligned RPS, execution changes, keep switches
   by sign, saved runs; pairing within start, start resampling within task, permutation variability separately; missing runs never scored 0.
3. Precision/power by simulation at the root level, cost, and the outcome that would make the design uninformative.
4. Outline (no launch) the live donor-substitution intervention of §4A with its donor-bank constraints.
Design only: no new collection. Report with the spec, a review, and an AUTHOR decision sheet if a Level 2 choice arises.

## Added 13 Dec (coordinator, from the Tier D manuscript review 05560607)
Budget-pacing alternative: tabular A5−A2 +1.163 coincides with A2−A0 −0.652 and four of A2's five call-cap stops. Include in the spec a
pre-declared check that separates edit information from budget pacing (e.g. arms matched on call/run pacing; report cap-stop counts per arm and
task). Also specify, as a descriptive exploratory computation on released D.3 campaign outputs (no new collection, labelled post hoc), the paired
A5−LADDER interval per task and pooled, with start-level resampling.

## REASSIGNED 13 Dec 07:10 (coordinator) → Writer in the Design role (`writer/20261213-10`). Local: do not start this card.
