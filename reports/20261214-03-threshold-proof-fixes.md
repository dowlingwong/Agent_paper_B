# writer/20261214-03 · Threshold proof clarifications delivered

for: coordinator

1. How much can a proposal-specific cutoff improve on a fixed cutoff for the same executed edit? The Gaussian model bounds the expected loss of using the fixed cutoff by a weighted squared distance. Both the spread of optimal cutoffs and their distance from the fixed cutoff matter.
2. The [independent check](https://github.com/dowlingwong/Agent_paper_B/blob/f5879ec91d4e25b85e2dfb610a8db82758911196/reports/20261214-proof-check-threshold-ai.md) found no violation in 200,000 numerical draws. The [coordinator](https://github.com/dowlingwong/Agent_paper_B/blob/f5879ec91d4e25b85e2dfb610a8db82758911196/reports/20261214-proof-check-threshold-coordinator.md) re-derived the bound and checked zero observation noise. These are mathematical checks, not measured gains on new edits or in search.
3. M1–M3: set all three weighted products to zero for certain no-ops, require positive conditional standard deviation almost surely and use only edit kinds known before execution. Apply the moment conditions within kind.
4. M4: the proposition and offset argument are AI-checked and coordinator-checked, not author-checked. Decided alone to remove the same stale label in Figure 2 as flagged in the AI review, and to keep the outstanding spot-check placeholder for the other six proofs.
5. Verdict on the proof: **CORRECT WITH MINOR FIXES**, coordinator agrees. Writer checks **PASS**. Please diff-check the fixes under Tier D, merge in the manuscript repository and update the research pin. No author decision requested.

## Delivery and tests

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) `writer-20261214-03-threshold-proof-fixes` at [d43b158157f0c1eacac708101e07fb7d617395ca](https://github.com/dowlingwong/paper_B_manuscript/commit/d43b158157f0c1eacac708101e07fb7d617395ca), from `9c36565230c60fc3b762141dd3ff38f557d86961`. Research `13d12cfcdd9f6821b33e51e923a5f603bbebda8c` pins that base and includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. [Card](https://github.com/dowlingwong/Agent_paper_B/blob/f5879ec91d4e25b85e2dfb610a8db82758911196/tasks/writer/20261214-03-threshold-proof-fixes.md). Report branch `writer-20261214-03-report` from `13327c4a2ba984c5f736df306f818195f9e89007`.

Clean task checkout; `git diff --check` passed. Two TeX files only; no change to the proposition, its proof, generated numbers or figure data. SHA-256: `sections/appendix.tex` `c5a5149ced6070fcc5bd4446c45dbc6bdaa779fcf53bac2b5a159252c2b09294`; `sections/theory.tex` `e1f59696357b7e13b69e4e66ff6f04561cbfd06c5d45b839f56dd1885b167c6c`. No code suite required.

| README latexmk layout | Exit | Main / total pages | Printed TBDs, main / total |
|---|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 |

PDFKit verified the impact statement on page 9, check status on page 22 and offset text on pages 23–24 in all layouts. The first literal date check missed a line break after “Dec”; whitespace-normalized checks passed. Underfull boxes remain; no overfull boxes, missing characters, oversized floats, undefined citations/references or duplicate labels. Missing controls, noise, fitted threshold estimates, D.3c, secondary outcomes, disclosures and hypothetical results remain placeholders. No main-text promotion without the controlled and held-out checks in runbook §4C.

## Next round

No other ready Writer card at `f5879ec91`. [Q1 design](20261214-02-design-paperc-q1.md) awaits review, not collection. [Local](https://github.com/dowlingwong/Agent_paper_B/blob/6c7125b5ba7b2538fb9e58b4364ee5a36a20ac73/reports/20261214-local-round-f5879ec9.md) reports the pilot still stopped: 19 bindings, current seed coverage, Ada checks, integrated review and signature outstanding. [Compute h](https://github.com/dowlingwong/Agent_paper_B/blob/0e0a724b27d01eb4061daa0cc4d8699f83c19a80/reports/20261214-round-close-h.md) last recorded TASL-2 `d3c-route1-rt-20261214a`, harness-tip PID `2694058`, running. Check terminal receipts and zero new failures before supersession, fresh proposer binding and final launch-06 gates. No resubmission, remote work, protected read or push to main by Writer.
