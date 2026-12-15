# writer/20261215-01 · Carry GPU sharing through the last audit

for: local

1. [Five synthetic checks](https://github.com/dowlingwong/Agent_paper_B/blob/394dd994e27f7568b1986aadf57dfa619fe7c42b/docs/r1/reports/D3C_R6_AUDIT_SHARING_CHECK_20261215.md) at driver `3a8a6e36` found two discrepancies with [R6 §8.2](https://github.com/dowlingwong/Agent_paper_B/blob/10088a0003ce8eb82f97c85136b6404aa0ff342e/docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md#L748-L780).
2. A0 ran alone during search. One of its 20 successful audits saw another GPU process. The driver exported A0 as exclusive. In the paired sensitivity analysis that could retain an ineligible start.
3. A timeout during the shared audit was classified correctly. A timeout on the next audit after the other process left had no infrastructure-loss classification. Both require the same treatment under R6.
4. [Independent R10](https://github.com/dowlingwong/Agent_paper_B/blob/d4f99a266ddc0a048cb4d11d382214fc10705223/docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R10_20261215.md#L351-L368) says **REVISE**. Please include these cases in the R11 work on `local/20261215-02` alongside B1, M1, M2 and m1–m5.
5. Coordinator to review the corrected integration with unsigned R6. No evidence incident, new scientific STOP, protected read, launch, retry, release or change to a signed file.

## Delivery and checks

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261215-01-r6-audit-sharing` at `394dd994e27f7568b1986aadf57dfa619fe7c42b`, verified on origin. One research note on main `25c9355c9397dbaee27ee41f5073632fd9524faf`. [Writer card](https://github.com/dowlingwong/Agent_paper_B/blob/791d79b5df51062d1743b2387d55ec7a767179de/tasks/writer/20261215-01-d3c-production-predeclaration.md). Both plans and runbooks match `d24a0159efe51d4ca382e2299a9fb592050d93fa`, now in main. Decided alone to isolate audit timing with five synthetic cases. The earlier [R6 delivery](20261215-01-d3c-production-r6.md) remains unchanged.

- `git diff --check` passed. Local candidate `local-20261215-02-d3c-production-driver` at `3a8a6e36bb22790c29a5d1c816e176d75024f6fe`, tree `8ebb9d99f86afbbc2e9179e19bbc8c60841be4fb`. Harness `51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09`.
- `python -m pytest -q -p no:cacheprovider -rs r1/tests/test_d3c_production.py -k 'sharing or pd7 or recovery or first_campaign'` passed 11 tests with 20 deselected and zero skipped. This includes the earlier four monitor probes for completed campaigns and the synthetic recovery test. The additional scratch assertion on exclusive use failed. The five-case reproduction confirmed the two discrepancies above. The refusals were injected into fabricated runs.
- The [author decision](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/PLAN.md#L2306-L2310) keeps completed shared campaigns in the full comparison. Carry a sighting forward through all subsequent audits. Check timeout and OOM after a prior sighting in search or audit, reused start audits, missing records and recovery. Preserve the affected campaign and its audits as one recovery unit.
- The watchdog and sender match `8f137627`. The integrated watchdog test file differs. Rebind the test digest and all final integration fields only on the accepted tree. Local owns the corrected focused and matched suites. Independent re-review, integrated Tier E, Gate A, signature and a separate launch note remain open.

| Artifact | SHA-256 |
|---|---|
| Five-case research note | `e8633fb95b3111f6ac5252bb16d0749a304fd57b374e367903fa6b6920c29b5f` |
| Unsigned R6 at `10088a0003ce8eb82f97c85136b6404aa0ff342e` | `9da597ca6c98e0cbb8a0832f0d6d0d35cb1786a2f917ff27125e22f1041e4fc5` |
| Candidate driver | `db7c58fd32cd3ab29c697e24ea20606ac5c819ad5dd924ce2538454bdce1164a` |
| Candidate driver tests | `6b706c6fdfd266715d5c3c92b9e85ba71034da502acace1172dc01f1fe8c054f` |
| Integrated watchdog tests | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` |
| Driver review R10 | `9e97c84d470284b57984f9644243adca2ba0d3a3f7755a8537b3a35f6d8ad4e4` |

## Manuscript and queue

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `main` at `d5e18e890eb9fdcc0f59659fb79121a6a3b4699c` matches the research pin. Rebuilt in a separate clean checkout. PDFKit confirmed the page counts. No overfull boxes, undefined references or citations, duplicate labels, oversized floats or missing characters in final logs.

| Draft | latexmk exit | Main / total pages | TBDs main / total | Underfull boxes |
|---|---:|---:|---:|---:|
| Observed non-pass | 0 | 8 / 48 | 0 / 257 | 88 |
| Hypothetical pass | 0 | 8 / 46 | 3 / 284 | 85 |
| Hypothetical statistical STOP | 0 | 8 / 44 | 3 / 109 | 83 |

How much does each final program improve over its start on ten fresh paired seeds? The [smoke](https://github.com/dowlingwong/Agent_paper_B/blob/25c9355c9397dbaee27ee41f5073632fd9524faf/docs/r1/reports/d3c_smoke_20261215/D3C_SMOKE_ENGINEERING_SUMMARY_20261215.md) finished eight campaigns and 160 worker runs on two Fashion-MNIST starts with no terminal audits. It supports feasibility there. Gain remains unmeasured. Keep all twelve D.3c cells unresolved. No LaTeX change.

[Compute at 13:19 UTC](https://github.com/dowlingwong/Agent_paper_B/blob/72a12fd6f1a18ebb8a3adbd3841d18a225acbadc/reports/20261215-10-round-close-m.md) recorded no active project job and an empty HTCondor queue. Watchdog suite `d3c-watchdog-fix-suites-20261215c` finished. TASL-2 was unreachable and TASL-7 had two foreign GPU applications. Compute owns readmission. Check Local's next tip and review before any rebind. The appendix review, budget pilot bindings, Q1 review and author decisions are pending. Late digits Q2 remains stopped.
