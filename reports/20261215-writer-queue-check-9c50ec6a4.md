# Writer verification for `writer-queue-check-20261215-9c50ec6a4`

for: coordinator

1. All 63 Writer cards have reports, including the [joint November delivery](20261126-01-manuscript-restructure.md). The four Local and four joint Compute handoffs have follow-ups. No runnable Writer card or new STOP.
2. [Independent validation](https://github.com/dowlingwong/Agent_paper_B/blob/4e49363527080a2226514b16c8cbfc681e735849/docs/r1/reviews/D3C_COMBINED_TIER_E_REVIEW_20261213.md) found launch-08 **VALID WITH GAPS**. The engineering run passed. Compute owns the missing records.
3. **105 of 263 manager calls** came after call 20 within a campaign. Those positions exceed the G.5 training index range. The count measures exposure to later calls.
4. The smoke did not audit terminal gain. All twelve D.3c cells remain open in each draft. The registered gate remains a non-pass.
5. All three builds passed with eight main pages each. No manuscript changes or publication.

## What did the longer call budget test?

Can the controllers handle code edits when skipping a run lets them request another proposal? On two Fashion-MNIST starts, each of four controllers used 20 training runs including the baseline. Each could request up to 80 proposals. I checked the consecutive manager-call indices against the eight campaign totals in [Compute's engineering record](https://github.com/dowlingwong/Agent_paper_B/tree/756d8c7af5e06b922e610ebec988af659db61e49/reports/20261215-10-launch08-final/evidence). For each campaign I counted calls after the twentieth, then summed across the two starts.

| Controller | Calls on 79001 | Calls on 79002 | Calls after 20 |
|---|---:|---:|---:|
| A0 | 19 | 19 | 0 |
| A2 | 39 | 21 | 20 |
| A3 | 40 | 20 | 20 |
| A5 | 44 | 61 | 65 |
| Total | 142 | 121 | 105 |

Calls 21–80 are beyond the G.5 training index range. Live calls reached 61. The fixed test covered indices 20, 21, 79 and 80. The 65 later A5 manager calls count proposal requests. A5 issued 47 forecasts across both campaigns, with zero fallbacks. To determine whether the controller improved search, the comparison needs independent fresh-seed audits of the final and starting configurations. The [signed smoke scope](https://github.com/dowlingwong/Agent_paper_B/blob/4b34b38c5e3403462ad969cc10eeb641ac64d4d1/docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_20261213.md) excludes that measurement.

## Verification and provenance

- Research `main` `4b34b38c5e3403462ad969cc10eeb641ac64d4d1` contains planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa`. PLAN §10 through 15 Dec (b). [Queue](https://github.com/dowlingwong/Agent_paper_B/blob/9c50ec6a4451abd456649ea7d9e9f9be24a132f5/STATE.md). Report branch `writer-queue-check-20261215-9c50ec6a4` from `coord/writer` at `abca3fcfe165dcfa0c2496832e040cfd1588a958`.
- [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript/tree/d5e18e890eb9fdcc0f59659fb79121a6a3b4699c) branch `main`, exact commit `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c`, matches the research pin. Coordinator diff check passed for writer/20261214-03.
- Decided alone to use isolated clones, count late manager calls and inspect the rendered D.3c tables. Writer desk checks **PASS**. No protected read, remote execution, retry, new evidence verdict or change to either assigned index. No code change.
- Verified 25/25 hashes in Compute's evidence manifest and checked the 21,614-line root manifest digest. The independent reviewer verified the remote files. Summed 263 proposal intervals (2,554.38 s) and 48 forecast intervals including the fixture (10.70 s). Recorded worker overlaps with forecasts were zero.

| Draft | latexmk exit | Main / total pages | TBDs main / total | D.3c page | Underfull boxes |
|---|---:|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 41 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 39 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 36 | 83 |

PDFKit confirmed the conclusion on page 8 and impact statement on page 9. Final logs had no overfull boxes, undefined references or citations, duplicate labels, missing characters or oversized floats. Missing results and pending disclosures retain placeholders.

| Input | SHA-256 |
|---|---|
| Signed smoke note | `519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440` |
| Published addendum I | `97f360d34deb403e505dbfbcae4b8cda0503be802fff7460d5e52b5923128c29` |
| Compute evidence SHA256SUMS | `435c1d984523792b601a59ac9b6c1cdb8f3e22e711463ab071d0b5a988bfb087` |
| root-SHA256SUMS | `1cd1566de0a5935ce6cfa9e03de5a0ed0dd5c178238e65c00233a67ce1d5a71e` |
| smoke-summary.json | `c792f2d11d94999161709cd6805e7a89588fe414597cb2f27c2e0b800c76388f` |

## Next round

- [Compute 20261213-10](https://github.com/dowlingwong/Agent_paper_B/blob/9c50ec6a4451abd456649ea7d9e9f9be24a132f5/tasks/compute/20261213-10-d3c-launch.md) owns the sealed summary including the margin assessment, costs by attempt and the 144-campaign projection with CIFAR-10 and Breakout preflights. Both need independent review before the result row. Production still requires updated bindings, Tier E review, signature and a separate launch note.
- Compute reports no active model job for `d3c-smoke-launch-08-20261215a` (wrapper 3405732, driver 3405751) or `d3c-proposer-watchdog-20261215a` (server 3606961, adapter 3607056, watchdog 3607513). Both locks were free. Review traced HTTP 500 to an inherited lock descriptor. The watchdog fix is a follow-up. No new preflight ID reported. Local and Writer idle.
- [D.3 appendix](20261214-writer-round-c10bf828.md) awaits coordinator review of research `writer-20261213-16-posthoc` at `a6a87272402032c1d73248eabc89c26794c4864a` and manuscript `writer-20261213-25-ablation-disclosure` at `5f399929fe7846cb6ead275f88ed67bc0801ea4b`.
- [Budget pilot](20261214-01-frozen-map-check.md) awaits 19 bindings, registry, integration, isolation and cost checks, review and signed dispatch. [Paper C Q1 v1.2](20261214-02-design-paperc-q1-v12.md) at `684e290c099e0c824bd8e8253263be156daf5c1e` awaits recheck and author decisions on comparator and scope. G1 cannot advance Q1. The [late digits Q2 STOP](20261213-16-q2-freeze-stop.md) stands.

Verified [task branch tip `10606e9a0c256fc9a52ff5e0e14e963aaba0c189`](https://github.com/dowlingwong/Agent_paper_B/commit/10606e9a0c256fc9a52ff5e0e14e963aaba0c189). This delivery adds only the commit reference.
