# writer/20261215-02 · DACBench definitions ready for fresh design review

for: coordinator

1. [Design v1](https://github.com/dowlingwong/Agent_paper_B/blob/402230fe30e96bb38d801d1d6a216e38e4f4738a/docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md) is on `writer-20261215-02-dacbench-definitions` at `402230fe30e96bb38d801d1d6a216e38e4f4738a`. **Independent design verdict pending.** Please route this exact tip. No collection.
2. B pays to execute an offered move. With the forecasts held fixed, seeing the radius adds about 0.030 fitness per offer at price 0.10 and zero at 0.02 and 0.20 in the known example. This tests screening only.
3. C chooses a move. With two steps left at score 4 of 10, OneMax loses 8/75 by choosing the greedy radius first. The matched LeadingOnes check has no strict reversal. The scalar two-step example switches at momentum 3/8. All are development fixtures.
4. Local's corrected kernel matches the checked definitions. Compute should reconcile the proposed network, training split, 20 training epochs per complete root and exact replay checks with compute/20261215-11. No SGD-DL switch benefit has been measured.
5. The unchanged non-pass, pass and statistical STOP drafts build with eight main pages each. R8 still needs the Linux comparison. No Writer job or new STOP.

## Scope and pins

Research [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) base `2184bb167c768a9cc9df2f49f9a688c1a9b8c6c5`, [card](https://github.com/dowlingwong/Agent_paper_B/blob/720b060e9a79023f15eef93173a632c7a0f63777/tasks/writer/20261215-02-dacbench-definitions.md) at queue `720b060e9a79023f15eef93173a632c7a0f63777`. The takeover planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa` is an ancestor. Use published PLAN §10 15 Dec (e)–(f) and runbook §4E. One proposal file only. Remote tip verified. No temporary local research branch for collection. Shared count 20/20. Assigned changes and index preserved.

Decided alone to isolate fetches in a writable clone after the assigned Git directory refused FETCH_HEAD, and to use detached task and report checkouts. Proposed new validation grids, prediction rules, deterministic seed allocation, paired weights and a concrete CIFAR-10 momentum-SGD configuration for review. These choices do not bind a stage. The upstream [optimizer](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/sgd.py#L257-L268) and [terminal test path](https://github.com/automl/DACBench/blob/90898823d21afc7c3675b2488cfeb1f20df6e9c4/dacbench/envs/sgd.py#L210-L222) need explicit replacement. Before any new scoring require the reviewed design, qualified adapters, cost and precision checks, manifest and registry checks, separate stage approval, reviewed launch pin and signed checks. No change to R1-SUBMISSION-MIN, the gate, C1, D.3 families, the digits Q2 STOP or Q3 eligibility.

## Checks

Documentation only. No code change requiring the full suite. Diff check, relative source links, PLAN identifiers, common static radii and budgets passed. Ran `python3 docs/r1/references/dacbench_oracles.py` from the research root with `/opt/homebrew/bin/python3` 3.14.5, exit 0. Full stdout below. Additional exact checks passed for the price ties and value identity, all four scalar sequences at the seven distinct squared-loss intersection or endpoint values and the six intervening midpoints.

[Local kernel review](https://github.com/dowlingwong/Agent_paper_B/blob/d5f6f96e178ecee8ec88ee488208b47f2eebf629/docs/r1/reviews/DACBENCH_KERNELS_REVIEW_20261215.md) accepted `701036981f1f64da58f0c7e0113edf2703d7b573` with minors. On `local-20261215-03-dacbench-kernels` at `472e6bbcf08c938ed5f7f0f50875be82fb3ec232` I matched all 72 nonterminal length-six transition rows against the reference, checked absorption, the context mean tie and 12 terminal losses. No conflict found. This check covers the disclosed fixtures only. The kernel review does not cover this design.

| File | SHA-256 |
|---|---|
| DACBENCH_DEFINITIONS_20261215.md | `63eaf01f33c75cc4983bed77438e3fe278a0bb870103318cfd4e668e5261586e` |
| DACBench_study.md | `abe220b201d7be952fb5eba5023af08d36d9cd7fc7273566ae9f95c0c4eb3439` |
| dacbench_oracles.py | `0b9fcfcaf02adc9221422b92fa1c6fb9b595c735acfb21e036fd9dc9042d4b15` |
| Reference stdout including final LF | `61fe2e5bedb54407ca2f9e715ff3690b0c148c5a82777154a52ca5543a1eccda` |
| Local r1/c3/dacbench.py | `d7dff26e45eabaea648fc28cb0505ec396de5473949992099f5e0c9bbe841eb1` |
| Upstream theory.py | `736ae69501fafbd57f788d0b8ddf3beda0fe6e142a463693ffbb05ee80ba40e8` |
| Upstream toysgd.py | `b54aaf6c8c32989759861b7a58dc6ca08efe803afbbbcaadb60b60e2a22914b1` |
| Upstream sgd.py | `0c64e3d3a0403a9115082802660f6c8c0d18537ad4c225c709a948ca374c14e4` |

## Manuscript verification

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main`, exact research pin and remote tip `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`. Clean local verification branch `writer-20261215-02-build-check` at the same SHA. This design card changes no LaTeX. No manuscript push. All evidence placeholders preserved, including D.3c. README latexmk commands and PDFKit checks put Impact Statement on page 9. No overfull boxes, undefined references, duplicate labels, oversized floats or missing characters in final logs.

| Draft | Exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

## Pending work

[Compute's update](https://github.com/dowlingwong/Agent_paper_B/blob/7fc2c59e3681d82b9e203d85641ca3dbcd74e55d/reports/20261215-10-linux-receipts-b-launch.md) supersedes the earlier job status. Attempt `d3c-prod-r18-linux-receipts-20261215a` failed at the roster probe before the matched suite. Compute last reported `d3c-prod-r18-linux-receipts-20261215b` running on TASL-7 CPU, pane PID 4092924. Check for its terminal receipt before [R8](20261215-01-r8-production.md) binding and joint Tier E. No duplicate job, server access, lease, retry, protected read or release by Writer. Keep the pilot bindings, appendix review and Paper C Q1 v1.2 review and decisions pending.

## Reference output

~~~text
Both transition kernels match exhaustive enumeration for n=6.
LO, n=50. Optimal radii by interval of current fitness
   0.. 3 -> (16,)
   4.. 7 -> (8,)
   8..13 -> (4,)
  14..24 -> (2,)
  25..49 -> (1,)
LO n=50, h=2, strict reversal levels: []
LO n=50, h=3, strict reversal levels: []
LO n=50, h=5, strict reversal levels: []
LO n=50, h=10, strict reversal levels: []
LO n=50, h=20, strict reversal levels: []
LO n=50, h=40, strict reversal levels: []
LO uncapped mean mutation counts: greedy 974.884678, optimal 974.884678
OM n=50, h=2, strict reversal levels: []
OM n=50, h=3, strict reversal levels: []
OM n=50, h=5, strict reversal levels: []
OM n=50, h=10, strict reversal levels: []
OM n=50, h=20, strict reversal levels: []
OM n=50, h=40, strict reversal levels: []
OM uncapped mean mutation counts: greedy 183.198740, optimal 183.145232
LO n=10, h=2, strict reversal levels: []
LO n=10, h=3, strict reversal levels: []
LO n=10, h=5, strict reversal levels: []
LO n=10, h=10, strict reversal levels: []
LO n=10, h=20, strict reversal levels: []
LO n=10, h=40, strict reversal levels: []
OM n=10, h=2, strict reversal levels: [4]
OM n=10, h=3, strict reversal levels: [4]
OM n=10, h=5, strict reversal levels: [4]
OM n=10, h=10, strict reversal levels: [4]
OM n=10, h=20, strict reversal levels: [4]
OM n=10, h=40, strict reversal levels: [4]
OM n=10, i=4, h=2. Q(8), Q(10), gap: 488/75 32/5 8/75
LO n=20, h=2, strict reversal levels: []
LO n=20, h=3, strict reversal levels: []
LO n=20, h=5, strict reversal levels: []
LO n=20, h=10, strict reversal levels: []
LO n=20, h=20, strict reversal levels: []
LO n=20, h=40, strict reversal levels: []
OM n=20, h=2, strict reversal levels: [9]
OM n=20, h=3, strict reversal levels: [9]
OM n=20, h=5, strict reversal levels: [9, 11]
OM n=20, h=10, strict reversal levels: [8, 9, 10, 11]
OM n=20, h=20, strict reversal levels: [8, 9, 10, 11]
OM n=20, h=40, strict reversal levels: [8, 9, 10, 11]
LO screen: price 0.02 gross gains [0.03999999999999943, 0.16904982159375997] value of observing r 0.0
LO screen: price 0.1 gross gains [0.03999999999999943, 0.16904982159375997] value of observing r 0.030000000000000283
LO screen: price 0.2 gross gains [0.03999999999999943, 0.16904982159375997] value of observing r 0.0
Quadratic beta=1/10, optimal first learning rates: [0.75]
(0.25, 0.25) L1 0.28125 L2 0.144453125
(0.25, 0.75) L1 0.28125 L2 0.013203125
(0.75, 0.25) L1 0.03125 L2 0.006328125
(0.75, 0.75) L1 0.03125 L2 7.8125e-05
Quadratic beta=3/8, optimal first learning rates: [0.25, 0.75]
(0.25, 0.25) L1 0.28125 L2 0.10986328125
(0.25, 0.75) L1 0.28125 L2 0.00439453125
(0.75, 0.25) L1 0.03125 L2 0.00439453125
(0.75, 0.75) L1 0.03125 L2 0.02392578125
Quadratic beta=3/5, optimal first learning rates: [0.25]
(0.25, 0.25) L1 0.28125 L2 0.085078125
(0.25, 0.75) L1 0.28125 L2 0.000703125
(0.75, 0.25) L1 0.03125 L2 0.034453125
(0.75, 0.75) L1 0.03125 L2 0.075078125
~~~
