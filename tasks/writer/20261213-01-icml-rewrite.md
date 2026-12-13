# writer/20261213-01 — P0 ICML manuscript rewrite: reconcile branches, eight-page argument, figures, discussion

Writer runtime: GPT-6.3 Astra (`gpt-6.3-astra`), reasoning high, Codex CLI. Planning revision d24a0159efe51d4ca382e2299a9fb592050d93fa
(read with git show): canon/PAPER_B_PLAN.md, runbook §3 "Paper B manuscript and results" (eight-page argument, four scientific figures,
discussion and readiness), docs/r1/references/ICML_RESEARCH_POSITIONING_20261212.md. Released evidence on research main 70ba7fce only.

Repository: paper_B_manuscript, main 5cc66c5. Unmerged inputs to reconcile (inspect each, adopt what is reviewed and still true, list what
you drop and why):
- `codex/icml-positioning-dec12` 68858d76772a4b067129dde6beb10a8811e4199d (author-approved ICML positioning, first round);
- `writer-20261210-01-d3b-esyn-manuscript`, `writer-20261210-03-manuscript-minors-appendix`, `writer-20261211-01-diagnostics-wording`
  (D.3b, E-SYN, diagnostics; check which parts already reached main via later merges);
- older: `codex/paper-b-evidence-dec08`, `codex/dev-decisions-dac-20261207`, `writer-20261206-02-t1-release-done` — report status only.
Work on a new task branch `writer-20261213-01-icml-rewrite` from manuscript main.

Deliver:
1. Title "When Does Better Prediction Improve Automated Research?" and the eight-page argument of runbook §3 (lead with the empirical puzzle
   LADDER 0.702 / 20.23 calls vs A5 0.695 / 26.15 calls, descriptive). Replace technical-report prose, chronological status, internal IDs;
   resolve logical conflicts; keep every registered contrast family (0/8, 0/5 Holm), rev 7 readings with qualification in the appendix.
2. Four vector scientific figures from versioned scripts over released tables (one search step; where a threshold matters — synthetic panels
   labelled; per-task paired effects + aggregates with LADDER and costs; forecast→action→outcome aligned panels with separate cohorts).
   Captions with estimand, population, interval method. Placeholder macros for anything unreleased — never an estimate.
3. Discussion that ties the threshold theory to the empirical results (and states what is still untested), practitioner guidance per cap,
   and the motivation for Paper C. Theory: keep the proposition in the appendix until R1-PROOF-POLICY review (local/20261213-04).
4. Three outcome previews of the gate paragraph (pass / non-pass / STOP) written before any gate value exists, from released aggregates only.
5. Both draft builds pass; page count ≤ 8 main pages; zero unresolved \todo except declared placeholders.
Never read a sealed, test or gate value. Report on coord/writer with repo URL, branch, commit, both build results and page counts,
remaining placeholders, the evidence reference for each number, and the list of adopted/dropped branch changes.
