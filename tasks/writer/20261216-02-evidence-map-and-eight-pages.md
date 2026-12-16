# writer/20261216-02 — P0 · ICML manuscript: evidence map and the eight-page text (start now; do not wait for new experiments)

Repository: dowlingwong/paper_B_manuscript, main d5e18e890eb9fdcc0f59659fb79121a6a3b4699c. Plan: canon/PAPER_B_PLAN.md, runbook §3. Dates: abstract 14 Jan 2027 AoE, paper 22 Jan 2027 AoE.
Supersedes writer/20261216-01 (both drafts are delivered; B continues as a Coordinator/Science stage, C stays separate) and parks D.3c text (P2).

1. Evidence map (first delivery, one table): every claim in abstract, introduction, results and discussion → released source file + hash, population, comparator, unit, interval, primary/exploratory, status (supported by a
   released number / theory / missing). Three separate columns: prediction gain, local decision gain, final trajectory gain. Include the negatives as results: gate non-pass, 0/8 and 0/5 Holm rejections, LADDER 0.702 vs A5 0.695
   (descriptive; neither equivalence nor superiority), priced utility −0.0336 [−0.1035, +0.0084], A4 calibration collapse, coverage limits.
2. Text: bring the main body to the eight-page argument of runbook §3 with the existing evidence. Central question: does predictive generalization become decision and trajectory generalization? Name the missing evidence plainly
   (§4A matched information test, L1 grouped table, M1, LeadingOnes) with a placeholder that cannot be mistaken for a result. No invented or expected numbers.
3. Figures 1–3 from released tables with versioned scripts; leave Figure 4 panels marked as unmeasured.
4. Abstract draft that is true today, plus a list of the sentences that would change for each §4A outcome (positive, null, stopped).
5. Daily: push the manuscript branch, report commit + three layout builds + page counts. The Coordinator merges manuscript main and advances the research pin; prepare the Overleaf package with `tools/prepare_overleaf.py`.
New claim wording about new results needs the Science verdict; wording of already released readings does not need another review.

**Rules for this card.** R1-BC-THREE-TIERS: tier 1/2 work needs no Science review, no signature and no formal review loop; run the affected tests and
report. Anything meant to support a paper claim is tier 3 and waits for its Science stage. No new worktree (321/32, additions frozen) and no local branch:
use the slot named in STATE.md "Slots" after you confirm your own release and run `tools/worktree_budget.py --check-reuse`. Push detached HEAD to the remote
task branch. Deliver partial results as soon as they exist. If this card blocks, report the blocker once and take the next card in the same round.
