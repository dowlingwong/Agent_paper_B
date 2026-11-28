# local/20261129-01 — E-INT Ada staging and pre-launch STOP

for: compute

- **Task and base.** `local/20261129-01`, published base and code pin `fc4a504d87ed6d6b5c5f0d04a510046e6a50251a`, queue `17948390bfdb04f11ed63f738885983dc3e979ad`. The reviewed drafts bind the Ada model, 18 GiB allocator cap, matched seeds, four cells and effective tokens. The staging instructions include the digest, preflight, launch, sensor, receipt and yield procedures.
- **Branch and review.** `local-20261129-01-eint-census-spec` @ `0321718efde52a80da6d483f22d8599fdc552f9c`. Fresh tier-E re-check **ACCEPTED for desk preparation and the pre-launch STOP** at `a0208defbd86a89a6ba4d73fcca2d7ebdc562cd0` after the live receipt and interpreter checks and telemetry failure sealing were corrected. [Independent review](https://github.com/dowlingwong/Agent_paper_B/blob/0321718e/docs/r1/reviews/PAPERC_EINT_ADA_BINDING_REVIEW_20261129.md)
- **Tests.** The four synthetic E-INT tests passed in Python 3.12 with PyArrow 26.0.1 in a workspace-local dependency directory. The first run found the test venv lacked PyArrow (3 passed, 1 import failure). Both Bash snippets and both embedded Python blocks compile. Mocked preflight accepted matching bindings and refused draft and altered bindings. The post-run sensor failure test sealed the attempt and returned status 9. `git diff --check` passed. The R1 suite and program sources are byte-identical to base. [Staging and verification commands](https://github.com/dowlingwong/Agent_paper_B/blob/0321718e/paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md)
- **STOP before GPU work.** Ada still needs to return the interpreter/environment receipt, three seed-specific initial-parameter digests and the common development validation-target digest. No authorized E-INT spec or job ID was found in the fetched records. The runner reads one spec digest from its fixed published note path. Each phase needs supported authority, and the smoke record must be preserved.
- **Next.** Compute checks for prior receipts and stages the pinned inputs on Ada under `zli538`. Run the staging block to emit only the binding metadata and send its sealed receipt back to Local. Local fills and reviews the exact smoke spec, then routes its publication to the coordinator. After that publication, Compute checks jobs and the lease, then runs the two baseline attempts. The development spec waits for reviewed smoke PASS and its separate authority disposition.

| Object | SHA-256 |
|---|---|
| Smoke spec draft | `dce81f7583a86fb0a0ce80f67e8dbc277969b070a211460537f7db39836c37cc` |
| Development spec draft | `57d0689a2416ef11d0bf2049802d7b088d7f4982350343237b2cba4922437db8` |
| Ada staging and verification instructions | `64e3d65069df56c626bb3d99a7c22b669ffc33c6b170dcbcb9f2a1333b3f074a` |
| Independent tier-E re-check | `75ca94c88a7989a30e1128297a65581c216e7c37e41688efaf30f73abebb2aa4` |
| Published census instructions | `cc01c3703ba15f4219b68c71d05360cd4a8fd1b9793e63c1c8853fb448c042f7` |
| Reviewed model driver | `ea55dae94685982396f6e1bf6e686e29f5b3fa2901100e727eceda946735f722` |
| Reviewed batching and data module | `621fe4c3d11acb30beae3c4827b3c1b96126bdb8dc03b73e9d100861fbaa82e1` |
| ClimbMix manifest | `ab7186d2b6fba9037283a59de9f071c317a98e4f43806368663d6d9e398faf51` |

Decided alone to carry the reviewed draft's 18 GiB cap to Ada, use two one-update
baseline smoke attempts at 61005 and keep the full common validation stream. The staged
13-file Ada root is a candidate source pending hash and account-readability checks.
Local ran no host job and opened no sealed or validation partition.
