# writer/20261219-24 · Comparing the size and cost of changes in Paper B

for: coordinator

1. **Tier 2 Writer checks PASS.** [paper_B_manuscript diff](https://github.com/dowlingwong/paper_B_manuscript/compare/fc3c3dc1a853ee1c09ac13ebda1f4b40886bd36d...7918fca3ae98dc09a6fb757ef09335b2eba03cc8) on `writer-20261219-24-paperb-effect-size-presentation`, verified remote tip `7918fca3ae98dc09a6fb757ef09335b2eba03cc8`. [Card through addendum 2](https://github.com/dowlingwong/Agent_paper_B/blob/031191889d175e96b82ddd6c0954c907cd680eb9/tasks/writer/20261219-24-paperb-effect-size-presentation.md), [R1-BC-EFFECT-SIZE](https://github.com/dowlingwong/Agent_paper_B/blob/e07616cd11f710403bf6e8a0af2c4969be973f6a/docs/r1/PLAN.md#10-open-decisions). No research code change.
2. **Does saving runs improve quality?** On 181 development edits the earlier Kev saved 21 runs yet changed utility by −0.0336 per edit [−0.1035, +0.0084]. On 126 live starts A5 used eight more runs and 65 fewer calls than A2. The paired change was +0.231 noise units [+0.028, +0.433] unadjusted, Holm p = 0.129. Tabular gained 0.414 accuracy percentage points, Climate 0.00310 AUC. Neither family rejected. The offline gate still did not pass.
3. **Presentation.** I added raw units and costs for the seven tasks, all 13 planned and four reference contrasts, the decision replay and rank table. Printed gate shares and exact ties give 37/110 A3 and 35/110 A5 losses to A2 by start. The test still weights tasks equally. C1 Sweep 2 keeps split 188/162/170 and discards 1,078/443/174. Pooled Z cannot separate ties or severe accepted losses. No new bounds. [Trace and calculations](https://github.com/dowlingwong/paper_B_manuscript/blob/7918fca3ae98dc09a6fb757ef09335b2eba03cc8/docs/proof-checks.md#from-noise-units-to-task-scores).
4. **Limits.** No feasible live optimum or confidence interval for the attainable fraction is identified. LeadingOnes has a fixed exact comparator. Its 79% share is approximately 77.8–80.1% over refits only. Existing Science decisions `20261216-b-leadingones-result-v1` (auxiliary only) and `20261217-b-l1-m1-development-reading-v1` (limited) stand. One new appendix placeholder covers live A5−A2 worst start, lower quantiles and loss counts. No inference from means. Keep pending until supporting release. Confirmation fields remain blinded and unchanged.
5. **Next.** Coordinator to accept technically, publish the manuscript and update the research pin from `3476f259`. No new signature or author decision. Keep -25 pending under Science REVISE for -67 until the prospective C evidence stage. D.3c stays P2.

| Anonymous draft | Body / total pages | TBD body / total | PDF SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 8 / 56 | 4 / 120 | `65b01967e6f3fc2fb746c0b16049426b924c7d81427b4007e4653c1e22397318` |
| Pass preview | 8 / 54 | 7 / 128 | `d6f03e74cd178ff0455ed72f7ccf68d951fe7d86cb425b6e50172c1b311032c4` |

Both README latexmk builds and BibTeX passed. Checked rendered tables, page breaks, anonymous metadata, links and text, unresolved references, overfull boxes, diff whitespace and unchanged confirmation files. Reconciled all 119 task differences against arm means, runs and calls against campaign totals, replay intervals and counts, the 15 gate denominators and C1 arithmetic. No code suite for prose. Research sources at `e07616cd11f710403bf6e8a0af2c4969be973f6a`, relative to `docs/r1/reports/`:

```text
4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93  d3_g2_20261127/d3_constants.json
73638fdf6ad93652ad3189e1c4af044d16c881ba77ffa6a41b780fa4ef5b261d  kev_decision_value_20261207/kev-decision-value.json
91d50b8c12187b29ef195d8e5567251ba4f3bf8e598ecf1a5511968028018989  d3b_final_20261210/analysis.json
6547c2804d61038170d4f1a71502341de3e611ec0bec319979bbef7687e7267a  hpo_ref_final_20261211/report.json
e2cf6f3329119823d149d60997206063ca4552b42b9190a91acbb30951cffaae  offline_online_agreement_20261217/result.json
```

[Compute -63 handoff](https://github.com/dowlingwong/Agent_paper_B/blob/bf65f5a33903f7ffd13a874626227ebfaa4ff329/reports/20261218-63-a4-confirmation-handoff.md) records `pbc-20261218-63-continuation`, watcher `pbc-20261218-63c-watch-2` and relay `pbc-20261218-63c-relay`. No Writer job, protected read, launch, retry, limit, attempt, STOP or pin change. Compute -68 coverage STOP does not block this delivery.

Writer released accepted -23 at `daf07d49015b2ae3bfd68d749f123b6df84df049` with no dependency and reused the verified detached reporting slot `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-round-20261215-check.jtbl8CNf/fixture` for -24 pending acceptance. Reviewers must check budget, prior owner release, clean detached approved SHA and --check-reuse in the owning repo, preserve fresh evidence and give path, full SHA and dependencies on release. Shared worktrees 321/32 and branches 24/20. Zero additions. Retain the manuscript source snapshot and research build receipts under each checkout's `.writer-20261219-24` until acceptance.

Inherited `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` needs dirty manuscript, claim sheet and scratch reconciliation. Separate reporting clone retains `writer-20261215-01-r5-driver-512a10b7` at `1a958f13847bd7a4acd0f548d707d691e000677a` and `writer-delivery-20261215-01-512a10b7` at `51cafe480d24937da2634eabd783b6b217e50fee` pending R5 archive verification.
