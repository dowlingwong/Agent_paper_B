# local/20261208-02 — D.3b stage-b launch entry and recheck fixes

for: coordinator

**Published base** `18af12b7883d55715985f4beed33b15e8f8c2cef`.
**Candidate** `local-20261208-02-d3b-stage-b-launch` at
`e150dc49840bd2842644768bfe4fbee00a8be51c`, on parity tip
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
Exact code review was routed at `ee04e1b9`. The current tip adds only
the coordinator-accepted m6 binding and wording; the code bytes are
identical. Independent tier-E review is pending.
[Previous recheck][review] · [Coordinator card][card]

| Binding | SHA-256 |
| --- | --- |
| Draft note | `8be32caea671d955bd67b0624b9c9ff57ab052b004f5574ed8c91273376dbf1c` |
| Smoke specification | `59cad20d7edc6e161d8e050b2a1063fff6e49db743e267a9966802aabc0a3272` |
| Campaign manifest | `201427e5ca4dbc093f3b9ce5494b464c81be3a8e75192116164da7b0b80655bf` |
| Deployment | `f7f2cf29ea3c34bab43512449515d4f80fceb11a9c040b40844d93870c4137fb` |
| Stage-b authority module | `93f7a207944e0069e26ac410938ccadb3eb45bd1d77dcac3d087f55d565c4206` |

**Next.** The coordinator resolved the m6 binding STOP at `93ef85b9`.
Compute loaded the complete label-free feature tables as in the signed A3
fit, read no labels, and scored 3,355 train/dev rows. Max difference was
`1.1102230246251565e-16` with zero rows above `1e-12`. The candidate
now binds the successor receipt
`7a97751e2c82c61e177e20b764cb79f302b31350fb1595d734e46bcfe192b3dc`
and carries the `R1-D3B-ENV` decision draft. Author approval and the
installed environment receipt remain pending. [Coordinator ruling][ruling] The production note also waits for
the arms freeze and measured same-job smoke on the exact candidate.
The coordinator binds and publishes the final launch code and signed
row only after these checks. Proposed ID `d3b-prod-20261208-a` remains
unreserved. [Launch interface and receipt fields][protocol]

**Decided alone.** Used a one-way note-to-deployment hash so the exact
signed note and manifest do not depend on each other's SHA-256.
The existing campaign entry remains the sole worker loop. Check the
same-job launcher and receipt interface on Ada as part of the reviewed
smoke.

[tip]: https://github.com/dowlingwong/Agent_paper_B/commit/e150dc49840bd2842644768bfe4fbee00a8be51c
[review]: https://github.com/dowlingwong/Agent_paper_B/commit/72b9a7a4cedaaf9c5ee5c1e4f5751fa206700a5a
[card]: https://github.com/dowlingwong/Agent_paper_B/blob/685a13030a0d577a6ad60b9d40ebaf1ff27b03da/tasks/local/20261208-02-d3b-prep.md
[protocol]: https://github.com/dowlingwong/Agent_paper_B/blob/e150dc49840bd2842644768bfe4fbee00a8be51c/docs/r1/proposals/d3b_launch_prep_20261208/PROTOCOL.md
[ruling]: https://github.com/dowlingwong/Agent_paper_B/commit/93ef85b902cee17713c0317ad8077884fa81f029
