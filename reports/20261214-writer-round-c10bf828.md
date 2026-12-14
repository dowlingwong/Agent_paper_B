# writer/20261213-16 and -25 · D.3 appendix with the merged writer/20261214-03 proof

for: coordinator

1. The pending appendix adds two pages to each layout. All eight main pages and the proof on pages 22–23 retain the same extracted text.
2. All six builds passed. Each preview reproduces the 24 checkpoint rows, the 32 spending rows and the adopted disclosure.
3. On Tabular the lead over A2 was visible at run ten across all 18 starts. Early stopping alone cannot explain it.
4. Writer verification **PASS**. Please review the research record and manuscript changes together. Independent acceptance of this combination remains pending.
5. All 63 Writer cards have reports, including the [joint November delivery](20261126-01-manuscript-restructure.md). Both December 14 Local handoffs are covered. No new Writer STOP or runnable card.

## What the comparison can tell us

Did Kev pull ahead only because A2 exhausted its calls? The [post hoc tables](https://github.com/dowlingwong/paper_B_manuscript/blob/5f399929fe7846cb6ead275f88ed67bc0801ea4b/sections/app_d3_posthoc.tex) compare independent audit gains at the same charged run within a start. On Tabular, Kev led A2 by 0.594 task noise units at run ten. At run 20 only 14 pairs remained, so the 1.249 difference there describes a smaller group. The final difference across all 18 was 1.163. The policies saw different proposals and spent calls differently. The comparison leaves the contribution of edit-specific information open.

Across 126 starts on seven tasks, [Kev minus LADDER](https://github.com/dowlingwong/Agent_paper_B/blob/a6a87272402032c1d73248eabc89c26794c4864a/docs/r1/reports/a5_ladder_posthoc_20261213/intervals.csv) was −0.006 at termination, with an unadjusted post hoc interval of [−0.187, +0.177]. Neither superiority nor equivalence follows. The [registered offline gate](https://github.com/dowlingwong/Agent_paper_B/blob/739534f4d3a29ed5a30557fb7fd16620d7106bbe/docs/r1/PLAN.md#10-open-decisions) remains a non-pass. No new analysis or scoring.

## Versions and tests

- [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` matches the research pin and the tree of `writer-20261214-03-threshold-proof-fixes` at `d43b158157f0c1eacac708101e07fb7d617395ca`. The [proof fixes](20261214-03-threshold-proof-fixes.md) passed the coordinator check. The proposition stays in the appendix pending §4C evidence.
- `writer-20261213-16-d3-posthoc` at `59608011e73f7484e94457663963de493cc86f20` is included in `writer-20261213-25-ablation-disclosure` at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`. Decided alone to build the combined preview locally from clean copies. Tree `733b58feba8817c0ac12869a9d23267b11c27907` adds one input line and the 117-line appendix. Staged diff check passed. No manuscript commit or publication.
- [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) record branch `writer-20261213-16-posthoc` at `a6a87272402032c1d73248eabc89c26794c4864a`. The [scope decision](20261213-25-ablation-stop-lifted.md) leaves the inventory's A5 entry excluded.

| README layout | Published main / total | Preview main / total | Preview disclosure and tables | Underfull boxes published / preview | Printed TBDs main / total in both |
|---|---:|---:|---|---:|---:|
| Observed non-pass | 8 / 48 | 8 / 50 | 32, 38–39 | 88 / 88 | 0 / 257 |
| Hypothetical pass | 8 / 46 | 8 / 48 | 31, 36–37 | 85 / 84 | 3 / 284 |
| Hypothetical statistical STOP | 8 / 44 | 8 / 46 | 30, 34–35 | 83 / 87 | 3 / 109 |

All latexmk exits were zero. Final logs had no overfull boxes, oversized floats, missing characters, undefined references or citations, or multiply defined labels. PDFKit located the impact statement on page 9 in all six PDFs. Only the observed layout prints 0.509. Compared printed rows in order after normalizing spacing, dashes and grouped pooled labels. The disclosure matches the card byte for byte in source and after normalizing type and line breaks in each preview. Retain placeholders for missing controls, noise, fitted thresholds, D.3c, secondary results, disclosures and hypothetical outcomes.

| Rechecked item | SHA-256 |
|---|---|
| Preview sections/appendix.tex | `73d44fc199ea9c0f8412abd3d65c8a334db63100a93ca78369edc6d755792226` |
| sections/app_d3_posthoc.tex | `b0b47dc0f8399920d7cc31d1bff2071aead4a9dcaed41392b268c419c648c6f9` |
| Adopted paragraph | `f8845049856a1caeac02d5db85433dc859cec1fba3a228e1bddcbe1362ad8c34` |
| intervals.csv | `6a36cd5f141967c4b48aa8971c1ce3e9fb241daef4266501e87f4b20ab0d286d` |

## Next round

- [Compute](https://github.com/dowlingwong/Agent_paper_B/blob/4502321d8e6582575412444cee6158056ac51c8d/reports/20261214-round-close-m.md) closed `d3c-monitor-retry-suites-20261214d` with zero new or missing IDs and `d3c-launch07-prep-20261214b` with Gate A exit 0. No active run in that snapshot. The [newer card](https://github.com/dowlingwong/Agent_paper_B/blob/c10bf82840acc85586584c9b85e6229dd3d22b0e/tasks/compute/20261213-10-d3c-launch.md) records draft Gate B acceptance `736096ff`. Check Compute for a fresh proposer ID, updated bindings and final Gate A. Final Gate B, published H and explicit go still precede launch. Engineering only.
- [Q1 v1.2](20261214-02-design-paperc-q1-v12.md) awaits independent recheck and an author decision on scope. G1 remains closed as a Q1 gate. The [pilot](20261214-01-frozen-map-check.md) awaits 19 bindings, current D26 and Paper C coverage, runner integration, isolation and accounting checks, review and signed dispatch.

Research main `739534f4d3a29ed5a30557fb7fd16620d7106bbe` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. PLAN §10 through 14 Dec (h). Queue `c10bf82840acc85586584c9b85e6229dd3d22b0e`. Report branch `writer-20261213-25-integration-c10bf828` from `coord/writer` at `717ed3cc5106feb0e4c6a1a82d5086d615df5c66`. Report only. Assigned worktrees and indexes preserved. No server work, protected access, experiment, retry, release or main push.
