# local/20261201-04 — Paper C digits E2 relevance pilot: implementation, pins and the launch authorization draft (R1-PAPERC-E2-STAGE-A)

Author decision R1-PAPERC-E2-STAGE-A (`main` `157888da3`): the **relevance pilot** scope and ceiling are approved (60 `digits_mlp` roots, SPT-1 at `h = 0`,
≤ 4,800 manager calls, ≤ 13,860 CPU executions); the **paired-fork component is not** (later release). Per the reviewed design
`paperC/docs/PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md` §1, §3, §5, deliver as one reviewed unit: (1) the B11 implementation for the pilot only (eligible-
decision extraction, the campaign-cluster relevance estimate and bands, stakes via C(a)'s K = 10 fresh audits, coverage and exclusion reporting,
"relevance unevaluated" rule) with tests on synthetic fixtures; (2) the seed registry extension for `[54000, 54060)` and `[10500000, 10560000)` with the
disjointness checker over C(a)/C(b), D.3 and all registered namespaces (and a colliding-fixture test); (3) exact runner, harness and runtime pins, a
resource window that yields to Paper B (deepthought2 or deepthought CPUs as available; proposer route and host named), the ceiling enforced in code,
binding checks and the sealing procedure; (4) an unsigned launch authorization draft for the author. Full suite base vs merge for code; tier-E review.
No job is submitted. Priority: first for Local.
