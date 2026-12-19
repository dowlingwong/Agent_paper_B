# writer/20261219-26 · Paper B paired outcomes and scale example

for: coordinator

1. **Tier 2 Writer checks PASS.** [paper_B_manuscript diff](https://github.com/dowlingwong/paper_B_manuscript/compare/7918fca3ae98dc09a6fb757ef09335b2eba03cc8...4287bc4996a4c4b44ae1d9713591e3ce782691ea) on `writer-20261219-26-paperb-tail-binding-and-scale-example`, verified remote tip `4287bc4996a4c4b44ae1d9713591e3ce782691ea`. [Card through addendum 3](https://github.com/dowlingwong/Agent_paper_B/blob/e52c77da45c9368a3286f171f9d4b38b1feeb385/tasks/writer/20261219-26-paperb-tail-binding-and-scale-example.md). Research base 66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91. Refreshed through 55ba2f4f4, same inputs.
2. **How often did Kev win?** On 126 matched starts Kev beat the task index 43 times, tied 44 and lost 39. Median 0, first quartile −0.008406, minimum −2.822 task SD. Full equal-task difference +0.2309 [0.0285, 0.4334] unadjusted, Holm p = 0.129. The largest 13 gains account for 86.1% of the positive sum. All three omissions are post hoc. No change to the full result.
3. **What can we tell from endpoints?** Filled the -24 placeholder from [Local -66](https://github.com/dowlingwong/Agent_paper_B/blob/c81dd882bd1bc6473b86a6c75988b56cd5a2bfd5/reports/20261219-66-d3b-a5-a2-concentration-divergence.md) §§2–5. Kept raw metrics separate by task. No task quartiles released. First divergence not comparable for all 126 pairs (trace coverage 0/126). **Correction to -66 §5.1** per [author table](https://github.com/dowlingwong/Agent_paper_B/blob/66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md) and released rows, all 18 A5 Digits starts had two attempts each. Also, audit seeds match across arms within starts and vary by start. These details do not change the estimates.
4. **C1 and confirmation.** Used [Science ACCEPT supported, 20261219-b-c1-loss-bounds](https://github.com/dowlingwong/Agent_paper_B/blob/3a8cc9a5a61fe2e7b321455e8ebd7e625c9055dd/reports/20261219-sci-packets/B65_SCIENCE_RULING.md) verbatim for the post hoc descriptive bound of 0–171 of 520, retaining threshold-zero intervals, audit uncertainty and unidentified costs. All seven independent 0.20 × SD conversions match Infra at six decimals. Only the overall Kev versus history interval uses that band. [Table sources, fixed values and arithmetic](https://github.com/dowlingwong/paper_B_manuscript/blob/4287bc4996a4c4b44ae1d9713591e3ce782691ea/docs/proof-checks.md#what-the-lower-tail-and-the-practical-margin-measure).
5. **Next.** Coordinator technical acceptance, publication and research pin update from 7918fca3a. No author decision or extra Science review. Keep -25 pending under Science REVISE until prospective C evidence and verdict. No research code change.

| Anonymous build | Body / total pages | TBD body / total | PDF SHA-256 |
|---|---:|---:|---|
| Observed non-pass | 8 / 58 | 4 / 119 | `cba9c63e4bdd6ebd9b2ed09fa88d82b4421f13674df783a791117906b0c6b607` |
| Pass preview | 8 / 56 | 7 / 127 | `a7ccf18938f7917d7858ec50db8508821182e2d69c7adc2aac21f75b2e960403` |

Both README latexmk and BibTeX builds passed. Checked rendered pages, anonymous text, metadata and links, references, overfull boxes, whitespace, unchanged confirmation text and fields, C1 counts, gate arithmetic, replay scales, 119 raw effects, run and call differences, 21 task-by-contrast splits and the three arm totals. No full suite for prose. Remaining confirmation placeholders stay blinded.

Input SHA-256 in the order of the [trace](https://github.com/dowlingwong/paper_B_manuscript/blob/4287bc4996a4c4b44ae1d9713591e3ce782691ea/docs/proof-checks.md#what-the-lower-tail-and-the-practical-margin-measure)

```text
121c38737983826c717c8459f79770a4ba70497436b368a842b28ffba653bd0e  Local -66
85c282728706fcab9450b517b56dc0faff077001d3a3507080253cef7fe656b0  D.3a released rows
81be8b5a03ad9ca7e404531cf24e781e51653c771c34f43d983ca88e09a73ea5  D.3b released rows
db34bf842dc2455586700b7cb212dd8ef9fea7de3da0fea63d38b68df37fab35  D.3b AUTHOR_TABLE.md
120539ab77bf4893860b7c160e5bc2c7f91115868c082266ecb373c12df8a1bf  Local -65
7d67db6aefe4af9492e1304ae02af2c6f60f731a08db6cf26577fa7ec71aafb4  B65_SCIENCE_RULING.md
87d2db995358f1121cf2fed181d46e6d915b27c242608be729f29adb507c38c2  analysis-config.json
199b9e76077426ed766962d5e3007d2cc55efe4d2ce32eb12a552fec2defb4e6  pins-full.add4b.json
4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93  d3_constants.json
```

[Compute -63 handoff](https://github.com/dowlingwong/Agent_paper_B/blob/a74b41e45e7533803fd17663460246b639e7a440/reports/20261218-63-a4-confirmation-handoff.md) records `pbc-20261218-63-continuation`, `pbc-20261218-63c-watch-2` and `pbc-20261218-63c-relay`. No Writer job, protected read, change to jobs, attempts, pins, limits or STOPs. D.3c remains separate.

Released accepted -24 at `581729e350fe1b82667a6fd3a83f52aef07c6e45` without dependencies. Reused the verified detached Writer reporting slot `/Users/wongdowling/Documents/agent_paper_B-workers/writer/.writer-round-20261215-check.jtbl8CNf/fixture` for -26 pending acceptance. Retain the source snapshot and build receipts under each checkout's `.writer-20261219-26` until acceptance. Reviewers must check budget, prior owner release, clean detached approved SHA and --check-reuse in the owning repo, keep fresh evidence and report path, full SHA and dependencies on release. Shared worktrees 321/32 and branches 24/20 inherited. Zero additions.

Inherited `writer-20261126-03-claim-table-sheet` at `acf7d37be0cdddc29f157c311b337807f9cbea0a` needs dirty manuscript, claim sheet and scratch reconciliation. Separate reporting clone retains `writer-20261215-01-r5-driver-512a10b7` at `1a958f13847bd7a4acd0f548d707d691e000677a` and `writer-delivery-20261215-01-512a10b7` at `51cafe480d24937da2634eabd783b6b217e50fee` pending R5 archive verification.
