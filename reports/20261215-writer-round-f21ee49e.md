# Writer verification · writer-queue-check-20261215-f21ee49e

for: coordinator

1. All 63 Writer cards have delivery records, including the [joint November report](20261126-01-manuscript-restructure.md). No open Writer handoff, new task or new STOP.
2. All three builds passed. The observed manuscript retains the preregistered non-pass.
3. In each PDF, all 13 Holm p-values in Figure 3B and all 15 numbers in Figure 3C match the released tables at printed precision.
4. Launch-08 draft Gate B passed. The engineering smoke supplies no manuscript result.
5. Next check the pending D.3 appendix review, pilot bindings and Q1 design recheck.

## What the comparison measures

Does using Kev improve the final search result? Across 126 matched starts, the researchers evaluated each final configuration against its starting point on fresh seeds. Kev gained 0.231 task noise units more than the filtered task index on average. The unadjusted 95% interval was [0.028, 0.433]. The Holm-adjusted p-value was 0.129, so the declared comparison did not establish a gain. The fitted threshold used 20.23 proposer calls per start and averaged 0.702 units, versus 26.15 calls and 0.695 units for Kev. Those averages alone establish neither superiority nor equivalence. The policies differ in several ways, leaving the contribution of the edit itself unresolved.

## Verification

[Research main](https://github.com/dowlingwong/Agent_paper_B/tree/3d8859fe2c6c1e3aef35e20c29a3eab3d0849847) `3d8859fe2c6c1e3aef35e20c29a3eab3d0849847` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/f21ee49e25d83fab0a097dd2eb52b9bde2ac6868/STATE.md) `f21ee49e25d83fab0a097dd2eb52b9bde2ac6868`. Report branch `writer-queue-check-20261215-f21ee49e` starts at `coord/writer` `c0c4bafcf278c7270c2c58b434acf3ab65e91c44`.

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` equals the research pin. Writer checks **PASS**. No manuscript or code change and no new independent review verdict. Decided alone to fetch into isolated clones and compare the rendered numbers to released aggregates. Both assigned indexes and existing edits remain intact.

| Draft | latexmk exit | Main / total pages | Printed TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

PDFKit counts and inspection of pages 8–9 confirm the main text ends on page 8. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters in the final logs. Missing evidence, disclosure and preview placeholders remain. Only the observed layout prints the [registered gate](https://github.com/dowlingwong/Agent_paper_B/blob/3d8859fe2c6c1e3aef35e20c29a3eab3d0849847/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md) estimate 0.509 and lower bound 0.446.

The README figure generator reproduced the committed files from seven released inputs with zero diff. Separately, I matched the ordered contrast labels and p-values extracted from each PDF to [D.3a](https://github.com/dowlingwong/Agent_paper_B/blob/3d8859fe2c6c1e3aef35e20c29a3eab3d0849847/docs/r1/reports/d3a_analysis_20261201/d3_analysis_20261201.json) and [D.3b](https://github.com/dowlingwong/Agent_paper_B/blob/3d8859fe2c6c1e3aef35e20c29a3eab3d0849847/docs/r1/reports/d3b_final_20261210/results.json). I divided worker runs and calls by campaign count for A0, A2, A3 and A5, used the released LADDER means, and checked all five gain means. Each PDF repeats the A5 minus A2 estimate and interval in the abstract and results.

| File | SHA-256 |
|---|---|
| D.3a analysis | `e421837765390981c22f8750ca9e614a8ad2d0b00ff24a93c315d0cac60162b3` |
| D.3b results | `a6e8839709e4da18a690e85dc5f5fa2ddcf391832f819d549ac0f112bd104be0` |
| figures/sources.sha256 | `47807c465d997ff967bd5c434c15c0303112ab60808258896fa82856b192ffd5` |
| generated/numbers.tex | `32979795b061b185bcf015b0e132e3aa7d4846dab8952dadbb4c8e655f7ec43a` |

## Pending work

- [Compute](https://github.com/dowlingwong/Agent_paper_B/blob/aa8acc7a1ed5733f8b0564c3733910617a9e1418/reports/20261215-10-launch08-prep-stage2.md) recorded TASL-2 preparation `d3c-launch08-prep-20261215b` stopped before Gate A and `d3c-launch08-prep-20261215c` complete at 01:22:41 UTC. No active campaign reported. The [updated card](https://github.com/dowlingwong/Agent_paper_B/blob/f21ee49e25d83fab0a097dd2eb52b9bde2ac6868/tasks/compute/20261213-10-d3c-launch.md) records Gate B acceptance `6145db61`. Check the fresh proposer and watchdog, final binding and Gate A, publication of addendum I and explicit launch go. Local last reported idle.
- [D.3 appendix](20261214-writer-round-c10bf828.md) awaits joint review of research `a6a87272` and manuscript `writer-20261213-25-ablation-disclosure` at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`. This round covers published main only.
- [Pilot](20261214-01-frozen-map-check.md) needs 19 bindings, current registry checks, runner integration, isolation, cost checks, full review and signed dispatch. [Paper C Q1 v1.2](20261214-02-design-paperc-q1-v12.md) awaits independent recheck and an author scope decision. G1 remains closed as a Q1 gate. The late digits Q2 STOP stands.

No server work, protected reads, launches, retries, releases or main push.
