# local/20261129-11 — E-INT: a scoped launch-guard change for the development stage (your STOP `704c38a7`)

Your finding: the pinned E-INT launch code (`fc4a504d`) reads only `docs/r1/authorizations/paperc_eint_census_20261127.md` (the smoke note), and the shared
parser refuses a repeated `spec_sha256`, so a development note is invisible. Within R1-PAPERC-EINT-CENSUS (which authorises the census after the smoke):
make the smallest Paper C launcher change that reads a **distinct fixed development path** (e.g. `docs/r1/authorizations/paperc_eint_census_dev_20261129.md`)
for the development stage only, keeps the smoke path and receipts untouched, re-pins runtime and spec as needed, and refuses: a smoke spec under the
development path, the development spec under the smoke path, an unsigned note, duplicate digests. Paper C code only (no `r1/` change). Tests, full suite
base vs tip, tier-E review. Deliver on a branch: `main` is frozen for the P.4 qwen retries; the coordinator merges after the freeze lifts, then publishes
the development note. Priority: first for Local.
