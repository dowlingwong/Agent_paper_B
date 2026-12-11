# writer/20261211-03 — D.3c engineering-scope (smoke) authorization draft (for the author's signature later)

All D.3c engineering units are delivered and worker-accepted: C1 hook, C4 featurizer, fixed fixture, A5 sidecar digests, seed-namespace
check, C7 outcome/analysis (Local) and C5 runner / C6 Y-audit / C8 sidecar placement (Compute 227; review a79fabfd accepted with minors).
Scope decided: PLAN §10 R1-D3C-SCOPE-Q1-Q8. Draft `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` per
docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md: smoke seeds (outside production namespaces), arms, nodes, caps (W = 20 + 80
calls), hosts/cards (Q6), GPU-h bound, what the smoke must record (proposal handling, arm parity, accounting, audit readiness, resource use,
the margin-reference check), STOP rules, and the exact code/harness commits + review commits to bind (leave hashes as `<pin>` where the
units are not yet on main). Leave the two author policy slots (`baseline_policy`, verify-seed policy) as marked `<author decision>` with the
recommended values (counted_in_w; per_call). No production declaration. Report path + sha for review.
