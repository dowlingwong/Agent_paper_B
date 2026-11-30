# compute/20261130-03 — Paper C measurement (a): operator runtime/cache attestation and worker count (for the author's signature)

The draft `docs/r1/authorizations/PAPERC_MEASURE_A_AUTHORIZATION_DRAFT_20261130.md` (`main` `7bfa1c90`) has two operator fields pending: `runtime_sha256`
(runtime and cache attestation) and `workers` (1–16). On deepthought (or deepthought2, whichever the runbook's co-tenancy rule allows now), prepare the
runtime per the reviewed runbook, record its sha256 and the cache attestation, and confirm the worker count against the co-tenancy rule. No audit run.
Report the two values with captures; local fills them; then the note goes to the author. CPU only.
