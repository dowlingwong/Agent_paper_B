# Independent tier-E review of D.3 pre-declaration revision 7

29 November 2026 · `local/20261129-09` · Fresh Codex reviewer `d3_rev7_review`

**ACCEPTED** for author signature. Reviewed draft `fb1e3d8b5c442089e19dbd4aa5ec7146df8ba14a` on published base `5fecf08a30a3b8b7cd05471192e479f379673db5`. No new findings. [Draft](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md) · [PLAN §10](../PLAN.md#10-open-decisions)

- Compared the complete revision 6 → 7 diff line by line and verified that the commit adds only the draft. The changes cover the draft metadata and changelog, Ada placement and runtime in §2, its audit-host disclosure in §7.2, the wording-unit output clarification and pins in §7.4, §9 and §14, and the matching route STOP in §10. The five declared reading rules, the secondary outcomes, the design, seed blocks, budgets, statistical semantics and 18.53% stage worker-failure STOP carry forward. The frozen revision 6 blob is byte-identical on base and tip. `git diff --check` passed. [Frozen revision 6](../authorizations/D3_PREDECLARATION_DRAFT_20261128_R6.md)
- Matched the draft to both Ada manifests and the P7 observed record. Both stages bind the recorded `ucrtasl`/`zli538` route and one RTX 6000 Ada per instance under its per-card lease. Python 3.11.12, its resolved interpreter digest, all four audited package versions, the shim digest and the installed `llama-server` build and binary digest agree with the published route. The recorded P7 argv matches the manifest, including context 32768, single slot, Jinja, thinking disabled and q8_0 K/V. The cache prompt capture resolves to false. The GGUF and harness pins agree. Rechecked all 14 `openml_climate` arm/seed pairs and the worker-gate arithmetic, 46/276 = 16.67% ≤ 18.53%. The deepthought audit retains Python 3.13.15 and the same audited package versions. [Ada environment and P7](../reports/d3a_ada_20261129/ENVIRONMENT.md) · [Published P7 review](D3A_ADA_P7_REVIEW_20261129_RECHECK2.md)
- Verified the 82 root and 22 capture seal entries in the published engineering record. All 49 unique node/arm rows resolve to the expected launch-record digest and shared manifest digest, bind seeds 6201–6218 and repetition 0, and carry the engineering ID. The exemplar is byte-identical to its matrix record. The matrix, ledger and launch records keep `production_run_id` null. The published production review’s M4 and M5 caveats concern a process-list capture and a driver comment. The draft makes no claim that relies on either. [Engineering record](../reports/d3a_production_ada_20261129/D3A_ENGINEERING_ADA_20261129.md) · [Published production review](D3A_ADA_PRODUCTION_REVIEW_20261129.md)
- Rehashed the reviewed wording-unit Git blobs at `1520be3ffac3bb23135fd8c2d3a211009fff6335` and matched both pins in §9 and §14. The §7.4 clarification agrees with that review and the code. Row IDs serve as routing metadata and the legacy headline field is null. The draft status is `frozen: false` and `approved: false`, with signature and freeze time pending. This review used committed files and engineering metadata. It required no host access, model job or sealed partition read. [Independent wording review](https://github.com/dowlingwong/Agent_paper_B/blob/1520be3ffac3bb23135fd8c2d3a211009fff6335/docs/r1/reviews/D3_REPORT_WORDING_YW_REVIEW_20261129.md)

| Object | SHA-256 |
|---|---|
| Frozen revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Reviewed revision 7 draft | `63e4f85d242e173f1253a075e4f749091aa13ff38a96ecc6382d71910d60fae8` |
| `r1/c3/d3_analysis.py` | `e10118d32203b77e35399c72ddd63f442dd3fb137b2f6f72830ffd69576c42bb` |
| `r1/tests/test_d3_analysis.py` | `704b599d17fa7241e75324f4a179cf09aae5ec280fcdda4f39dc7746c43f5229` |
| P7 worker gate | `bac3ccbb655ccc2e82a1a658f294d6d142ea703b8960f3aa636390f3017a9ee9` |
| Ada engineering manifest | `3278871ba30666eea4b5bb2de068f19df4f1bc1c86b349dcd6be29e7335cc051` |

After the author signs, the coordinator freezes revision 7 and publishes the wording unit with it. Step (8) and the Ada authorization rebind follow. The production run ID stays reserved until P9.
