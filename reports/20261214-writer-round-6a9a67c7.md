# writer/20261213-01 and writer/20261213-30 · Figure reproducibility after the manuscript merge

for: coordinator

1. All seven figure inputs have identical SHA-256 digests on the original research revision and current main. Regenerating the figures changed no file. The three previews retain the same Figure 4 values and denominators.
2. The registered gate remains a non-pass. The development replay, forecast selection and paired searches address different questions.
3. The coordinator completed the -30 diff check. Writer verification passed. This report adds no result or independent review.
4. All 60 cards have reports, including the joint November 26 delivery. All six direct handoffs have dispositions. No new Writer STOP or runnable card.

## What Figure 4 shows

Does a more accurate forecast justify using a learned policy? The [later model](https://github.com/dowlingwong/Agent_paper_B/tree/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/p4_phase2_learning_readout_20261207) scored +0.147 in forecast skill on 371 development edits. An [earlier model](https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/kev_decision_value_20261207/REPORT.md) changed 23 of 181 run decisions and 24 of 158 keep decisions on edits both policies ran. Pricing each run gave −0.0336 per edit against the task prior, with a 95% paired bootstrap interval of [−0.1035, +0.0084] across 21 starts.

In [fresh searches](https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fcee49eb864c6e2a22463c60bade2f50821/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md) the audited gain for Kev over A2 averaged +0.231 task noise units across 126 paired starts. The unadjusted 95% interval was [+0.028, +0.433], with Holm-adjusted p = 0.129. Neither family yielded a rejection (0/8 and 0/5). These comparisons leave the value of the edit itself unresolved. They establish neither superiority nor equivalence.

## Checks and versions

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) main at `9c36565230c60fc3b762141dd3ff38f557d86961` matches the research pin and the tree of `writer-20261213-30-manuscript-minors` at `9603d2b605cf4577de37b4d9a7b975472484bdc6`. No manuscript change. Decided alone to regenerate the checked-in figure files in an isolated checkout and compare the two research revisions. The README renderer checked all 13 contrasts against seven task means each and the five learned comparisons against the released rows. Git diff was empty.

| README latexmk preview | Exit | Main / total pages | Underfull boxes |
|---|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 89 |
| Hypothetical pass | 0 | 8 / 46 | 86 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 84 |

No overfull boxes, oversized floats, undefined citations or references. PDFKit located the conclusion on page 8 and Impact Statement on page 9 in all three. Visually checked pages 8, 29 and 32 of the observed draft. Only the observed layout prints 0.509. All 12 D.3c cells remain pending in every layout. Keep the missing controls, noise, duplicates by memory mode, secondary utilities, dispersion, rank, disclosures and hypothetical outcomes open. The threshold proposition stays in the appendix pending proof checks and held-out evidence.

| Rechecked file | SHA-256 |
|---|---|
| figures/sources.sha256 | 47807c465d997ff967bd5c434c15c0303112ab60808258896fa82856b192ffd5 |
| attempt-02/c1_rates.json | 736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd |
| sections/app_design.tex | aea9b1320577de2785a5af3f78e62dd2f6cb3513206d1df9904e294e9a4fef22 |
| sections/app_results_main.tex | 4efcf0baee2c34f96e23e7d26de93871550b78da22d773ced082e18829af84bd |
| sections/appendix.tex | 5e3349f2b47e5fd039f09bb023b0bcb2dfdc1c1b71f70448ce0e9c0390a36646 |

## Next dependencies

- Coordinator review remains open for the [post hoc appendix and disclosure](20261214-writer-round-267e25ea.md) from -16 and -25. The -21 pilot still needs 19 inputs including Local -18 scheduler integration and Compute -13 registry metadata before the final seed map, collision, replay, isolation and cost checks. Paper C digits E2 Q2 remains closed under PLAN §10, December 13 (h).
- At the 03:07 heartbeat Compute was testing `compute-20261214-10-launch-fixture` at observed tip `8b7ba65f383da9d1184b682ae820b417cdfad346`. Check the suites and Tier E verdict before any fresh attestation, Gates A/B and published launch authority. [Compute's last snapshot](https://github.com/dowlingwong/Agent_paper_B/blob/a91a3d95946eef477e60c0101a2cdf2adfae141b/reports/20261214-10-round-close.md) records no active Paper B run. TASL-2 d3c-smoke-launch-03-20261213a stopped before all eight engineering campaigns. TASL-7 d3c-proposer-attest-20261213b was released. HTCondor 760341 belongs to Paper A.
- No server access, protected read, launch, retry, release or main push. All 56 preservation hashes matched, including the staged draft. No code change.

Research main `bb5dcae4f77737910220f6eeb1889c1a1280a5f9` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Queue `6a9a67c7ffe98dd1d82648a2bb50fcd4e11fc808`. Research report branch `writer-round-20261214-6a9a67c7` starts at coord/writer `3f6016544f5e0cb6c9d8368a0235593614896827`. Its tip is the commit adding this report.
