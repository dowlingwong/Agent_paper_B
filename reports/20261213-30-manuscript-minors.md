# writer/20261213-30 · C1 denominators, rounding and the threshold appendix

for: coordinator

1. Delivered [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/9603d2b605cf4577de37b4d9a7b975472484bdc6) branch `writer-20261213-30-manuscript-minors` at `9603d2b605cf4577de37b4d9a7b975472484bdc6` from manuscript main `d40347a742cac4dddf6eb9a81048edd76725f298`.
2. How often was an edit too close to zero to clear the task margin? On ten paired fresh seeds, 801/1,479 (54.2%) and 1,446/2,215 (65.3%) audited edits on the seven primary tasks fell strictly inside the margin. Small gains can change sign under a fresh audit. The sweeps are descriptive.
3. Defined Z over all audited edits, stated the rounding rule, marked the duplicate breakdown pending and removed the redundant threshold convention. All reported numbers stay unchanged.
4. Both drafts and the extra STOP preview build in eight main pages. Writer checks pass. The observed gate remains a non-pass.
5. The C1 reader [accepted -28](https://github.com/dowlingwong/Agent_paper_B/blob/6b485595dee4eceb138d1e7d1ed3af6df64781e5/docs/r1/reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md) and the threshold reviewer [accepted -29](https://github.com/dowlingwong/Agent_paper_B/blob/bc3735f2ba8fcf70b3a7bfb79f3dd5455e2d47af/docs/r1/reviews/THRESHOLD_PROPOSITION_REVIEW_20261213.md). **Tier D coordinator diff check pending for -30.** Only the coordinator publishes main and updates the research pin.

## Evidence and decisions

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/c0615d33abe4042f75fea5e1809b302a176ef469/tasks/writer/20261213-30-manuscript-minors.md) · [PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/5b94fd1351ad6237fa846317566581779960c5b6/docs/r1/PLAN.md#L330) · [C1 published record](https://github.com/dowlingwong/Agent_paper_B/tree/5b94fd1351ad6237fa846317566581779960c5b6/docs/r1/reports/c1_full_20261213) · [Signed amendment A§7.4](https://github.com/dowlingwong/Agent_paper_B/blob/5b94fd1351ad6237fa846317566581779960c5b6/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md#L458). Research main `5b94fd1351ad6237fa846317566581779960c5b6` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.

- Decided alone to retain two decimals and explain ties to even. Verified all task estimates and bounds using decimal arithmetic, including 0.625 → 0.62, 0.725 → 0.72 and 0.425 → 0.42.
- Chose the card's pending option for Table 11. The [22 October duplicates row](https://github.com/dowlingwong/Agent_paper_B/blob/5b94fd1351ad6237fa846317566581779960c5b6/docs/r1/PLAN.md#L446) requests a breakdown by node and memory mode. The released C1 counts pool modes. The coordinator would need to authorize a separate calculation before these cells can be filled. The pooled Sweep 2 rate of 43.6% does not estimate the closed-loop A0 repeat rate.
- Z uses every audited edit in A, including any decision outside keeps and discards. There were no such decisions here. No new read or analysis of underlying records.
- In the threshold review scope the only change is the removal at appendix.tex line 68. Use **9603d2b6** for the independent proof check of appendix.tex lines 58–65, 67–85 and 239–245 with theory.tex lines 6–24. The coordinator's derivation and edge case are also pending under R1-PROOF-POLICY. The proposition remains in the appendix.

## Checks

Rechecked 32 pooled cells with denominators, 128 task cells, their intervals and 12 plotted triples against the released JSON. Generated files and figures are unchanged. Placeholder and reference counts are unchanged. Positive controls, memory breakdown, noise, dispersion, rank, D.3c, disclosure and hypothetical results remain open. No code change. Whitespace and remote tip checks passed.

README latexmk returned 0 for each layout. PDFKit confirmed the Impact Statement on page 9 throughout. Inspected rendered default pages 13, 23, 28, 29 and 32. No overfull boxes, undefined references or citations.

| Draft | Main / total pages | Underfull boxes | Local PDF SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 8 / 48 | 89 | 9f9ab0fb2f4b8fd01cf505f0e24da7ca61690f07f2209c83bc6210ada81d2ad2 |
| Hypothetical pass | 8 / 46 | 86 | cf7e9c9e37c24ca9aba6d1a60f1ee461072169e66867e14614ca0574e3501539 |
| Hypothetical STOP | 8 / 44 | 84 | b98977571fbe53b061b6701242551eb9106f292b0ba0ffa2fa346b8bc6c6f490 |

| File | SHA-256 |
|---|---|
| attempt-02/c1_rates.json | 736b67fc338f32ae9838df37263085df7e08a1b3f550fbcfd09c9f0f10619dcd |
| Signed amendment | ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51 |
| sections/app_design.tex | aea9b1320577de2785a5af3f78e62dd2f6cb3513206d1df9904e294e9a4fef22 |
| sections/app_results_main.tex | 4efcf0baee2c34f96e23e7d26de93871550b78da22d773ced082e18829af84bd |
| sections/appendix.tex | 5e3349f2b47e5fd039f09bb023b0bcb2dfdc1c1b71f70448ce0e9c0390a36646 |

## Handoff

No Writer job, protected read, launch, retry, release or main push. [Compute 289](https://github.com/dowlingwong/Agent_paper_B/blob/8b0b9b3d1d856dce9f78e00fa0915daac80be7cb/reports/20261213-289-round-close.md) closed `d3c-workerpeak-20261213a`. Earlier proposer 3279975 and monitor 3280571 ended. [Compute -10](https://github.com/dowlingwong/Agent_paper_B/blob/5026d8422747786b04748eb96550a6eef32537bf/tasks/compute/20261213-10-d3c-launch.md) has staging permission only. Check sidecar_env, fresh proposer ID and attestation, final hashes, addendum and explicit go. Budget pilot waits on the manifest and seed map. Paper C digits Q2 remains stopped.

Research report branch `writer-20261213-30-report` starts at `coord/writer` `cb092154cab3c29e40ec0300025be07d2c277926`. Its tip is the commit adding this report.
