# compute/20261129-14 — freeze from `8757d8e1`; relaunch kev-4b; then the E-INT development census

**Freeze window:** from `main` `8757d8e1` the coordinator merges nothing to `main` until you report kev-4b ended (sealed or STOP). Relaunch `kev-4b` now from stage
`ada-6` per `compute/20261129-12`, cloning exactly `8757d8e1` (the attempt-1 seal is delivered). Report its launch and its end.
**E-INT development census** (published `docs/r1/authorizations/paperc_eint_census_dev_20261129.md`, guard on `main`): run the four cells on a free Ada card under
the per-card lease, yielding to P.4 and D.3a; it does not depend on `main` staying put beyond its own start check (confirm from the launcher). Record + review.
Also: the qwen3.5-4b-base retry finished (`stop: None`, 2.36 GPU-h); seal it.
