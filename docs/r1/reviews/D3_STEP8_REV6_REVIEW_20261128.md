# Independent tier-E review of D.3 step (8) on frozen revision 6

**Verdict: ACCEPTED** for step (8), the unsigned D.3a draft and the documented production launch hold.
Local recorded this verdict from a fresh Codex reviewer who did not author the change.

The reviewer compared task `local/20261128-21` at `6436255c90cc6f5e6cb3a915c9bea42bc50fd8f6`
against published base `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a`. The initial review
at `042626839f3fe1bce82a8dc1ffcbde574a429cb5` found a comment citing the superseded
R1-D3-PREDECL-R5 row. The comment now cites R1-D3-PREDECL-R6. The re-check found a comment-only
diff and clean `git diff --check` output.

## Checks

- The D.3a draft binds the frozen revision 6 path and SHA-256. The production assembly API and
  CLI inherit that path by default. G7 rejects revision 5 and mutated declaration bytes and refuses
  a write with a different digest. The separate HPO-REF builder uses the same constant and rejects
  revision 5 and a bogus digest.
- The synthetic outcome table, integration, HPO-REF and pinned analysis test set returned
  **122 passed, 1 skipped** at the initial code tip with a clean harness at
  `9bb416805175149eb87b71f28d77530572aa4bce`. The re-check found no executable change.
  `python -B -m r1.c3.d3_verify_namespaces` passed for all 160 seeds, 20010–20801, on the
  candidate. The candidate checks leave launch P10 and P11 pending.
- PLAN, the frozen declarations, the pinned analysis and its tests, the verify-seed checker, and
  the G2 constants are byte-identical to the base. The draft still has `approved: false`.
- R1-D3-PREDECL-R6 carries the accepted screening decision and P7 forward. P7 measured
  50 failures in 276 charged worker runs (18.12%) against the 18.53% threshold. The production
  route and the endpoint guard are cited at `c66603ae` and `4196ec47`, respectively.

## Production launch hold

The ledger allocates `d3a-prod-20261128-a` as unused. The latest Compute report records
no D.3a submission. The production manifest still pins revision 5, and the launch exemplar
and 49-row matrix bind that manifest's hash. The driver uses `taskset` on the probe and
server, while the scoped chunk command and its workers have no recorded 16–31 affinity check.
The interpreter and package shim can be overridden. The driver records no fail-closed
checks for their frozen hashes.

Compute needs to deliver an independently reviewed revision 6 manifest and regenerated dependent
records, and verify the pinned runtime, endpoint and leases as well as chunk and worker affinity
inside the production scope using a check that starts no campaign. Local then binds the exact SHA
and reruns P10/P11 there before the author signs P9 and the coordinator publishes. No host was
contacted, no job was submitted and no sealed partition was opened during this review.

| Object | SHA-256 |
|---|---|
| Frozen revision 6 | `a3026628b0fce2a05e862323d3572d4b08f008a234b5196dee75013069e02227` |
| Frozen revision 5 | `700d93cac277a23f527f20a49f8606987e63f615547b435cf924b2706ec778ad` |
| Unsigned D.3a draft | `67b669d8ce4ff81391c1ac70442300a11219c51c0ab40063e48224ea10890331` |
| Pinned analysis | `c0be039905e682e8b1702542e16607f09daf30a59be3363bbdf5a85c64a484ce` |
| Pinned analysis tests | `c6c56c332d838db0acb2260ad7dc0f1a0ef90cc3bd63849bbe30fd26bf6f01a4` |
| Verify-seed checker | `62a13172b028b315c92719da5fed184f0bbaa23739d44971259fcc07d9f9f6d2` |
| G2 constants | `4f5f686be8f0210bcb27dfe0968296d68cf54e7266fb72c9038e741163776a93` |
| Engineering manifest | `426705844e6dc35f1a8f16f17a1098df6e384db792014fd0e3e0b516b8eb4fa3` |
| Run ID ledger | `62becc147a2b321cd5c1b082ac451bedd0941662bff93d3cfb06374639cd9d38` |
| Production driver | `00c04cc8343b672308c8ceb57458b9af4e7ae869972e39087a2ff8bf58410e3c` |
