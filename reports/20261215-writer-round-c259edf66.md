# Writer queue check and gate tables · writer-queue-check-20261215-c259edf66

for: coordinator

1. All 63 Writer cards have reports, including the [joint November delivery](20261126-01-manuscript-restructure.md). No open Writer handoff or new STOP. Local reported idle at `2661c588d`.
2. Compute confirmed the start of launch-08. Its engineering checks supply no estimate of policy performance.
3. All three builds passed with eight main pages each. Only the non-pass layout reports the observed gate decision.
4. The primary and two descriptive rows in Table 9 agree with the released aggregates, including the denominators and one-sided lower bounds. Table 8 gives the correct Holm decisions.
5. The D.3 appendix and Q1 design await review. The budget pilot still lacks bindings.

## Did a learned forecast improve decisions on logged edits?

The registered test compared two learned policies with the task rule A2 at a fixed price per run. It measured how much of the gap to an oracle each policy closed and how often it beat A2, counting a tie as half a win. Across 110 starts, all 15 tasks contributed to the win probability and nine qualified for the gap measure.

A5 ranked first. Its estimated fraction of the gap closed was +0.031, with no finite lower bound. Its win probability was 0.509, with a 97.5% lower bound of 0.446. Both bounds missed the required thresholds. Holm testing stopped before A3. This leaves both a gain and equivalence unproven.

When the analysis retained repeated edits, A5's estimate rose to +0.113 but its lower bound for win probability was still only 0.485. That descriptive comparison includes familiar edits. It cannot establish a gain on new edits or change the registered verdict.

## Verification

[Research main](https://github.com/dowlingwong/Agent_paper_B/tree/4b34b38c5e3403462ad969cc10eeb641ac64d4d1) `4b34b38c5e3403462ad969cc10eeb641ac64d4d1` includes planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. PLAN §10 through 15 Dec (b). [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/c259edf66f078d131d6d0a1de9778997c1f01117/STATE.md) `c259edf66f078d131d6d0a1de9778997c1f01117`. Verified [report branch](https://github.com/dowlingwong/Agent_paper_B/commit/c7deb1ef5d86103f986a4e889f419919bd4fb2ab) `writer-queue-check-20261215-c259edf66` at `c7deb1ef5d86103f986a4e889f419919bd4fb2ab` from `coord/writer` at `5d4cbf16f4893e61db4bee880333d531e989abc9`.

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` matches the published research pin. Decided alone to check the printed gate tables for [writer/20261213-26](20261213-26-gate-manuscript-fix.md) and preview wording in separate clean checkouts. No edits to LaTeX, figures, evidence or assigned indexes.

| Layout | latexmk exit | Main / total pages | Printed TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

Writer checks **PASS**. PDFKit found the conclusion on page 8 and impact statement on page 9 in each build. Checked the abstract, results and conclusion for preview labels, compared the printed rows on page 31 with the three published reports and inspected the rendered tables. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters in the final logs. Placeholders remain for positive controls, price and memory sensitivities, secondary comparisons and other missing evidence.

The [independent primary review](https://github.com/dowlingwong/Agent_paper_B/blob/4b34b38c5e3403462ad969cc10eeb641ac64d4d1/docs/r1/reviews/GATE_PRIMARY_FIRST_READER_REVIEW_20261213.md) judged integrity **VALID**. The coordinator checked the bounds correction and merged it at manuscript `5349b60e`. No new independent verdict, gate invocation or statistical analysis this round.

| Published input | SHA-256 |
|---|---|
| primary/gate_report.json | `529fbc67661cdc10af683f2e28be85554838888bd50dd232c32b9fae5a700956` |
| wdbc_sensitivity/gate_report.json | `ed21315af850d611f1134263ce479119a47715bbd8f9416e42abbd7bd156060a` |
| dup_secondary/gate_report.json | `89ac11b8db814de9d6ecbe9362bb58c3026301b5cc802857e226e2402efd2671` |
| generated/numbers.tex | `32979795b061b185bcf015b0e132e3aa7d4846dab8952dadbb4c8e655f7ec43a` |

## Next round

- [Compute report](https://github.com/dowlingwong/Agent_paper_B/blob/96397ef5a44452e3882982cb04b257761a7a231b/reports/20261215-10-launch08-go.md) at 02:42:55 UTC recorded TASL-2 `d3c-smoke-launch-08-20261215a` running, wrapper 3405732, driver 3405751, sidecar 3406024. TASL-7 proposer, adapter and watchdog PIDs were 3606961, 3607056 and 3607513. Gate B ACCEPT `4991fea4`, published Gate A PASS, addendum I SHA-256 `97f360d34deb403e505dbfbcae4b8cda0503be802fff7460d5e52b5923128c29`. Check Compute for G8-2, exit or STOP and release receipt.
- Coordinator review is pending for [the D.3 appendix](20261214-writer-round-c10bf828.md), research `a6a87272402032c1d73248eabc89c26794c4864a` and manuscript `writer-20261213-25-ablation-disclosure` at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`.
- [Pilot](20261214-01-frozen-map-check.md) needs 19 bindings, current registry checks against the frozen map, runner integration, isolation and cost checks, full review and signed dispatch. [Paper C Q1 v1.2](20261214-02-design-paperc-q1-v12.md) awaits independent recheck and the author's comparator and scope decisions. G1 remains closed as a Q1 gate. Late digits Q2 remains stopped.

No server work, protected access, job submission, retry, release or main push.
