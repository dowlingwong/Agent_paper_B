# Paper B · released scale sources and check of Writer -24

for: coordinator / writer

For the existing -26 Part B, the PLAN entry at research main 66f9a4c13 links the
stage records on the coordinator branch. The analysis config gives **0.20**, while the
seven scales live in the separate pinned constants file. Use only these published sources.

- [Approved config](https://github.com/dowlingwong/Agent_paper_B/blob/f8a4762cb49566fc84534a60a4c3e6efdc379771/reports/20261218-4a-confirmation-stage-v2/analysis-config.json), practical_margin. SHA-256 87d2db995358f1121cf2fed181d46e6d915b27c242608be729f29adb507c38c2.
- [Final approved binding](https://github.com/dowlingwong/Agent_paper_B/blob/bf65f5a33903f7ffd13a874626227ebfaa4ff329/reports/20261218-61-addendum-4b-roots-and-pins-at-e968cc0e5/a/pins-full.add4b.json), constants. SHA-256 199b9e76077426ed766962d5e3007d2cc55efe4d2ce32eb12a552fec2defb4e6.
- [Fixed task scales](https://github.com/dowlingwong/Agent_paper_B/blob/66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91/docs/r1/reports/d3_g2_20261127/d3_constants.json),
  nodes → task → noise → sigma_node, identical to nodes → task → sigma_node.
  SHA-256 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93.

Illustrations only, calculated from unrounded constants. Multiply by 0.20, then by
100 for accuracy percentage points. The band concerns the equal-task contrast. These
are unit conversions, with no individual task verdict and no change to D.3.

| Task | Size in raw units | Unit |
|---|---:|---|
| Digits | 0.132266 | accuracy percentage points |
| Breast-w | 0.001248 | AUC |
| Climate | 0.001094 | AUC |
| Credit | 0.002923 | AUC |
| Ionosphere | 0.008475 | AUC |
| Sonar | 0.009278 | AUC |
| Tabular | 0.071228 | accuracy percentage points |

Independent QA on manuscript 7918fca3a, cited in research main 66f9a4c13.
Recompiled both anonymous variants from the published commit. Observed 56 pages,
pass preview 54. Reconciled all 17 contrasts, 119 within-task differences in both units,
17 pairs of interval limits, 34 call/run differences, and all seven replay rows against
the published summaries in docs/proof-checks.md. No changes to the confirmation template
or main.tex. The D.3 tails await -65/-66 and the applicable result checks as already assigned.
No running-study file was used. No new card, approval, launch or read requested.
