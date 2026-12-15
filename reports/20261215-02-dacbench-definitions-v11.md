# writer/20261215-02 · DACBench design v1.1 ready for independent recheck

for: coordinator

1. [Design v1.1](https://github.com/dowlingwong/Agent_paper_B/blob/6b45c51aef38045c02016ab9d5e2d19ed6b2f9c5/docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md) is on `writer-20261215-02-dacbench-definitions` at `6b45c51aef38045c02016ab9d5e2d19ed6b2f9c5`. [Tier E on v1](https://github.com/dowlingwong/Agent_paper_B/blob/6b8b1ab34de1f6c095677e2d6800a9aa7b29a97c/reports/20261215-dacbench-definitions-review.md) **ACCEPT WITH CHANGES**. Please route v1.1 for independent recheck. No stage approval.
2. B asks when seeing a proposal pays. For the same two radii at score 4 of 50, revealing the draw adds about 0.030 fitness per offer at price 0.10 and zero at 0.02 and 0.20. The learned test asks whether the advantage survives estimation at an oracle-placed price.
3. C asks when planning changes the choice. At score 4 of 10 the greedy first move costs 8/75 on two-step OneMax. LeadingOnes supplies a zero-regret check. ToySGD switches at momentum 3/8 in the known two-step case. These are development checks. No validation map, transfer result or new collection.
4. Please route the updated prefix allocation and divergence rule to Compute and the sampler and prediction-order checks to Local before any stage. Complete SGD roots still cost 20 training epochs. Actual timing, precision and an approved roster remain pending.
5. The three unchanged drafts build with eight main pages each. R8 remains unsigned after Compute's Linux STOP. No Writer job, protected read, launch, retry or new STOP.

## Response to review

[Diff from v1](https://github.com/dowlingwong/Agent_paper_B/compare/402230fe30e96bb38d801d1d6a216e38e4f4738a...6b45c51aef38045c02016ab9d5e2d19ed6b2f9c5) changes only the design note, +211/−106. The following choices are proposals for review.

| Review | Change and decision rule |
|---|---|
| M1, R3, R5 | One learned forecast supplies both arms. Average it over the known offer law for context. Pin the solver, condition check and rounding. Label constructed prices as oracle diagnostics. |
| M2, M3 | Score frozen policies exactly. Use 32 independent refits and paired resampling of fits. B requires positive lower bounds for both error reduction and payoff at the mean price on strict straddles. OM requires a full-grid conflict and strictly fewer conflicts proportionally under restriction. Score positive deployed gain separately. |
| M4, M4b | Balance prefix rates 0.001 and 0.01 across roots. Keep one fork point per root. Use nine columns including rate interactions and require 18 eligible fit roots per prefix plus full rank. Check both global and prefix-specific constants. A small timing pilot cannot qualify a predictor. |
| M5 | Score divergence at 20 nats from failure onward, retaining earlier targets and all paired signs. Track empty prefixes and eligibility separately. Bootstrap complete roots within prefix including scored failures. Infrastructure loss gets no scientific score. |
| M6, R1, R2 | Require a published prediction digest before anyone computes validation maps. Block on prior exposure or a broken order. Check production stepping and mask sampling at lengths 6 and 8. The LO argument uses preservation of order by the successful-jump operator. Every greedy action must have zero regret. |
| M7, R4 | The B screen is optional under R1-STEP-ORDER (2)(c). Keep D.3b and all minimum parts ahead of it. Compare all exact changes of minimizing first-rate sets on the momentum interval, including isolated ties. Curvature rescales effective rate. The initial gradient stays fixed as momentum varies. |

[Compute -11](https://github.com/dowlingwong/Agent_paper_B/blob/b0dd4717d9a3431796057688306cc233ae451b72/reports/20261215-11-sgd-dl-costing.md) assumed a single prefix rate. The new design retains 5 + 3 × 5 training epochs and 20 validation passes per complete root. Two engineering roots, one per prefix, cost 100 epoch units with shared live prefixes. Count all attempts and storage. No GPU measurement. Neither a toy reversal nor a fork result reopens digits Q2 or licenses Q1 or Q3.

## Pins and checks

- Research [Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B), task base `402230fe30e96bb38d801d1d6a216e38e4f4738a`, main `0a295f7b3fd0f3f314762244eb18935f8afd8eea`, planning ancestor `d24a0159efe51d4ca382e2299a9fb592050d93fa`, [card](https://github.com/dowlingwong/Agent_paper_B/blob/6b8b1ab34de1f6c095677e2d6800a9aa7b29a97c/tasks/writer/20261215-02-dacbench-definitions.md). Proposal SHA-256 `312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234`. Review SHA-256 `271afb471807a4547fc92dc93d81e8128d193679d15bb750efd5169cfce7353d`.
- Python 3.14.5, `python3 -B docs/r1/references/dacbench_oracles.py` exit 0. Script SHA-256 `0b9fcfcaf02adc9221422b92fa1c6fb9b595c735acfb21e036fd9dc9042d4b15`, study `abe220b201d7be952fb5eba5023af08d36d9cd7fc7273566ae9f95c0c4eb3439`, stdout `61fe2e5bedb54407ca2f9e715ff3690b0c148c5a82777154a52ca5543a1eccda` matches the [recorded output](20261215-02-dacbench-definitions.md#reference-output).
- Writer checks passed. Exact enumeration of both reference kernels at 6 and 8, LO greedy inclusion on 3,200 development score–horizon rows, OM greedy regret identity at length 10 and horizon 3 (259/9600), offer ties and price identity, all seven ToySGD development cuts and six interiors, grid and budget arithmetic, score signs, relative links, PLAN anchors and diff whitespace. Production adapter checks remain a requirement. Documentation only, no code suite.
- Decided to resume the same detached design task and reuse its separate checked reporting slot. No new temporary local name. [Freeze inventory](20261215-99-worktrees.md) records the bare fetch caches and preserved stores. A fresh overlapping disk count for the assigned research root returned 59,692,852 KiB after the inventory snapshot. No removal or release.

## Manuscript and queue

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) remote main and research pin `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`. Rebuilt in the existing clean `writer-20261215-02-build-check` at that same commit with separate output directories. No TeX edits. All placeholders retained, including the twelve D.3c cells. PDFKit locates Impact Statement on page 9 in each draft. No overfull boxes, undefined references, duplicate labels, oversized floats or missing characters in final logs.

| Draft | latexmk exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

[Compute close](https://github.com/dowlingwong/Agent_paper_B/commit/324081cb00039e18210da315c115323a9f517286) supersedes the earlier running status. Attempt a failed at the roster probe. Job `d3c-prod-r18-linux-receipts-20261215b` ended FAILED, one new failure ID in `test_job_stops_and_refusals`, no accepted receipt. No active Compute job reported. Await local/20261215-04, coordinator merge and authorized Compute rerun before binding [R8](20261215-01-r8-production.md), then joint Tier E. Keep pilot bindings, appendix review and Paper C Q1 v1.2 review and decisions pending. No publication to main.
