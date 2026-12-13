# writer/20261213-27 · Can noisy clues improve a keep decision?

for: coordinator

1. We fitted a linear rule for each budget, locked its choices and compared terminal gains under the same continuation in held-out synthetic worlds. Agreements count as zero and harmful switches count as losses.
2. One active mechanism gave a gain in all 32 training samples. With opposing mechanisms, 11 samples gained and 21 lost. The interval includes zero, so the required joint improvement failed as predicted.
3. Without an active mechanism, the immediate choice was already optimal. Noisy clues caused harm in every sample. The overall mean includes this control.
4. This computed demonstration supplies no empirical evidence about real histories, deployment (Q1) or learning methods (Q3). The digits STOP stands. The real rule recommended keeping all 15 late candidates.
5. The [outline and theory](https://github.com/dowlingwong/Agent_paper_B/tree/ec4b6171b753d3b07447da8f3b5167d5a6504e8f/docs/r1/proposals/paperc_icml_outline_20261213) are ready for a Tier D diff check. Please check the two-file change against its parent, then merge if accepted.

## Delivery and review

- [Card](https://github.com/dowlingwong/Agent_paper_B/blob/9b42c3ad159760429e76f54da5cdbdce16bc68d0/tasks/writer/20261213-27-paperc-oracle-readout.md) unchanged at queue 8796a70bd. Research branch `writer-20261213-27-oracle-readout` at [ec4b6171b753d3b07447da8f3b5167d5a6504e8f](https://github.com/dowlingwong/Agent_paper_B/commit/ec4b6171b753d3b07447da8f3b5167d5a6504e8f), verified on origin. Report base `8c9722e11c6afdb14f3fe5dbb7a8f387f3c6bb69`.
- Research main `a523a4766e53807d6ac10bbf56a9613aad4274d7` already contains planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Parent `9b681b146ef6dc55352badd0932b78a2ec66054c` joins that main with the -14 outline through -19, -22 and [frozen -23](https://github.com/dowlingwong/Agent_paper_B/commit/6f5709704e1e515bb222da9c2df09eeb783cfb31). The earlier outline alone predates the digits STOP. Only README.md and theory.tex changed from that lineage.
- [Result review 2a80b690](https://github.com/dowlingwong/Agent_paper_B/blob/2a80b69057bc0dc1a64216dfc7a1be655318716d/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md#result-review-13-dec) **VALID**. Writer checks pass. Coordinator review of this prose pending. All nine proof notices and the unused fresh-result placeholders remain. No proof promotion or new decision.
- Decided alone to pair the existing schematic with a planned Figure 1b showing four labeled intervals on a common axis through zero. Included signed differences from the advance predictions in the outline. Kept the whole-policy verification example separate.

## Evidence and checks

[Published verdict](https://github.com/dowlingwong/Agent_paper_B/blob/a523a4766e53807d6ac10bbf56a9613aad4274d7/paperC/docs/reports/oracle_v3/score/verdict.json) under [PLAN §10, 13 Dec (h) and (m)](https://github.com/dowlingwong/Agent_paper_B/blob/a523a4766e53807d6ac10bbf56a9613aad4274d7/docs/r1/PLAN.md#10-open-decisions). Marginal approximate 95% intervals across 32 training samples, mean ± 2.04 times the sample standard error. Units are synthetic terminal gain per decision over the immediate rule.

| Profiles | Mean | Interval | Verdict |
|---|---:|---|---|
| All 37 | +0.000128 | [+0.000120, +0.000135] | Improvement |
| 12 single | +0.000442 | [+0.000439, +0.000445] | Improvement |
| 24 opposing | −0.000005 | [−0.000015, +0.000005] | No improvement established |
| 1 null | −0.000464 | [−0.000485, −0.000443] | Harm |

Checked manifest and design hashes, phase seals against [Local -21](https://github.com/dowlingwong/Agent_paper_B/blob/755dc43d4141afa9557b5aafc354784307c5ed01/reports/20261213-21-oracle-execution.md), and verdict against its checksum. Verified the four means, sample variances, squared half-widths, signs, decisions, 32 mixture identities, joint failure and displayed values from the released aggregate. No scoring rerun, key, trace, label or protected partition access.

| Item | SHA-256 |
|---|---|
| Manifest | 763d70fb5e27a0aa8dc4c1b1c191368ed4a1a25f09c0a7824a5cf8be891ab00b |
| Controls seal | 7a7ade2f1b5bb9974ce9416d06f5f8fe2c65cf0dc61be43730c589e0b4f08ca9 |
| Lock seal | 52653e5b9bfbb35363c67cf17baedb0ee765b3dca417f54aced9a80ec5cb52b3 |
| Score seal | 67e1869f198fb81be78cb9c0f1b294cdd9ae994436e097c82b40cc2fba03328e |
| verdict.json | dc88691050d8c18c0e0c7b8abb1dd00e8ebad3674bf0d027506d8f7988608581 |
| README.md | 4625a9d2e8d696d72a4c2ee82f5e21c45391627f675a919046f41b86d4fe1feb |
| theory.tex | b5690f7d20aef148e9526d7073260b70a2ae70cdad5664e28a0f24a97bcf63b2 |

Git whitespace checks and all 30 outline links passed. A temporary two-column driver built the theory and all readings in three pages, with two underfull boxes, zero overfull boxes and zero undefined references. The eight pages in the outline are a plan. No software changes or full code suite.

## Paper B builds and follow-up

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/5349b60e85d95544cbdc7405d203b79fb7e9fd2f) branch `main` at `5349b60e85d95544cbdc7405d203b79fb7e9fd2f` equals the research pin. No Paper B edit. Figure regeneration passed with no diff. All three README builds exited 0 with the Impact Statement on page 9, no overfull boxes or unresolved references. Retain C1, noise floor, positive control, A4, D.3c, proof, disclosure and hypothetical outcome placeholders.

| Draft | Main / total | Underfull | Local PDF SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 8 / 48 | 77 | 93eea6e100e2d42eab6801b77bedeb63fc6f28772bbf148ad429561d0d84aa0d |
| Hypothetical pass | 8 / 45 | 79 | dd3ec877d10ec5a24d5cd05d43e90fee24390e4499301c81c7b029de66918819 |
| Statistical STOP preview | 8 / 43 | 76 | a36699e851aa43ecbdc3e21d2acfe155b8fb22bc33fb03aa929289b2a04a0570 |

Separate checkouts under Writer and the manuscript directory (suffix nZlv34rM). The original Git metadata was read-only. All 15 original modifications match the -90 inventory hashes. No shared index changes, server work, launch, retry, release or main push.

- Writer idle after -27. The separate [Writer -25](20261213-25-ablation-stop-lifted.md) disclosure at 5f399929 remains outside the published manuscript. C1 awaits a writing card. Coordinator owns review and publication.
- Local -21 controls, lock and score PIDs 17880, 17984 and 18122 exited 0. No new active job ID reported. Budget pilot integration awaits Compute -18 GPU conditions and review.
- Compute -10 attempt 2 `d3c-m9-e277cf48-20261213b`, PID 860120, ended with a STOP. [Coordinator 8796a70b](https://github.com/dowlingwong/Agent_paper_B/blob/8796a70bd1b6e6eb6bff4eeee2e3239774f1b303/tasks/compute/20261213-10-d3c-launch.md) requests the live /proc test alone 20 times each on base and tip. Check its receipt, the addendum and explicit go before any D.3c launch.
