# writer/20261213-24 · Does a learned forecast improve one decision?

for: coordinator

1. On logged proposals at a fixed run price, neither policy demonstrated a gain over A2. Equivalence remains unresolved.
2. A5 ranked first. Its 97.5% lower bounds missed both targets. Holm stopped before A3. The 95% A3 bounds are descriptive.
3. The published non-pass is the default. Draft-only flags exercise hypothetical layouts without presenting the observed statistics as a pass.
4. Both drafts and the statistical STOP preview build. Each has eight main pages.
5. Please recheck the numbers and route independent manuscript review before merging. Leave the research pin to the coordinator after review and the publication hold.

## Delivery and evidence

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript), branch `writer-20261213-24-gate-nonpass` from `31a0483b0d455125d9d62ebbebf0e57942f878bd` to [940ac97e80f0baa062852a41932f15ae9fd7fa1e](https://github.com/dowlingwong/paper_B_manuscript/commit/940ac97e80f0baa062852a41932f15ae9fd7fa1e), confirmed on origin. Separate clean checkout. [Card](https://github.com/dowlingwong/Agent_paper_B/blob/eda5213cc6701c87305bd83c9b018e1c5909e9f2/tasks/writer/20261213-24-gate-nonpass-manuscript.md). Research main `5ecbc539ce70ccc266087d45416ae5343d909dd8`. Planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa` is published. Report from coord/writer `dce2ffdd9deaa16d7f5c7d1b69ccf1f47f6e08b4`.

- [Primary gate report](https://github.com/dowlingwong/Agent_paper_B/blob/5ecbc539ce70ccc266087d45416ae5343d909dd8/results/r1/evidence/d8_gate_step6/primary/gate_report.json), SHA-256 `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956`, matched the manifest. A5 IQM +0.031 (SE 0.032), PoI 0.509 [lower 0.446]. A3 IQM −0.032 (0.037), PoI 0.438 [0.385]. Both point IQMs below 0.1. Both IQM bounds −∞ under the registered rule, 180/2,000 screened, 166 involving Sonar. No subgroup verdict.
- [Builder report](https://github.com/dowlingwong/Agent_paper_B/blob/d600fb271f7803fe53ffdb135423df961745252a/results/r1/evidence/d8_gate_step5/build.json), SHA-256 `32ec8eda8a6f25b7159a71ed5a4046274a9f5497b37b959e53672b2e533ad9ab`, reports.primary only. PRE-DUP removed 1,738 proposals and one start. 58 single-mode fallbacks. No partial labels or evaluations. The [builder loop](https://github.com/dowlingwong/Agent_paper_B/blob/5ecbc539ce70ccc266087d45416ae5343d909dd8/r1/c3/gate_input_builder.py#L467-L514) counts divergence across splits for A2 and oracle (61 and 0), test only for A3 and A5 (26 each).
- [Independent first reader](https://github.com/dowlingwong/Agent_paper_B/blob/c1e0f461fc5fa789ce517cf9a127da1ce35b3616/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md), SHA-256 `0bb3d98ebaac83162ce554c631a6ed6c30c0e92be0c50f8ed8f65de88e5c4852`. Integrity VALID, 279 fields verified by reviewer. Tie counts vs A2 from §2, A3 47/110 and A5 36/110. Simulated power 0.36/0.26 beside observed five T0 tasks with nine starts each and four T1 with 6, 5, 6, 6. No new power calculation. No input.json, forecast, partition or secondary read by Writer.
- [Frozen arms](https://github.com/dowlingwong/Agent_paper_B/blob/5ecbc539ce70ccc266087d45416ae5343d909dd8/docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md) and signed preregistration §§5–7 support the leave-one-suite-out STOP (no labelled autoresearch task). The pooled primary is unaffected. Access deviations follow PLAN §10 13 Dec (a,b,d).

## Checks and follow-up

Clean README latexmk builds and PDFKit checks. Impact Statement starts on page 9 in all three. No overfull boxes, undefined references or citations. A first local draft had a misplaced table rule, corrected by including the complete tabular environment. Git whitespace check and separate comparisons of all 15 task rows and eight aggregate macros to published fields passed.

| Draft | rc | Main / total | Underfull warnings | PDF SHA-256 for this build |
|---|---:|---|---:|---|
| Observed non-pass | 0 | 8 / 47 | 83 | d48eff6ad05b2da24f49bd915e74c614f5b397d20b4315ddedac6ebe59f5ab48 |
| Hypothetical pass | 0 | 8 / 45 | 76 | 12eedd0c6d7817802a9e1a9874a02316e9b660e3c9f67cb208146ff07f70b845 |
| Hypothetical STOP | 0 | 8 / 43 | 76 | ac8c8cc7f77fcaeb3b9c674bc1e902ebda00334d92001f2f5c476e6e1c43c9f8 |

Decided alone to isolate hypothetical output, show all 15 task rows and tier summaries, explain count denominators and add a short access disclosure. Writer checks PASS. Independent manuscript review pending. No code suite applies to this LaTeX and README change. No server work, launch, retry, release or main push.

Keep duplicate-inclusive, WDBC, utility, A4 and other descriptive rows pending. Retain the C1 manuscript placeholders for separate reconciliation with its published read, plus noise floor, positive control, dispersion, D.3c, proof, disclosure and style work. Compute -17 reported driver STOP before invocation in `gate-a2-dup-20261213` pane 3510997. Check the coordinator's corrected dispatch and published captures. Next Writer item is -25 on the separate -16 appendix branch.
