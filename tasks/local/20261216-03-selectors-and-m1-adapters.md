# local/20261216-03 — P0 · Kev-Pred vs Kev-Decision outer selection, and the shared M1 adapter contract (tier 1/2)

Source: runbook §4F selector table and §4H M1 step 1. Start the code and synthetic tests now; real scoring needs local/20261216-01's folds.
A. Selectors. One candidate pool, same predictions for both criteria. Kev-Pred = minimum mean RPS of the audited increment. Kev-Decision = maximum mean retained increment minus price × charged evaluations
   on supported decisions, agreements at zero difference. Freeze in code before any ranking: tie rule, scoring population, price (0.1 σ per run), verification access, decision rule, task scales. Average within root, then
   roots within task, then tasks equally. Output: per-fold and overall ranks, Spearman of higher-is-better scores, winner stability, switch directions, signed value, root-bootstrap intervals conditional on the fits.
   A skipped, unmeasured run has unknown gain: coverage is reported, never imputed as zero. Kev-Return is P2, not here.
B. Candidate inventory: which Kev settings (learning rate, step, seed) already have predictions made without the scored root? If none are out-of-fold, say so and give the refit list with GPU cost. No refit yet.
C. M1 adapter contract for compute/20261216-02: 12 categories by id, inert bin preserved, fixtures (normalization, boundaries, option order, truncated edit = failure, invalid JSON = failure), with/without-edit prompt
   pair where the without version leaks no derived edit clue. Ship C first; Compute needs it.
Done when: module + synthetic tests with planted cases where the two selectors must agree and must differ; then the development table, labelled exploratory. Identical winners is a valid result.

**Rules for this card.** R1-BC-THREE-TIERS: tier 1/2 work needs no Science review, no signature and no formal review loop; run the affected tests and
report. Anything meant to support a paper claim is tier 3 and waits for its Science stage. No new worktree (321/32, additions frozen) and no local branch:
use the slot named in STATE.md "Slots" after you confirm your own release and run `tools/worktree_budget.py --check-reuse`. Push detached HEAD to the remote
task branch. Deliver partial results as soon as they exist. If this card blocks, report the blocker once and take the next card in the same round.
