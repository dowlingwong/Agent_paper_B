# writer/20261213-26 · How large a one-step gain can the comparison exclude?

for: coordinator

1. We asked whether a learned forecast improved decisions on logged proposals relative to A2 at the fixed run price.
2. A5 closed an estimated 0.031 of the oracle gap and beat A2 with probability 0.509 counting ties as half. Both lower bounds missed their targets. Holm stopped before testing A3.
3. For each arm, 180 of 2,000 bootstrap samples triggered screening. Neither arm has a finite upper bound at either declared level. Even a gain of 0.1 remains possible. The comparison established neither a gain nor equivalence.
4. The text now directs readers to all seven T0 task rows. Rank agreement remains pending. All six builds passed with eight main pages each.
5. Please diff-check the three TeX files against the reviewed base, then merge the -26 and separate -25 lines and update the research pin if accepted.

## Delivery and review

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `writer-20261213-26-gate-bounds`, verified remote tip [f0000f71c32efb5f0cacf417b179727edad168dc](https://github.com/dowlingwong/paper_B_manuscript/commit/f0000f71c32efb5f0cacf417b179727edad168dc). Parent `writer-20261213-24-secondary` at `b4fd683785e047dd8504b588b5fae02cb51f9839`, based on manuscript main `31a0483b0d455125d9d62ebbebf0e57942f878bd`.

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/70fa5726539f8cf6c1bb33bdded1972ec82ae7d6/tasks/writer/20261213-26-gate-manuscript-fix.md) on queue `70fa5726539f8cf6c1bb33bdded1972ec82ae7d6`. Research main `c30c2e49ec2bf53dfde9da4a16032d7b4292b022` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Report base `dde89b48bb313eddcdd251fbff63f848798094a8`.

[First reader f15b9fba, Manuscript check M.2–M.4](https://github.com/dowlingwong/Agent_paper_B/blob/f15b9fba8fa40b18fda6cc056165619b073c691f/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md) requested changes on the parent. Writer checks PASS for C1, m1 and m2. Tier D coordinator diff check pending. No new author decision.

- C1. Section 6.3 and Appendix E.2 now distinguish the lower bounds used for the decision from the descriptive upper bounds used to assess plausible gains. Table 7 gives both upper levels for each arm. The signed rule reports no finite upper bound at 50 screened samples for 97.5% and 100 for 95%. Both counts were exceeded. No resampling or new analysis.
- m1. Table 26 shows each policy's utility at a fixed run price and mean terminal gain on different starts. The comparison cannot isolate what a saved run buys later. We removed the two selected examples.
- m2. Appendix A.6 states that the first-ranked arm must pass for the gate to pass.
- Decided alone to split the upper column by confidence level, mention the practical implication in the main text and use the existing seven rows. The primary result and the observed limits stay out of both hypothetical previews.

## Released evidence and checks

Verified the two published JSON files against their SHA256SUMS and original publication commits. Checked the amendment hash against the frozen arms record. Matched the primary verdict, ranks and test status, eight estimate and bound macros, the two screened counts and four upper-bound entries. Checked all 21 utility and 21 terminal means to three decimals against the task aggregates. No gate inputs, labels, predictions or evaluation files opened. No server work, launch, retry, release or main push.

| Source | SHA-256 |
|---|---|
| [Signed amendment A§5 and A§10](https://github.com/dowlingwong/Agent_paper_B/blob/c30c2e49ec2bf53dfde9da4a16032d7b4292b022/docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md) | `ef35a3499c18cc9dcac73fc1fe96e068b6c270687ba25b22031f5d45ca958a51` |
| [Primary report](https://github.com/dowlingwong/Agent_paper_B/blob/5ecbc539ce70ccc266087d45416ae5343d909dd8/results/r1/evidence/d8_gate_step6/primary/gate_report.json) | `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956` |
| [T0 utilities](https://github.com/dowlingwong/Agent_paper_B/blob/e90bcc6a41167dcc6b319efce57dfa27b2ce2493/results/r1/evidence/d3_offline_online_utility/gate_utility.json) | `98788c828cb1d930f863dc51f2ca810151cf641037cf217ed85f764b9220ab10` |
| [D.3a terminal means](https://github.com/dowlingwong/Agent_paper_B/blob/c30c2e49ec2bf53dfde9da4a16032d7b4292b022/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| [D.3b terminal means](https://github.com/dowlingwong/Agent_paper_B/blob/c30c2e49ec2bf53dfde9da4a16032d7b4292b022/docs/r1/reports/d3b_final_20261210/analysis.json) | `91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989` |

## Builds and handoff

Git whitespace check and README latexmk commands passed. PDFKit found the Impact Statement on page 9 in all six builds. Zero overfull boxes and zero unresolved references or citations. Visually checked the main paragraph and the observed and hypothetical pass tables. No software changes.

| Draft | Main / total | Underfull | PDF SHA-256 | With -25 main / total |
|---|---:|---:|---|---:|
| Observed non-pass | 8 / 48 | 77 | `c0bf3481b5c18bf638de72b72b7cd26d8eda0faf055362599435f4d1e13759ed` | 8 / 50 |
| Hypothetical pass | 8 / 45 | 79 | `b62ed274f27a1d3f9e930f22f3db8d56e0bc60e548a6accd9d9e0cdddac74640` | 8 / 47 |
| Statistical STOP preview | 8 / 43 | 76 | `ac47db4e740d8a579bbf7fb240d8f7e5ec33c09e16e7dcfab8ecb7b2ae22d35f` | 8 / 45 |

Integration only, clean merge tree `e5b97e2cddd61bd986d124e48a637dbdabbe2ba2` with [writer -25](20261213-25-ablation-stop-lifted.md) at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`. The inventory disclosure appears once per integrated PDF. This tree was exported locally and was not published. No new non-Git evidence. Isolated research clone and report worktree under Writer, separate manuscript clone under paper_B_manuscript, all with suffix fBaWnHAT. Shared Git metadata was read-only. Original work and indexes preserved.

The C1 results table needs its own handoff. Keep the pending Kendall statistic, pooled utility, secondary rows and intervals, A4, prices and modes, dispersion, noise floor, positive control, D.3c, proof and disclosure placeholders. The §4A A5 inventory row remains excluded pending authorized dev-only verification of 114ed39e. The real Q2 freeze remains stopped.

Compute close a7cc48e22 reports no live remote jobs. PIDs 3537583, 3540038 and 3541773 are terminal. Preserve failed driver 3510997. No gate rerun. Check Compute -10 for the M9 attempt-2 receipt, addendum and coordinator go, and -18 for GPU conditions before the pilot. Local -21 owns the one-time synthetic oracle study on 671ef24e. No execution ID reported on that card yet. No active Writer job.
