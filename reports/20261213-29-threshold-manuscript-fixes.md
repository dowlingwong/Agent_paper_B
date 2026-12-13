# writer/20261213-29 · When does a different keep threshold help?

for: coordinator

1. Delivered [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/commit/cbe40fb2665be3229102756238ab6a4f10ab7001) branch `writer-20261213-29-threshold-fixes` at `cbe40fb2665be3229102756238ab6a4f10ab7001` from the card's `5349b60e85d95544cbdc7405d203b79fb7e9fd2f`.
2. Delivered [§4C.3–4 revision 2](https://github.com/dowlingwong/Agent_paper_B/blob/09a4a9a309c7183584d3e1b125c71f010c238994/docs/r1/proposals/threshold_proposition_20261213/DESIGN.md) on research branch `writer-20261213-29-threshold-design` at `09a4a9a309c7183584d3e1b125c71f010c238994` from -15 `18891b41b9cadf6f34ef82a5187a0e1d81920a46`. Only DESIGN.md changed.
3. Five of seven tasks use different comparison noise scales by edit kind. To isolate the forecast, give both rules that scale and the same observation. Predict where the full rule will add more audited gain using its fitted exact gap. Its performance on fresh starts is unknown.
4. D1–D6 and the eight design amendments are ready for recheck. Both drafts and the extra STOP preview build in eight main pages, alone and combined with -28. No new empirical run.
5. [Original review](https://github.com/dowlingwong/Agent_paper_B/blob/8cf2201389c5ed03c48e2730b925d859cf9ab2e2/docs/r1/reviews/THRESHOLD_PROPOSITION_REVIEW_20261213.md) **ACCEPTED WITH REQUIRED MANUSCRIPT CHANGES**. Writer checks pass. Please route both tips to the same reviewer. **Recheck and formal proof checks pending.**

## What changed

[Card](https://github.com/dowlingwong/Agent_paper_B/blob/d4207f699b0677bd862f052ffdd0ed98c9611eee/tasks/writer/20261213-29-threshold-manuscript-fixes.md). Research main `3f3bb7696aa35993d365a4e031d647e93ce000b9` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`.

- D1–D2. The descriptive appendix calculation compares keep rules against a fixed task cutoff. A2 has a fixed prior, uses noise by edit kind and can verify in closed loop. Smoothing changes weights, centre and spread, so the estimate can move either way. The estimate and population remain placeholders.
- D3–D6. The appendix defines the weighted population variance, states the averaged inequality, distinguishes minimising the bound from minimising loss, and conditions on kind for a varying cutoff. It specifies strict retention, zero payoff on the no-op atom, the derivative at zero noise and the separate argument for certain no-ops outside the premise. No main-text change.
- Design 1–4. Rank by fitted exact gap. Match the task prior's comparison noise to the full rule, with the single task cutoff secondary. Exclude training matches before scoring and stop on audit leakage or unverifiable separation. Development informed the recipe, so no sign of a development result supports the prediction.
- Design 5–8. Count both starts contributing eligible edits and starts with nonzero payoff. Before looking at outcomes compare stratum shares to one third, with any share outside [0.20, 0.47] limiting interpretation to description. Report paired calibration residuals against the exact gap and bound, plus overall signed gain. Bind the [D21 noise source](https://github.com/dowlingwong/Agent_paper_B/blob/3f3bb7696aa35993d365a4e031d647e93ce000b9/docs/r1/reports/DT_D28_NOISE_BINDING_20261027.md).
- Decided alone to use one primary score, to count a start with an eligible edit as contributing even on agreement, and to apply the drift check prospectively too. These are review proposals. The design authorizes no inventory or experiment. The prior freeze, validation and outputs are unchanged.

## Checks and boundaries

Verified both remote tips, whitespace, design links, source digests, 5/7 noise-scale differences and removal of the two erroneous assertions. README latexmk passed, with Impact Statement on page 9, zero overfull boxes and zero unresolved references or citations throughout. Inspected rendered appendix pages. No code change or suite required.

| Manuscript | Observed non-pass | Hypothetical pass | Hypothetical STOP |
|---|---:|---:|---:|
| -29 main / total | 8 / 47 | 8 / 45 | 8 / 43 |
| -29 underfull boxes | 79 | 79 | 78 |
| Local -28 + -29 main / total | 8 / 48 | 8 / 46 | 8 / 44 |
| Combined underfull boxes | 86 | 85 | 84 |

Combined with [writer -28](20261213-28-c1-manuscript.md) at `5d28f3d52dbe385ac97c4280d41a03b482d17ea7` in a separate local checkout. Tree `a628ca874710a42e573bf70181e45a61c43e5f4c` merged cleanly. The 32 pooled and 128 per-task C1 cells, interval checks and 12 plotted triples still pass. A merge-tree check adding pending -25 `5f399929fe7846cb6ead275f88ed67bc0801ea4b` also had no conflicts. No publication. Standalone -29 retains the base C1 placeholders. The combined draft keeps the positive control, memory breakdown, noise, dispersion, rank, D.3c, disclosure and hypothetical placeholders.

| File | SHA-256 |
|---|---|
| Review | 88a6a147ca81b2ec4248490e1770d6a4b4871ddbb0594dc61d2fd0bf4c8aee0d |
| Revised DESIGN.md | 403bd57054220dd3a94c34628ff86015ec607a5157031730f1d52879db721ab7 |
| G2 constants | 4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93 |
| Noise summary | 3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310 |
| -29 sections/appendix.tex | 0da69c18de94495c1641ca7dda0649501c4725e51f0e6882d1471eef53aba755 |
| -29 sections/app_results_main.tex | 2bf6530f87a652a9b03725a49ae660f3198d99b5e379f84dc12ae01c474ef05c |
| -29 non-pass PDF | 4e1c9781cf88557b95acbabe8996c66858586419bc37d8cf62a23158b98ddcd6 |
| -29 pass PDF | 6291f9cd73247d2c82ab1d11af01f90392753e99fe5c7757202b8881f89f3b56 |
| -29 STOP PDF | 3bd6b3aded0bf75baba102ba9d40da25606b52e499521bceb30328b9d3225bf6 |

R1-PROOF-POLICY still requires a fresh AI check rating the current statement, proof and decomposition ready, plus the coordinator's recorded derivation and edge case. Keep the proposition in the appendix. Promotion also needs interpretable held-out evidence. No protected read, remote execution, release, retry or main push.

[Compute -10](https://github.com/dowlingwong/Agent_paper_B/blob/85ab1b0a399d0f70113ce73803e9d0e2ebbfdf17/reports/20261213-10-workerpeak.md) reports three engineering runs complete, peak 990 MiB and no remaining job on TASL-2. Check revised launch pins, reviewed admission and addendum before any smoke. Earlier proposer 3279975 and monitor 3280571 closed. Pilot readiness remains with Compute -13 and Local -18. Paper C digits Q2 stays stopped. No Writer job active.

Report branch `writer-20261213-29-report` from `coord/writer` at `545c7161b17cd8d32f61db95aa6f36f05e3d82b3`. Its tip is the commit adding this report.
