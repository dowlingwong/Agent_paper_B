# local/20261208-02 — D.3b stage-b launch entry and recheck fixes

for: coordinator

**Published base** `18af12b7883d55715985f4beed33b15e8f8c2cef`.
**Candidate** `local-20261208-02-d3b-stage-b-launch` at
`ee04e1b968bc98f2339c883d0244a972f2e58f25`, on parity tip
`8be8f38a047e379b7870e1ca54894b16a46f89f9`. The stage-b entry checks the
published author row, signed note, reviewed checkout, deployment roster,
freeze, environment and nine-case smoke. It uses the existing A3/A5
factory after live CPU and GPU lease and endpoint checks. The A5 service
has a P.4 entry point using the frozen pin. On `SidecarLost`, the chunk
seals the interrupted scene for the operator's existing retry ledger.
[Candidate branch][tip]

**Review and tests.** The previous pair was ACCEPTED WITH MINORS at
`72b9a7a4`. This candidate applies m7/m8 and the n3/n4 smoke text. It
requires the frozen A3 prior digests, no train/dev row differing by more
than 1e-12, and determinism within D.3b. 106 focused tests passed, with
synthetic regressions for authorization, roster, receipts, sidecar health
identity and interruption sealing. The full-suite comparison is queued.
The exact new code and draft bindings await independent tier-E review.
[Previous recheck][review] · [Coordinator card][card]

| Binding | SHA-256 |
| --- | --- |
| Draft note | `40f5c595f19dd87bbd86b92a5eca45b395d3db2851ad00bfc4885d0b7b1409d3` |
| Smoke specification | `59cad20d7edc6e161d8e050b2a1063fff6e49db743e267a9966802aabc0a3272` |
| Campaign manifest | `cc1f966629cda13334eea3a419aa0e92aff9c848163a10f0d7628499866e68bc` |
| Deployment | `4e06fac409e84e6baa3985e7cb3e30012cfaa38b0da87aa5503ba23466d4d5e6` |
| Stage-b authority module | `93f7a207944e0069e26ac410938ccadb3eb45bd1d77dcac3d087f55d565c4206` |

**Next.** Compute's m6 train/dev-only A3 reproduction receipt is
pending. The 6,658-row comparison remains recorded as a disclosure and
has no binding authority. On receipt, the environment decision can
follow independent acceptance. The production note also waits for
the arms freeze and measured same-job smoke on the exact candidate.
The coordinator binds and publishes the final launch code and signed
row only after these checks. Proposed ID `d3b-prod-20261208-a` remains
unreserved. [Launch interface and receipt fields][protocol]

**Decided alone.** Used a one-way note-to-deployment hash so the exact
signed note and manifest do not depend on each other's SHA-256.
The existing campaign entry remains the sole worker loop. Check the
same-job launcher and receipt interface on Ada as part of the reviewed
smoke.

[tip]: https://github.com/dowlingwong/Agent_paper_B/commit/ee04e1b968bc98f2339c883d0244a972f2e58f25
[review]: https://github.com/dowlingwong/Agent_paper_B/commit/72b9a7a4cedaaf9c5ee5c1e4f5751fa206700a5a
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/685a13030a0d577a6ad60b9d40ebaf1ff27b03da/tasks/local/20261208-02-d3b-prep.md
[protocol]: https://github.com/dowlingwong/Agent_paper_B/blob/ee04e1b968bc98f2339c883d0244a972f2e58f25/docs/r1/proposals/d3b_launch_prep_20261208/PROTOCOL.md
