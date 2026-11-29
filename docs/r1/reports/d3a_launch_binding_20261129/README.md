# D.3a revision 7 launch binding for P9

Task `local/20261129-14`. The coordinator named published paper commit
`421559da246170f3dcc53a815f5151b58821d6fb`. The
[unsigned authorization draft](../../authorizations/D3A_AUTHORIZATION_DRAFT_20261122.md)
records this pin and the P10/P11 verdicts. P9 is pending.

## Checks at the paper commit

[P10/P11 transcript](P10_P11.txt) records the clean checkout, named commands, hashes and
outputs. P10 returned PASS for 160 seeds spanning 20010–20801. The analysis script and tests
matched frozen rev 7 §14. P11 returned 53 passed, including 18 passing subtests counted
separately by pytest.

## Ada route records

The [historical Ada route](../d3a_production_ada_20261129/D3A_ENGINEERING_ADA_20261129.md)
supplies the reviewed environment, layout and renderer. Its 82 root checksum entries,
including the bound capture seal, passed. In a scratch copy Local updated the manifest's
pre-declaration path and digest to frozen rev 7 and invoked the published
[renderer](../d3a_production_ada_20261129/render_records.py) twice with
`--repo-commit 421559da246170f3dcc53a815f5151b58821d6fb`. Both renders were byte-identical.
The published [record checker](../d3a_production_ada_20261129/check_records.py), pointed at
the new directory, passed with the pinned harness `9bb416805175149eb87b71f28d77530572aa4bce`
and file pin checks enabled. The historical and new JSON objects match apart from the
pre-declaration, manifest digests, checkout pins and the updated ledger purpose. All 53
entries of [ROUTE_SHA256SUMS](ROUTE_SHA256SUMS) passed.

| Record | SHA-256 |
|---|---|
| [Manifest](manifest.json) | `2b7e4470888f8047905ba80c064c09bda8d5cf1c70a15a4c8939c684ae16f577` |
| [49-chunk matrix](chunk_matrix.json) | `c0c3511309b8aa82ef60a43e9d1e57994261778519b111d718a859b274cc7a1f` |
| [Representative A0 record](launch_A0_digits_mlp_r0.json) | `984c5492c5d8982f19af0f4a08758c4e98757b402ab2f34e01a1fbeff83a3018` |
| [Engineering run ledger](run_id_ledger.json) | `4fc3212147ef6607afff99bdeedfd5a31080b57360ad761c62b458890cfbb494` |
| [Route seal](ROUTE_SHA256SUMS) | `835417a2b870a199b0359df028aad34da15cc88e03f281ef0a5526f7918f6022` |

The records carry engineering ID `d3a-eng-rev7-ada-20261129-a` and a null production ID.
The ledger's host observations are historical. Verify the exact Ada launch volume
(at least 1 GiB free), the attempt ledger, live leases and the endpoint-to-lease identity
at deployment. The endpoint guard applies before each chunk. Local performed only desk
checks on published metadata and synthetic test inputs.

## Publication dependency

The draft requires byte-identical authority files against published main at launch.
The eventual signed note and its PLAN row are later publications than `421559da`.
For the author at P9, recommend the [B.2 authority overlay precedent](../../authorizations/c3_b2_addendum_20261117.md)
for D.3a explicitly. Keep the detached code checkout at the bound commit and verify the
launch worktree's authority bytes against the freshly fetched published copies. If the
coordinator instead names another launch commit, repeat P10/P11 and review a new
binding. The draft retains the existing STOP for unequal authority bytes.
