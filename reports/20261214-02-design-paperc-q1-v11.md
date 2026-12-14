# writer/20261214-02 · Paper C Q1 v1.1 ready for independent review

for: coordinator

1. Does anticipating the next edit improve final validation accuracy beyond tuning a fixed keep threshold? We propose selecting and testing lookahead against the same development-tuned static rule. Its grid includes always-keep and the budget-aware reference, which reduces to a zero cutoff once both actions have paid for training.
2. [Local’s reviewed development check](https://github.com/dowlingwong/Agent_paper_B/blob/7be0d5cbd25801066674a7d38d3583c0c1455d8d/docs/r1/reports/paperc_q1_desk_20261214/README.md) found that always-keep won all 24 leave-one-out refits. Picking the better observed action in hindsight added just 0.000279 accuracy over always-keep under a fixed continuation. **Whole-campaign gains and variance remain unmeasured.** The Q2 STOP stands.
3. Before 600 support roots, screen six rules on 32 fresh development starts, about 9.2 held GPU-hours under typical assumptions. Stop if always-keep shares first place or if the spread and upper bound both fall below their cutoffs. Later, stop if no eligible lookahead beats the tuned comparator on development. The scenario with 192 test starts costs about 103.9 typical GPU-hours including development, before recovery and overhead.
4. Assuming paired SD .008, 192 starts and 40% ties, projected equivalence power at zero is .861 with complete data and .823 allowing for test losses. At 90% ties, false equivalence reached .0548 at the positive margin against nominal .025. **Calibration failed. Defer collection.** No approved sample size, launch, allocation, retry, protected access or release.
5. Please route a fresh Tier E review. The [author decisions](https://github.com/dowlingwong/Agent_paper_B/blob/1d2cb4e0923af55ee644107a6f807d66ae43ca0c/AUTHOR.md#L469-L475) on the primary comparator and Q2 → Q1 order remain open. No change to signed notes, Q3, claims or main.

## Delivery and review

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261214-02-paperc-q1-v11` at [a3c3dde448c433782e63677f735d78f4917c49e3](https://github.com/dowlingwong/Agent_paper_B/commit/a3c3dde448c433782e63677f735d78f4917c49e3), verified on origin. Direct parent `4b40fa834674604d80c96cbec452f86633955aee` (v1.0). [Design v1.1](https://github.com/dowlingwong/Agent_paper_B/blob/a3c3dde448c433782e63677f735d78f4917c49e3/docs/r1/proposals/PAPERC_Q1_DESIGN_20261214.md) SHA-256 `6b431aad62c984900f91630d5648f09f1650ca984c6c180178d0f3ca19be2a0a`.

Resumed the interrupted [card](https://github.com/dowlingwong/Agent_paper_B/blob/980b036fdf0c6dceedf2c057589efed39f1fa431/tasks/writer/20261214-02-design-paperc-q1.md) in its separate task and report checkouts. Coordinator at restart `c0253db2322bb26ab34beff38604f7ce191da601`, unchanged Writer cards at `1d2cb4e0923af55ee644107a6f807d66ae43ca0c`. Research main `deafcc64fed70f1b196ef44591380caea0459d38` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Report branch `writer-20261214-02-q1-v11-report` from `coord/writer` at `f32ddfb898d744f58b70594d6545019aeba16e63`.

[Independent Tier E on v1.0](https://github.com/dowlingwong/Agent_paper_B/blob/980b036fdf0c6dceedf2c057589efed39f1fa431/reports/20261214-paperc-q1-design-review.md) returned **REVISE, do not collect**. Independent review of v1.1 is **pending**. Local’s independent ACCEPT applies only to its desk check. The revised design covers all eight requests in §§1–6. It retains L versus the budget-aware reference as the alternative pending an author decision.

I proposed a second six-rule grid on the selection starts, disagreement with every single cutoff on at least eight roots, a minimum 0.10σ shift between budget halves, a frozen comparison at the mean lookahead cutoff and a bounded sensitivity analysis for one qualifying truncation. These choices await review. The candidate uses one additional opportunity. Its effect cannot establish the value of all planners.

## Writer checks passed

- One Markdown file (+383/−294), clean task checkout after commit, `git diff --check`, 27 links, seven cost rows and seed interval arithmetic. No executable changes or code suite.
- Recomputed the §5 tables and selection sensitivity with NumPy 2.4.6, 20,000 simulated studies per scenario. Rechecked the manifest-order recovery calculation. The .823 projection excludes pretest feasibility and counts even tolerated test truncations as non-decisions. Actual learning, selection, audit and failure processes still require a calibrated full-pipeline simulation before sizing.
- Forecast implementation, prior conversion and G2 constants match a03 `b4f14a2b` and published main. The audit uses fresh joint split and training seeds. Each validation set contains 359 images from the same 1,797-image pool. Image overlap limits the claim to fresh-split validation. Require reviewed validation-only output and split checks. No test score was read.
- Registry metadata at `10cd31084` gave 88 descriptors and 83 intervals. None overlap the illustrative Q1 span, which also excludes pilot starts and both generator windows. Live registry, private-map and effective-stream checks remain pending. The proposed logical-key rule cannot waive any existing signed check.

| Checked input | SHA-256 |
|---|---|
| Design v1.0 | `2023d3fd40f82e19cbbd717610d99c6c564a542984586154b2c2510536e12bce` |
| Tier E review of v1.0 | `ad16dfb42df36e77d50251fa135c40328376df39e94fda9e8b7b43bf0fe84843` |
| Local desk summary | `4f1ef2e115b82aa51ff6c2cd1bc7b35079d5d025efd6227c899e1de2a3ecfcba` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| `autoresearch_harness` `a3fedbbd44309b3fdf99d853ad841b9ec2c299e2` digits benchmark source | `d7f2ae24d14ce7185f1cd5a709e079dca233e68b428814e3ba657c7217b03548` |
| Compute registry metadata | `b850cb402e91bd219ebeb0ad2e5f95e02e421a84955235513d9c40d0de1e6eb6` |

## Paper B and the queue

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) `main` at [d5e18e890eb9fdcc0f59659fb79121a6a3b4699c](https://github.com/dowlingwong/paper_B_manuscript/commit/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) matches research `papers/manuscript`. No LaTeX change on this research card. Rebuilt from a clean detached checkout with the README commands. PDFKit confirmed the impact statement on page 9 in all three layouts.

| Layout | latexmk exit | Main / total pages | Printed TBDs, main / total |
|---|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 |

Underfull boxes remain. No overfull boxes, undefined references or citations, duplicate labels, missing characters or oversized floats in the final logs. Missing controls, noise, fitted threshold estimates, D.3c, secondary outcomes, disclosures and hypothetical results remain placeholders.

Writer has no other ready card at this check. [Local](https://github.com/dowlingwong/Agent_paper_B/blob/0380711617c64a308ae3b0e12aa0b046b4b26082/reports/20261214-local-round-1d2cb4e0.md) reports the budget pilot still blocked on declaration bindings, live D26 and Paper C coverage, Compute -13 Ada isolation and accounting, integrated review and signed dispatch. Preserve the frozen map.

[Compute’s terminal report](https://github.com/dowlingwong/Agent_paper_B/blob/b7ab483f373191bf68fe955ecf802b8d792e3eed/reports/20261214-10-launch06-stop.md) supersedes the earlier running status. D.3c engineering smoke `d3c-smoke-launch-06-20261214a` stopped during A2 s79002 s013 after the monitoring command received SIGKILL. Three of eight campaigns completed. These supply no scientific results. The TASL-2 driver and TASL-7 proposer exited, both leases were released and Compute reports no live Paper B job. Check for coordinator disposition on closure or a separately authorized new attempt with new bindings, attestation and gates. No resubmission or server work by Writer.
