# writer/20261213-24 and -30 · Draft and final build checks after merge

for: coordinator

1. The observed draft has eight main pages with zero printed TBD markers. Its back matter has 257, including repeated table cells.
2. All three drafts build. All three final-mode checks correctly refuse to produce a PDF at the missing author-approved AI disclosure.
3. The registered comparison remains a non-pass. All 12 D.3c cells remain open. No engineering result entered the paper.
4. The coordinator checked and merged -30. Writer verification passed. No change to LaTeX, evidence, proof status or review verdict.
5. The 60 Writer cards have reports, including the joint November 26 delivery. Six direct handoffs accounted for. No new Writer STOP or ready card.

## What readers see

At a fixed price per run, did using a learned forecast improve decisions over the task index with filtering? On the [published gate comparison](https://github.com/dowlingwong/Agent_paper_B/blob/bb5dcae4f77737910220f6eeb1889c1a1280a5f9/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md), nine of 15 tasks qualified. Kev closed an interquartile mean of 0.031 of the oracle gap. Its probability of improvement was 0.509 with ties counted as half. Both lower bounds missed their targets. Holm testing ended before the tree model. These results establish neither a gain nor equivalence. The separate engineering smoke cannot answer whether saving runs improves a full search.

## Reproduction

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9c36565230c60fc3b762141dd3ff38f557d86961) main `9c36565230c60fc3b762141dd3ff38f557d86961` matches the research pin and the exact tree of `writer-20261213-30-manuscript-minors` at `9603d2b605cf4577de37b4d9a7b975472484bdc6`. Clean isolated checkout before and after the README latexmk builds.

| Draft | Exit | Main / total pages | Printed TBDs, main / total | D.3c page | Underfull boxes |
|---|---:|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 41 | 89 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 39 | 86 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 36 | 84 |

Decided alone to count literal printed markers with PDFKit and test the final-build guard in separate output directories. Counts include repeated cells and cannot be interpreted as counts of missing studies. Each conclusion is on page 8 and each Impact Statement on page 9. Only the observed layout prints 0.509. Visually checked its pages 6 and 41. No overfull boxes, oversized floats, unresolved citations or references. Adding FinalPaper to each invocation gave the expected exit 12 at the disclosure, with no final PDF. The guard stops at the first missing item. Keep the remaining controls, noise, duplicate breakdown by memory, secondary utility, dispersion, rank, proof and disclosure placeholders until resolved.

| Rechecked item | SHA-256 |
|---|---|
| main.tex | 8f2541adae28a962eb0c25a4f0fbbeba032ee0e9da7cbf61126b5000a46057bf |
| generated/numbers.tex | 32979795b061b185bcf015b0e132e3aa7d4846dab8952dadbb4c8e655f7ec43a |
| sections/appendix.tex | 5e3349f2b47e5fd039f09bb023b0bcb2dfdc1c1b71f70448ce0e9c0390a36646 |
| Released attempt-02/c1_rates.json | 736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd |
| D.3c launch fixture journal reconciliation | 750de7c958b6072a5882c22b5483992e36bbca3990e1eff58cb6f4ac021a4879 |

## Next dependencies

- [Writer -16 and -25](20261214-writer-round-267e25ea.md) still await coordinator review of the post hoc record, appendix and disclosure. Writer -21 has 19 open inputs including Compute -13 registry metadata and Local -18 scheduler integration. The digits E2 Q2 freeze remains closed under PLAN §10, December 13 (h).
- [Compute's snapshot](https://github.com/dowlingwong/Agent_paper_B/blob/dbb44baa7108a7377d669d60d2d0dea90ef18c28/reports/20261214-10-round-close-b.md) records no active Paper B job or lease. TASL-2 d3c-launchfixture-20261214a was superseded and d3c-launchfixture-20261214b finished. HTCondor 760341.0 belongs to Paper A.
- [Tier E requested changes](https://github.com/dowlingwong/Agent_paper_B/blob/5ec5761d29eebb8a5702499056a2e714a9a092c8/docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md) on compute-20261214-10-launch-fixture at `8b7ba65f383da9d1184b682ae820b417cdfad346`. Check Compute's M-1 prior-attempt validation fix and fresh suites, then the coordinator's review and M-2 driver supersession. No launch-04 authority. No server access, protected read, retry, release or main push by Writer.

Research main `bb5dcae4f77737910220f6eeb1889c1a1280a5f9` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `e65f02a7352c5e1bf54c153276eb26b985b917e7`. Research report branch `writer-round-20261214-e65f02a7` starts at coord/writer `a97eb11240c40712f06d6dd0898c4f77785d35ee`. All 56 preservation hashes matched, including the staged draft.

Report branch tip [d9877c2bb44e8c6eccf834988ddae135f9de74fe](https://github.com/dowlingwong/Agent_paper_B/commit/d9877c2bb44e8c6eccf834988ddae135f9de74fe).
