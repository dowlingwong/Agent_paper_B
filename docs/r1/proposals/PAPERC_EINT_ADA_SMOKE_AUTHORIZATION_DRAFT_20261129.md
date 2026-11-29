# Paper C E-INT Ada smoke authorization draft

Under R1-PAPERC-EINT-CENSUS, this draft binds the
[smoke spec](../../../paperC/census/eint_ada_smoke_bound_20261129.json) for two
fresh baseline attempts at seed 61005, on one empty RTX 6000 Ada card under
`zli538`. Each repeat has one 8,192-target update and the common 65,536
development validation targets. The 18 GiB allocator cap and the
[receipt, sensor, lease and yield procedure](../../../paperC/docs/PAPERC_EINT_ADA_BINDING_20261129.md)
apply. The [staging receipt](../reports/paperc_eint_staging_20261129/STAGING.md)
must match a fresh CPU-only verification on the launch runtime.

The fixed publication path expected by the runner is
`docs/r1/authorizations/paperc_eint_census_20261127.md`. The coordinator
routes approval and publication of the exact smoke spec. Compute checks current
attempt IDs and the lease before starting the repeats. Paper B has priority on Ada.

The [development spec](../../../paperC/census/eint_ada_development_bound_20261129.json)
requires reviewed smoke PASS and its own published binding. Preserve the smoke
note and both sealed repeat receipts when arranging the development binding.

```text
task: local/20261127-20
approved: false
paper_commit: fc4a504d87ed6d6b5c5f0d04a510046e6a50251a
spec_sha256: 7b984fe2c28dde2dbfab1a6df9b86f19c92bd1393fa993e7b4438d5af12f0ea2
review: 2fe76523e715cc855cbb65851c5c0e1297650025da866d050e35c9b1c4595b9b
```
