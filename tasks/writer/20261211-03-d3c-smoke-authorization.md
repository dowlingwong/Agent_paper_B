# writer/20261211-03 — D.3c engineering-scope (smoke) authorization draft (for the author's signature later)

All D.3c engineering units are delivered and worker-accepted: C1 hook, C4 featurizer, fixed fixture, A5 sidecar digests, seed-namespace
check, C7 outcome/analysis (Local) and C5 runner / C6 Y-audit / C8 sidecar placement (Compute 227; review a79fabfd accepted with minors).
Scope decided: PLAN §10 R1-D3C-SCOPE-Q1-Q8. Draft `docs/r1/authorizations/D3C_SMOKE_AUTHORIZATION_DRAFT_20261211.md` per
docs/r1/proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md: smoke seeds (outside production namespaces), arms, nodes, caps (W = 20 + 80
calls), hosts/cards (Q6), GPU-h bound, what the smoke must record (proposal handling, arm parity, accounting, audit readiness, resource use,
the margin-reference check), STOP rules, and the exact code/harness commits + review commits to bind (leave hashes as `<pin>` where the
units are not yet on main). Leave the two author policy slots (`baseline_policy`, verify-seed policy) as marked `<author decision>` with the
recommended values (counted_in_w; per_call). No production declaration. Report path + sha for review.

## Coordinator review 12 Dec: CHANGES REQUIRED (docs/r1/reviews/D3C_DRAFTS_CLAUDE_REVIEW_20261212.md, main) — apply S1, S3, S4, S5, S6, S7, S8
Smoke draft (892b0cb6…): S1 fill paper_commit 8d7b1a3e… / harness_commit 100dd560… and list the only fields the coordinator may complete
(29 pinned files must stay byte-identical); S3 state current fixture evidence (0af0a49c fixture + per-call integration at 100dd560 = one
funded verify), require a reviewed final-fixture receipt on 100dd560, add "a SKIP of a required test is a failure" to STOP; S4 counted_in_w
supersedes the spec's shared-start-measurement line; S5 write the review's PROPOSED reading (own idle sidecar ≠ foreign process; record per
campaign whether resident) clearly marked as the reading the author signs; S6 the C8 admission rule + bind max_foreign_processes = 0; S7 6.2
GPU-h is a reporting threshold over all held leases incl. retries, report only; S8 Q6(d) re-smoke needs a reviewed addendum; name
d3_sidecar_failures/v2 and the fallback prior. Also S2: name the live smoke driver (unbuilt) as a pinned unit needing tier-E review and that it
refuses to start unless the signed note reads approved: true. Keep approved: false. Push; the coordinator re-reviews.
